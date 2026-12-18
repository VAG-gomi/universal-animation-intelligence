import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace43(unittest.TestCase):
    def test_model_shape_determinism(self):
        from uai.race43.run import make_model
        X = np.random.default_rng(0).normal(size=(2, 675, 10)).astype(np.float32)
        a, b = make_model(42), make_model(42)
        ya, yb = a.predict_np(X), b.predict_np(X)
        self.assertEqual(ya.shape, (2, 225, 2))
        self.assertTrue(np.allclose(ya, yb))

if __name__ == "__main__":
    unittest.main()
