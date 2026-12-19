import os, sys, unittest
import numpy as np
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from uai.feedback_loop.core import (section_features, bad_transforms,
                                    Judge, default_theta, clip_theta,
                                    FEATURES)
from uai.preunseen.core import Segment
from uai.race47.run import K

def synth_seg(seed):
    rng = np.random.default_rng(seed)
    lab = np.repeat(np.arange(K), 19)[:225]
    fg = np.ones(225, bool)
    states = np.cumsum(rng.normal(0, 0.5, (63, 48)), axis=0)
    return Segment("x", 0, lab, fg, states, rng.normal(0, 1, 4),
                   unknown=0, viol=0, tot=660)

class TestFeedback(unittest.TestCase):
    def test_features_shape_finite(self):
        seg = synth_seg(1)
        f = section_features(seg.deltas[:10], seg.seg[0])
        self.assertEqual(len(f), len(FEATURES))
        self.assertTrue(np.all(np.isfinite(f)))
    def test_freeze_spacing_below_actual(self):
        seg = synth_seg(2)
        bad = bad_transforms(seg.deltas, np.random.default_rng(0))
        self.assertLess(section_features(bad["freeze"][:10], seg.seg[0])[0],
                        section_features(seg.deltas[:10], seg.seg[0])[0])
    def test_judge_and_shuffle_differ(self):
        segs = [synth_seg(i) for i in range(4)]
        j = Judge(segs, seed=7); sj = Judge(segs, seed=100, permute=True)
        self.assertFalse(np.allclose(j.w, sj.w))
    def test_theta_clip_bounds(self):
        th = default_theta(); th["log_gains"][:] = 99; th["spring"] = 9
        c = clip_theta(th)
        self.assertLessEqual(c["log_gains"].max(), np.log(6.0) + 1e-9)
        self.assertLessEqual(c["spring"], 0.2)
if __name__ == "__main__":
    unittest.main()
