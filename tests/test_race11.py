import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.race11.eye import synthetic_control, CLIPS

EX = os.path.join(os.path.dirname(__file__), "..", "examples", "race11")

class Race11Eye(unittest.TestCase):
    def test_synthetic_flow_exact(self):
        self.assertLessEqual(synthetic_control()["error_px"], 1.5)
        self.assertEqual(synthetic_control()["provenance"], "synthetic_control")

    def test_results_bars_and_provenance(self):
        r = json.load(open(os.path.join(EX, "results.json")))
        self.assertTrue(all(r["bars"].values()), r["bars"])
        self.assertEqual(len(r["clips"]), 5)
        for v in r["clips"].values():
            self.assertEqual(v["provenance"], "actual_animation")
            self.assertEqual(v["frames"], 120)
            self.assertTrue(v["heldout"]["warp_beats_copy"])
            self.assertGreaterEqual(v["shuffled_ratio"], 3)

    def test_st_schema(self):
        for c in CLIPS:
            tl = json.load(open(os.path.join(EX, f"S_t_{c}.json")))
            self.assertEqual(len(tl["frames"]), 120)
            self.assertEqual(len(tl["spacing"]), 119)
            for fr in tl["frames"]:
                self.assertEqual(fr["provenance"], "actual_animation")
                self.assertIn("regions", fr)
            self.assertTrue(2 <= len(tl["keys"]) <= 20)

    def test_demo_inspector(self):
        html = open(os.path.join(EX, "demo.html")).read()
        for token in ("actual_animation", "flow_sample", "spacing", "keys"):
            self.assertIn(token, html)

if __name__ == "__main__":
    unittest.main()
