import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race31.learn import PCModel, Helper, K, HORIZON


def fake_P(seed=0):
    rng = np.random.default_rng(seed)
    out = {}
    for i, n in enumerate(["a", "b", "c", "d"]):
        t = np.arange(120)
        base = rng.normal(0, 5, (30, 30, 45)).astype(np.float32)
        amp = rng.normal(0, 1, (30, 30, 45)).astype(np.float32)
        out[n] = (base[None] + amp[None] *
                  np.sin(2 * np.pi * t / 60 + i)[:, None, None, None]
                  ).astype(np.float32)
    return out


class TestRace31(unittest.TestCase):
    def test_pc_rollout_shape_and_clip(self):
        m = PCModel(fake_P())
        s = m.seed_score(fake_P()["a"][2])
        scores = m.rollout_scores(s)
        self.assertEqual(scores.shape, (HORIZON, K))
        self.assertTrue(np.all(np.abs(scores) <= m.clip[None] + 1e-5))
        self.assertEqual(m.delta_coef(scores, s).shape, (HORIZON, 30, 30, 45))

    def test_helper_correction_shape(self):
        rng = np.random.default_rng(1)
        inner = {n: {"seed_resid": rng.normal(0, 1, (30, 30, 45)).astype(np.float32),
                     "resid": rng.normal(0, 1, (HORIZON, 30, 30, 45)).astype(np.float32)}
                 for n in "ab"}
        h = Helper(inner)
        c = h.correction(inner["a"]["seed_resid"])
        self.assertEqual(c.shape, (HORIZON, 30, 30, 45))


if __name__ == "__main__":
    unittest.main()
