import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.race41.run import init_params, loss_grads, make_X, BIAS, G, T

class TestRace41(unittest.TestCase):
    def test_token_shape_true_2d(self):
        z = np.zeros((G*G, 2)); rgb = np.zeros((G*G, 3))
        X = make_X([z]*3, [z]*3, rgb)
        self.assertEqual(X.shape, (675, 10))  # 15x15 cells x 3 times
        # x channel varies across cells, y varies, dt varies over time
        self.assertGreater(len(set(X[:225, 7].round(3))), 10)
        self.assertGreater(len(set(X[:225, 8].round(3))), 10)
        self.assertEqual(sorted(set(X[::225, 9])), [-2.0, -1.0, 0.0])

    def test_gradcheck(self):
        rng = np.random.default_rng(0)
        p = init_params(1)
        X = rng.normal(0, 0.5, (2, 675, 10))
        Y = rng.normal(0, 0.2, (2, 225, 2))
        loss, g = loss_grads(p, X, Y)
        for name in ("We", "Wq", "Wk", "Wv", "Wo", "Wh"):
            idx = tuple(rng.integers(0, s) for s in p[name].shape)
            eps = 1e-6; orig = p[name][idx]
            p[name][idx] = orig + eps; lp, _ = loss_grads(p, X, Y)
            p[name][idx] = orig - eps; lm, _ = loss_grads(p, X, Y)
            p[name][idx] = orig
            num = (lp - lm) / (2 * eps)
            self.assertAlmostEqual(num, g[name][idx], places=5,
                                   msg=f"{name}{idx}")

    def test_bias_locality(self):
        # centre cell query attends nearer cells with higher bias
        centre = 7 * G + 7
        near = 2 * G*G + centre; far = 2 * G*G + 0
        self.assertGreater(BIAS[centre, near], BIAS[centre, far])
        # older time penalised vs latest at same cell
        self.assertGreater(BIAS[centre, near], BIAS[centre, centre])

if __name__ == "__main__":
    unittest.main()

class TestDimensionID(unittest.TestCase):
    def test_synthetic_known_dimensions(self):
        from uai.race41.dimension import synthetic_control
        for d in range(1, 6):
            self.assertEqual(synthetic_control(d)["identified_dimension"], d)
