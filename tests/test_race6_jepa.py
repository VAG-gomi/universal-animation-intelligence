import unittest
import numpy as np
from uai.race6.jepa import (JEPA, evaluate, latent_stats,
                            mask_joint_groups, vicreg_loss_and_grad,
                            HORIZONS)


def sine_series(n=240, dim=42, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    series = np.stack([np.sin(t / 10 + i) for i in range(dim)], axis=1)
    return series + rng.normal(0, 0.01, series.shape)


class TestRace6JEPA(unittest.TestCase):
    def _small_model(self, **kw):
        kw.setdefault("epochs", 2)
        model = JEPA(**kw)
        series = sine_series()
        model.fit([series], [144])
        model.fit_decoder([series], [144])
        return model, series

    def test_loss_gradient_finite_difference(self):
        model, _ = self._small_model()
        rng = np.random.default_rng(3)
        X_ctx = rng.normal(size=(8, 42))
        X_tgt = rng.normal(size=(8, 42))
        h_idx = rng.integers(0, len(HORIZONS), size=8)
        _, (g_eW, g_eb), (g_pW, g_pb) = model.loss_and_grads(
            X_ctx, h_idx, X_tgt)
        eps = 1e-6
        cases = [(model.enc_W_, g_eW), (model.enc_b_, g_eb),
                 (model.pred_W_, g_pW), (model.pred_b_, g_pb)]
        for params, grads in cases:
            for layer in range(len(params)):
                idx = tuple(rng.integers(0, s)
                            for s in params[layer].shape)
                orig = params[layer][idx]
                params[layer][idx] = orig + eps
                plus = model.loss_and_grads(X_ctx, h_idx,
                                            X_tgt)[0]["total"]
                params[layer][idx] = orig - eps
                minus = model.loss_and_grads(X_ctx, h_idx,
                                             X_tgt)[0]["total"]
                params[layer][idx] = orig
                self.assertAlmostEqual((plus - minus) / (2 * eps),
                                       grads[layer][idx], places=5)

    def test_vicreg_gradient_finite_difference(self):
        rng = np.random.default_rng(5)
        z = rng.normal(size=(16, 6)) * 0.5
        var_l, cov_l, grad = vicreg_loss_and_grad(z)
        eps = 1e-6
        for _ in range(10):
            i, j = rng.integers(0, 16), rng.integers(0, 6)
            orig = z[i, j]
            z[i, j] = orig + eps
            vp, cp, _ = vicreg_loss_and_grad(z)
            z[i, j] = orig - eps
            vm, cm, _ = vicreg_loss_and_grad(z)
            z[i, j] = orig
            numeric = ((vp + 0.04 * cp) - (vm + 0.04 * cm)) / (2 * eps)
            self.assertAlmostEqual(numeric, grad[i, j], places=5)
        self.assertGreater(var_l, 0.0)  # std 0.5 < 1 hinge active
        self.assertGreaterEqual(cov_l, 0.0)

    def test_exact_parameter_counts(self):
        model, _ = self._small_model()
        counts = model.parameter_counts()
        self.assertEqual(counts["context_encoder_trainable"], 3792)
        self.assertEqual(counts["predictor_trainable"], 2384)
        self.assertEqual(counts["trainable_total"], 6176)
        self.assertEqual(counts["ema_target_encoder_non_trainable"],
                         3792)
        self.assertEqual(counts["ridge_decoder_separate"], 714)
        self.assertEqual(counts["standardisation_mean"], 42)
        self.assertEqual(counts["standardisation_std"], 42)
        self.assertEqual(counts["imported"], 0)
        no_ema, _ = self._small_model(use_ema=False)
        self.assertEqual(
            no_ema.parameter_counts()
            ["ema_target_encoder_non_trainable"], 0)

    def test_masking_whole_joint_groups_only(self):
        rng = np.random.default_rng(7)
        X = np.ones((400, 42))
        masked = mask_joint_groups(X, rng, prob=0.30)
        groups = masked.reshape(400, 14, 3)
        # each group fully kept or fully zeroed
        self.assertTrue(np.all((groups == 0).all(axis=2)
                               | (groups == 1).all(axis=2)))
        frac_masked = float((groups[:, :, 0] == 0).mean())
        self.assertAlmostEqual(frac_masked, 0.30, delta=0.03)

    def test_ema_target_moves_toward_encoder_not_equal(self):
        model, _ = self._small_model(epochs=5)
        diff = np.abs(model.ema_W_[0] - model.enc_W_[0]).max()
        self.assertGreater(diff, 0.0)  # EMA lags the trained encoder

    def test_latent_stats_anti_collapse_bar(self):
        rng = np.random.default_rng(1)
        healthy = latent_stats(rng.normal(size=(200, 16)))
        self.assertTrue(healthy["anti_collapse_pass"])
        self.assertGreater(healthy["effective_rank"], 2)
        collapsed = latent_stats(np.zeros((200, 16)))
        self.assertFalse(collapsed["anti_collapse_pass"])
        self.assertEqual(collapsed["effective_rank"], 0.0)
        self.assertEqual(collapsed["mean_std"], 0.0)

    def test_training_reduces_latent_loss_and_beats_shuffled(self):
        series = sine_series()
        split = 144
        model = JEPA(epochs=300)
        model.fit([series], [split])
        model.fit_decoder([series], [split])
        ev = evaluate(model, series, split)
        for h in HORIZONS:
            row = ev["per_horizon"][str(h)]
            self.assertIsNotNone(row["decoded_mse"])
            self.assertLess(row["latent_mse"],
                            row["latent_mse_shuffled_control"])
        self.assertTrue(
            ev["context_z_test_frames"]["anti_collapse_pass"])

    def test_ablations_run_same_budget(self):
        series = sine_series()
        for kw in ({"use_ema": False}, {"use_var_cov": False},
                   {"use_masking": False}):
            model = JEPA(epochs=10, **kw)
            model.fit([series], [144])
            model.fit_decoder([series], [144])
            ev = evaluate(model, series, 144)
            self.assertIsNotNone(
                ev["per_horizon"]["1"]["decoded_mse"])
            self.assertEqual(model.train_losses_["origins_per_epoch"],
                             143)


if __name__ == "__main__":
    unittest.main()
