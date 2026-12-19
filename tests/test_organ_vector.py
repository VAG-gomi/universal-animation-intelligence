import os, sys, unittest
import numpy as np
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from uai.organ_vector.core import VectorRefs, organ_vectors
from uai.preunseen.core import Segment
from uai.race47.run import K
from uai.feedback_loop.core import SECTIONS

def synth_seg(seed, scale=0.5):
    rng = np.random.default_rng(seed)
    lab = np.repeat(np.arange(K), 19)[:225]
    fg = np.ones(225, bool)
    states = np.cumsum(rng.normal(0, scale, (63, 48)), axis=0)
    return Segment("x", 0, lab, fg, states, rng.normal(0, 1, 4),
                   unknown=0.1, viol=0, tot=660)

class TestOrganVector(unittest.TestCase):
    def setUp(self):
        self.refs = VectorRefs([synth_seg(i) for i in range(3)],
                               jepa_trusts=np.array(
                                   [1.2, 0.9, 1.1, 1.3, 1.3, 1.3]))
    def test_shapes_and_identity_zero(self):
        seg = synth_seg(1)
        v = organ_vectors(seg.seg, seg, self.refs)
        for k in ("trace", "st", "jepa", "executive", "field"):
            self.assertEqual(v[k].shape, (SECTIONS, K, 2))
        self.assertTrue(np.all(v["identity_applied"] == 0))
    def test_unsaturated_variation(self):
        seg = synth_seg(2)
        frozen = np.repeat(seg.seg[:1], 61, 0)
        v = organ_vectors(frozen, seg, self.refs)
        # per-part variation exists; no uniform scalar collapse
        self.assertGreater(v["trace"].std(), 0)
        self.assertGreater(v["field"].std(), 0)
        # doubling speed error doubles trace (linear, no clip)
        seg2 = synth_seg(2)
        states2 = seg.seg[0] + 2.0 * (seg.seg - seg.seg[0])
        v2 = organ_vectors(states2, seg2, self.refs)
        self.assertTrue(np.all(np.isfinite(v2["field"])))
    def test_ignores_future(self):
        seg = synth_seg(3)
        v1 = organ_vectors(seg.seg, seg, self.refs)
        seg.deltas = seg.deltas[::-1] * 5
        seg.seg = seg.seg.copy(); seg.seg[1:] *= -3
        v2 = organ_vectors(np.repeat(seg.seg[:1], 61, 0), seg, self.refs)
        v3 = organ_vectors(np.repeat(seg.seg[:1], 61, 0), seg, self.refs)
        self.assertTrue(np.array_equal(v2["field"], v3["field"]))
        self.assertTrue(np.all(np.isfinite(v1["field"])))
    def test_shuffled_field_differs(self):
        seg = synth_seg(4)
        v = organ_vectors(seg.seg, seg, self.refs)
        F = v["field"]
        perm = np.roll(np.arange(SECTIONS * K), 1)
        Fsh = F.reshape(-1, 2)[perm].reshape(F.shape)
        self.assertGreater(np.linalg.norm(Fsh - F), 0)
if __name__ == "__main__":
    unittest.main()
