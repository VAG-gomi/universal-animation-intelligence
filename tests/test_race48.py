import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace48(unittest.TestCase):
    def test_dmp_basis_rollout_state_flow(self):
        from uai.race48.run import (basis, dmp_rollout,
                                    learn_forcing, state_to_flow)
        Phi = basis(np.exp(-3.0 * np.arange(61) / 60.0))
        self.assertEqual(Phi.shape, (61, 20))
        self.assertTrue(np.isfinite(Phi).all())
        # synthetic smooth segments: forcing learnable, finite
        u = np.arange(61) / 60.0
        segs = []
        for k in range(4):
            y = np.zeros((61, 48))
            y[:, 0] = (10 + k) * (1 - np.cos(np.pi * u)) / 2
            y[:, 1] = 5 * np.sin(np.pi * u)
            segs.append(y)
        w = learn_forcing(segs)
        self.assertEqual(w.shape, (20, 48))
        self.assertTrue(np.isfinite(w).all())
        # spring-only rollout reaches near goal, deterministic
        y0 = np.zeros(48); g = np.zeros(48); g[0] = 10.0
        tr1 = dmp_rollout(y0, np.zeros(48), g, None)
        tr2 = dmp_rollout(y0, np.zeros(48), g, None)
        self.assertEqual(tr1.shape, (61, 48))
        self.assertTrue(np.allclose(tr1, tr2))
        self.assertLess(abs(tr1[-1, 0] - 10.0), 1.0)
        # zero state -> zero flow
        lab = np.zeros(225, int); fg = np.ones(225, bool)
        flow = state_to_flow(np.zeros((3, 48)), lab, fg)
        self.assertTrue(np.allclose(flow, 0.0))

if __name__ == "__main__":
    unittest.main()
