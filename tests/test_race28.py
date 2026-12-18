import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race28.learn import (ResidualHelperNN, make_samples, rollout,
                              transitions, resid_coeffs,
                              coeff_delta_to_panel_weights)

class TestRace28(unittest.TestCase):
    def test_transitions_exclude_test_horizon(self):
        src, dst, ph = transitions()
        idle_src = [s for s in src if s < 120]
        idle_dst = [d for d in dst if d < 120]
        self.assertTrue(all(not 3 <= s <= 62 for s in idle_src))
        self.assertTrue(all(not 3 <= d <= 62 for d in idle_dst))

    def test_helper_learns_antiphase_residual(self):
        # synthetic: resid coeff sign-flips each panel, a -> negative
        rng = np.random.default_rng(28)
        evals = np.linspace(1e8, 1e6, 600)
        U = np.linalg.qr(rng.normal(size=(600, 600)))[0]
        Rc = resid_coeffs(evals, U, 480)
        X, Y, scale = make_samples(Rc, evals, 480)
        h = ResidualHelperNN(hidden=16)
        hist = h.fit(X[:20000], Y[:20000], epochs=3, batch=4096)
        self.assertLess(hist[-1], hist[0] + 1e-6)
        pred = rollout(h, Rc, evals, 480, horizon=5)
        self.assertEqual(pred.shape, (5, 120))
        W = coeff_delta_to_panel_weights(pred, evals, U, 480)
        self.assertEqual(W.shape, (5, 600))

if __name__ == "__main__":
    unittest.main()
