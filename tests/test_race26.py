import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race26.learn import (gram_eig, var_frac, choose_k,
                              delta_weights, generate, boundary_ratio,
                              laplacian_energy, diagnostics)

class TestRace26(unittest.TestCase):
    def test_full_k_reconstructs_exactly(self):
        rng = np.random.default_rng(26)
        X = rng.normal(0, 10, (20, 300)).astype(np.float32)
        evals, U = gram_eig([X])
        W = delta_weights(U, 20, 0, [1, 2, 3])
        gen = generate(np.zeros(300, np.float32), W, [X], (300,))
        # full K: delta = stored trajectory difference (ceiling)
        np.testing.assert_allclose(gen, X[1:4] - X[0], atol=1e-3)

    def test_k_truncation_var_frac_monotone(self):
        rng = np.random.default_rng(1)
        t = np.arange(60)
        X = np.stack([10*np.sin(2*np.pi*t[i]/60) * np.ones(50)
                      + rng.normal(0, 0.1, 50) for i in range(60)]
                     ).astype(np.float32)
        evals, U = gram_eig([X])
        self.assertLess(var_frac(evals, 1), var_frac(evals, 10))
        self.assertGreater(var_frac(evals, 2), 0.9)
        self.assertIn(choose_k(evals, sweep=(1, 2, 5)), (1, 2, 5))

    def test_boundary_ratio_detects_blocks(self):
        smooth = np.tile(np.linspace(0, 100, 480, dtype=np.float32),
                         (2, 480, 1))[..., None].repeat(3, axis=3)
        blocky = smooth.copy()
        blocky[:, :, ::16] += 40  # spikes on 16px boundaries
        self.assertGreater(boundary_ratio(blocky, 16),
                           boundary_ratio(smooth, 16))
        d = diagnostics(smooth, blocky)
        self.assertIn("laplacian_ratio_gen_over_actual", d)
        self.assertGreater(laplacian_energy(blocky),
                           laplacian_energy(smooth))

if __name__ == "__main__":
    unittest.main()
