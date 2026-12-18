import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race31.learn import HORIZON
from uai.race34.learn import (capacitor_envelope, physical_secondary,
                              drive_delta, mean_drive)

def fake_st(blush_slope=0.01, spacing=1.0):
    panels = []
    for t in range(120):
        reg = {r: {"centroid_norm": [0.5, 0.3 if r == "hair" else 0.8],
                   "area_frac": 0.05 + (blush_slope * t if r == "blush" else 0)}
               for r in ("hair", "blush", "cardigan", "skirt", "skin")}
        panels.append({"M": {"spacing": spacing, "root_dx_px": 0.0,
                             "root_dy_px": 0.0},
                       "confidence": 0.9,
                       "unknown": {"unknown_frac": 0.1},
                       "A": {"regions": reg}})
    return panels

class TestRace34(unittest.TestCase):
    def test_capacitor_leak_then_release(self):
        env, t_rel = capacitor_envelope(fake_st(blush_slope=0.0))
        self.assertEqual(env.shape, (HORIZON,))
        self.assertLess(env[0], 0.6)          # leak small first
        self.assertGreater(env[-1], 0.9)      # release later
        self.assertTrue(np.all(np.diff(env) >= 0))
        env2, t2 = capacitor_envelope(fake_st(blush_slope=0.005))
        self.assertLess(t2, t_rel)            # more charge, earlier

    def test_physical_secondary_lags_and_masks(self):
        delta = np.zeros((HORIZON, 30, 30, 45), np.float32)
        delta[:, :, :, :] = np.linspace(0, 10, HORIZON)[:, None, None, None]
        sec = physical_secondary(delta, fake_st())
        self.assertEqual(sec.shape, delta.shape)
        # spring lags rising drive -> secondary negative in bands
        self.assertLess(sec[30, 9].mean(), 0)
        # outside hair/skirt bands: zero
        self.assertTrue(np.all(sec[:, 15] == 0))

    def test_drive_is_real_delta_identity_free(self):
        rng = np.random.default_rng(1)
        P = {"a": rng.normal(0, 1, (120, 30, 30, 45)).astype(np.float32)}
        d = drive_delta(P, "a", 10)
        self.assertTrue(np.allclose(d[0], P["a"][11] - P["a"][10]))
        # constant identity offset cancels in drive
        P2 = {"a": P["a"] + 100.0}
        self.assertTrue(np.allclose(drive_delta(P2, "a", 10), d, atol=1e-4))
        self.assertEqual(mean_drive(P).shape, (HORIZON, 30, 30, 45))

if __name__ == "__main__":
    unittest.main()
