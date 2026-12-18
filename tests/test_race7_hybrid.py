import unittest
import numpy as np
from uai.race6.jepa import HORIZONS, JEPA
from uai.race7.hybrid import (
    ARMS, FEATURE_DIM, apply_hybrid, bars_verdict, blend_weight,
    direct_predict, eval_origins, evaluate_within_clip,
    fit_hybrid, fit_residual_ridge, parameter_counts,
    residual_features, summarise, train_origins)


def sine_series(n=240, dim=42, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    series = np.stack([np.sin(t / 10 + i) for i in range(dim)], axis=1)
    return series + rng.normal(0, 0.01, series.shape)


class TestRace7Hybrid(unittest.TestCase):
    def test_blend_weight_least_squares_and_clipping(self):
        direct = np.zeros((4, 2))
        jepa = np.ones((4, 2))
        # truth = direct + 0.25 * (jepa - direct)
        w_raw, w = blend_weight(direct, jepa, 0.25 * jepa)
        self.assertAlmostEqual(w_raw, 0.25)
        self.assertAlmostEqual(w, 0.25)
        # raw above 1 clips to 1; raw below 0 clips to 0
        w_raw, w = blend_weight(direct, jepa, 3.0 * jepa)
        self.assertAlmostEqual(w_raw, 3.0)
        self.assertEqual(w, 1.0)
        w_raw, w = blend_weight(direct, jepa, -2.0 * jepa)
        self.assertAlmostEqual(w_raw, -2.0)
        self.assertEqual(w, 0.0)
        # jepa == direct: denominator 0, w = 0, raw reported None
        w_raw, w = blend_weight(direct, direct, jepa)
        self.assertIsNone(w_raw)
        self.assertEqual(w, 0.0)

    def test_residual_features_shape_and_values(self):
        z_ctx = np.arange(32, dtype=float).reshape(2, 16)
        z_pred = z_ctx + 1.0
        F = residual_features(z_ctx, z_pred)
        self.assertEqual(F.shape, (2, 33))
        self.assertEqual(FEATURE_DIM, 33)
        np.testing.assert_array_equal(F[:, :16], z_ctx)
        np.testing.assert_array_equal(F[:, 16:32], np.ones((2, 16)))
        np.testing.assert_array_equal(F[:, 32], np.ones(2))

    def test_residual_ridge_param_count_and_unpenalised_bias(self):
        rng = np.random.default_rng(0)
        F = rng.normal(size=(50, 33))
        F[:, 32] = 1.0
        Y = rng.normal(size=(50, 42))
        W = fit_residual_ridge(F, Y, lam=10.0)
        self.assertEqual(W.shape, (33, 42))
        self.assertEqual(W.size, 1386)
        # Only the bias column active + constant residual: unpenalised
        # bias recovers the constant exactly despite lambda=10.
        F0 = np.zeros((20, 33))
        F0[:, 32] = 1.0
        W0 = fit_residual_ridge(F0, np.full((20, 42), 0.7), lam=10.0)
        np.testing.assert_allclose(W0[32], 0.7)
        np.testing.assert_allclose(W0[:32], 0.0)

    def test_residual_ridge_shrinks_vs_unpenalised(self):
        rng = np.random.default_rng(1)
        F = rng.normal(size=(40, 33))
        F[:, 32] = 1.0
        Y = F @ rng.normal(size=(33, 42))
        w_small = np.linalg.norm(fit_residual_ridge(F, Y, lam=10.0))
        w_big = np.linalg.norm(fit_residual_ridge(F, Y, lam=1e6))
        self.assertLess(w_big, w_small)

    def test_direct_predict_formula(self):
        series = np.arange(20, dtype=float).reshape(10, 2)
        # t=5: x=[10,11], v=[2,2], a_prev=[0,0]
        pred = direct_predict(series, [5], h=4, a=0.5, b=9.0)
        np.testing.assert_allclose(pred, [[14.0, 15.0]])
        self.assertEqual(direct_predict(series, [], 1, 0.0, 0.0).shape,
                         (0, 2))

    def test_origins_match_race5_6_conventions(self):
        self.assertEqual(train_origins(51, 1), list(range(3, 50)))
        self.assertEqual(train_origins(51, 15), list(range(3, 36)))
        self.assertEqual(eval_origins(86, 51, 1), list(range(51, 85)))
        self.assertEqual(eval_origins(37, 22, 15), list(range(22, 22)))

    def test_exact_parameter_counts(self):
        model = JEPA(epochs=1)
        series = sine_series()
        model.fit([series], [144])
        model.fit_decoder([series], [144])
        counts = parameter_counts(model.parameter_counts())
        self.assertEqual(counts["persistence"]["total_stored"], 0)
        self.assertEqual(counts["linear"]["total_stored"], 0)
        self.assertEqual(
            counts["ridge_direct_h"]["learned_per_horizon"], 2)
        self.assertEqual(
            counts["ridge_direct_h"]["total_stored_all_horizons"], 8)
        # shared JEPA: 3792 + 2384 + 3792 + 714 + 42 + 42
        self.assertEqual(
            counts["jepa_decoded"]
            ["shared_across_horizons_total_stored"], 10766)
        self.assertEqual(
            counts["hybrid_blend"]["learned_per_horizon_incremental"],
            3)
        self.assertEqual(
            counts["hybrid_blend"]["total_stored_all_horizons"],
            10766 + 12)
        self.assertEqual(
            counts["hybrid_residual_ridge"]
            ["learned_per_horizon_incremental"], 1388)
        self.assertEqual(
            counts["hybrid_residual_ridge"]
            ["total_stored_all_horizons"], 10766 + 1388 * 4)
        self.assertEqual(
            counts["shuffled_latent_residual"]
            ["total_stored_all_horizons"],
            counts["hybrid_residual_ridge"]
            ["total_stored_all_horizons"])
        self.assertEqual(counts["imported"], 0)

    def test_shuffled_control_deterministic_seed11(self):
        rng_data = np.random.default_rng(2)
        n, dim = 60, 42
        train = {"direct": rng_data.normal(size=(n, dim)),
                 "jepa": rng_data.normal(size=(n, dim)),
                 "features": rng_data.normal(size=(n, 33)),
                 "n_origins": n}
        train["features"][:, 32] = 1.0
        train["truth"] = train["direct"] + train["features"][:, :1]
        test = {"direct": rng_data.normal(size=(30, dim)),
                "jepa": rng_data.normal(size=(30, dim)),
                "truth": rng_data.normal(size=(30, dim)),
                "features": rng_data.normal(size=(30, 33)),
                "n_origins": 30}
        test["features"][:, 32] = 1.0
        results = []
        for _ in range(2):
            rng = np.random.default_rng(11)
            fit = fit_hybrid(train, rng)
            results.append((fit, apply_hybrid(fit, test, rng)))
        np.testing.assert_array_equal(results[0][0]["shuffled_W"],
                                      results[1][0]["shuffled_W"])
        self.assertEqual(results[0][1], results[1][1])
        # Shuffled fit differs from the real residual fit on
        # feature-dependent residuals.
        self.assertFalse(np.allclose(results[0][0]["residual_W"],
                                     results[0][0]["shuffled_W"]))

    def test_summarise_and_bars_logic(self):
        def table(direct, blend, resid, shuf):
            t = {arm: {str(h): 9.0 for h in HORIZONS} for arm in ARMS}
            for name, vals in (("ridge_direct_h", direct),
                               ("hybrid_blend", blend),
                               ("hybrid_residual_ridge", resid),
                               ("shuffled_latent_residual", shuf)):
                t[name] = {str(h): v for h, v in zip(HORIZONS, vals)}
            return t
        tables = {
            "c1": table([1, 1, 1, 1], [0.5, 2, 0.5, 0.5],
                        [0.5, 0.5, 2, 0.5], [3, 3, 3, 3]),
            "c2": table([1, 1, 1, 1], [0.5, 0.5, 0.5, 0.5],
                        [0.5, 0.5, 0.5, 2], [0.1, 3, 3, 3])}
        summary = summarise(tables)
        self.assertEqual(
            summary["mean_mse_by_method_horizon"]["hybrid_blend"]["4"],
            1.25)
        self.assertEqual(
            summary["wins_vs_ridge_direct_h"]["hybrid_blend"]["1"],
            {"wins": 2, "ties": 0, "denominator": 2})
        bars = bars_verdict(summary)
        # blend fails short bar (mean h4 1.25 > 1), passes long
        self.assertFalse(bars["hybrid_blend"]
                         ["short_horizon_bar_h1_and_h4"])
        self.assertTrue(bars["hybrid_blend"]
                        ["long_horizon_retention_h8_and_h15"])
        # residual passes short, fails long (h8 mean 1.25, h15 1.25)
        self.assertTrue(bars["hybrid_residual_ridge"]
                        ["short_horizon_bar_h1_and_h4"])
        self.assertFalse(bars["hybrid_residual_ridge"]
                         ["long_horizon_retention_h8_and_h15"])
        # shuffled mean h1 = 1.55 > residual 0.5: not <=
        self.assertFalse(bars["shuffled_vs_residual"]["1"]
                         ["shuffled_le_residual"])

    def test_end_to_end_small_jepa_all_arms(self):
        series = sine_series()
        split = 144
        model = JEPA(epochs=3)
        model.fit([series], [split])
        model.fit_decoder([series], [split])
        rng = np.random.default_rng(11)
        table, detail = evaluate_within_clip(model, series, split, rng)
        for arm in ARMS:
            for h in HORIZONS:
                self.assertIsNotNone(table[arm][str(h)], (arm, h))
                self.assertTrue(np.isfinite(table[arm][str(h)]))
        for h in HORIZONS:
            self.assertGreaterEqual(detail[str(h)]["w_clipped"], 0.0)
            self.assertLessEqual(detail[str(h)]["w_clipped"], 1.0)
            self.assertEqual(detail[str(h)]["n_train_origins"],
                             len(train_origins(split, h)))
            self.assertEqual(detail[str(h)]["n_test_origins"],
                             len(eval_origins(len(series), split, h)))


if __name__ == "__main__":
    unittest.main()
