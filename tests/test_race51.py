import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace51(unittest.TestCase):
    def test_fear_and_warp(self):
        from uai.race51.run import fear_vec, warp_torch, G, K
        states = np.zeros((63, 48))
        # all parts move down (+y) and inward-ish over seed
        states[1] = np.tile([0, 1, 0, 0], K)
        states[2] = np.tile([0, 2, 0, 0], K)
        lab = np.arange(G * G) % K
        fg = np.ones(G * G, bool)
        f = fear_vec(states, lab, fg)
        self.assertEqual(f.shape, (4,))
        self.assertTrue(np.isfinite(f).all())
        self.assertGreater(f[1], 0)          # downward drift
        self.assertGreater(f[3], 0)          # speed
        seed = (np.random.default_rng(51).random((480, 480, 3))
                * 255).astype(np.uint8)
        same = warp_torch(seed, np.zeros((225, 2)))
        self.assertLess(np.abs(same - seed).mean(), 1.0)
        moved = warp_torch(seed, np.tile([10.0, 0.0], (225, 1)))
        self.assertGreater(np.abs(moved - seed).mean(), 1.0)

if __name__ == "__main__":
    unittest.main()
