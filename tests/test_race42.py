import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.race42.run import (init_params, loss_grads, fg_weights,
                            make_X, synthetic_control, per_cell_features,
                            BUDGET, G)


class TestRace42(unittest.TestCase):
    def test_gradcheck_full_loss(self):
        # weighted MSE + anti-shrink spacing + LayerNorm backprop
        rng = np.random.default_rng(0)
        p = {k: v.astype(np.float64) for k, v in init_params(1).items()}
        X = rng.normal(0, 0.5, (2, 675, 10))
        Y = rng.normal(0, 0.3, (2, 225, 2))
        W = fg_weights(Y.astype(np.float32)).astype(np.float64)
        loss, g = loss_grads(p, X, Y, W)
        for name in ("We", "Wq", "Wk", "Wv", "Wo", "lg", "lb", "Wh"):
            idx = tuple(rng.integers(0, s) for s in p[name].shape)
            eps = 1e-5; orig = float(p[name][idx])
            p[name][idx] = orig + eps
            lp, _ = loss_grads(p, X, Y, W)
            p[name][idx] = orig - eps
            lm, _ = loss_grads(p, X, Y, W)
            p[name][idx] = orig
            num = (lp - lm) / (2 * eps)
            self.assertAlmostEqual(num, float(g[name][idx]), places=4,
                                   msg=f"{name}{idx}")

    def test_fg_weights_foreground_higher(self):
        Y = np.zeros((1, 225, 2), np.float32)
        Y[0, 0] = [1.0, 0.0]           # fast cell
        W = fg_weights(Y)
        self.assertGreater(W[0, 0], W[0, 1])
        self.assertAlmostEqual(float(W[0, 1]), 1.0, places=5)

    def test_dimension_synthetic_1_to_5(self):
        for d in range(1, 6):
            self.assertEqual(
                synthetic_control(d)["identified_dimension"], d)

    def test_per_cell_equal_budget(self):
        z = np.zeros((G * G, 2)); rgb = np.zeros((G * G, 3))
        X = np.stack([make_X([z] * 3, [z] * 3, rgb)] * 2)
        feats = per_cell_features(X)
        for d in range(1, 6):
            self.assertEqual(feats[d].shape, (2 * 225, BUDGET))


if __name__ == "__main__":
    unittest.main()
