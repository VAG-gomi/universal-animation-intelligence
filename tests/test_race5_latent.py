import unittest
import numpy as np
from uai.race5.latent import (MLP, NonlinearLatentPredictor,
                              latent_evaluate, baseline_table, summarise,
                              HORIZONS)


def sine_series(n=200, dim=42, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    series = np.stack([np.sin(t / 10 + i) for i in range(dim)], axis=1)
    return series + rng.normal(0, 0.01, series.shape)


class TestRace5Latent(unittest.TestCase):
    def test_mlp_gradient_finite_difference(self):
        rng = np.random.default_rng(3)
        mlp = MLP([4, 5, 3], seed=1)
        X, Y = rng.normal(size=(6, 4)), rng.normal(size=(6, 3))
        _, gW, gb = mlp.loss_and_grads(X, Y, wd=1e-4)
        eps = 1e-6
        for params, grads in ((mlp.W, gW), (mlp.b, gb)):
            for layer in range(len(params)):
                idx = tuple(rng.integers(0, s) for s in params[layer].shape)
                orig = params[layer][idx]
                params[layer][idx] = orig + eps
                plus, _, _ = mlp.loss_and_grads(X, Y, wd=1e-4)
                params[layer][idx] = orig - eps
                minus, _, _ = mlp.loss_and_grads(X, Y, wd=1e-4)
                params[layer][idx] = orig
                # wd term is in grads but not in loss: account for it
                wd_part = 1e-4 * orig if params is mlp.W else 0.0
                self.assertAlmostEqual((plus - minus) / (2 * eps),
                                       grads[layer][idx] - wd_part,
                                       places=5)

    def test_exact_parameter_counts(self):
        model = NonlinearLatentPredictor(ae_epochs=2, pred_epochs=2)
        series = sine_series()
        model.fit_encoder(series[:120])
        model.fit_predictors([series], [120], horizons=HORIZONS)
        counts = model.parameter_counts()
        self.assertEqual(counts["encoder"], 1640)
        self.assertEqual(counts["decoder"], 1674)
        self.assertEqual(counts["autoencoder_trainable"], 3314)
        self.assertEqual(counts["predictor_per_horizon"],
                         {str(h): 808 for h in HORIZONS})
        self.assertEqual(counts["trainable_one_horizon"], 4122)
        self.assertEqual(counts["trainable_all_horizons"], 7354)
        self.assertEqual(counts["non_trainable_stored"], 84)
        self.assertEqual(counts["stored_values_all_horizons"], 7438)
        self.assertEqual(counts["imported"], 0)

    def test_training_reduces_loss_and_latent_beats_shuffled(self):
        series = sine_series()
        model = NonlinearLatentPredictor(ae_epochs=200, pred_epochs=200)
        Xs = (series[:120] - series[:120].mean(axis=0)) \
            / series[:120].std(axis=0)
        untrained = MLP([42, 32, 8, 32, 42], seed=17)
        init_loss = float(np.mean((untrained.predict(Xs) - Xs) ** 2))
        model.fit_encoder(series[:120])
        self.assertLess(model.train_losses_["autoencoder"], init_loss)
        model.fit_predictors([series], [120], horizons=(1, 4))
        ev = latent_evaluate(model, series, 120, horizons=(1, 4))
        self.assertLess(ev["1"]["latent_mse"],
                        ev["1"]["latent_mse_shuffled_control"])
        self.assertGreater(ev["1"]["predicted_latent_effective_rank"], 1.0)
        self.assertIsNotNone(ev["1"]["reconstruction_mse_at_origins"])

    def test_deterministic_same_seed(self):
        series = sine_series(n=80)
        weights = []
        for _ in range(2):
            model = NonlinearLatentPredictor(ae_epochs=10, pred_epochs=10)
            model.fit_encoder(series[:48])
            model.fit_predictors([series], [48], horizons=(1,))
            weights.append([w.copy() for w in model.ae_.W]
                           + [w.copy() for w in model.predictors_[1].W])
        for a, b in zip(weights[0], weights[1]):
            self.assertTrue(np.array_equal(a, b))

    def test_constant_coordinate_std_floor(self):
        series = sine_series(n=60)
        series[:, :3] = 0.0  # hips coords after relativisation
        model = NonlinearLatentPredictor(ae_epochs=5, pred_epochs=5)
        model.fit_encoder(series[:36])
        self.assertTrue(np.all(model.std_[:3] == 1.0))
        self.assertTrue(np.all(np.isfinite(model.encode(series))))

    def test_short_series_null_horizon(self):
        series = np.random.default_rng(1).normal(size=(37, 42)).cumsum(axis=0)
        table = baseline_table(series, 22, horizons=(1, 30))
        self.assertIsNotNone(table["linear"]["1"])
        self.assertIsNone(table["linear"]["30"])
        model = NonlinearLatentPredictor(ae_epochs=5, pred_epochs=5)
        model.fit_encoder(series[:22])
        model.fit_predictors([series], [22], horizons=(1, 30))
        self.assertIsNone(model.predictors_[30])  # no train origins
        ev = latent_evaluate(model, series, 22, horizons=(1, 30))
        self.assertIsNotNone(ev["1"]["decoded_mse"])
        self.assertIsNone(ev["30"]["decoded_mse"])
        self.assertEqual(ev["30"]["n_origins"], 0)

    def test_summarise_wins_and_means(self):
        def table(nonlinear):
            return {"persistence": {"1": 2.0}, "linear": {"1": 1.0},
                    "ridge_direct_h": {"1": 0.5},
                    "nonlinear_latent": {"1": nonlinear}}
        summary = summarise({"a": table(0.4), "b": table(0.6)},
                            horizons=(1,))
        self.assertEqual(summary["mean_mse_by_method_horizon"]
                         ["nonlinear_latent"]["1"], 0.5)
        self.assertEqual(summary["nonlinear_wins_vs_baseline"]
                         ["ridge_direct_h"]["1"],
                         {"wins": 1, "denominator": 2})
        self.assertEqual(summary["best_method_counts_per_horizon"]["1"],
                         {"nonlinear_latent": 1, "ridge_direct_h": 1})


if __name__ == "__main__":
    unittest.main()
