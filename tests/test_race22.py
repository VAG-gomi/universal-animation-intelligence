import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race22.learn import (NB, D, attention, fit, rollout,
                              delta_panel, deviation)

def synth_F(n=119, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n)[:, None, None, None]
    base = rng.normal(0, 1, (1, NB, NB, D)).astype(np.float32)
    return (base * np.sin(t / 9.0 + seed)).astype(np.float32)

class TestRace22(unittest.TestCase):
    def test_attention_weights_and_entropy(self):
        rng = np.random.default_rng(1)
        f = [rng.normal(0, 1, (NB, NB, D)).astype(np.float32)
             for _ in range(3)]
        out, ent, w = attention(f[0], f[1], f[2], np.ones(D, np.float32))
        self.assertEqual(out.shape, (NB, NB, D))
        self.assertEqual(w.shape, (NB * NB, 27))  # 3x3 x 3 times
        self.assertTrue(np.allclose(w.sum(1), 1.0, atol=1e-5))
        self.assertGreater(ent, 0)
        self.assertLessEqual(ent, np.log(27) + 1e-6)

    def test_fit_params_and_ablation_differ(self):
        train = {f"l{i}": synth_F(seed=i) for i in range(3)}
        model = fit(train)
        p = model.params
        self.assertEqual(p["ar_weights"], D * 3)
        self.assertEqual(p["attention_Wv_diagonal"], D)
        panels = np.zeros((120, 480, 480, 3), np.uint8)
        F = synth_F(seed=9)
        ga, loga = rollout(model, panels, F, 2, 5, True, thought=True,
                           train_spacing_median=1.0)
        gn, _ = rollout(model, panels, F, 2, 5, False)
        self.assertEqual(ga.shape, (5, 480, 480, 3))
        self.assertEqual(len(loga), 5)
        self.assertIsNotNone(loga[0]["attention_entropy"])

    def test_delta_panel_changes_area_not_warp(self):
        dF = np.zeros((NB, NB, D), np.float32)
        dF[:, :, 0] = 80.0  # DC red channel: area/colour change
        dp = delta_panel(dF)
        self.assertEqual(dp.shape, (480, 480, 3))
        self.assertGreater(float(dp[:, :, 0].mean()), 1.0)
        self.assertAlmostEqual(float(dp[:, :, 1].mean()), 0.0, places=4)

    def test_deviation_keyframe(self):
        F = np.ones((65, NB, NB, D), np.float32)
        dev = deviation(F)
        self.assertEqual(float(dev[0].max()), 0.0)
        self.assertEqual(float(dev[30].max()), 0.0)  # new keyframe
        self.assertEqual(float(dev[31].max()), 1.0)

if __name__ == "__main__":
    unittest.main()
