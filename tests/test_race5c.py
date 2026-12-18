import copy
import unittest

import numpy as np
from PIL import Image

from uai.race5.identity_hand import (
    anchor_breaking, auroc, descriptor, descriptor_distance,
    evaluate_hand, evaluate_hands, invariance_controls,
    make_synthetic_hand)


def synthetic_image():
    arr = np.zeros((128, 128, 3), dtype=np.uint8)
    arr[:, :64] = (200, 30, 30)      # red hair-like block
    arr[:, 64:] = (220, 200, 170)    # beige cardigan-like block
    arr[90:, :] = (40, 40, 90)       # navy skirt-like band
    return Image.fromarray(arr)


class TestDescriptor(unittest.TestCase):
    def test_identical_distance_zero(self):
        d = descriptor(synthetic_image())
        self.assertEqual(descriptor_distance(d, d)["combined"], 0.0)

    def test_hue_shift_farther_than_flip(self):
        img = synthetic_image()
        ref = descriptor(img)
        hue = descriptor_distance(
            ref, descriptor(anchor_breaking(img)["decoy_hue180"]))
        flip = descriptor_distance(
            ref, descriptor(invariance_controls(img)["inv_flip"]))
        self.assertGreater(hue["combined"], flip["combined"])
        self.assertGreater(hue["components"]["palette"], 0.3)

    def test_missing_pose_renormalises(self):
        img = synthetic_image()
        a, b = descriptor(img), descriptor(anchor_breaking(img)
                                           ["decoy_grayscale"])
        dist = descriptor_distance(a, b)
        self.assertEqual(dist["missing_components"], ["pose"])
        expected = (0.5 * dist["components"]["palette"]
                    + 0.3 * dist["components"]["edge"]) / 0.8
        self.assertAlmostEqual(dist["combined"], expected, places=6)

    def test_auroc_known(self):
        self.assertEqual(auroc([0.1, 0.2], [0.3, 0.4]), 1.0)
        self.assertEqual(auroc([0.3, 0.4], [0.1, 0.2]), 0.0)
        self.assertEqual(auroc([0.2], [0.2]), 0.5)
        self.assertIsNone(auroc([], [0.2]))


class TestHandGate(unittest.TestCase):
    def test_synthetic_hand_passes(self):
        hand = make_synthetic_hand()
        self.assertEqual(evaluate_hand(hand)["verdict"], "pass_bounded")
        pair = [make_synthetic_hand("Left"), make_synthetic_hand("Right")]
        self.assertEqual(evaluate_hands(pair)["verdict"], "pass_bounded")

    def test_coincident_tips_fail(self):
        hand = make_synthetic_hand()
        for tip in (8, 12, 16, 20):  # merge all finger tips onto thumb tip
            hand["landmarks"][tip] = dict(hand["landmarks"][4])
        result = evaluate_hand(hand)
        self.assertEqual(result["verdict"], "fail")
        self.assertIn("g_tip_separation_over_palm>=0.03", result["failed"])

    def test_stretched_phalanx_fails(self):
        hand = make_synthetic_hand()
        # stretch middle DIP->TIP segment x4 in world landmarks
        dip, tip = hand["world"][11], hand["world"][12]
        hand["world"][12] = {"x": dip["x"] + 4 * (tip["x"] - dip["x"]),
                             "y": dip["y"] + 4 * (tip["y"] - dip["y"]),
                             "z": 0.0}
        result = evaluate_hand(hand)
        self.assertEqual(result["verdict"], "fail")
        self.assertIn("d_phalanx_fraction_factor<=2.0", result["failed"])

    def test_degenerate_angle_fails(self):
        hand = make_synthetic_hand()
        # fold index DIP back over PIP: interior angle ~0 at PIP (6)
        hand["world"][7] = {"x": hand["world"][5]["x"],
                            "y": hand["world"][5]["y"] + 0.001, "z": 0.0}
        hand["world"][8] = {"x": hand["world"][5]["x"],
                            "y": hand["world"][5]["y"] + 0.002, "z": 0.0}
        result = evaluate_hand(hand)
        self.assertEqual(result["verdict"], "fail")
        self.assertIn("f_interior_angles_in_[60,180]", result["failed"])

    def test_undetected_never_passes(self):
        self.assertEqual(evaluate_hands([])["verdict"], "not_established")
        self.assertEqual(evaluate_hands([make_synthetic_hand()])["verdict"],
                         "not_established")
        self.assertEqual(evaluate_hands(None)["verdict"], "not_established")

    def test_same_handedness_pair_fails(self):
        pair = [make_synthetic_hand("Right"), make_synthetic_hand("Right")]
        self.assertEqual(evaluate_hands(pair)["verdict"], "fail")

    def test_wrong_landmark_count_fails(self):
        hand = copy.deepcopy(make_synthetic_hand())
        hand["landmarks"] = hand["landmarks"][:20]
        self.assertEqual(evaluate_hand(hand)["verdict"], "fail")


if __name__ == "__main__":
    unittest.main()
