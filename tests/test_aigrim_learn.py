import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.aigrim_learn import (rng, merge, task_vector, apply_vector,
                              interpolate, safe_apply, limits,
                              DeltaMLP)

class TestAigrimLearn(unittest.TestCase):
    def test_rng_deterministic(self):
        a, b = rng(52), rng(52)
        self.assertEqual([a() for _ in range(5)],
                         [b() for _ in range(5)])
    def test_weightspace_identities(self):
        A = {"W": np.ones((2, 2))}; B = {"W": np.full((2, 2), 3.0)}
        self.assertTrue(np.allclose(merge([A, B])["W"], 2.0))
        tv = task_vector(A, B)
        self.assertTrue(np.allclose(apply_vector(A, tv)["W"], 3.0))
        self.assertTrue(np.allclose(interpolate(A, B, 0.5)["W"], 2.0))
    def test_safe_apply_clamps_tiny(self):
        A = {"W": np.zeros((2, 2))}; tv = {"W": np.ones((2, 2))}
        out = safe_apply(A, tv, alpha=1.0, params=1000)
        self.assertEqual(out["appliedAlpha"], 0.5)
        self.assertTrue(out["clamped"])
        self.assertEqual(limits(1000)["tier"], "tiny")
    def test_mlp_learns_and_same_init(self):
        r = np.random.default_rng(0)
        X = r.normal(size=(200, 48)); Y = 0.5 * X
        n1, n2 = DeltaMLP(seed=52), DeltaMLP(seed=52)
        self.assertTrue(np.allclose(n1.W["W1"], n2.W["W1"]))
        before = np.abs(n1.predict(X) - Y).mean()
        n1.train(X, Y, epochs=200)
        self.assertLess(np.abs(n1.predict(X) - Y).mean(), before)

if __name__ == "__main__":
    unittest.main()
