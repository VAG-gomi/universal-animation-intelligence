import hashlib, json, os, sys, unittest
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from uai.preunseen.core import (Pipeline, Segment, HazardTracker,
                                hazard_features_from_history, auroc,
                                ROLLOUT_ARMS, ONE_STEP_ARMS)
from uai.race47.run import K


def synth_seg(loop, anchor, seed):
    rng = np.random.default_rng(seed)
    lab = np.repeat(np.arange(K), 19)[:225]
    fg = np.ones(225, bool)
    states = np.cumsum(rng.normal(0, 0.5, (63, 48)), axis=0)
    states[:, 2::4] *= 0.01
    states[:, 3::4] *= 0.01
    return Segment(loop, anchor, lab, fg, states,
                   rng.normal(0, 1, 4), unknown=0, viol=0, tot=660)


def synth_pipe():
    segs = {n: [synth_seg(n, a, hash((n, a)) % 10000)
                for a in (0, 15)] for n in ("a", "b", "c")}
    return Pipeline(["a", "b"], segs), segs


class TestOrgansSynthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pipe, cls.segs = synth_pipe()

    def test_hazard_part_permutation_equivariance(self):
        rng = np.random.default_rng(1)
        edges = rng.random((K, K)); np.fill_diagonal(edges, 0)
        edges /= edges.sum(1, keepdims=True)
        frag = rng.random(K)
        events = [(rng.random(K) > 0.5).astype(float) for _ in range(5)]
        X = hazard_features_from_history(events, edges, frag)
        perm = rng.permutation(K)
        Xp = hazard_features_from_history(
            [e[perm] for e in events], edges[perm][:, perm], frag[perm])
        np.testing.assert_allclose(Xp, X[perm], atol=1e-12)

    def test_hazard_prefix_future_invariance(self):
        rng = np.random.default_rng(2)
        edges = np.eye(K) * 0 + 1.0 / (K - 1); np.fill_diagonal(edges, 0)
        frag = np.full(K, 0.25)
        past = [(rng.random(K) > 0.5).astype(float) for _ in range(3)]
        X1 = hazard_features_from_history(past, edges, frag)
        # future events are not an input; prefix features identical
        tr = HazardTracker(edges, frag)
        for e in past:
            X2 = tr.update(e)
        np.testing.assert_array_equal(X1, X2)

    def test_rollout_causality_seed_only(self):
        seg = self.segs["c"][0]
        ctx = seg.seed_context()
        g1 = self.pipe.rollout(ctx)
        seg.seg[1:] = 9999.0  # perturb validation future
        seg.deltas[:] = -9999.0
        g2 = self.pipe.rollout(ctx)
        np.testing.assert_array_equal(g1["states"], g2["states"])
        np.testing.assert_array_equal(g1["hazards"], g2["hazards"])
        np.testing.assert_array_equal(g1["gates"], g2["gates"])

    def test_gate_hazard_from_predicted(self):
        seg = synth_seg("c", 0, 7)
        out = self.pipe.rollout(seg.seed_context())
        # gate at t must equal gate_of(prev issued raw delta)
        prev_raw = seg.seed_delta_raw
        for t in range(60):
            self.assertAlmostEqual(out["gates"][t],
                                   self.pipe.gate_of(prev_raw), places=12)
            prev_raw = self.pipe.raw_delta(out["deltas_norm"][t])

    def test_copy_true_freeze_vs_mean_delta(self):
        seg = synth_seg("c", 0, 8)
        ctx = seg.seed_context()
        copy = self.pipe.rollout(
            ctx, fixed_delta_norm=self.pipe.norm_delta(np.zeros(48)))
        mean = self.pipe.rollout(ctx, fixed_delta_norm=np.zeros(48))
        np.testing.assert_allclose(
            copy["states"], np.tile(ctx.seed_state, (61, 1)), atol=1e-9)
        # mean_delta drifts by raw train mean delta, not freeze
        np.testing.assert_allclose(
            mean["states"][-1] - mean["states"][0], 60 * self.pipe.dmu,
            atol=1e-8)

    def test_auroc_and_psi_nondegenerate(self):
        self.assertEqual(auroc([0.1, 0.9], [0, 1]), 1.0)
        for psi in self.pipe.psi.values():
            self.assertGreater(np.linalg.norm(psi), 0.0)

    def test_warp_zero_flow_identity(self):
        try:
            import cv2  # noqa
        except ImportError:
            self.skipTest("cv2 unavailable")
        from uai.race47.run import fast_warp, G
        seed = np.random.default_rng(3).integers(
            0, 255, (480, 480, 3), dtype=np.uint8)
        out = fast_warp(seed, np.zeros((G, G, 2)))
        np.testing.assert_array_equal(out, seed)


class TestResults(unittest.TestCase):
    def test_results_consistency(self):
        path = os.path.join(ROOT, "examples/preunseen/results.json")
        if not os.path.exists(path):
            self.skipTest("results not yet produced")
        r = json.load(open(path))
        proto = open(os.path.join(
            ROOT, "docs/PREUNSEEN_PROTOCOL.md")).read()
        self.assertEqual(r["protocol_sha256"],
                         hashlib.sha256(proto.encode()).hexdigest())
        self.assertFalse(r["step3_unseen_pass"])  # validation only
        self.assertEqual(r["rollout_arms"], list(ROLLOUT_ARMS))
        self.assertEqual(r["one_step_arms"], list(ONE_STEP_ARMS))
        self.assertEqual(r["n_shuffled_draws"], 20)
        self.assertTrue(r["summary"]["causality_all_pass"])
        for fold in r["folds"].values():
            self.assertIn("copy_true_freeze", fold["rollout"])
            self.assertIn("mean_delta", fold["rollout"])
            self.assertEqual(
                len(fold["cfhm"]["shuffled_edges_auroc"]["draws"]), 20)
            self.assertEqual(
                len(fold["controls"]["shuffled_fear_rollout"]
                    ["spacing_corr"]["draws"]), 20)
        self.assertTrue(os.path.exists(os.path.join(
            ROOT, "examples/preunseen/"
                  "actual_vs_layer_vs_copy_idle_validation.mp4")))


if __name__ == "__main__":
    unittest.main()
