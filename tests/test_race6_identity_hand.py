import unittest

import numpy as np
from PIL import Image

from uai.race5.identity_hand import anchor_breaking, invariance_controls
from uai.race6.identity_hand import (
    descriptor_v2, descriptor_v2_distance, evaluate_hand_v2,
    foreground_mask, mirrored, render_hand, synthetic_gt_hands)


def synthetic_image():
    arr = np.full((128, 128, 3), (240, 240, 240), dtype=np.uint8)
    arr[20:110, 30:64] = (200, 30, 30)
    arr[20:110, 64:98] = (220, 200, 170)
    arr[90:110, 30:98] = (40, 40, 90)
    return Image.fromarray(arr)


class TestDescriptorV2(unittest.TestCase):
    def test_identical_distance_zero(self):
        d = descriptor_v2(synthetic_image())
        self.assertEqual(descriptor_v2_distance(d, d)["combined"], 0.0)

    def test_mask_excludes_background(self):
        mask, fallback = foreground_mask(synthetic_image())
        self.assertFalse(fallback)
        self.assertFalse(mask[0, 0])
        self.assertTrue(mask[64, 64])
        self.assertLess(mask.mean(), 0.8)

    def test_blank_mask_fallback(self):
        img = Image.new("RGB", (64, 64), (128, 128, 128))
        mask, fallback = foreground_mask(img)
        self.assertTrue(fallback)
        self.assertTrue(mask.all())

    def test_hue_shift_palette_farther_than_flip(self):
        img = synthetic_image()
        ref = descriptor_v2(img)
        hue = descriptor_v2_distance(
            ref, descriptor_v2(anchor_breaking(img)["decoy_hue180"]))
        flip = descriptor_v2_distance(
            ref, descriptor_v2(invariance_controls(img)["inv_flip"]))
        self.assertGreater(hue["components"]["masked_palette"], 0.5)
        self.assertEqual(flip["components"]["masked_palette"], 0.0)

    def test_equal_weights_mean_of_available(self):
        img = synthetic_image()
        a = descriptor_v2(img)
        b = descriptor_v2(anchor_breaking(img)["decoy_grayscale"])
        dist = descriptor_v2_distance(a, b)
        self.assertEqual(dist["missing_components"],
                         ["pose_proportions"])
        avail = [v for v in dist["components"].values() if v is not None]
        self.assertAlmostEqual(dist["combined"],
                               sum(avail) / len(avail), places=6)


class TestHandGT(unittest.TestCase):
    def test_valid_hands_pass(self):
        gt = synthetic_gt_hands()
        for name in ("valid_right", "valid_left"):
            self.assertEqual(evaluate_hand_v2(gt[name])["verdict"],
                             "pass_bounded", name)

    def test_each_defect_fails(self):
        gt = synthetic_gt_hands()
        defects = {k: v for k, v in gt.items()
                   if k.startswith("defect")}
        self.assertEqual(len(defects), 6)
        for name, hand in defects.items():
            self.assertEqual(evaluate_hand_v2(hand)["verdict"], "fail",
                             name)

    def test_defects_fail_intended_criterion(self):
        gt = synthetic_gt_hands()
        expected = {
            "defect_merged_fingers": "g_tip_separation_over_palm>=0.03",
            "defect_elongated_finger_2p5x":
                "e_middle_over_palm_in_[0.4,1.8]",
            "defect_reversed_joint_hyperextension":
                "f_interior_angles_in_[60,180]",
            "defect_extra_long_phalanx_ratio":
                "d_phalanx_fraction_factor<=2.0",
            "defect_missing_finger_collapsed":
                "c_positive_segment_lengths",
            "defect_mirrored_handedness":
                "h_chirality_matches_handedness",
        }
        for name, criterion in expected.items():
            self.assertIn(criterion,
                          evaluate_hand_v2(gt[name])["failed"], name)

    def test_mirrored_geometry_with_correct_label_passes(self):
        gt = synthetic_gt_hands()
        relabelled = mirrored(gt["valid_right"], "Left")
        self.assertEqual(evaluate_hand_v2(relabelled)["verdict"],
                         "pass_bounded")

    def test_render_produces_image(self):
        gt = synthetic_gt_hands()
        img = render_hand(gt["valid_right"], rotation_deg=25.0)
        self.assertEqual(img.size, (512, 512))
        arr = np.asarray(img)
        self.assertGreater((arr < 240).any(axis=2).mean(), 0.05)


if __name__ == "__main__":
    unittest.main()
