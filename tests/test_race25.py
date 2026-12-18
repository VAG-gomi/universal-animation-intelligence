import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race25.learn import PhaseOscillatorModel, pose_coef, NB, D

def synth_loop(phase=0.0, n=120):
    rng = np.random.default_rng(7)
    base = rng.normal(0, 5, (NB, NB, D)).astype(np.float32)
    t = np.arange(n)
    P = np.stack([base + 10*np.sin(2*np.pi*(t[i]/60)+phase)
                  + 5*np.cos(2*np.pi*(t[i]/30)+phase)
                  for i in range(n)]).astype(np.float32)
    return P

class TestRace25(unittest.TestCase):
    def test_phase_identification_and_seed_only(self):
        train = {"a": synth_loop(0.0), "b": synth_loop(2.0)}
        m = PhaseOscillatorModel(train, {"a": {"mean_confidence": 0.9},
                                         "b": {"mean_confidence": 0.8}})
        # seed panel: flat panel, generation must not need future panels
        seed = np.full((480, 480, 3), 128, np.uint8)
        gen, info = m.generate(seed, 10, "phase")
        self.assertEqual(gen.shape, (10, 480, 480, 3))
        self.assertIn(info["identified_loop"], ("a", "b"))
        gen2, _ = m.generate(seed, 10, "oscillator")
        self.assertEqual(gen2.shape, (10, 480, 480, 3))

    def test_sign_flip_oscillation(self):
        m = PhaseOscillatorModel({"a": synth_loop()}, {})
        self.assertGreater(m.sign_flip_rate, 0.0)
        self.assertLess(m.sign_flip_rate, 1.0)
        self.assertGreater(m.var_frac, 0.5)

    def test_pose_coef_shape(self):
        panels = np.zeros((3, 480, 480, 3), np.uint8)
        self.assertEqual(pose_coef(panels).shape, (3, NB, NB, D))

if __name__ == "__main__":
    unittest.main()
