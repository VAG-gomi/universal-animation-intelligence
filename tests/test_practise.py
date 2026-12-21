import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.newborn.practise import features, label_of, train_arm

class TestPractise(unittest.TestCase):
    def test_label_direction(self):
        p = np.zeros((15, 12, 2)); p[-1, :, 0] = 10
        sec, mag, _ = label_of(p)
        self.assertAlmostEqual(mag, 10.0)
        self.assertIn(sec, range(8))
    def test_features_shape(self):
        self.assertEqual(features(np.zeros((12, 2)), 0, 5).shape, (36,))
    def test_repeated_beats_single_on_toy(self):
        rng = np.random.default_rng(0)
        X = rng.normal(0, 1, (64, 36))
        Wt = rng.normal(0, 0.1, (36, 15 * 12 * 2))
        Y = (X @ Wt).reshape(-1, 15, 12, 2)
        mags = np.linalg.norm(Y[:, -1].mean(1), axis=1)
        s = train_arm(X, Y, mags, "single")
        r = train_arm(X, Y, mags, "repeated", epochs=30)
        self.assertLess(r.path_mae(X, Y), s.path_mae(X, Y))
if __name__ == "__main__":
    unittest.main()
