#!/usr/bin/env python3
"""Brings the gallery in README.md up to date, and makes dist/: a zip and a picture of each
template, and index.json, which lists them for Teach and the website.

    python3 tools/build.py
"""

import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from urllib.parse import quote

from check import CATEGORIES, ROOT, check_template, folders, read_json

START, END = "<!-- gallery -->", "<!-- end of gallery -->"


def templates():
    return [(folder, read_json(folder / "template.json")) for folder in folders()]


def with_gallery(readme):
    """The README with its gallery made afresh from the templates."""
    lines = []
    for category, title in CATEGORIES.items():
        chosen = [entry for entry in templates() if entry[1]["category"] == category]
        if not chosen:
            continue
        lines += [f"### {title}", "", "<table>"]
        for i in range(0, len(chosen), 3):
            lines.append("<tr>")
            for folder, details in chosen[i : i + 3]:
                lines.append(
                    f'<td width="33%" valign="top"><a href="templates/{folder.name}">'
                    f'<img src="templates/{folder.name}/preview.png" alt="{escape(details["name"])}"></a><br>'
                    f'<b>{escape(details["name"])}</b><br>{escape(details["description"])}</td>')
            lines.append("</tr>")
        lines += ["</table>", ""]
    before, rest = readme.split(START)
    return before + START + "\n\n" + "\n".join(lines) + "\n" + END + rest.split(END)[1]


def escape(words):
    return words.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def make_zip(package, path):
    # The same notebook gives the same zip, whenever it is made.
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(item for item in package.rglob("*") if item.is_file()):
            entry = zipfile.ZipInfo(file.relative_to(package.parent).as_posix(), (1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, file.read_bytes())


def build(out):
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    listed = []
    for folder, details in templates():
        problems = check_template(folder)
        if problems:
            raise SystemExit(f"{folder.name}: {problems[0]}")
        package = folder / f"{details['name']}.lumoranotebook"
        archive = out / f"{folder.name}.zip"
        make_zip(package, archive)
        shutil.copyfile(folder / "preview.png", out / f"{folder.name}.png")
        data = archive.read_bytes()
        listed.append(dict(
            details, id=folder.name, file=quote(archive.name), preview=quote(f"{folder.name}.png"), bytes=len(data),
            sha256=hashlib.sha256(data).hexdigest(),
            formatVersion=read_json(package / "manifest.json")["formatVersion"]))
    index = dict(version=1, categories=[dict(id=key, name=name) for key, name in CATEGORIES.items()], templates=listed)
    (out / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return listed


def main():
    listed = build(ROOT / "dist")
    readme = ROOT / "README.md"
    readme.write_text(with_gallery(readme.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"Built {len(listed)} templates into dist/.")


if __name__ == "__main__":
    main()
