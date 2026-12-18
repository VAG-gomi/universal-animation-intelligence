"""Race-7 Parts D+E preparation: scorecard structure, verdict enum,
demo static/no-external-requests, publish checklist guards."""
import json
import re
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENUM = {"PASS_BOUNDED", "PARTIAL", "FAIL", "NOT_ESTABLISHED", "NOT_TESTED"}
IDS = [f"UAI-{i:03d}" for i in range(1, 16)]


def load():
    return json.loads((ROOT / "examples/race7/scorecard.json").read_text())


class TestScorecardJson(unittest.TestCase):
    def test_structure_and_ids(self):
        d = load()
        self.assertEqual(d["protocol_sha256"],
                         "8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85")
        self.assertIn("none upgraded", d["status"])
        self.assertIn("NOT claimed", d["overall"])
        self.assertEqual(set(d["verdict_enum"]), ENUM)
        self.assertEqual([e["id"] for e in d["entries"]], IDS)

    def test_entry_fields_and_verdicts(self):
        for e in load()["entries"]:
            for k in ("tests", "bar", "best_evidence_files",
                      "best_evidence_result", "verdict", "bound"):
                self.assertTrue(e[k], (e["id"], k))
            self.assertIn(e["verdict"], ENUM)
            self.assertIsInstance(e["best_evidence_files"], list)
            for f in e["best_evidence_files"]:
                self.assertTrue((ROOT / f).exists(), (e["id"], f))

    def test_counts_match_entries(self):
        d = load()
        actual = Counter(e["verdict"] for e in d["entries"])
        for v in ENUM:
            self.assertEqual(d["verdict_counts"][v], actual.get(v, 0), v)
        self.assertEqual(sum(d["verdict_counts"].values()), 15)

    def test_uai015_not_upgraded(self):
        e = load()["entries"][-1]
        self.assertEqual(e["id"], "UAI-015")
        # Integrated > max individual was never measured that way.
        self.assertEqual(e["verdict"], "NOT_ESTABLISHED")
        self.assertIn("never measured", e["best_evidence_result"] + e["bound"])

    def test_race7_pending_cleared(self):
        pending = {e["id"]: e["race7_pending"] for e in load()["entries"]
                   if e["race7_pending"]}
        self.assertEqual(pending, {})


class TestScorecardMd(unittest.TestCase):
    def test_md_covers_all_and_counts(self):
        md = (ROOT / "docs/UAI_SCORECARD.md").read_text()
        for i in IDS:
            self.assertIn(i, md)
        for v in ENUM:
            self.assertIn(v, md)
        self.assertIn("none upgraded", md)
        self.assertIn("General UAI is NOT claimed", md)
        d = load()
        for e in d["entries"]:
            self.assertIn(e["verdict"], md)


class TestDemo(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "examples/race7/demo.html").read_text()

    def test_no_external_requests(self):
        low = self.html.lower()
        self.assertNotIn("http://", low)
        self.assertNotIn("https://", low)
        self.assertNotIn("src=", low)
        self.assertNotIn("href=", low)
        self.assertNotIn("@import", low)
        self.assertNotIn("url(", low)
        self.assertNotIn("fetch(", low)

    def test_final_numbers_and_scorecard(self):
        # One clearly marked placeholder per Part A/B/C section.
        self.assertEqual(self.html.count("RACE7_RESULTS_PENDING"), 0)
        for i in IDS:
            self.assertIn(i, self.html)
        self.assertIn("NOT claimed", self.html)
        self.assertIn("likeness UNKNOWN", self.html)


class TestPublishChecklist(unittest.TestCase):
    def test_checklist_guards(self):
        md = (ROOT / "docs/RACE7_PUBLISH.md").read_text()
        for needle in ("does not publish", "parent action",
                       "Must NOT be claimed", "may not resell",
                       "Apache-2.0", "imported frozen",
                       "do not embed as downloadable assets",
                       "RACE7_RESULTS_PENDING", "UAI-015"):
            self.assertIn(needle, md)
        self.assertTrue(re.search(r"- \[ \] Insert race-7 Part A", md))


if __name__ == "__main__":
    unittest.main()
