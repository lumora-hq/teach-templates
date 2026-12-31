#!/usr/bin/env python3
"""Makes a catalogue: the numbered set of templates that Teach is given. PUBLISHING.md says how
these steps are used. Merging to main changes no catalogue.

    release.py prepare --number 4 --commit <sha> --out <folder> --notes <file>
                       [--live <folder of the live catalogue>] [--hold <ids>] [--remove <ids>]
    release.py verify <folder> --number 4 [--published]
    release.py site <folder> --out <folder> [--live <folder of the live catalogue>]
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

import build
from check import CATEGORIES, KEYS, check_template, read_json

INDEX_VERSION = 1
REPOSITORY = "lumora-hq/teach-templates"
ENTRY_KEYS = KEYS | {"id", "file", "preview", "bytes", "sha256", "previewSha256", "content", "formatVersion"}


class Stop(Exception):
    """Why a catalogue cannot be made or used, in words."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def content_of(package):
    """One value for what is in a notebook. A zip's bytes can differ with the computer that made it."""
    files = sorted(path for path in package.rglob("*") if path.is_file())
    return digest("\n".join(f"{path.relative_to(package).as_posix()} {digest(path.read_bytes())}" for path in files).encode())


def names(words):
    return {word for word in re.split(r"[\s,]+", words or "") if word}


def write_index(folder, number, entries):
    index = dict(version=INDEX_VERSION, catalogue=number,
                 categories=[dict(id=key, name=name) for key, name in CATEGORIES.items()],
                 templates=sorted(entries, key=lambda entry: entry["id"]))
    (folder / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def prepare(out, number, live=None, hold=(), remove=()):
    """Fills `out` with catalogue `number`, and returns what changes for people who use Teach."""
    hold, remove = set(hold), set(remove)
    before = {entry["id"]: entry for entry in verify(live, published=True)["templates"]} if live else {}
    here = {folder.name: (folder, details) for folder, details in build.templates()}
    for name in sorted((hold | remove) - set(here) - set(before)):
        raise Stop(f"there is no template called {name}")
    for name in sorted(remove - set(before)):
        raise Stop(f"{name} is not in the live catalogue, so it cannot be removed: hold it back instead")
    if hold & remove:
        raise Stop(f"{sorted(hold & remove)[0]} cannot be both held back and removed")
    for name in sorted(set(before) - set(here) - remove - hold):
        raise Stop(f"{name} is live and is no longer in templates/: name it under remove, or hold it back")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    entries, changes = [], dict(added=[], changed=[], removed=sorted(remove), held=sorted(hold))
    for name in sorted((set(here) | set(before)) - remove):
        old = before.get(name)
        if name in hold:
            if old:
                keep(live, out, old)
                entries.append(old)
            continue
        entry = add(*here[name], out, live, old)
        entries.append(entry)
        if not old:
            changes["added"].append(name)
        elif entry != old:
            changes["changed"].append(name)
    if not entries:
        raise Stop("the catalogue would be empty")
    if not (changes["added"] or changes["changed"] or changes["removed"]):
        raise Stop("nothing has changed since the live catalogue")
    write_index(out, number, entries)
    verify(out, number)
    return changes


def add(folder, details, out, live, old):
    problems = check_template(folder)
    if problems:
        raise Stop(f"{folder.name}: {problems[0]}")
    package = folder / f"{details['name']}.lumoranotebook"
    content = content_of(package)
    if old and old["content"] == content:
        data = (live / old["file"]).read_bytes()
    else:
        with tempfile.TemporaryDirectory() as place:
            build.make_zip(package, Path(place) / "a.zip")
            data = (Path(place) / "a.zip").read_bytes()
    picture = (folder / "preview.png").read_bytes()
    # A file's name says what is in it, so nothing is ever replaced under a name already in use.
    entry = dict(details, id=folder.name, file=f"{folder.name}-{digest(data)[:12]}.zip",
                 preview=f"{folder.name}-{digest(picture)[:12]}.png", bytes=len(data), sha256=digest(data),
                 previewSha256=digest(picture), content=content,
                 formatVersion=read_json(package / "manifest.json")["formatVersion"])
    (out / entry["file"]).write_bytes(data)
    (out / entry["preview"]).write_bytes(picture)
    return entry


def keep(live, out, entry):
    for file in (entry["file"], entry["preview"]):
        shutil.copyfile(live / file, out / file)


def verify(folder, number=None, published=False):
    """Reads a catalogue as Teach would, and stops at anything that is not as its list says. One that
    was published before is not held to rules made since: it must always be possible to go back."""
    index = read_json(folder / "index.json")
    if index.get("version") != INDEX_VERSION:
        raise Stop("index.json is of a version these tools do not know")
    if not isinstance(index.get("catalogue"), int) or (number is not None and index["catalogue"] != number):
        raise Stop(f"this is catalogue {index.get('catalogue')}, not {number}")
    if not index["templates"]:
        raise Stop("the catalogue is empty")
    expected, seen = {"index.json"}, set()
    for entry in index["templates"]:
        name = entry.get("id", "")
        if set(entry) != ENTRY_KEYS or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or name in seen:
            raise Stop(f"index.json lists {name or 'a template'} wrongly")
        seen.add(name)
        for key, wanted, ending in (("file", "sha256", "zip"), ("preview", "previewSha256", "png")):
            if entry[key] != f"{name}-{entry[wanted][:12]}.{ending}":
                raise Stop(f"{name} has a {key} of the wrong name")
            path = folder / entry[key]
            if not path.is_file() or digest(path.read_bytes()) != entry[wanted]:
                raise Stop(f"{entry[key]} is missing, or is not the one that was listed")
            expected.add(entry[key])
        if (folder / entry["file"]).stat().st_size != entry["bytes"]:
            raise Stop(f"{entry['file']} is not the size that was listed")
        if not published:
            verify_template(folder, entry)
    for path in sorted(folder.iterdir()):
        if path.name not in expected:
            raise Stop(f"{path.name} does not belong in the catalogue")
    return index


def verify_template(folder, entry):
    """The checks of a template again, on what is in the zip and not on what is in the repository."""
    with tempfile.TemporaryDirectory() as place, zipfile.ZipFile(folder / entry["file"]) as archive:
        if sum(item.file_size for item in archive.infolist()) > 10_000_000:
            raise Stop(f"{entry['file']} is far larger inside than a template")
        for name in archive.namelist():
            if PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or "\\" in name:
                raise Stop(f"{entry['file']} has a file that leads elsewhere")
        root = Path(place) / entry["id"]
        archive.extractall(root)
        shutil.copyfile(folder / entry["preview"], root / "preview.png")
        (root / "template.json").write_text(json.dumps({key: entry[key] for key in KEYS}), encoding="utf-8")
        problems = check_template(root)
        if problems:
            raise Stop(f"{entry['id']}: {problems[0]}")
        package = root / f"{entry['name']}.lumoranotebook"
        if content_of(package) != entry["content"] or read_json(package / "manifest.json")["formatVersion"] != entry["formatVersion"]:
            raise Stop(f"{entry['id']} is not the notebook that was listed")


def site(folder, out, live=None):
    """What goes online: the catalogue, and the files of the one it follows. A list is kept by the
    network for some minutes, so someone can still be reading the one before."""
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(folder, out)
    if live:
        for entry in verify(live, published=True)["templates"]:
            for file in (entry["file"], entry["preview"]):
                if not (out / file).exists():
                    shutil.copyfile(live / file, out / file)


def notes(changes, index, commit, before=None):
    entries = {entry["id"]: entry for entry in index["templates"]}
    raw = f"https://raw.githubusercontent.com/{REPOSITORY}"
    lines = [f"{len(entries)} templates. " + (f"Compared with catalogue {before}, the live one." if before else "The first catalogue."), ""]
    for title, key in (("New", "added"), ("Changed", "changed")):
        if changes[key]:
            lines += [f"## {title}", ""]
            for name in changes[key]:
                lines += [f"**{build.escape(entries[name]['name'])}**: {build.escape(entries[name]['description'])}", ""]
                lines += [f'<img src="{raw}/{commit}/templates/{name}/preview.png" width="480" alt="">', ""]
    if changes["removed"]:
        lines += ["## Removed", "", *[f"- {name}" for name in changes["removed"]], ""]
    if changes["held"]:
        lines += ["## Held back", "", "As in the live catalogue, or left out if new:", "", *[f"- {name}" for name in changes["held"]], ""]
    return "\n".join([*lines, "Publishing this page by hand changes nothing in Teach. See PUBLISHING.md for how it goes live."]) + "\n"


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("prepare")
    one.add_argument("--number", type=int, required=True)
    one.add_argument("--commit", required=True)
    one.add_argument("--out", type=Path, required=True)
    one.add_argument("--notes", type=Path, required=True)
    one.add_argument("--live", type=Path)
    one.add_argument("--hold", default="")
    one.add_argument("--remove", default="")
    two = commands.add_parser("verify")
    two.add_argument("folder", type=Path)
    two.add_argument("--number", type=int, required=True)
    two.add_argument("--published", action="store_true")
    three = commands.add_parser("site")
    three.add_argument("folder", type=Path)
    three.add_argument("--out", type=Path, required=True)
    three.add_argument("--live", type=Path)
    given = parser.parse_args(arguments)
    try:
        if given.command == "prepare":
            changes = prepare(given.out, given.number, given.live, names(given.hold), names(given.remove))
            before = read_json(given.live / "index.json")["catalogue"] if given.live else None
            given.notes.write_text(notes(changes, read_json(given.out / "index.json"), given.commit, before), encoding="utf-8")
            print(f"Catalogue {given.number}: " + ", ".join(f"{len(value)} {key}" for key, value in changes.items()) + ".")
        elif given.command == "verify":
            print(f"Catalogue {given.number} is good: {len(verify(given.folder, given.number, given.published)['templates'])} templates.")
        else:
            site(given.folder, given.out, given.live)
            print(f"{len(list(given.out.iterdir()))} files to put online.")
    except (Stop, OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
