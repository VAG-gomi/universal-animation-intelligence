import json, unittest
from pathlib import Path
ROOT = Path.home() / "workspace/uai"
class T(unittest.TestCase):
    def test_bars(self):
        r = json.load(open(ROOT / "examples/race37/results.json"))
        self.assertTrue(all(r["bars"].values()))
    def test_main_unchanged(self):
        r = json.load(open(ROOT / "examples/race37/results.json"))
        m = r["main_unchanged"]
        self.assertEqual(m["maxdiff_main_pre_encode"], 0)
        self.assertAlmostEqual(m["spacing_ratio"], 0.9573, places=3)
        self.assertGreaterEqual(m["spacing_corr"], 0.999)
    def test_observers_not_applied(self):
        r = json.load(open(ROOT / "examples/race37/results.json"))
        self.assertFalse(r["step2_observer"]["main"]["applied_to_output"])
        c = json.load(open(
            ROOT / "examples/race37/S_t_restored_main_idle.json"))
        self.assertEqual(len(c["panels"]), 60)
        self.assertTrue(c["observer_only"])
if __name__ == "__main__":
    unittest.main()
