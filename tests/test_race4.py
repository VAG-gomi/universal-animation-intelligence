import unittest
import numpy as np
from uai.race4.core import (continuity_metrics, sine_frames,
                            stricter_criteria, learn_verbs, verb_example,
                            scene_vector, known_prototype, classify_vector,
                            build_parallel_scene, signature_ranges,
                            LatentPredictor, latent_evaluate,
                            horizon_predict4)
from uai.race3.core import generate_candidate
from uai.planner import parse_instruction
from uai.curves import sample_keyframes

class TestRace4(unittest.TestCase):
    def test_fps_normalised_velocity_invariant(self):
        vels = []
        for fps in (6, 12, 24, 48, 60):
            m = continuity_metrics(sine_frames(0.5, fps))
            self.assertTrue(m["new_pass"])
            vels.append(m["max_velocity_deg_s"])
        self.assertLess(max(vels) - min(vels), 15.0)
        self.assertFalse(continuity_metrics(sine_frames(3.0, 24))["new_pass"])

    def test_old_rule_fps_dependent(self):
        scene = parse_instruction("wave", fps=6)
        frames = sample_keyframes(scene["keyframes"], 6, 2.0)
        m = continuity_metrics(frames)
        self.assertFalse(m["old_pass"])
        self.assertTrue(m["new_pass"])

    def test_stricter_rejects_control_accepts_generated(self):
        gen = generate_candidate("reach", 1000, control=False)
        crit, _ = stricter_criteria(gen, "reach")
        self.assertTrue(all(crit.values()))
        ctl = generate_candidate("reach", 1000, control=True)
        crit, _ = stricter_criteria(ctl, "reach")
        self.assertFalse(all(crit.values()))
        self.assertFalse(crit["b_signature_mad_le_20"])

    def test_novel_verb_learning_and_abstention(self):
        prototypes, info = learn_verbs()
        for verb in prototypes:
            self.assertTrue(info[verb]["template_verified_motion_checks"])
            self.assertFalse(info[verb]["template_schema_valid"])
            vec = scene_vector(verb_example(verb, 3000))
            best, _ = classify_vector(vec, prototypes)
            self.assertEqual(best, verb)
        vec = scene_vector(verb_example("swim", 4000))
        all_protos = dict(prototypes)
        all_protos["idle"] = known_prototype("idle")
        _, dists = classify_vector(vec, all_protos)
        self.assertGreater(min(dists.values()), 120.0)

    def test_parallel_merge_and_conflicts(self):
        scene = build_parallel_scene("hide while wave then bow")
        frames = sample_keyframes(scene["keyframes"], 24,
                                   scene["duration_s"])
        seg0 = [f for f in frames if f["t"] <= 2.0 + 1e-9]
        ranges = signature_ranges(seg0)
        self.assertGreater(ranges["shoulder_r"], 100.0)  # wave present
        self.assertGreater(ranges["shoulder_l"], 40.0)   # hide present
        self.assertIn("shoulder_r",
                      scene["ownership_conflicts"][0]["conflict_joints"])

    def test_latent_predictor_params_and_collapse(self):
        rng = np.random.default_rng(0)
        t = np.arange(200)
        series = np.stack([np.sin(t / 10 + i) for i in range(42)], axis=1)
        series = series + rng.normal(0, 0.01, series.shape)
        model = LatentPredictor().fit_encoder(series[:120])
        model.fit_predictors([series], [120], horizons=(1, 4))
        counts = model.parameter_counts()
        self.assertEqual(counts["encoder_total"], 378)
        self.assertEqual(counts["predictor_per_horizon"]["1"], 136)
        ev = latent_evaluate(model, series, 120, horizons=(1, 4))
        self.assertLess(ev["1"]["latent_mse"],
                        ev["1"]["latent_mse_shuffled_control"])
        self.assertGreater(ev["1"]["predicted_latent_effective_rank"], 1.0)

    def test_short_series_null_horizon(self):
        series = np.random.default_rng(1).normal(size=(37, 42)).cumsum(axis=0)
        table, _ = horizon_predict4(series, 22, horizons=(1, 30))
        self.assertIsNotNone(table["linear"]["1"])
        self.assertIsNone(table["linear"]["30"])

if __name__ == "__main__":
    unittest.main()
