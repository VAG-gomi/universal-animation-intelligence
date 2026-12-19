import os, sys, unittest
import numpy as np
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from uai.organ_feedback.core import (OrganRefs, organ_verdicts,
                                     correct_from_organs, clip_theta2)
from uai.feedback_loop.core import default_theta
from uai.preunseen.core import Segment
from uai.race47.run import K

def synth_seg(seed, scale=0.5):
    rng = np.random.default_rng(seed)
    lab = np.repeat(np.arange(K), 19)[:225]
    fg = np.ones(225, bool)
    states = np.cumsum(rng.normal(0, scale, (63, 48)), axis=0)
    return Segment("x", 0, lab, fg, states, rng.normal(0, 1, 4),
                   unknown=0.1, viol=0, tot=660)

class TestOrganFeedback(unittest.TestCase):
    def test_refs_from_training_only(self):
        refs = OrganRefs([synth_seg(i) for i in range(3)],
                         jepa_trust=0.5, cora_damping=0.5)
        self.assertGreater(refs.ref_spacing, 0)
        self.assertEqual(refs.expression_cap, 0.61)
    def test_frozen_section_gets_positive_gain_correction(self):
        seg = synth_seg(1)
        refs = OrganRefs([synth_seg(i) for i in range(3)])
        frozen = np.repeat(seg.seg[:1], 61, 0)
        v = organ_verdicts(frozen, seg, refs)
        th = correct_from_organs(clip_theta2(default_theta()), v, refs)
        self.assertTrue(np.all(th["log_gains"] > 0))
    def test_gain_cap_and_sign_flip(self):
        seg = synth_seg(2)
        refs = OrganRefs([synth_seg(i) for i in range(3)])
        frozen = np.repeat(seg.seg[:1], 61, 0)
        v = organ_verdicts(frozen, seg, refs)
        th = correct_from_organs(clip_theta2(default_theta()), v, refs,
                                 sign=-1.0)
        self.assertTrue(np.all(th["log_gains"] < 0))
        big = clip_theta2({**default_theta(),
                           "log_gains": np.full(6, 99.0)})
        self.assertLessEqual(big["log_gains"].max(), np.log(3.0) + 1e-9)
    def test_verdict_ignores_future_deltas(self):
        seg = synth_seg(3)
        refs = OrganRefs([synth_seg(i) for i in range(3)])
        v1 = organ_verdicts(seg.seg, seg, refs)
        seg.deltas = seg.deltas[::-1] * 5
        v2 = organ_verdicts(seg.seg, seg, refs)
        self.assertTrue(np.allclose(v1["section_spacing"],
                                    v2["section_spacing"]))
if __name__ == "__main__":
    unittest.main()
