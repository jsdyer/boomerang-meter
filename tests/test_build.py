import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, build, metadata


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(ROOT / "web", self.root / "web")
        shutil.copyfile(ROOT / "tool.json", self.root / "tool.json")
        shutil.copyfile(ROOT / "README.md", self.root / "README.md")

    def edit(self, **changes):
        tool = json.loads((self.root / "tool.json").read_text())
        tool.update(changes)
        (self.root / "tool.json").write_text(json.dumps(tool))

    def test_build_is_scoped_to_web_and_escapes_metadata(self):
        (self.root / "private.txt").write_text("must not publish")
        self.edit(title='<img src=x onerror="bad()">')
        build(self.root)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn('&lt;img', page)
        self.assertNotIn('<img', page)
        self.assertNotIn('{{', page)
        self.assertIn('href="./style.css"', page)
        self.assertFalse((self.root / "dist/private.txt").exists())
        self.assertTrue((self.root / "dist/.nojekyll").exists())

    def test_new_york_evidence_uses_only_the_original_pair_and_dates(self):
        data = self.root / "web/data"
        shutil.copyfile(data / "2026-11-28.json", data / "2026-11-29.json")
        build(self.root)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn("188 of 240 (78.3%)", page)
        self.assertIn("0 of 238 (0.0%)", page)
        self.assertNotIn("date=2026-11-29", page)
        self.assertNotIn("date=2026-12-14", page)
        self.assertIn("date=2026-11-26&amp;direction=6775-6888#route-title", page)
        self.assertIn("6 to Toronto, November 26, 2026", page)
        self.assertIn("https://www.de-cix.net/en/locations/new-york/", page)
        self.assertIn("https://www.de-cix.net/en/north-america", page)
        for date, expected in (("2026-11-18", {"TorIX": 8}), ("2026-11-19", {"DE-CIX New York": 6})):
            groups = json.loads((data / f"{date}.json").read_text())["groups"]
            trace = next(g for g in groups if (g["from"],g["to"]) == (6888,6775))
            self.assertEqual(trace["reached"], 8)
            self.assertEqual(trace["evidence"], expected)

    def test_url_matches_tool_id(self):
        self.edit(url="/different/")
        with self.assertRaises(ValueError): metadata(self.root)

    def test_requires_a_source_sentence_and_a_guide_note(self):
        (self.root / "README.md").write_text("# A tool")
        with self.assertRaisesRegex(ValueError, "README note"):
            metadata(self.root)
        self.edit(data_info={"mode": "local", "detail": ""})
        with self.assertRaisesRegex(ValueError, "homepage card"):
            metadata(self.root)

    def test_browser_access_is_explicit(self):
        self.edit(access="install")
        with self.assertRaisesRegex(ValueError, "immediately usable"):
            metadata(self.root)

    def test_failed_build_keeps_existing_output(self):
        build(self.root)
        existing = (self.root / "dist/index.html").read_bytes()
        self.edit(source="javascript:bad()")
        with self.assertRaises(ValueError): build(self.root)
        self.assertEqual((self.root / "dist/index.html").read_bytes(), existing)


if __name__ == "__main__": unittest.main()
