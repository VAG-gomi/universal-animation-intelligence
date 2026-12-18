import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race31.learn import HORIZON
from uai.race33.learn import confidence_gate, apply_gate, TAU


class TestRace33(unittest.TestCase):
    def test_confident_moves_unsure_holds(self):
        rng = np.random.default_rng(3)
        delta = rng.normal(0, 1, (HORIZON, 30, 30, 45)).astype(np.float32)
        actual = delta.copy()          # perfect direction everywhere
        actual[:, :, :, 22:] = -delta[:, :, :, 22:]  # reversed half
        inner = {n: {"delta": delta, "actual": actual} for n in "ab"}
        gate, stats = confidence_gate(inner)
        self.assertEqual(gate.shape, (HORIZON, 30, 30, 45))
        self.assertTrue(np.all((gate >= 0) & (gate <= 1)))
        # confident channels move at gain 1, reversed hold UNKNOWN 0
        self.assertTrue(np.allclose(gate[:, :, :, :22], 1.0))
        self.assertTrue(np.all(gate[:, :, :, 22:] == 0))
        self.assertAlmostEqual(stats["moved_frac"], 22 / 45, places=3)
        gated = apply_gate(delta, gate)
        self.assertTrue(np.all(gated[:, :, :, 22:] == 0))
        # shuffled control: same moved amount, different places
        g2, s2 = confidence_gate(inner, shuffled=True)
        self.assertEqual(s2["moved_frac"], stats["moved_frac"])
        self.assertFalse(np.array_equal(g2, gate))


if __name__ == "__main__":
    unittest.main()
