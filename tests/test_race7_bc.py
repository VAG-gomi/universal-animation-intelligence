import unittest

import numpy as np

from uai.race7.hand_research import (
    CANDIDATES, MAX_SAMPLE_BYTES, check_sample_cap, gate_summary)
from uai.race7.identity_metric import (
    FEATURE_NAMES, auroc_scores, evaluate_loo, fit_logistic,
    loo_scores, shuffled_label_control, standardise_train_test)


def toy_X_y():
    rng = np.random.default_rng(0)
    genuine = rng.normal(0.1, 0.05, (7, 6))
    decoy = rng.normal(0.6, 0.05, (9, 6))
    X = np.vstack([genuine, decoy])
    y = np.array([1.0] * 7 + [0.0] * 9)
    kinds = ["genuine"] * 7 + ["decoy_other_avatar"] * 4 \
        + ["decoy_anchor_breaking"] * 5
    return X, y, kinds


class TestIdentityMetric(unittest.TestCase):
    def test_feature_dim_six(self):
        self.assertEqual(len(FEATURE_NAMES), 6)
        self.assertEqual(FEATURE_NAMES[-1], "race5_whole_palette")

    def test_auroc_ties_and_direction(self):
        self.assertEqual(auroc_scores([0.9, 0.8], [0.1, 0.2]), 1.0)
        self.assertEqual(auroc_scores([0.1], [0.9]), 0.0)
        self.assertEqual(auroc_scores([0.5], [0.5]), 0.5)
        self.assertIsNone(auroc_scores([], [0.5]))

    def test_logistic_separable_and_l2_shrinks(self):
        X, y, _ = toy_X_y()
        train, _, _, _ = standardise_train_test(X, X)
        w_small, _ = fit_logistic(train, y, l2=0.01)
        w_big, _ = fit_logistic(train, y, l2=100.0)
        self.assertLess(np.linalg.norm(w_big),
                        np.linalg.norm(w_small))
        # distance features: genuine smaller -> weights negative
        self.assertTrue(np.all(w_small < 0))

    def test_loo_separable_set(self):
        X, y, kinds = toy_X_y()
        result = evaluate_loo(X, y, kinds)
        self.assertEqual(result["auroc_all"], 1.0)
        self.assertEqual(result["accuracy_at_0p5"], 1.0)
        self.assertGreater(
            result["margin_min_genuine_minus_max_decoy"], 0)
        self.assertEqual(len(result["scores"]), 16)

    def test_missing_imputed_to_train_mean(self):
        X_train = np.array([[0.0, 1.0], [2.0, np.nan], [4.0, 3.0]])
        X_test = np.array([[np.nan, np.nan]])
        train, test, mean, _ = standardise_train_test(X_train, X_test)
        self.assertFalse(np.isnan(train).any())
        self.assertTrue(np.allclose(test, 0.0))  # mean -> 0
        self.assertEqual(mean[1], 2.0)  # observed train values only

    def test_loo_with_missing_values(self):
        X, y, _ = toy_X_y()
        X[8:, 4] = np.nan  # pose missing on some decoys
        scores = loo_scores(X, y)
        self.assertEqual(len(scores), 16)
        self.assertTrue(np.all((scores >= 0) & (scores <= 1)))

    def test_shuffled_control_deterministic(self):
        X, y, _ = toy_X_y()
        a = shuffled_label_control(X, y, seed=3, permutations=20)
        b = shuffled_label_control(X, y, seed=3, permutations=20)
        self.assertEqual(a, b)
        self.assertEqual(a["seed"], 3)
        self.assertLessEqual(a["auroc_95th_percentile"],
                             a["auroc_max"])


class TestHandResearch(unittest.TestCase):
    def test_all_protocol_candidates_present(self):
        names = [c["name"] for c in CANDIDATES]
        for expected in ("FreiHAND", "HaGRID", "InterHand2.6M",
                         "HO3D", "RHD", "NYU", "MediaPipe"):
            self.assertTrue(any(expected in n for n in names),
                            expected)

    def test_only_one_download_decision(self):
        downloads = [c for c in CANDIDATES
                     if c["decision"] != "reject_no_download"]
        self.assertEqual(len(downloads), 1)
        self.assertEqual(downloads[0]["name"], "FreiHAND")

    def test_sample_cap(self):
        self.assertTrue(check_sample_cap([100, 200]))
        self.assertFalse(check_sample_cap([MAX_SAMPLE_BYTES + 1]))
        self.assertFalse(check_sample_cap([0]))
        self.assertTrue(check_sample_cap([712821]))

    def test_gate_summary_counts(self):
        per_image = [
            {"hands_detected": 1,
             "per_hand_gate_v2": [{"verdict": "pass_bounded"}]},
            {"hands_detected": 0, "per_hand_gate_v2": []},
            {"hands_detected": 1,
             "per_hand_gate_v2": [{"verdict": "fail"}]},
        ]
        summary = gate_summary(per_image)
        self.assertEqual(summary["detection_rate"], "2/3")
        self.assertEqual(summary["hands_total"], 2)
        self.assertEqual(summary["per_hand_gate_v2_verdicts"],
                         {"pass_bounded": 1, "fail": 1})
        self.assertIn("UNKNOWN", summary["landmark_accuracy"])


if __name__ == "__main__":
    unittest.main()
