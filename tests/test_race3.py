import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
from uai.race3.core import (horizon_predict, select_filter, apply_filter,
                            synthetic_trajectory, label_template,
                            validate_labels, score_labels, inter_rater,
                            generate_candidate, generative_experiment,
                            camera_metrics, apply_camera,
                            invert_camera_point, light_metrics,
                            image_descriptor, descriptor_distance,
                            histogram_match)
from uai.race2.core import POSES, GT_NAMES
from uai.planner import JOINT_LIMITS, parse_instruction
from uai.curves import sample_keyframes

class Race3(unittest.TestCase):
    def test_horizon_linear_series(self):
        t = np.arange(80.)[:, None]
        series = np.concatenate([t, 2 * t], axis=1)
        table, info = horizon_predict(series, 48, horizons=(1, 4))
        self.assertLess(table["linear"]["4"], 1e-20)
        self.assertGreater(table["persistence"]["4"], table["persistence"]["1"])
        self.assertEqual(info["ridge_small_params"], 2)
        self.assertEqual(info["ridge_direct_params_per_horizon"], 2)

    def test_filter_selection_deterministic(self):
        sel = select_filter()
        self.assertEqual(sel["n_candidates"], 5 + 16 + 12)
        self.assertIn(sel["winner"]["family"], ("ema", "one_euro", "kalman"))
        gt, noisy = synthetic_trajectory(14)
        est = apply_filter(sel["winner"], noisy)
        self.assertEqual(est.shape, gt.shape)

    def test_label_template_incomplete_not_failed(self):
        findings = validate_labels(label_template())
        self.assertTrue(findings)
        self.assertTrue(all(f["status"] == "incomplete" for f in findings))
        self.assertEqual(len(findings), 8 * 13)

    def test_label_scorer_visible_only(self):
        pose = POSES["stand"]
        labels = {"format": "uai-owner-landmark-labels", "images": [{
            "name": "x", "joints": {
                j: {"x": pose[j][0], "y": pose[j][1],
                    "visibility": 2 if j != "left_ankle" else 0}
                for j in GT_NAMES}}]}
        # absent joint must have null x/y
        labels["images"][0]["joints"]["left_ankle"] = {
            "x": None, "y": None, "visibility": 0}
        self.assertEqual(validate_labels(labels), [])
        scored = score_labels(labels, {"x": {j: pose[j] for j in GT_NAMES}})
        self.assertEqual(scored["x"]["scored_joints"], 12)
        self.assertAlmostEqual(scored["x"]["mpjpe_norm"], 0.0)
        self.assertEqual(inter_rater(labels, labels)["compared_joints"], 12)

    def test_generative_clamped_and_deterministic(self):
        a = generate_candidate("wave", 1000)
        b = generate_candidate("wave", 1000)
        self.assertEqual(a["keyframes"], b["keyframes"])
        for kf in a["keyframes"]:
            for joint, deg in kf["angles"].items():
                lo, hi = JOINT_LIMITS[joint]
                self.assertTrue(lo <= deg <= hi)
        res = generative_experiment(n=5, seeds=range(1000, 1005))
        self.assertIn("wave", res); self.assertIn("wave_control", res)
        self.assertTrue(0 <= res["wave"]["acceptance_rate"] <= 1)

    def test_camera_inverse_and_clipping(self):
        scene = parse_instruction("wave")
        frames = sample_keyframes(scene["keyframes"], scene["fps"],
                                  scene["duration_s"])
        m = camera_metrics(frames, "close_shy")
        self.assertLess(m["inverse_transform_max_error"], 1e-9)
        self.assertTrue(0 <= m["clipped_joint_frame_fraction"] <= 1)
        cam, desc = apply_camera(frames, "medium")
        back = invert_camera_point(cam[0]["positions"]["head"],
                                   desc["zoom"], desc["centre"])
        self.assertTrue(np.allclose(back, frames[0]["positions"]["head"]))

    def test_light_metrics(self):
        img = np.full((10, 10, 3), 100.0)
        m = light_metrics(img, "neutral")
        self.assertAlmostEqual(m["mean_luminance"], 100.0)
        self.assertEqual(m["clipped_pixel_fraction"], 0.0)

    def test_style_histogram_matching(self):
        rng = np.random.default_rng(0)
        src = rng.integers(0, 80, (64, 64, 3)).astype(float)
        tgt = rng.integers(150, 256, (64, 64, 3)).astype(float)
        out = histogram_match(src, tgt)
        d = lambda a, b: descriptor_distance(image_descriptor(a),
                                             image_descriptor(b))
        self.assertLess(d(out, tgt), d(src, tgt))

if __name__ == "__main__":
    unittest.main()
