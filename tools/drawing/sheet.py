"""A page to draw a template on, saved as a Lumora Teach notebook.

The lines and shapes become one PDF that lies at the back of the page, so they stay sharp and the
eraser never takes them away. The words are typed text in Teach, so anyone can change or translate
them. Everything is made from the template's name, so the same drawing gives the same files.
"""

import hashlib
import json
import math
import uuid
import zlib
from pathlib import Path

SPACE = uuid.UUID("6a0d5f0e-52a4-4c8e-9a53-0c1b7c0f2d11")
DATE = "2026-12-30T00:00:00.000Z"
KAPPA = 0.5522847498

WIDE = (1280, 720)
UPRIGHT = (595, 842)


def rgb(colour):
    return [round(int(colour[i : i + 2], 16) / 255, 4) for i in (1, 3, 5)]


def number(value):
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


class Sheet:
    def __init__(self, slug, name, size=WIDE, paper="#ffffff"):
        self.slug, self.name, self.size, self.paper = slug, name, size, paper
        self.shapes = []
        self.words = []

    # Shapes. Each is a list of steps: ("M", x, y), ("L", x, y), ("C", ...six numbers), ("Z",).

    def path(self, steps, fill=None, stroke=None, width=2, dash=None):
        self.shapes.append(dict(steps=steps, fill=fill, stroke=stroke, width=width, dash=dash))

    def line(self, *points, stroke, width=2, dash=None):
        self.path([("M" if i == 0 else "L", *p) for i, p in enumerate(points)], stroke=stroke, width=width, dash=dash)

    def rect(self, x, y, w, h, r=0, **look):
        if not r:
            self.path([("M", x, y), ("L", x + w, y), ("L", x + w, y + h), ("L", x, y + h), ("Z",)], **look)
            return
        k = r * (1 - KAPPA)
        self.path(
            [
                ("M", x + r, y), ("L", x + w - r, y), ("C", x + w - k, y, x + w, y + k, x + w, y + r),
                ("L", x + w, y + h - r), ("C", x + w, y + h - k, x + w - k, y + h, x + w - r, y + h),
                ("L", x + r, y + h), ("C", x + k, y + h, x, y + h - k, x, y + h - r),
                ("L", x, y + r), ("C", x, y + k, x + k, y, x + r, y), ("Z",),
            ],
            **look,
        )

    def circle(self, x, y, r, **look):
        k = r * KAPPA
        self.path(
            [
                ("M", x + r, y), ("C", x + r, y + k, x + k, y + r, x, y + r),
                ("C", x - k, y + r, x - r, y + k, x - r, y), ("C", x - r, y - k, x - k, y - r, x, y - r),
                ("C", x + k, y - r, x + r, y - k, x + r, y), ("Z",),
            ],
            **look,
        )

    def arc(self, x, y, r, start, end, **look):
        """Part of a circle, in degrees clockwise from three o'clock."""
        count = max(2, int(abs(end - start) / 6))
        angles = [math.radians(start + (end - start) * i / count) for i in range(count + 1)]
        self.line(*[(x + r * math.cos(a), y + r * math.sin(a)) for a in angles], **look)

    def text(self, words, x, y, w, size, colour, weight="semibold", align="leading"):
        height = math.ceil(size * 1.2) * (words.count("\n") + 1)
        self.words.append(
            dict(string=words, frame=[x, y, w, height], size=size, color=colour, weight=weight, alignment=align)
        )

    # Saving

    def pdf(self):
        width, height = self.size
        out = ["1 J 1 j", f"1 0 0 -1 0 {height} cm"]
        for shape in [dict(steps=[("M", 0, 0), ("L", width, 0), ("L", width, height), ("L", 0, height), ("Z",)],
                           fill=self.paper, stroke=None, width=0, dash=None)] + self.shapes:
            if shape["fill"]:
                out.append(" ".join(map(number, rgb(shape["fill"]))) + " rg")
            if shape["stroke"]:
                out.append(" ".join(map(number, rgb(shape["stroke"]))) + " RG")
                out.append(f"{number(shape['width'])} w")
                out.append(f"[{' '.join(map(number, shape['dash'] or []))}] 0 d")
            for step in shape["steps"]:
                operator = {"M": "m", "L": "l", "C": "c", "Z": "h"}[step[0]]
                out.append(" ".join([*map(number, step[1:]), operator]))
            out.append({(1, 1): "B", (1, 0): "f", (0, 1): "S"}[(int(bool(shape["fill"])), int(bool(shape["stroke"])))])
        stream = zlib.compress("\n".join(out).encode(), 9)
        parts = [
            b"<</Type/Catalog/Pages 2 0 R>>",
            b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
            f"<</Type/Page/Parent 2 0 R/MediaBox[0 0 {width} {height}]/Resources<<>>/Contents 4 0 R>>".encode(),
            f"<</Length {len(stream)}/Filter/FlateDecode>>stream\n".encode() + stream + b"\nendstream",
        ]
        data, places = b"%PDF-1.4\n", []
        for index, part in enumerate(parts, 1):
            places.append(len(data))
            data += f"{index} 0 obj".encode() + part + b"endobj\n"
        table = len(data)
        data += f"xref\n0 {len(parts) + 1}\n0000000000 65535 f \n".encode()
        data += b"".join(f"{place:010d} 00000 n \n".encode() for place in places)
        return data + f"trailer<</Size {len(parts) + 1}/Root 1 0 R>>\nstartxref\n{table}\n%%EOF\n".encode()

    def save(self, folder):
        def new_id(what):
            return str(uuid.uuid5(SPACE, f"{self.slug}/{what}"))

        art = self.pdf()
        asset = hashlib.sha256(art).hexdigest() + ".pdf"
        page = new_id("page")
        width, height = self.size
        contents = [([0, 0, width, height], {"picture": {"asset": asset, "fit": "fill", "pdfPage": 1}})]
        for words in self.words:
            text = {key: value for key, value in words.items() if key != "frame"}
            text["color"] = rgb(text["color"]) + [1]
            contents.append((words["frame"], {"text": text}))
        keys = "123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
        objects = [
            dict(id=new_id(f"object {i}"), order=keys[i] + "V", orderModified=DATE, frame=frame, frameModified=DATE,
                 contentModified=DATE, **content)
            for i, (frame, content) in enumerate(contents)
        ]
        package = Path(folder) / f"{self.name}.lumoranotebook"
        write_json(package / "manifest.json", dict(
            format="xyz.lumorahq.teach.notebook", formatVersion=2, id=new_id("notebook"), title=self.name,
            titleModified=DATE, created=DATE, pages=[dict(id=page, order="V", orderModified=DATE)], removedPages=[]))
        line = "#3d424a" if sum(rgb(self.paper)) < 1.2 else "#c7ccd6"
        write_json(package / "pages" / page / "page.json", dict(
            formatVersion=1, size=dict(width=width, height=height), sizeModified=DATE, paperModified=DATE,
            paper=dict(pattern="blank", background=rgb(self.paper) + [1], line=rgb(line) + [1], spacing=32)))
        write_json(package / "pages" / page / "ink.json", dict(
            formatVersion=1, modified=DATE, removedStrokes=[], strokes=[],
            pointLayout=["x", "y", "timeOffset", "width", "height", "opacity", "force", "azimuth", "altitude",
                         "secondaryScale"]))
        write_json(package / "pages" / page / "objects.json", dict(
            formatVersion=2, modified=DATE, objects=objects, removedObjects=[]))
        (package / "assets").mkdir(parents=True, exist_ok=True)
        (package / "assets" / asset).write_bytes(art)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
