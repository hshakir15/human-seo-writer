import json
import subprocess
import sys
import unittest
from pathlib import Path

from scripts.check import check


class EditorialChecks(unittest.TestCase):
    def kinds(self, text):
        return [f["kind"] for f in check(text)["findings"]]

    def test_plain(self):
        self.assertEqual(self.kinds("Use 2.5 cups of water."), [])

    def test_filler(self):
        self.assertEqual(self.kinds("In order to save time, book ahead."), ["filler"])

    def test_formatting(self):
        self.assertEqual(self.kinds("a\u200bb\u00a0c"), ["unicode", "unicode"])

    def test_fences(self):
        self.assertEqual(self.kinds("~~~py\nalways\n~~~\n`never`"), [])

    def test_long_line(self):
        self.assertEqual(self.kinds("words " * 31), ["length"])

    def test_repeat(self):
        line = "You can return the box within fourteen business days."
        self.assertEqual(self.kinds(line + "\n" + line.upper()), ["repeat"])

    def test_location(self):
        self.assertEqual(check("\nGuaranteed.")["findings"][0]["line"], 2)

    def test_cli(self):
        path = Path(__file__).resolve().parents[1] / "scripts/check.py"
        out = subprocess.run([sys.executable, str(path), "-", "--strict", "--json"],
                             input=b"Always.", capture_output=True)
        self.assertEqual(out.returncode, 1)
        self.assertEqual(json.loads(out.stdout)["findings"][0]["kind"], "claim")

    def test_manifest(self):
        text = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: human-seo-writer\ndescription: "))
        self.assertIn("\n---\n", text)
