import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace44(unittest.TestCase):
    def test_2d_only_shape_determinism(self):
        from uai.race44.run import make_model, make_X2d
        X = make_X2d(np.zeros((225, 2)), np.zeros((225, 2)),
                     np.zeros((225, 3)))
        self.assertEqual(X.shape, (225, 9))  # screen cells only, no t axis
        Xin = np.random.default_rng(0).normal(size=(2, 225, 9)).astype(np.float32)
        for arm in ("with_fork", "without_fork"):
            a, b = make_model(arm), make_model(arm)
            ya, yb = a.predict_np(Xin), b.predict_np(Xin)
            self.assertEqual(ya.shape, (2, 225, 2))
            self.assertTrue(np.allclose(ya, yb))

if __name__ == "__main__":
    unittest.main()
