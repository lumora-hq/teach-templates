"""python3 -m unittest discover -s tools"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import build
from check import ROOT, check_template


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.place = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.place)
        self.folder = self.place / "big-idea"
        shutil.copytree(ROOT / "templates" / "big-idea", self.folder)
        self.package = self.folder / "Big Idea.lumoranotebook"
        self.page = next((self.package / "pages").iterdir())

    def change(self, path, **values):
        path.write_text(json.dumps({**json.loads(path.read_text()), **values}))

    def assert_problem(self, words):
        problems = check_template(self.folder)
        self.assertTrue(any(words in problem for problem in problems), problems)

    def test_a_good_template_passes(self):
        self.assertEqual(check_template(self.folder), [])

    def test_private_notes(self):
        (self.page / "notes.json").write_text('{"formatVersion": 4, "text": "Call Sam"}')
        self.assert_problem("private notes")

    def test_a_recording(self):
        (self.package / "assets" / "recording-1.m4a").write_bytes(b"sound")
        self.assert_problem("recording")

    def test_a_file_nothing_uses(self):
        (self.package / "assets" / "left-over.png").write_bytes(b"x")
        self.assert_problem("not used")

    def test_things_that_were_erased(self):
        self.change(self.page / "ink.json", removedStrokes=["f0e1d2c3-b4a5-4697-8879-6a5b4c3d2e13"])
        self.assert_problem("erased")

    def test_two_pages(self):
        pages = json.loads((self.package / "manifest.json").read_text())["pages"]
        self.change(self.package / "manifest.json", pages=pages * 2)
        self.assert_problem("one page")

    def test_a_newer_format(self):
        self.change(self.package / "manifest.json", formatVersion=99)
        self.assert_problem("newer Teach")

    def test_another_license(self):
        self.change(self.folder / "template.json", license="MIT")
        self.assert_problem("CC0-1.0")

    def test_a_name_that_leads_elsewhere(self):
        self.change(self.folder / "template.json", name="../../Big Idea")
        self.assert_problem("name")

    def test_a_picture_that_was_changed(self):
        asset = next((self.package / "assets").iterdir())
        asset.write_bytes(asset.read_bytes() + b" /JavaScript ")
        self.assert_problem("not named for")
        self.assert_problem("more than show")

    def test_a_missing_picture(self):
        next((self.package / "assets").iterdir()).unlink()
        self.assert_problem("missing")

    def test_no_preview(self):
        (self.folder / "preview.png").unlink()
        self.assert_problem("preview.png")

    def test_a_preview_of_another_shape(self):
        shutil.copyfile(ROOT / "templates" / "prayer-list" / "preview.png", self.folder / "preview.png")
        self.assert_problem("shape")

    def test_broken_json(self):
        (self.page / "page.json").write_text("{")
        self.assert_problem("could not be read")


class BuildTests(unittest.TestCase):
    def test_the_same_templates_give_the_same_files(self):
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            first, second = Path(one) / "dist", Path(two) / "dist"
            listed = build.build(first)
            build.build(second)
            self.assertEqual(len(listed), len(list(first.glob("*.zip"))))
            for file in first.iterdir():
                self.assertEqual(file.read_bytes(), (second / file.name).read_bytes(), file.name)


if __name__ == "__main__":
    unittest.main()
