"""Tests for the deterministic UAI Stage 2 vertical slice."""

import json
import math
import tempfile
import unittest
from pathlib import Path

from uai.curves import sample_keyframes, smoothstep
from uai.evaluate import evaluate
from uai.model import Scene, validate_scene
from uai.planner import BONES, JOINTS, forward_kinematics, parse_instruction
from uai.predict import run_experiment
from uai.render import export_project, render_svg


def bone_lengths(positions):
    return {
        (parent, child): math.hypot(
            positions[child][0] - positions[parent][0],
            positions[child][1] - positions[parent][1],
        )
        for parent, child, _length, _rest in BONES
    }


class TestValidation(unittest.TestCase):
    def test_parsed_scene_is_valid(self):
        self.assertEqual(validate_scene(parse_instruction("she waves")), [])

    def test_scene_dataclass_round_trip_is_valid(self):
        scene = Scene.from_dict(parse_instruction("she bows"))
        self.assertEqual(validate_scene(scene), [])
        self.assertEqual(scene.to_dict()["action"], "bow")

    def test_validation_rejects_bad_scenes(self):
        good = parse_instruction("she waves")
        bad_cases = [
            None,
            "not a scene",
            {**good, "version": ""},
            {**good, "instruction": "  "},
            {**good, "action": "backflip"},
            {**good, "duration_s": 0},
            {**good, "duration_s": -1.0},
            {**good, "fps": 0},
            {**good, "fps": 24.5},
            {**good, "character": {"id": "", "identity_anchors": ["a"]}},
            {**good, "character": {"id": "c", "identity_anchors": []}},
            {**good, "keyframes": []},
            {**good, "keyframes": [{"t": 0.0, "angles": {"tail": 10.0}}]},
            {**good, "keyframes": [{"t": 99.0, "angles": {}}]},
            {
                **good,
                "keyframes": [
                    {"t": 1.0, "angles": {}},
                    {"t": 0.5, "angles": {}},
                ],
            },
            {
                **good,
                "constraints": {"joint_limits": {"spine": [50.0, -50.0]}},
            },
        ]
        for bad in bad_cases:
            with self.subTest(bad=repr(bad)[:80]):
                self.assertTrue(validate_scene(bad), "expected validation errors")


class TestPlanner(unittest.TestCase):
    def test_parse_actions(self):
        cases = {
            "she waves": "wave",
            "please bow": "bow",
            "reach for it": "reach",
            "stand idle": "idle",
            "she hides": "shy_hide",
            "shy": "shy_hide",
            "shy_hide": "shy_hide",
            # Strong verb beats the weak adjective "shy".
            "Miss Shy Lady waves": "wave",
            # Unknown instruction defaults to idle, words recorded.
            "quantum banana": "idle",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_instruction(text)["action"], expected)

    def test_unknown_words_recorded(self):
        scene = parse_instruction("quantum banana waves")
        self.assertEqual(scene["action"], "wave")
        self.assertEqual(scene["unknown_words"], ["quantum", "banana"])

    def test_parse_is_deterministic(self):
        self.assertEqual(
            parse_instruction("she waves"), parse_instruction("she waves")
        )

    def test_empty_instruction_rejected(self):
        with self.assertRaises(ValueError):
            parse_instruction("   ")


class TestForwardKinematics(unittest.TestCase):
    def test_all_joints_present(self):
        self.assertEqual(set(forward_kinematics()), set(JOINTS))

    def test_bone_lengths_constant_across_poses(self):
        nominal = {(p, c): length for p, c, length, _r in BONES}
        poses = [
            {},
            {"shoulder_r": 150.0, "elbow_r": 20.0},
            {"spine": 45.0, "neck": 20.0, "pelvis": -10.0},
            {"shoulder_l": -60.0, "elbow_l": -110.0,
             "shoulder_r": 60.0, "elbow_r": 110.0},
            {"hip_l": 30.0, "knee_l": -45.0, "hip_r": -30.0, "knee_r": 45.0},
        ]
        for angles in poses:
            lengths = bone_lengths(forward_kinematics(angles))
            for bone, expected in nominal.items():
                self.assertAlmostEqual(lengths[bone], expected, places=9)

    def test_unknown_joint_rejected(self):
        with self.assertRaises(ValueError):
            forward_kinematics({"tail": 10.0})

    def test_wave_raises_right_wrist(self):
        rest = forward_kinematics()["wrist_r"]
        raised = forward_kinematics({"shoulder_r": 150.0})["wrist_r"]
        self.assertGreater(raised[1], rest[1])


class TestCurves(unittest.TestCase):
    def test_smoothstep_endpoints_and_midpoint(self):
        self.assertEqual(smoothstep(0.0), 0.0)
        self.assertEqual(smoothstep(1.0), 1.0)
        self.assertEqual(smoothstep(0.5), 0.5)
        self.assertEqual(smoothstep(-3.0), 0.0)
        self.assertEqual(smoothstep(3.0), 1.0)

    def test_interpolation_endpoints_and_midpoint(self):
        keyframes = [
            {"t": 0.0, "angles": {"spine": 0.0}},
            {"t": 1.0, "angles": {"spine": 40.0}},
        ]
        frames = sample_keyframes(keyframes, fps=10, duration=1.0)
        self.assertEqual(len(frames), 11)
        self.assertEqual(frames[0]["t"], 0.0)
        self.assertEqual(frames[0]["angles"]["spine"], 0.0)
        self.assertEqual(frames[-1]["t"], 1.0)
        self.assertEqual(frames[-1]["angles"]["spine"], 40.0)
        # Smoothstep midpoint is exactly halfway.
        self.assertAlmostEqual(frames[5]["angles"]["spine"], 20.0, places=9)
        # Eased, not linear: quarter point lags the linear value (10 deg).
        self.assertLess(frames[2]["angles"]["spine"], 8.0)  # t=0.2, linear=8

    def test_frames_have_positions_and_monotonic_time(self):
        scene = parse_instruction("she waves")
        frames = sample_keyframes(
            scene["keyframes"], scene["fps"], scene["duration_s"]
        )
        times = [f["t"] for f in frames]
        self.assertTrue(all(b > a for a, b in zip(times, times[1:])))
        for frame in frames:
            self.assertEqual(set(frame["positions"]), set(JOINTS))


class TestEvaluate(unittest.TestCase):
    def _findings_by_requirement(self, scene, frames):
        return {f["requirement"]: f for f in evaluate(scene, frames)}

    def test_good_scene_passes_all_checks(self):
        for text in ("she waves", "she bows", "reach", "idle", "she hides"):
            with self.subTest(text=text):
                scene = parse_instruction(text)
                frames = sample_keyframes(
                    scene["keyframes"], scene["fps"], scene["duration_s"]
                )
                findings = evaluate(scene, frames)
                failures = [f for f in findings if f["status"] != "pass"]
                self.assertEqual(failures, [])

    def test_finding_shape(self):
        scene = parse_instruction("she waves")
        frames = sample_keyframes(
            scene["keyframes"], scene["fps"], scene["duration_s"]
        )
        for finding in evaluate(scene, frames):
            self.assertEqual(
                set(finding),
                {"requirement", "expected", "observed", "status", "failure",
                 "affected", "evidence", "proposed_correction"},
            )

    def test_joint_limit_violation_caught(self):
        scene = parse_instruction("she waves")
        # Spine limit is [-50, 50]; force a violation through the frames.
        frames = sample_keyframes(
            [{"t": 0.0, "angles": {"spine": 0.0}},
             {"t": scene["duration_s"], "angles": {"spine": 120.0}}],
            scene["fps"],
            scene["duration_s"],
        )
        finding = self._findings_by_requirement(scene, frames)[
            "joint_limits_respected"
        ]
        self.assertEqual(finding["status"], "fail")
        self.assertIn("spine", finding["affected"])
        self.assertTrue(finding["proposed_correction"])

    def test_continuity_break_caught(self):
        scene = parse_instruction("she waves")
        # 170-degree shoulder swing inside a single frame interval.
        frames = [
            {"t": 0.0, "angles": {"shoulder_r": 0.0},
             "positions": forward_kinematics()},
            {"t": 1.0 / scene["fps"], "angles": {"shoulder_r": 170.0},
             "positions": forward_kinematics({"shoulder_r": 170.0})},
        ]
        finding = self._findings_by_requirement(scene, frames)["motion_continuity"]
        self.assertEqual(finding["status"], "fail")
        self.assertIn("shoulder_r", finding["affected"])

    def test_missing_identity_anchors_caught(self):
        scene = parse_instruction("she waves")
        scene["character"]["identity_anchors"] = []
        frames = sample_keyframes(
            scene["keyframes"], scene["fps"], scene["duration_s"]
        )
        finding = self._findings_by_requirement(scene, frames)[
            "identity_anchors_present"
        ]
        self.assertEqual(finding["status"], "fail")


class TestPredict(unittest.TestCase):
    def test_linear_beats_persistence_on_linear_motion(self):
        result = run_experiment(seed=0)
        self.assertLess(
            result["linear_extrapolation_mse"], result["persistence_mse"]
        )
        self.assertAlmostEqual(result["linear_extrapolation_mse"], 0.0, places=12)
        self.assertGreater(result["persistence_mse"], 0.0)
        self.assertEqual(result["winner"], "linear_extrapolation")

    def test_deterministic_per_seed(self):
        self.assertEqual(run_experiment(seed=7), run_experiment(seed=7))
        self.assertNotEqual(
            run_experiment(seed=7)["persistence_mse"],
            run_experiment(seed=8)["persistence_mse"],
        )


class TestRenderExport(unittest.TestCase):
    def test_render_and_export_files_exist(self):
        scene = parse_instruction("she waves")
        frames = sample_keyframes(
            scene["keyframes"], scene["fps"], scene["duration_s"]
        )
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = render_svg(frames, Path(tmp) / "contact_sheet.svg")
            project_path = export_project(scene, frames, Path(tmp) / "project.json")
            self.assertTrue(svg_path.exists())
            self.assertTrue(project_path.exists())

            svg = svg_path.read_text(encoding="utf-8")
            self.assertIn("<svg", svg)
            self.assertIn("not final art", svg)

            project = json.loads(project_path.read_text(encoding="utf-8"))
            self.assertEqual(project["scene"]["action"], "wave")
            self.assertEqual(len(project["frames"]), len(frames))
            self.assertTrue(project["editable"])


if __name__ == "__main__":
    unittest.main()
