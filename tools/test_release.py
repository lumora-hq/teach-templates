"""python3 -m unittest discover -s tools"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))

import build
import check
import release
from release import Stop

USED = ("big-idea", "prayer-list", "four-answers")


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.place = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.place)
        self.root = self.place / "repo"
        for name in USED[:2]:
            self.merge(name)
        patch = mock.patch.object(build, "folders", lambda: check.folders(self.root))
        patch.start()
        self.addCleanup(patch.stop)
        self.first = self.place / "first"
        release.prepare(self.first, 1)

    def merge(self, name):
        shutil.copytree(check.ROOT / "templates" / name, self.root / "templates" / name)

    def redraw(self, name):
        """Another notebook under the same name, as a changed design would be."""
        manifest = next((self.root / "templates" / name).glob("*.lumoranotebook")) / "manifest.json"
        manifest.write_text(json.dumps({**json.loads(manifest.read_text()), "titleModified": "2027-01-01T00:00:00.000Z"}))

    def next(self, **choices):
        return release.prepare(self.place / "next", 2, self.first, **choices)

    def index(self, folder="next"):
        return {entry["id"]: entry for entry in json.loads((self.place / folder / "index.json").read_text())["templates"]}

    def test_a_merge_does_not_touch_the_live_catalogue(self):
        before = {path.name: path.read_bytes() for path in self.first.iterdir()}
        self.merge("four-answers")
        self.redraw("big-idea")
        self.next()
        self.assertEqual(before, {path.name: path.read_bytes() for path in self.first.iterdir()})
        release.verify(self.first, 1)

    def test_what_changed_is_told(self):
        self.merge("four-answers")
        self.redraw("big-idea")
        changes = self.next()
        self.assertEqual((changes["added"], changes["changed"], changes["removed"]), (["four-answers"], ["big-idea"], []))
        self.assertNotEqual(self.index()["big-idea"]["file"], self.index("first")["big-idea"]["file"])
        self.assertEqual(self.index()["prayer-list"], self.index("first")["prayer-list"])

    def test_nothing_new_makes_no_catalogue(self):
        with self.assertRaisesRegex(Stop, "nothing has changed"):
            self.next()

    def test_another_computers_zip_is_not_a_change(self):
        with mock.patch.object(build.zipfile, "ZIP_DEFLATED", build.zipfile.ZIP_STORED):
            with self.assertRaisesRegex(Stop, "nothing has changed"):
                self.next()

    def test_what_is_held_back_stays_as_it_is_live(self):
        self.merge("four-answers")
        self.redraw("big-idea")
        self.redraw("prayer-list")
        self.next(hold=["big-idea", "four-answers"])
        self.assertEqual(self.index()["big-idea"], self.index("first")["big-idea"])
        self.assertNotIn("four-answers", self.index())

    def test_a_template_is_taken_away_only_by_name(self):
        shutil.rmtree(self.root / "templates" / "prayer-list")
        with self.assertRaisesRegex(Stop, "prayer-list is live and is no longer"):
            self.next()
        self.assertEqual(self.next(remove=["prayer-list"])["removed"], ["prayer-list"])
        self.assertEqual(set(self.index()), {"big-idea"})

    def test_a_name_nobody_knows(self):
        with self.assertRaisesRegex(Stop, "no template called big-idae"):
            self.next(hold=["big-idae"])

    def test_a_bad_template_makes_no_catalogue(self):
        self.merge("four-answers")
        (self.root / "templates" / "four-answers" / "preview.png").unlink()
        with self.assertRaisesRegex(Stop, "four-answers"):
            self.next()

    def test_a_file_changed_after_it_was_prepared(self):
        for ending in ("zip", "png"):
            path = next(self.first.glob(f"big-idea-*.{ending}"))
            good = path.read_bytes()
            path.write_bytes(good + b"x")
            with self.assertRaisesRegex(Stop, "not the one that was listed"):
                release.verify(self.first, 1)
            path.write_bytes(good)

    def test_a_file_that_was_added(self):
        (self.first / "extra.html").write_text("hello")
        with self.assertRaisesRegex(Stop, "does not belong"):
            release.verify(self.first, 1)

    def test_the_wrong_number(self):
        with self.assertRaisesRegex(Stop, "catalogue 1, not 2"):
            release.verify(self.first, 2)

    def test_stricter_rules_do_not_stop_going_back(self):
        with mock.patch.object(release, "check_template", lambda folder: ["a rule made since"]):
            release.verify(self.first, 1, published=True)
            with self.assertRaisesRegex(Stop, "a rule made since"):
                release.verify(self.first, 1)

    def test_the_site_keeps_the_files_of_the_catalogue_before(self):
        self.redraw("big-idea")
        self.next()
        release.site(self.place / "next", self.place / "site", self.first)
        for folder in (self.first, self.place / "next"):
            for entry in self.index(folder.name).values():
                self.assertTrue((self.place / "site" / entry["file"]).is_file())
        self.assertEqual((self.place / "site" / "index.json").read_bytes(), (self.place / "next" / "index.json").read_bytes())

    def test_going_back(self):
        self.redraw("big-idea")
        self.next()
        release.site(self.first, self.place / "site", self.place / "next")
        self.assertEqual((self.place / "site" / "index.json").read_bytes(), (self.first / "index.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
