import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race35.identity_gate import (calibrate, gate_panel,
    gate_sequence_v2, panel_metrics, boundary_ratio_panel)
from uai.race35.construction import warp_panel, smooth_flow


class TestRace35(unittest.TestCase):
    def test_calibrate_separates_and_excludes(self):
        g = [{"boundary16": 1.05 + 0.01 * i, "local_mean": 0.01}
             for i in range(10)]
        b = [{"boundary16": 1.5 + 0.01 * i, "local_mean": 0.01}
             for i in range(10)]
        cal = calibrate(g, b, ("boundary16", "local_mean"))
        self.assertTrue(cal["boundary16"]["separates"])
        self.assertFalse(cal["local_mean"]["separates"])
        self.assertIsNone(cal["local_mean"]["threshold"])
        v = gate_panel({"boundary16": 1.6, "local_mean": 9.0}, cal)
        self.assertFalse(v["accepted"])
        self.assertIn("boundary16", v["reasons"][0])

    def test_ghost_sequence_rejected_named(self):
        seed = np.zeros((480, 480, 3), np.uint8)
        rows = [{"boundary16": 1.62}] * 60
        seq = {"pose_detect_rate": 0.17, "hand_detect_rate": 0.0}
        v = gate_sequence_v2(seq, rows, seed, 0.021, 0.98)
        self.assertFalse(v["accepted"])
        joined = " ".join(v["reasons"])
        self.assertIn("pose anatomy collapse", joined)
        self.assertIn("macroblock ghost breaking", joined)

    def test_warp_zero_flow_is_seed_no_additive(self):
        rng = np.random.default_rng(0)
        seed = rng.integers(0, 255, (480, 480, 3)).astype(np.uint8)
        out = warp_panel(seed, np.zeros((30, 30, 2)))
        self.assertTrue(np.allclose(out, seed, atol=1e-4))
        # shifted warp: colours still come from seed range only
        flow = smooth_flow(np.tile(np.array([8.0, 0.0]), (30, 30, 1)))
        out2 = warp_panel(seed, flow)
        self.assertLessEqual(out2.max(), seed.max())
        self.assertGreaterEqual(out2.min(), seed.min())

    def test_boundary_detects_block_breaking(self):
        rng = np.random.default_rng(1)
        smooth = np.tile(np.linspace(0, 200, 480)[None, :, None],
                         (480, 1, 3)).astype(np.float32)
        blocks = smooth.copy()
        blocks[::16] += 60; blocks[:, ::16] += 60
        self.assertGreater(boundary_ratio_panel(blocks, 16),
                           boundary_ratio_panel(smooth, 16) + 0.5)


if __name__ == "__main__":
    unittest.main()
