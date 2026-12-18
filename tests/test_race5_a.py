"""Race-5 Part A tests. Protocol docs/RACE5_PROTOCOL.md sha256
c14ccd35a9a3c0a7dff87f7e81fc5ea27d024796bde3cd57db1450d371f5b480
pre-registered before implementation/scoring."""
import copy
import math
import unittest

from uai.curves import sample_keyframes
from uai.model import validate_scene
from uai.planner import parse_instruction
from uai.race5.schema_blend import (
    BLEND_ARMS, LearnedVerbRegistry, UnknownVerbError, blend_metrics,
    build_blended_scene, build_registry, evaluate_extended,
    learned_scene, parse_learned_instruction, prototype_sha256,
    validate_scene_extended,
)


class TestSchemaExtension(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = build_registry()

    def test_registry_admits_four_verbs_320_values(self):
        self.assertEqual(sorted(self.registry.entries),
                         ["clap", "dance", "jump", "spin"])
        self.assertEqual(self.registry.rejected, {})
        self.assertEqual(sum(e["stored_values"]
                             for e in self.registry.entries.values()), 320)

    def test_admission_rejects_unverified_or_sparse(self):
        reg = LearnedVerbRegistry()
        self.assertFalse(reg.register(
            "dance", [0.0] * 80, examples_kept=20,
            examples_excluded_unverified=0, template_verified=False))
        self.assertFalse(reg.register(
            "jump", [0.0] * 80, examples_kept=14,
            examples_excluded_unverified=6, template_verified=True))
        self.assertNotIn("dance", reg)
        self.assertIn("jump", reg.rejected)

    def test_learned_scene_extended_8of8_old_rejects(self):
        for verb in ("dance", "jump", "clap", "spin"):
            scene = learned_scene(verb, self.registry)
            self.assertEqual(scene["version"], "1.1")
            self.assertEqual(validate_scene_extended(scene, self.registry), [])
            self.assertTrue(validate_scene(scene))  # old schema unchanged
            frames = sample_keyframes(scene["keyframes"], 24, 2.0)
            findings = evaluate_extended(scene, frames, self.registry)
            self.assertEqual([f["status"] for f in findings], ["pass"] * 8)

    def test_tamper_rejected(self):
        scene = learned_scene("dance", self.registry)
        variants = []
        v = copy.deepcopy(scene); v["version"] = "1.0"; variants.append(v)
        v = copy.deepcopy(scene); del v["learned_verb"]; variants.append(v)
        v = copy.deepcopy(scene)
        v["learned_verb"]["prototype_sha256"] = "0" * 64; variants.append(v)
        v = copy.deepcopy(scene)
        v["learned_verb"]["prototype_sha256"] = \
            self.registry.entries["spin"]["prototype_sha256"]
        variants.append(v)
        v = copy.deepcopy(scene); v["action"] = "swim"
        v["learned_verb"]["verb"] = "swim"; variants.append(v)
        v = copy.deepcopy(scene)
        v["keyframes"][1]["angles"]["spine"] = math.inf; variants.append(v)
        v = parse_instruction("wave"); v["version"] = "1.1"; variants.append(v)
        for variant in variants:
            self.assertTrue(validate_scene_extended(variant, self.registry))

    def test_preset_regression_both_validators(self):
        for action in ("wave", "bow", "reach", "idle", "shy_hide"):
            scene = parse_instruction(action)
            self.assertEqual(validate_scene(scene), [])
            self.assertEqual(validate_scene_extended(scene, self.registry), [])

    def test_prototype_hash_canonical(self):
        proto = self.registry.entries["dance"]["prototype"]
        self.assertEqual(prototype_sha256(proto),
                         self.registry.entries["dance"]["prototype_sha256"])
        self.assertNotEqual(prototype_sha256(proto),
                            prototype_sha256(proto + 1.0))

    def test_planner_forms_and_abstention(self):
        for text, verb in (("she dances", "dance"), ("jumping", "jump"),
                           ("claps", "clap"), ("spin", "spin"),
                           ("she waves", "wave")):
            self.assertEqual(
                parse_learned_instruction(text, self.registry)["action"], verb)
        for text in ("she swims", "hello", "dance wave", "dance jump"):
            with self.assertRaises(UnknownVerbError):
                parse_learned_instruction(text, self.registry)


class TestBlending(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = build_registry()

    def test_additive_preserves_wave_while_bow_signature(self):
        additive = blend_metrics(
            build_blended_scene("wave while bow", self.registry,
                                arm="additive_clamped"), self.registry)
        ownership = blend_metrics(
            build_blended_scene("wave while bow", self.registry,
                                arm="ownership"), self.registry)
        self.assertGreater(
            additive["signature_ranges_segment0"]["shoulder_r"], 100.0)
        self.assertLess(
            ownership["signature_ranges_segment0"]["shoulder_r"], 50.0)
        self.assertEqual(additive["evaluation_passed"], 8)

    def test_clamp_logged_and_limits_respected(self):
        scene = build_blended_scene("wave while hide", self.registry)
        metrics = blend_metrics(scene, self.registry)
        self.assertGreater(metrics["clamp_events_applied"], 0)
        self.assertGreater(metrics["max_exceedance_deg"], 0.0)
        # Scored bound (kept, not tuned): interpolation between two
        # keyframes clamped to exactly 170 deg yields
        # 170.00000000000003 deg, failing joint_limits_respected.
        self.assertEqual(metrics["evaluation_passed"], 7)
        self.assertEqual(metrics["evaluation_failures"],
                         ["joint_limits_respected"])
        for arm in ("ownership", "mean", "max_abs"):
            other = blend_metrics(
                build_blended_scene("wave while hide", self.registry, arm=arm),
                self.registry)
            self.assertEqual(other["limit_exceedance_events"], 0)

    def test_identical_parallel_deduplicated(self):
        for arm in BLEND_ARMS:
            scene = build_blended_scene("wave while wave", self.registry, arm=arm)
            self.assertEqual(scene["dedup_log"][0]["duplicates_removed"], ["wave"])
            metrics = blend_metrics(scene, self.registry)
            self.assertEqual(
                metrics["signature_ranges_segment0"]["shoulder_r"], 150.0)

    def test_learned_parallel_and_unknown_abstains(self):
        scene = build_blended_scene("spin while hide then jump", self.registry)
        self.assertEqual(scene["action"], "spin")
        self.assertEqual(validate_scene_extended(scene, self.registry), [])
        self.assertEqual(blend_metrics(scene, self.registry)["evaluation_passed"], 8)
        with self.assertRaises(UnknownVerbError):
            build_blended_scene("wave while swimming", self.registry)

    def test_shared_joints_logged(self):
        scene = build_blended_scene("bow while reaching", self.registry)
        shared = scene["shared_joints_by_segment"][0]["shared_joints"]
        self.assertIn("spine", shared)
        self.assertIn("shoulder_r", shared)


if __name__ == "__main__":
    unittest.main()
