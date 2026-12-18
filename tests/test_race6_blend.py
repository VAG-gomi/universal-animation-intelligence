"""Race-6 Part A + D tests. Protocol docs/RACE6_PROTOCOL.md sha256
56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c
pre-registered before scoring; no tuning after."""
import json
import tempfile
import unittest
from pathlib import Path

from uai.curves import sample_keyframes
from uai.planner import JOINT_LIMITS
from uai.race5.schema_blend import BLEND_INSTRUCTIONS, build_registry
from uai.race6.blend_budget import (
    BUDGET_ARM, CONTROL_ARM, INNER_MARGIN_DEG, budget_metrics,
    budget_scale, build_budget_scene, build_demo, exceedance_counts,
)


class TestBudgetScale(unittest.TestCase):
    def test_positive_overflow_scales_to_inner_bound(self):
        # shoulder_r limit 170, inner 169.99; raw max 210 -> s=169.99/210
        info = budget_scale([0.0, 210.0, 105.0], "shoulder_r")
        self.assertAlmostEqual(info["scale_factor"], 169.99 / 210.0)
        self.assertAlmostEqual(info["planned_max_deg"], 169.99, places=9)
        self.assertEqual(info["raw_exceedance_events"], 1)

    def test_negative_overflow_scales_to_inner_bound(self):
        # spine limit (-50, 50), inner lo -49.99; raw min -100
        info = budget_scale([-100.0, 10.0], "spine")
        self.assertAlmostEqual(info["scale_factor"], 0.4999)
        self.assertAlmostEqual(info["planned_min_deg"], -49.99, places=9)

    def test_both_sides_tightest_wins(self):
        # spine: hi'/60 = 0.83317, lo'/-100 = 0.4999 -> negative wins
        info = budget_scale([60.0, -100.0], "spine")
        self.assertAlmostEqual(info["scale_factor"], 49.99 / 100.0)
        self.assertLessEqual(info["planned_max_deg"], 49.99)

    def test_in_bounds_and_zero_sums_unscaled(self):
        self.assertEqual(
            budget_scale([10.0, -20.0], "spine")["scale_factor"], 1.0)
        self.assertEqual(budget_scale([0.0, 0.0], "spine")
                         ["scale_factor"], 1.0)
        self.assertEqual(budget_scale([], "spine")["scale_factor"], 1.0)

    def test_margin_is_protocol_value(self):
        self.assertEqual(INNER_MARGIN_DEG, 0.01)
        info = budget_scale([1000.0], "neck")  # limit 40
        self.assertEqual(info["inner_limits_deg"], [-39.99, 39.99])


class TestBudgetScenes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = build_registry()
        cls.budget = {}
        cls.control = {}
        for text in BLEND_INSTRUCTIONS:
            cls.budget[text] = build_budget_scene(
                text, cls.registry, arm=BUDGET_ARM)
            cls.control[text] = build_budget_scene(
                text, cls.registry, arm=CONTROL_ARM)

    def test_all_nine_evaluation_8of8(self):
        for text, scene in self.budget.items():
            m = budget_metrics(scene, self.registry)
            self.assertEqual(m["evaluation_passed"], 8, text)
            self.assertEqual(m["evaluation_total"], 8, text)

    def test_zero_exceedance_keyframes_and_sampled(self):
        for text, scene in self.budget.items():
            kf = exceedance_counts([k["angles"] for k in scene["keyframes"]])
            frames = sample_keyframes(scene["keyframes"], 24,
                                      scene["duration_s"])
            sampled = exceedance_counts([f["angles"] for f in frames])
            self.assertEqual(kf["events"], 0, text)
            self.assertEqual(sampled["events"], 0, text)
            # Strictly inside limits, not merely at them: the 0.01deg
            # inner margin absorbs interpolation/float epsilon.
            for frame in frames:
                for joint, value in frame["angles"].items():
                    lo, hi = JOINT_LIMITS[joint]
                    self.assertGreaterEqual(value, lo, (text, joint))
                    self.assertLessEqual(value, hi, (text, joint))

    def test_no_clamp_applied_by_construction(self):
        for scene in self.budget.values():
            self.assertTrue(all(c["clamp_events_applied"] == 0
                                for c in scene["clamp_log"]))

    def test_planned_equals_scale_times_raw_sum(self):
        # wave while hide: shoulder_r raw max 210, s = 169.99/210,
        # planned keyframe max must be exactly s*210 (scaled, not
        # clamped to 170 as race-5 did).
        scene = self.budget["wave while hide"]
        info = [i for seg in scene["budget_log"]
                for i in seg["shared_joint_scales"]
                if i["joint"] == "shoulder_r"][0]
        self.assertAlmostEqual(info["raw_max_deg"], 210.0)
        self.assertAlmostEqual(info["scale_factor"], 169.99 / 210.0)
        planned_max = max(k["angles"].get("shoulder_r", 0.0)
                          for k in scene["keyframes"])
        self.assertAlmostEqual(planned_max, 169.99, places=9)
        self.assertLess(planned_max, 170.0)

    def test_control_unscaled_keeps_exceedances(self):
        total_kf = total_sampled = 0
        for scene in self.control.values():
            total_kf += exceedance_counts(
                [k["angles"] for k in scene["keyframes"]])["events"]
            frames = sample_keyframes(scene["keyframes"], 24,
                                      scene["duration_s"])
            total_sampled += exceedance_counts(
                [f["angles"] for f in frames])["events"]
            self.assertTrue(all(
                i["scale_factor"] == 1.0
                for seg in scene["budget_log"]
                for i in seg["shared_joint_scales"]))
        self.assertEqual(total_kf, 18)
        self.assertGreater(total_sampled, total_kf)

    def test_budget_and_control_share_raw_sums(self):
        # Same raw additive sums; only the plan-time scale differs.
        for text in BLEND_INSTRUCTIONS:
            for seg_b, seg_c in zip(self.budget[text]["budget_log"],
                                    self.control[text]["budget_log"]):
                for ib, ic in zip(seg_b["shared_joint_scales"],
                                  seg_c["shared_joint_scales"]):
                    self.assertEqual(ib["joint"], ic["joint"])
                    self.assertEqual(ib["raw_max_deg"], ic["raw_max_deg"])
                    self.assertEqual(ib["raw_min_deg"], ic["raw_min_deg"])
                    self.assertLessEqual(ib["scale_factor"], 1.0)

    def test_wave_wave_dedup_no_shared_joints(self):
        scene = self.budget["wave while wave"]
        self.assertEqual(scene["dedup_log"],
                         [{"segment": 0, "duplicates_removed": ["wave"]}])
        self.assertEqual(scene["budget_log"][0]["shared_joint_scales"], [])
        self.assertAlmostEqual(
            max(k["angles"].get("shoulder_r", 0.0)
                for k in scene["keyframes"]), 150.0)

    def test_unknown_arm_rejected(self):
        with self.assertRaises(ValueError):
            build_budget_scene("wave while bow", self.registry,
                               arm="additive_clamped")


class TestDemo(unittest.TestCase):
    def test_demo_placeholders_and_no_external_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build_demo(examples_dir=Path(tmp),
                             out_path=Path(tmp) / "demo.html")
            page = out.read_text(encoding="utf-8")
            self.assertIn("Placeholder: examples/race6/blend.json", page)
            self.assertIn("Placeholder: examples/race6/identity_hand.json",
                          page)
            self.assertIn("Placeholder: examples/race6/jepa.json", page)
            self.assertIn("Prior summary (race-5", page)
            self.assertNotIn("http://", page)
            self.assertNotIn("https://", page)
            self.assertNotIn("src=", page)

    def test_demo_embeds_present_jsons(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "identity_hand.json").write_text(json.dumps(
                {"part": "race6-B test", "bars": {"x": True}}))
            (tmp / "jepa.json").write_text(json.dumps(
                {"part": "race6-C test", "verdict": "kept"}))
            page = build_demo(examples_dir=tmp,
                              out_path=tmp / "demo.html").read_text()
            self.assertIn("race6-B test", page)
            self.assertIn("race6-C test", page)
            self.assertNotIn("Placeholder: examples/race6/identity_hand.json",
                             page)
            self.assertNotIn("Placeholder: examples/race6/jepa.json", page)


if __name__ == "__main__":
    unittest.main()
