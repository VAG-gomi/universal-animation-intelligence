import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace47(unittest.TestCase):
    def test_similarity_kmeans_phase(self):
        from uai.race47.run import (similarity, apply_sim, kmeans,
                                    phase_of, CENTRES)
        rng = np.random.default_rng(0)
        X = rng.normal(size=(30, 2)) * 50 + 240
        th = np.deg2rad(10)
        A = np.array([[np.cos(th), np.sin(th)],
                      [-np.sin(th), np.cos(th)]])
        Y = 1.1 * (X - X.mean(0)) @ A + X.mean(0) + [5, -3]
        sim = similarity(X, Y)
        self.assertTrue(np.allclose(apply_sim(X, sim), Y, atol=1e-6))
        self.assertAlmostEqual(sim[1], th, places=6)
        self.assertAlmostEqual(np.exp(sim[2]), 1.1, places=6)
        Xf = rng.normal(size=(200, 5))
        self.assertTrue(np.allclose(kmeans(Xf), kmeans(Xf)))
        s = np.abs(np.sin(np.arange(63) / 10)) + 0.1
        phi = phase_of(s, -1.0, 0.5, 0.2)
        self.assertEqual(phi.shape, (63,))
        self.assertTrue(((phi >= -np.pi) & (phi <= np.pi)).all())
        self.assertEqual(CENTRES.shape, (225, 2))

if __name__ == "__main__":
    unittest.main()
