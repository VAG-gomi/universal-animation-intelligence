"""Stages 5-8 tests: contracts, integration faults, planted errors,
correction, optimisation quality equivalence, unseen generalisation."""
import copy
import unittest

from uai.curves import sample_keyframes
from uai.evaluate import evaluate
from uai.planner import parse_instruction
from uai.stages5_8.contracts import CONTRACTS, validate_payload
from uai.stages5_8.evaluation_harness import (correction_experiment,
                                              repair_scene,
                                              run_planted_error_suite)
from uai.stages5_8.generalization import (motion_generalization,
                                          pipeline_generalization,
                                          unseen_trajectory)
from uai.stages5_8.integration import (FAULTS, cross_module_failure_experiment,
                                       run_pipeline)
from uai.stages5_8.optimization import (SceneEvaluationCache,
                                        evaluator_summary,
                                        fast_evaluate_summary)


class TestContracts(unittest.TestCase):
    def test_registry_covers_modules(self):
        for name in ("creative", "identity", "anatomy", "temporal", "physics",
                     "memory", "executive", "construction", "evaluation",
                     "correction"):
            self.assertIn(name, CONTRACTS)

    def test_missing_field_fails(self):
        findings = validate_payload("identity", "outputs", {"score": 1.0})
        self.assertTrue(findings)
        self.assertTrue(all(f["status"] == "fail" for f in findings))

    def test_wrong_type_fails_no_coercion(self):
        findings = validate_payload("temporal", "inputs",
                                    {"action": "wave", "duration_s": "two",
                                     "fps": 24})
        self.assertEqual(len(findings), 1)

    def test_bool_is_not_int(self):
        findings = validate_payload("creative", "inputs",
                                    {"instruction": "wave", "self_id": "genki",
                                     "charge": True})
        self.assertTrue(findings)

    def test_unknown_module_fails(self):
        self.assertTrue(validate_payload("nope", "inputs", {}))


class TestIntegration(unittest.TestCase):
    def test_clean_pipeline_passes(self):
        r = run_pipeline("Miss Shy Lady waves shyly then bows")
        self.assertTrue(r["passed"], r["failed_requirements"])
        self.assertEqual(r["stages"]["creative"]["actions"], ["wave", "bow"])

    def test_all_faults_detected(self):
        result = cross_module_failure_experiment()
        self.assertTrue(result["clean_passed"])
        self.assertTrue(result["all_faults_detected"], result["faults"])
        self.assertEqual(set(result["faults"]), set(FAULTS))

    def test_identity_failure_blocks_expression_claim(self):
        r = run_pipeline("wave", faults=("identity_drift",))
        self.assertFalse(r["passed"])
        self.assertIn("expression_claim", r["blocked_claims"])

    def test_anatomy_failure_blocks_expression_claim(self):
        r = run_pipeline("wave", faults=("hidden_hand",))
        self.assertFalse(r["passed"])
        self.assertIn("anatomy_gate", r["failed_requirements"])

    def test_unknown_character_raises(self):
        with self.assertRaises(ValueError):
            run_pipeline("wave", character_id="nobody")

    def test_novel_verb_recorded_unknown(self):
        r = run_pipeline("she dances gracefully")
        self.assertIn("dances", r["stages"]["scene"]["unknown_words"])
        self.assertEqual(r["stages"]["creative"]["actions"], ["idle"])


class TestEvaluationHarness(unittest.TestCase):
    def test_planted_suite_recall_and_no_false_positives(self):
        suite = run_planted_error_suite()
        self.assertEqual(suite["detected"], suite["planted"], suite["rows"])
        self.assertEqual(suite["false_positives"], 0)

    def test_correction_experiment(self):
        result = correction_experiment()
        self.assertTrue(result["joint_limit_keyframe"]["repaired"])
        snap = result["continuity_snap_keyframe"]
        self.assertTrue(snap["detected_before"])
        self.assertTrue(snap["repaired"])
        self.assertTrue(result["identity_missing_refused"]["refused"])
        self.assertTrue(result["identity_missing_refused"]["still_failing"])
        self.assertTrue(result["bone_stretch_regenerated"]["pass_after"])

    def test_repair_refuses_identity_invention(self):
        scene = parse_instruction("wave")
        scene["character"]["identity_anchors"] = []
        r = repair_scene(scene)
        self.assertLess(r["passed"], r["total"])


class TestOptimization(unittest.TestCase):
    def _scene_frames(self):
        scene = parse_instruction("wave", identity_anchors=["a"])
        frames = sample_keyframes(scene["keyframes"], scene["fps"],
                                  scene["duration_s"])
        return scene, frames

    def test_fast_summary_matches_baseline_clean_and_planted(self):
        scene, frames = self._scene_frames()
        planted = copy.deepcopy(frames)
        planted[10]["angles"]["elbow_r"] = 999.0
        frame_reqs = {"joint_limits_respected", "bone_lengths_constant",
                      "motion_continuity", "exactly_two_wrist_endpoints",
                      "timing_monotonic"}
        for fr in (frames, planted):
            base = evaluator_summary(evaluate(scene, fr))
            fast = fast_evaluate_summary(scene, fr)
            self.assertEqual(fast["failed"],
                             sorted(set(base["failed"]) & frame_reqs))

    def test_scene_cache_identical_and_hits(self):
        scene, _frames = self._scene_frames()
        cache = SceneEvaluationCache()
        f1, find1 = cache.run(scene)
        f2, find2 = cache.run(scene)
        self.assertEqual(f1, f2)
        self.assertEqual(find1, find2)
        self.assertEqual((cache.hits, cache.misses), (1, 1))


class TestGeneralization(unittest.TestCase):
    def test_pipeline_unseen_combinations_mostly_pass_failures_kept(self):
        result = pipeline_generalization(max_cases=48)
        self.assertEqual(result["cases"], 48)
        # Honest bound: fps-12/short-segment continuity failures are kept.
        self.assertGreaterEqual(result["ok"], 40)
        self.assertEqual(result["ok"] + result["failure_count"], 48)
        for failure in result["failures"]:
            self.assertIn("motion_continuity", failure["failed_requirements"])
        self.assertEqual(len(result["novel_verb_probes"]), 4)

    def test_motion_unseen_families_per_family_result(self):
        result = motion_generalization()
        self.assertEqual(result["total_parameters"], 18)
        self.assertEqual(set(result["results"]),
                         {"chirp", "damped", "circular", "piecewise_ramp"})
        # Learned model does not win everywhere; losing families kept.
        wins = [f for f, r in result["results"].items()
                if r["learned_beats_both_baselines"]]
        self.assertLess(len(wins), 4)

    def test_unseen_trajectory_deterministic(self):
        self.assertEqual(unseen_trajectory("chirp", 9000),
                         unseen_trajectory("chirp", 9000))


if __name__ == "__main__":
    unittest.main()
