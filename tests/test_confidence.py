import unittest
import numpy as np
from uai.confidence import (
    direction_magnitude_loss, observe_confidence, wta_select,
    spacing_gate, rollout_loss,
)


class TestConfidenceFix(unittest.TestCase):
    def test_freeze_no_longer_wins(self):
        # Future left or right, equally likely.
        true = np.array([[-1.0], [1.0]])
        freeze = np.array([[0.0], [0.0]])
        commit = np.array([[1.0], [1.0]])
        self.assertAlmostEqual(direction_magnitude_loss(freeze, true), 3.0)
        self.assertAlmostEqual(direction_magnitude_loss(commit, true), 2.0)
        self.assertLess(direction_magnitude_loss(commit, true),
                        direction_magnitude_loss(freeze, true))

    def test_confidence_never_holds(self):
        self.assertFalse(observe_confidence([[0.0], [10.0]])["hold"])

    def test_wta_commits_not_averages(self):
        chosen = wta_select([[-1.0], [1.0]], intention=[1.0])
        self.assertEqual(float(chosen[0]), 1.0)
        brave = wta_select([[0.1], [-2.0]])
        self.assertEqual(float(brave[0]), -2.0)

    def test_spacing_gate_rejects_timid(self):
        true = np.array([[0.0], [1.0], [2.0], [3.0]])
        timid = np.array([[0.0], [0.1], [0.2], [0.3]])
        self.assertFalse(spacing_gate(timid, true)["passed"])
        self.assertTrue(spacing_gate(true, true)["passed"])

    def test_rollout_feeds_own_predictions(self):
        true = np.array([[0.0], [1.0], [2.0], [3.0]])
        result = rollout_loss(lambda h, i: h[-1] + 1.0, [[0.0]], true)
        self.assertAlmostEqual(result["loss"], 0.0)
        self.assertTrue(result["spacing"]["passed"])


if __name__ == "__main__":
    unittest.main()
