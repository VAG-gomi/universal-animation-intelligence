import os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race35.construction import warp_panel
from uai.race36.run import boundary16, BANNED


class TestRace36(unittest.TestCase):
    def test_gate_components_removed_from_loop_code(self):
        path = os.path.join(os.path.dirname(__file__), "..", "src",
                            "uai", "race36", "run.py")
        src = open(path).read()
        for b in BANNED:
            hits = len(re.findall(rf"\b\w*{b}\w*\b", src, re.I))
            self.assertLessEqual(hits, 1, b)  # only the BANNED list
        self.assertNotIn("race35.identity", src)
        self.assertIn("race35.construction", src)  # warp kept

    def test_warp_zero_flow_is_seed_no_ghost(self):
        rng = np.random.default_rng(0)
        seed = rng.integers(0, 255, (480, 480, 3)).astype(np.uint8)
        out = warp_panel(seed, np.zeros((30, 30, 2)))
        self.assertTrue(np.allclose(out, seed, atol=1e-4))

    def test_boundary_diagnostic(self):
        smooth = np.tile(np.linspace(0, 200, 480)[None, :, None],
                         (480, 1, 3)).astype(np.float32)
        blocks = smooth.copy()
        blocks[:, ::16] += 60
        self.assertGreater(boundary16(blocks), boundary16(smooth))


if __name__ == "__main__":
    unittest.main()
