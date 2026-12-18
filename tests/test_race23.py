import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race23.trace import trace_clip, top_movers, falsifiers

def moving(n=30):
    rng = np.random.default_rng(3)
    tex = rng.integers(0, 60, (60, 60, 3)).astype(float)
    frames = []
    for t in range(n):
        a = np.full((240, 240, 3), 255.0)
        x = 30 + t * 2 + (t * t) // 12
        a[90:150, x:x+60] = tex
        frames.append(a)
    return frames

class TestRace23(unittest.TestCase):
    def test_trace_chains_and_query(self):
        tr = trace_clip("synth", moving(), provenance="synthetic_control")
        self.assertEqual(tr["organ"], "eye_traceability")
        self.assertTrue(tr["not_codec"])
        self.assertEqual(len(tr["panel_hashes"]), 30)
        q = top_movers(tr, 0, 29)
        self.assertTrue(q["top_movers"])
        self.assertGreater(q["top_movers"][0]["path_px"], 0)

    def test_shuffled_breaks_trace(self):
        f = moving()
        fals = falsifiers(f, moving()[::-1])
        self.assertGreater(fals["shuffled"]["cost_ratio"], 1.15)
        self.assertGreater(fals["reversed"]["displacement_sign_corr"], 0.8)

    def test_unknown_honest_empty(self):
        frames = [np.full((240, 240, 3), 255.0) for _ in range(5)]
        tr = trace_clip("empty", frames, provenance="synthetic_control")
        self.assertTrue(all(v["unknown_panels"] == 5
                            for v in tr["regions"].values()))
        self.assertTrue(all(not s["claim"] for s in tr["secondary_lag"].values()))

if __name__ == "__main__":
    unittest.main()
