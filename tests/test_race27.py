import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race27.learn import (HelperMLP, block_features, block_targets,
                              apply_helper)

class TestRace27(unittest.TestCase):
    def test_helper_learns_rebuild_error(self):
        rng = np.random.default_rng(27)
        main = rng.normal(128, 20, (6, 480, 480, 3)).astype(np.float32)
        actual = main + 16.0  # systematic rebuild error: +16 DC
        X, _ = block_features(main, np.arange(6))
        Y = block_targets(main, actual)
        Xf = X.reshape(-1, X.shape[3]); Yf = Y.reshape(-1, 4)
        h = HelperMLP(Xf.shape[1], hidden=16)
        hist = h.fit(Xf, Yf, epochs=3, batch=4096)
        self.assertLess(hist[-1], hist[0])
        out = apply_helper(main, np.arange(6), h)
        self.assertEqual(out.shape, main.shape)
        self.assertLess(np.abs(actual - out).mean(),
                        np.abs(actual - main).mean())

    def test_targets_zero_when_no_error(self):
        rng = np.random.default_rng(2)
        main = rng.normal(128, 20, (2, 480, 480, 3)).astype(np.float32)
        Y = block_targets(main, main.copy())
        self.assertLess(np.abs(Y).max(), 1e-4)

if __name__ == "__main__":
    unittest.main()
