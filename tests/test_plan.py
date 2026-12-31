import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.plan import STAGES, audit, read_plan


class PlanTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.url = "https://example.org/a/"
        self.raw = (b"Page URL,Original keyword,Protection category,Protected section,Case policy\n"
                    b"/a/,tile calculator,Category A - Exact Protected,body,strict\n"
                    b"/a/,box count,B,faq,\n/a/,free design,C,body,\n")
        self.page = dict(url=self.url, title="Tile", description="", canonical=self.url,
                         headings=[], links=[], body="A tile calculator helps.", faq="Divide by box size.")
        for stage in STAGES:
            (self.root / stage).mkdir()
            self.save(stage, self.page)
        self.rows = {str(i): dict(url=self.url, term=t, reason="Explains quantity",
                                  kind="passage", quote=q) for i, t, q in [
                                      (1, "tile calculator", self.page["body"]),
                                      (2, "box count", self.page["faq"])]}

    def save(self, stage, page, name="a"):
        (self.root / stage / (name+".json")).write_text(json.dumps(page), encoding="utf8")

    def run_check(self, edits=()):
        evidence = dict(plan_sha256=hashlib.sha256(self.raw).hexdigest(), rows=self.rows)
        return audit(self.raw, self.root, "https://example.org", evidence, edits)

    def test_full_plan_and_optional_research(self):
        result = self.run_check()
        self.assertEqual(result["status"], "editor review required")
        self.assertEqual(result["rows"][2]["evidence"], "optional")
        self.assertEqual(len(result["pages"][self.url]["comparisons"]), 2)

    def test_new_term_absent_even_with_fluent_copy(self):
        self.raw = self.raw.replace(b"tile calculator", b"box calculator")
        self.rows["1"]["term"] = "box calculator"
        self.assertIn("required phrase missing", str(self.run_check()["issues"]))

    def test_shorter_phrase_cannot_replace_lock(self):
        self.rows["1"]["term"] = "tile"
        self.assertIn("mismatched", str(self.run_check()["issues"]))

    def test_case_requires_explicit_policy(self):
        self.raw = self.raw.replace(b"tile calculator", b"Tile calculator")
        self.rows["1"]["term"] = "Tile calculator"
        self.assertEqual(self.run_check()["status"], "hold")
        self.raw = self.raw.replace(b"strict", b"ignore-case")
        result = self.run_check()
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["rows"][0]["literal"][-1], 0)

    def test_section_move(self):
        self.raw = self.raw.replace(b",body,strict", b",faq,strict")
        self.assertIn("missing in faq", str(self.run_check()["issues"]))

    def test_unsupported_or_false_quote(self):
        for record in [{"kind":"unsupported"}, {"quote":"Other text"}, {"reason":""}]:
            self.rows["2"].update(kind="passage", quote=self.page["faq"])
            self.rows["2"].update(record)
            self.assertEqual(self.run_check()["status"], "hold")

    def test_interaction_needs_results(self):
        self.rows["2"].update(kind="interaction", inputs="9", steps="Divide by 3", method="browser", expected="3")
        for observed in ("", "4", "3"):
            self.rows["2"]["observed"] = observed
            self.assertEqual(bool(self.run_check()["issues"]), observed != "3")

    def test_no_evidence(self):
        report = audit(self.raw, self.root, "https://example.org")
        self.assertEqual(len(report["issues"]), 2)

    def test_missing_or_duplicate_snapshot(self):
        self.save(STAGES[1], self.page, "copy")
        with self.assertRaises(ValueError):
            self.run_check()
        for p in (self.root / STAGES[1]).glob("*.json"):
            p.unlink()
        with self.assertRaises(ValueError):
            self.run_check()

    def test_rewrite_required_and_pre_edit_loss(self):
        self.assertEqual(self.run_check([self.url])["status"], "hold")
        self.save(STAGES[1], dict(self.page, body="A tile calculator helps estimate waste.", keywords=["estimate waste"]))
        self.assertIn("against pre-humanization", str(self.run_check()["issues"]))
        self.save(STAGES[2], dict(self.page, body="A tile calculator helps estimate waste."))
        self.rows["1"]["quote"] = "estimate waste"
        self.assertFalse(self.run_check([self.url])["issues"])

    def test_repeated_template(self):
        self.raw += b"/b/,paint calculator,A,body,strict\n"
        for stage in STAGES:
            self.save(stage, dict(self.page, body="Use this tile calculator to count."))
            self.save(stage, dict(self.page, url="https://example.org/b/", body="Use this paint calculator to measure."), "b")
        result = audit(self.raw, self.root, "https://example.org")
        self.assertEqual(len(result["repeated_openings"]["use this calculator to"]), 2)

    def test_invalid_or_modified_plan(self):
        for raw in [b"", self.raw.replace(b"strict", b"approximate"), self.raw.replace(b",B,", b",Z,")]:
            with self.assertRaises(ValueError):
                read_plan(raw, "")
        with self.assertRaises(ValueError):
            audit(self.raw, self.root, evidence={"plan_sha256":"stale"})

    def test_cli_digest_guard(self):
        path = self.root / "plan.csv"
        path.write_bytes(self.raw)
        cmd = [sys.executable, "-B", Path(__file__).resolve().parents[1]/"scripts/plan.py",
               path, self.root, "--origin", "https://example.org"]
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)
        self.assertEqual(subprocess.run(cmd + ["--expect-sha256", "wrong"], capture_output=True).returncode, 2)
