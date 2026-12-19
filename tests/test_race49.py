import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace49(unittest.TestCase):
    def test_progress_laban_biomech(self):
        from uai.race49.run import (progress_curve, laban_features,
                                    biomech, traj_with_progress)
        states = np.zeros((63, 48))
        u = np.arange(63) / 62.0
        states[:, 0] = 10 * u ** 2          # accelerating hit
        states[:, 4] = 5 * np.sin(np.pi * u)
        curve = progress_curve(states)
        self.assertEqual(curve.shape, (61,))
        self.assertAlmostEqual(curve[0], 0.0)
        self.assertAlmostEqual(curve[-1], 1.0)
        self.assertTrue(np.all(np.diff(curve) >= -1e-12))
        # still segment -> linear fallback, finite
        self.assertTrue(np.allclose(progress_curve(np.zeros((63, 48))),
                                    np.arange(61) / 60.0))
        f = laban_features(states)
        self.assertEqual(f.shape, (10,))
        self.assertTrue(np.isfinite(f).all())
        # laban features use seed+goal only: changing held
        # middle panels must not change features
        states2 = states.copy(); states2[10:50] += 100.0
        self.assertTrue(np.allclose(f, laban_features(states2)))
        b = biomech(states[2:63])
        self.assertTrue(np.isfinite(list(b.values())[:-1]).all())
        self.assertEqual(b["joint_violation_frac"], 0.0)
        tr = traj_with_progress(states[2], states[62], curve)
        self.assertEqual(tr.shape, (61, 48))
        self.assertTrue(np.allclose(tr[-1], states[62]))
        self.assertTrue(np.allclose(tr[0], states[2]))

if __name__ == "__main__":
    unittest.main()
