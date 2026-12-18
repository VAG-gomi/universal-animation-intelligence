"""Perception evaluation tests (pure stdlib; no mediapipe import)."""
import copy
import unittest

from uai.perception.landmarks import LANDMARK_NAMES, evaluate_pose
from uai.stages5_8.contracts import CONTRACTS, validate_payload


def synthetic_pose():
    pts = {name: (0.5, 0.5) for name in LANDMARK_NAMES}
    pts.update({
        "nose": (0.50, 0.12),
        "left_shoulder": (0.40, 0.25), "right_shoulder": (0.60, 0.25),
        "left_elbow": (0.34, 0.42), "right_elbow": (0.66, 0.42),
        "left_wrist": (0.38, 0.58), "right_wrist": (0.62, 0.58),
        "left_hip": (0.44, 0.55), "right_hip": (0.56, 0.55),
        "left_knee": (0.43, 0.75), "right_knee": (0.57, 0.75),
        "left_ankle": (0.43, 0.94), "right_ankle": (0.57, 0.94),
    })
    return [{"x": pts[n][0], "y": pts[n][1], "z": 0.0,
             "visibility": 0.95, "presence": 0.95}
            for n in LANDMARK_NAMES]


class TestPerception(unittest.TestCase):
    def test_good_pose_passes_bounded_identity_not_established(self):
        result = evaluate_pose(synthetic_pose())
        self.assertTrue(result["pose_detected"])
        self.assertEqual(result["anatomy_gate"], "pass_bounded")
        self.assertEqual(result["passed"], result["total"])
        self.assertEqual(result["identity_gate"],
                         "not_established_by_pose")

    def test_no_pose_is_explicit_finding(self):
        result = evaluate_pose(None)
        self.assertFalse(result["pose_detected"])
        self.assertEqual(result["anatomy_gate"], "not_established")
        self.assertEqual(result["findings"][0]["status"], "fail")

    def test_wrong_count_rejected(self):
        result = evaluate_pose(synthetic_pose()[:20])
        self.assertEqual(result["anatomy_gate"], "fail")

    def test_planted_asymmetry_caught(self):
        pose = copy.deepcopy(synthetic_pose())
        pose[15]["y"] = 0.95  # left forearm hugely elongated
        result = evaluate_pose(pose)
        failed = [f["requirement"] for f in result["findings"]
                  if f["status"] == "fail"]
        self.assertTrue(any("forearm" in name for name in failed))
        self.assertEqual(result["anatomy_gate"], "fail")

    def test_hidden_wrist_caught(self):
        pose = copy.deepcopy(synthetic_pose())
        pose[15]["visibility"] = 0.05
        result = evaluate_pose(pose)
        failed = [f["requirement"] for f in result["findings"]
                  if f["status"] == "fail"]
        self.assertIn("exactly_two_wrists_visible", failed)

    def test_perception_contract_registered_and_validated(self):
        self.assertIn("perception", CONTRACTS)
        ok = validate_payload("perception", "outputs", {
            "pose_detected": True, "landmark_count": 33,
            "anatomy_gate": "pass_bounded",
            "identity_gate": "not_established_by_pose",
            "passed": 17, "total": 17})
        self.assertEqual(ok, [])
        bad = validate_payload("perception", "outputs",
                               {"pose_detected": "yes"})
        self.assertTrue(bad)


if __name__ == "__main__":
    unittest.main()
