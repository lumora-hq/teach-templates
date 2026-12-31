#!/usr/bin/env python3
"""Checks every template before it is accepted. Python 3.9 or later, nothing to install.

    python3 tools/check.py
"""

import hashlib
import json
import re
import struct
import sys
import uuid
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {"preaching": "Preaching", "study": "Bible study", "groups": "Groups", "kids": "Kids and youth"}
NEWEST_FORMAT = 4
MOST_BYTES = 2_000_000
MOST_PREVIEW_BYTES = 500_000
KEYS = {"name", "description", "category", "author", "license", "shape"}


def check_template(folder):
    """What is wrong with the template in this folder, in words. Empty if nothing is."""
    problems = []
    try:
        look_at(folder, problems)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, struct.error, zlib.error) as error:
        problems.append(f"could not be read: {type(error).__name__}: {error}")
    return problems


def look_at(folder, problems):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name):
        problems.append("the folder's name must be small letters, numbers and hyphens")
    if any(path.is_symlink() for path in folder.rglob("*")):
        problems.append("links to other files are not allowed")
        return
    details = read_json(folder / "template.json")
    if set(details) != KEYS:
        problems.append(f"template.json must have exactly these keys: {', '.join(sorted(KEYS))}")
        return
    if any(not isinstance(value, str) or not value.strip() for value in details.values()):
        problems.append("every value in template.json must be words")
        return
    name = details["name"]
    if len(name) > 40 or re.search(r'[/\\:*?"<>|\x00-\x1f]', name) or name.startswith("."):
        problems.append("the name must be 40 letters or fewer, and one that can be a file's")
        return
    if len(details["description"]) > 120:
        problems.append("the description must be 120 letters or fewer")
    if details["category"] not in CATEGORIES:
        problems.append(f"the category must be one of: {', '.join(CATEGORIES)}")
    if details["license"] != "CC0-1.0":
        problems.append("the license must be CC0-1.0")
    package = folder / f"{name}.lumoranotebook"
    for item in folder.iterdir():
        if item.name not in {"template.json", "preview.png", package.name}:
            problems.append(f"{item.name} does not belong here")
    if not package.is_dir():
        problems.append(f"there is no {package.name}")
        return
    size = look_in_notebook(package, problems)
    if not size:
        return
    if details["shape"] != ("widescreen" if size[0] > size[1] else "upright"):
        problems.append("the shape must be widescreen for a wide page and upright for a tall one")
    look_at_preview(folder / "preview.png", size, problems)


def look_in_notebook(package, problems):
    files = {path.relative_to(package).as_posix() for path in package.rglob("*") if path.is_file()}
    if sum((package / name).stat().st_size for name in files) > MOST_BYTES:
        problems.append("the notebook is larger than 2 MB")
        return None
    manifest = read_json(package / "manifest.json")
    check_version(manifest, "manifest.json", problems)
    pages = manifest["pages"]
    if len(pages) != 1:
        problems.append(f"a template has one page, and this has {len(pages)}")
        return None
    if manifest.get("removedPages"):
        problems.append("it remembers pages that were erased: save the page as a template in Teach, and send that")
    page = str(uuid.UUID(pages[0]["id"]))
    base = f"pages/{page}"
    sheet = read_json(package / base / "page.json")
    ink = read_json(package / base / "ink.json")
    has_objects = f"{base}/objects.json" in files
    things = read_json(package / base / "objects.json") if has_objects else {"objects": []}
    check_version(sheet, "page.json", problems)
    check_version(ink, "ink.json", problems)
    check_version(things, "objects.json", problems)
    if ink.get("removedStrokes") or things.get("removedObjects"):
        problems.append("it remembers things that were erased: save the page as a template in Teach, and send that")
    if f"{base}/notes.json" in files:
        problems.append("it has the speaker's private notes in it")
    if any(name.startswith("assets/recording-") for name in files):
        problems.append("it has a recording in it")
    used = set()
    for thing in things["objects"]:
        if "link" in thing:
            problems.append("it has a link to another page, and a template has only one")
        if "picture" in thing:
            used.add(f"assets/{thing['picture']['asset']}")
    for name in sorted(used - files):
        problems.append(f"{name} is missing")
    known = {"manifest.json", f"{base}/page.json", f"{base}/ink.json", f"{base}/objects.json", f"{base}/notes.json"}
    for name in sorted(files - known - used):
        problems.append(f"{name} is not used by the page")
    for name in sorted(used & files):
        look_at_asset(package / name, problems)
    size = sheet.get("size", {"width": 1280, "height": 720})
    width, height = float(size["width"]), float(size["height"])
    if not (100 <= width <= 4000 and 100 <= height <= 4000):
        problems.append("the page must be between 100 and 4000 points each way")
        return None
    return width, height


def look_at_asset(path, problems):
    data = path.read_bytes()
    starts = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".pdf": b"%PDF-"}
    if path.suffix not in starts or not data.startswith(starts[path.suffix]):
        problems.append(f"{path.name} must be a PNG, a JPEG or a PDF")
        return
    if path.stem != hashlib.sha256(data).hexdigest():
        problems.append(f"{path.name} is not named for what is in it")
    # A photo can say where it was taken, and who took it.
    if (path.suffix == ".jpg" and b"Exif\x00\x00" in data) or (path.suffix == ".png" and b"eXIf" in data):
        problems.append(f"{path.name} has camera details in it, such as a place: take them out")
    if path.suffix == ".pdf" and re.search(rb"/(JavaScript|JS|Launch|EmbeddedFile|OpenAction|AA)\b", data):
        problems.append(f"{path.name} does more than show a page")


def look_at_preview(path, size, problems):
    if not path.is_file():
        problems.append("there is no preview.png")
        return
    data = path.read_bytes()
    if len(data) > MOST_PREVIEW_BYTES:
        problems.append("preview.png is larger than 500 KB")
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        problems.append("preview.png is not a PNG")
        return
    width, height = struct.unpack(">II", data[16:24])
    if not 600 <= max(width, height) <= 2000:
        problems.append("preview.png must be 600 to 2000 pixels along its longer side")
    if abs(width / height - size[0] / size[1]) > 0.02:
        problems.append("preview.png is not the page's shape")


def check_version(value, name, problems):
    if value.get("formatVersion", 1) > NEWEST_FORMAT:
        problems.append(f"{name} was saved by a newer Teach than these checks know")


def read_json(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} is not an object")
    return value


def folders(root=ROOT):
    return sorted(path for path in (root / "templates").iterdir() if not path.name.startswith("."))


def main():
    from build import with_gallery

    failed, names = False, {}
    for folder in folders():
        problems = check_template(folder) if folder.is_dir() else ["only folders belong in templates/"]
        if not problems:
            other = names.setdefault(read_json(folder / "template.json")["name"].casefold(), folder.name)
            if other != folder.name:
                problems.append(f"it has the same name as {other}")
        for problem in problems:
            failed = True
            print(f"{folder.name}: {problem}")
    if not failed:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        if readme != with_gallery(readme):
            failed = True
            print("README.md: the gallery is out of date: run python3 tools/build.py")
    print("There are problems to put right." if failed else f"All {len(folders())} templates are good.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
