import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace45(unittest.TestCase):
    def test_wta_heads_determinism_augment(self):
        from uai.race45.run import make_model, augment, KH
        Xin = np.random.default_rng(0).normal(size=(2, 225, 13)).astype(np.float32)
        a, b = make_model(), make_model()
        ha, sa = a.predict_np(Xin); hb, sb = b.predict_np(Xin)
        self.assertEqual(ha.shape, (2, KH, 225, 2))
        self.assertEqual(sa.shape, (2, KH))
        self.assertTrue(np.allclose(ha, hb) and np.allclose(sa, sb))
        self.assertTrue(np.allclose(sa.sum(1), 1.0, atol=1e-5))
        X = np.random.default_rng(1).normal(size=(4, 225, 13)).astype(np.float32)
        Y = np.random.default_rng(2).normal(size=(4, 225, 2)).astype(np.float32)
        Xa, Ya = augment(X, Y, np.random.default_rng(3))
        self.assertEqual(Xa.shape, X.shape); self.assertEqual(Ya.shape, Y.shape)
        # POS channels (7:9) never move under augmentation
        self.assertTrue(np.allclose(Xa[:, :, 7:9], X[:, :, 7:9]))

if __name__ == "__main__":
    unittest.main()
