import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree, copy
from scripts.workflow import load, STAGES, ROOT, ROUTES
from scripts.review import review


class Bundle(unittest.TestCase):
    def test_originals(self):
        self.assertEqual(len(load()), 10)
        for name, body in load().items():
            self.assertIn("name: " + name, body)
            self.assertTrue(body.startswith("---\n"))

    def test_paths(self):
        top = (ROOT / "SKILL.md").read_text(encoding="utf8")
        for name in STAGES:
            self.assertIn(f"originals/{name}/original.md", top)
        self.assertEqual(list(ROUTES["full"]), list(range(10)))

    def test_tamper(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            copytree(ROOT / "originals", root / "originals")
            copy(ROOT / "sources.json", root)
            (root / "originals/humanizer/original.md").write_text("changed")
            with self.assertRaises(ValueError):
                load(root)

    def test_sample(self):
        packet = json.loads((ROOT / "examples/packet.json").read_text())
        found = [(x['claim'],x['issue']) for x in review(packet)['issues']]
        for i, problem in enumerate(["arithmetic mismatch","unconfirmed feature","possible overlap",
                                     "missing source URL","missing or unmatched quote"], 1):
            self.assertIn((i, problem), found)

    def test_control(self):
        claim = dict(text="Two quarts cover 175 square feet.", url="https://example.org",
                     provenance="checked", citation="matches", quote="350", excerpt="350 square feet per gallon", support="supported",
                     math=["0.5", "*", 350, 175])
        self.assertEqual(review(dict(claims=[claim]))['status'], "editor review required")
        claim['support'] = "conflicting"
        self.assertEqual(review(dict(claims=[claim]))['status'], "hold")

    def test_empty(self):
        with self.assertRaises(ValueError):
            review({"claims":[]})

    def test_all_routes_use_both_checks(self):
        for route in ROUTES.values():
            names = [list(STAGES)[n] for n in route]
            self.assertLess(names.index('source-verification'), names.index('citation-check-skill'))
            self.assertEqual(names[-1], 'verification-before-completion')

    def test_real_quote_missing_qualification(self):
        claim = dict(text="You can export files.", url="https://example.org",
                     quote="export files", excerpt="Only Pro accounts can export files.",
                     required_terms=["Pro"], provenance="checked", citation="matches",
                     support="supported")
        self.assertEqual(review(dict(claims=[claim]))["status"], "hold")
        claim["text"] = "You can export files on Pro."
        self.assertFalse(review(dict(claims=[claim]))["issues"])

    def test_two_independent_decisions(self):
        claim = dict(text="Refunds available.", url="https://example.org",
                     quote="Refunds", excerpt="Refunds", support="supported")
        for origin, match in [('unchecked','matches'), ('checked','misleading')]:
            claim.update(provenance=origin, citation=match)
            self.assertEqual(review(dict(claims=[claim]))["status"], "hold")
