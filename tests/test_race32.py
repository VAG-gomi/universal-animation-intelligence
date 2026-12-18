import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race31.learn import PCModel, K, HORIZON
from uai.race32.learn import (DeltaDynamics, seed_velocity,
                              horizon_gains, HorizonHelper)
from test_race31 import fake_P


class TestRace32(unittest.TestCase):
    def test_delta_starts_zero_identity_constant(self):
        P = fake_P(); m = PCModel(P)
        dyn = DeltaDynamics(m)
        dsc = dyn.rollout_delta_scores(seed_velocity(m, P["a"]))
        self.assertEqual(dsc.shape, (HORIZON, K))
        # identity offset never enters: adding constant offset to all
        # seed-context panels changes velocity not at all
        off = np.full((30, 30, 45), 7.0, np.float32)
        P2 = P["a"].copy(); P2[:3] += off
        self.assertTrue(np.allclose(seed_velocity(m, P["a"]),
                                    seed_velocity(m, P2), atol=1e-4))
        self.assertEqual(dyn.delta_coef(dsc).shape, (HORIZON, 30, 30, 45))

    def test_gains_and_helper_shapes(self):
        rng = np.random.default_rng(2)
        inner = {n: {"delta": rng.normal(0, 1, (HORIZON, 30, 30, 45)
                                         ).astype(np.float32),
                     "actual": rng.normal(0, 1, (HORIZON, 30, 30, 45)
                                          ).astype(np.float32)}
                 for n in "ab"}
        g = horizon_gains(inner)
        self.assertEqual(g.shape, (HORIZON,))
        self.assertTrue(np.all((g >= 0) & (g <= 1)))
        for v in inner.values():
            v["resid"] = v["actual"] - v["delta"]
        h = HorizonHelper(inner)
        self.assertEqual(h.correction().shape, (HORIZON, 30, 30, 45))
        self.assertEqual(h.correction(shuffled=True).shape,
                         (HORIZON, 30, 30, 45))


if __name__ == "__main__":
    unittest.main()
