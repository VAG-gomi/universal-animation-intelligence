import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path.home() / "workspace/uai/src"))
from uai.fullstack.core import executive_plan, boundary16
import numpy as np

ROOT = Path.home() / "workspace/uai"

class T(unittest.TestCase):
    def test_plan_known_and_unknown_abstains(self):
        self.assertEqual(executive_plan("Miss Shy Lady waves shyly")["verb"], "wave")
        self.assertTrue(executive_plan("Miss Shy Lady swims")["abstain"])
        self.assertTrue(executive_plan("wave")["capacitor"]["shyness_never_zero"])
    def test_boundary_ghost_higher(self):
        clean = np.full((480, 480, 3), 128, np.uint8)
        ghost = clean.copy(); ghost[:, ::16] = 255
        self.assertGreater(boundary16(ghost), boundary16(clean))
    def test_results_bars_bounds(self):
        r = json.load(open(ROOT / "examples/fullstack/results.json"))
        self.assertTrue(all(r["bars"].values()), r["bars"])
        self.assertIn("FAIL", r["bounds"]["unseen_generalisation"])
        self.assertFalse(r["step12_observer"]["applied_to_output"])
        self.assertGreaterEqual(len(r["stages_seconds"]), 8)
    def test_ui_exists(self):
        html = (ROOT / "examples/fullstack/index.html").read_text()
        self.assertIn("UAI Full Stack", html)
        self.assertIn("FAIL kept", html)
