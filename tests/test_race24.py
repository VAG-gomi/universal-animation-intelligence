import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race24.trace import prepare, trace_prepared, falsifiers, adaptive_threshold

def moving(n=30, vanish=False):
    rng = np.random.default_rng(3)
    tex = rng.integers(0, 60, (60, 60, 3)).astype(float)
    frames = []
    for t in range(n):
        a = np.full((240, 240, 3), 255.0)
        if not (vanish and t >= n // 2):
            x = 30 + t * 2 + (t * t) // 12
            a[90:150, x:x+60] = tex
        frames.append(a)
    return frames

class TestRace24(unittest.TestCase):
    def test_fine_subcell_and_adaptive(self):
        prep = prepare(moving())
        tr = trace_prepared("synth", prep, list(range(30)), "fine48",
                            provenance="synthetic_control")
        self.assertEqual(tr["grid"], 48)
        self.assertTrue(any(abs(e["dx"] - round(e["dx"])) > 0.01
                            for e in tr["edges"]))
        self.assertTrue(all(0.25 <= s["threshold"] <= 1.35
                            for s in tr["link_stats"]))
        self.assertGreater(tr["summary"]["mean_displacement_px"], 0)

    def test_falsifiers_fine(self):
        prep = prepare(moving())
        other = prepare(moving()[::-1])
        f = falsifiers(prep, other, "fine48")
        self.assertGreater(f["shuffled"]["cost_ratio"], 1.15)
        self.assertGreater(f["reversed"]["displacement_sign_corr"], 0.8)

    def test_occlusion_vanish(self):
        prep = prepare(moving(vanish=True))
        tr = trace_prepared("vanish", prep, list(range(30)), "medium24",
                            provenance="synthetic_control")
        s = tr["link_stats"][14]
        self.assertGreater(s["unknown"] + s["occluded"] + s["death"], 0)

    def test_adaptive_threshold_bounds(self):
        self.assertLessEqual(adaptive_threshold(np.array([10.0]*10)), 1.35)
        self.assertGreaterEqual(adaptive_threshold(np.array([0.0]*10)), 0.25)

if __name__ == "__main__":
    unittest.main()
