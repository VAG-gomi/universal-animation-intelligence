"""Race-5 part B: small nonlinear latent predictor vs baselines.

Protocol docs/RACE5_PROTOCOL_B.md sha256
974300b654168cdff9614ebd18cc513e31eaa27bf1699adb22f631b064715ab1
pre-registered before scoring; no tuning after.

MLP autoencoder 42->32(tanh)->8->32(tanh)->42 in standardised space;
per-horizon latent predictor MLP [z_t, z_t-z_{t-1}] 16->32(tanh)->8
predicting delta z_{t+h}-z_t against the frozen encoder (JEPA-style
only in the race-4 sense; not JEPA). Pure NumPy float64, CPU, manual
backprop, full-batch Adam, fixed epochs, no validation/early stopping.
"""
from __future__ import annotations
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np
from ..race3.core import ridge_direct_fit

ROOT = Path.home() / "workspace/uai"
PROTOCOL_SHA = ("974300b654168cdff9614ebd18cc513e31eaa27bf1699adb22f"
                "631b064715ab1")
HORIZONS = (1, 4, 8, 15, 30)
CLIPS = ["02_01", "05_01", "08_01", "09_01", "13_01",
         "16_01", "20_01", "25_01", "35_01", "49_01"]
INPUT_DIM, HIDDEN_DIM, LATENT_DIM = 42, 32, 8
AE_EPOCHS = PRED_EPOCHS = 500
LR, WD, CLIP = 0.003, 1e-4, 5.0
AE_SEED = 17


class MLP:
    """Tanh-hidden / linear-output MLP, MSE loss, manual backprop."""

    def __init__(self, dims, seed):
        rng = np.random.default_rng(seed)
        self.W, self.b = [], []
        for fan_in, fan_out in zip(dims, dims[1:]):
            limit = np.sqrt(6.0 / (fan_in + fan_out))  # Xavier uniform
            self.W.append(rng.uniform(-limit, limit, (fan_in, fan_out)))
            self.b.append(np.zeros(fan_out))

    def forward(self, X):
        acts = [X]
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            pre = acts[-1] @ W + b
            acts.append(np.tanh(pre) if i < len(self.W) - 1 else pre)
        return acts

    def predict(self, X):
        return self.forward(np.atleast_2d(np.asarray(X, dtype=float)))[-1]

    def loss_and_grads(self, X, Y, wd=WD):
        acts = self.forward(X)
        diff = acts[-1] - Y
        loss = float(np.mean(diff ** 2))
        delta = 2.0 * diff / diff.size
        gW = [None] * len(self.W)
        gb = [None] * len(self.b)
        for i in reversed(range(len(self.W))):
            gW[i] = acts[i].T @ delta + wd * self.W[i]  # biases exempt
            gb[i] = delta.sum(axis=0)
            if i > 0:
                delta = (delta @ self.W[i].T) * (1.0 - acts[i] ** 2)
        return loss, gW, gb

    def train_adam(self, X, Y, epochs, lr=LR, wd=WD, clip=CLIP):
        """Full-batch Adam; returns final (post-training) MSE loss."""
        mW = [np.zeros_like(w) for w in self.W]
        vW = [np.zeros_like(w) for w in self.W]
        mb = [np.zeros_like(b) for b in self.b]
        vb = [np.zeros_like(b) for b in self.b]
        beta1, beta2, eps = 0.9, 0.999, 1e-8
        for step in range(1, epochs + 1):
            _, gW, gb = self.loss_and_grads(X, Y, wd)
            norm = np.sqrt(sum(float(np.sum(g ** 2)) for g in gW + gb))
            if norm > clip:
                scale = clip / norm
                gW = [g * scale for g in gW]
                gb = [g * scale for g in gb]
            for params, grads, ms, vs in ((self.W, gW, mW, vW),
                                          (self.b, gb, mb, vb)):
                for i in range(len(params)):
                    ms[i] = beta1 * ms[i] + (1 - beta1) * grads[i]
                    vs[i] = beta2 * vs[i] + (1 - beta2) * grads[i] ** 2
                    m_hat = ms[i] / (1 - beta1 ** step)
                    v_hat = vs[i] / (1 - beta2 ** step)
                    params[i] -= lr * m_hat / (np.sqrt(v_hat) + eps)
        return float(np.mean((self.predict(X) - Y) ** 2))

    def parameter_count(self):
        return int(sum(w.size + b.size for w, b in zip(self.W, self.b)))


class NonlinearLatentPredictor:
    """Protocol section 3. Constructor overrides exist for synthetic
    tests only; experiment defaults are the protocol values."""

    def __init__(self, input_dim=INPUT_DIM, hidden_dim=HIDDEN_DIM,
                 latent_dim=LATENT_DIM, ae_epochs=AE_EPOCHS,
                 pred_epochs=PRED_EPOCHS, lr=LR, wd=WD, clip=CLIP,
                 ae_seed=AE_SEED):
        self.input_dim, self.hidden_dim = input_dim, hidden_dim
        self.latent_dim = latent_dim
        self.ae_epochs, self.pred_epochs = ae_epochs, pred_epochs
        self.lr, self.wd, self.clip, self.ae_seed = lr, wd, clip, ae_seed
        self.predictors_ = {}
        self.train_losses_ = {}

    def fit_encoder(self, X):
        X = np.asarray(X, dtype=float)
        self.mean_ = X.mean(axis=0)
        std = X.std(axis=0)
        self.std_ = np.where(std < 1e-8, 1.0, std)
        Xs = (X - self.mean_) / self.std_
        self.ae_ = MLP([self.input_dim, self.hidden_dim, self.latent_dim,
                        self.hidden_dim, self.input_dim], seed=self.ae_seed)
        self.train_losses_["autoencoder"] = self.ae_.train_adam(
            Xs, Xs, self.ae_epochs, self.lr, self.wd, self.clip)
        return self

    def encode(self, X):
        Xs = (np.atleast_2d(np.asarray(X, dtype=float)) - self.mean_) \
            / self.std_
        h = np.tanh(Xs @ self.ae_.W[0] + self.ae_.b[0])
        return h @ self.ae_.W[1] + self.ae_.b[1]

    def decode(self, Z):
        Z = np.atleast_2d(np.asarray(Z, dtype=float))
        h = np.tanh(Z @ self.ae_.W[2] + self.ae_.b[2])
        return (h @ self.ae_.W[3] + self.ae_.b[3]) * self.std_ + self.mean_

    def fit_predictors(self, series_list, splits, horizons=HORIZONS):
        self.predictors_ = {}
        for h in horizons:
            X, Y = [], []
            for series, split in zip(series_list, splits):
                Z = self.encode(series)
                for t in range(1, split - h):
                    X.append(np.concatenate([Z[t], Z[t] - Z[t - 1]]))
                    Y.append(Z[t + h] - Z[t])
            if not X:
                self.predictors_[h] = None
                self.train_losses_[f"predictor_h{h}"] = None
                continue
            mlp = MLP([2 * self.latent_dim, self.hidden_dim,
                       self.latent_dim], seed=1000 + h)
            self.train_losses_[f"predictor_h{h}"] = mlp.train_adam(
                np.array(X), np.array(Y), self.pred_epochs,
                self.lr, self.wd, self.clip)
            self.predictors_[h] = mlp
        return self

    def predict_latent(self, series, t, h):
        Z = self.encode(series[t - 1:t + 1])
        feat = np.concatenate([Z[1], Z[1] - Z[0]])
        return Z[1] + self.predictors_[h].predict(feat)[0]

    def parameter_counts(self):
        enc = int(self.ae_.W[0].size + self.ae_.b[0].size
                  + self.ae_.W[1].size + self.ae_.b[1].size)
        dec = int(self.ae_.W[2].size + self.ae_.b[2].size
                  + self.ae_.W[3].size + self.ae_.b[3].size)
        pred = {str(h): (int(m.parameter_count()) if m is not None
                         else None)
                for h, m in self.predictors_.items()}
        fitted = [v for v in pred.values() if v is not None]
        stored = int(self.mean_.size + self.std_.size)
        return {"standardisation_mean": int(self.mean_.size),
                "standardisation_std": int(self.std_.size),
                "non_trainable_stored": stored,
                "encoder": enc, "decoder": dec,
                "autoencoder_trainable": enc + dec,
                "predictor_per_horizon": pred,
                "trainable_one_horizon":
                    enc + dec + (fitted[0] if fitted else 0),
                "trainable_all_horizons": enc + dec + sum(fitted),
                "stored_values_one_horizon":
                    stored + enc + dec + (fitted[0] if fitted else 0),
                "stored_values_all_horizons":
                    stored + enc + dec + sum(fitted),
                "imported": 0}


def latent_evaluate(model, series, split, horizons=HORIZONS):
    """Decoded/latent MSE + collapse checks on test origins (protocol 5)."""
    Z = model.encode(series)
    out = {}
    rng = np.random.default_rng(7)
    for h in horizons:
        origins = [t for t in range(max(split, 4), len(series) - h)]
        if not origins or model.predictors_.get(h) is None:
            out[str(h)] = {"decoded_mse": None, "latent_mse": None,
                           "latent_mse_shuffled_control": None,
                           "reconstruction_mse_at_origins": None,
                           "predicted_latent_variance_per_dim": None,
                           "predicted_latent_effective_rank": None,
                           "n_origins": 0}
            continue
        dec_errs, lat_errs, shuffled_errs, recon_errs, pred_z = \
            [], [], [], [], []
        targets = np.array([Z[t + h] for t in origins])
        shuffled = targets[rng.permutation(len(targets))]
        for i, t in enumerate(origins):
            zp = model.predict_latent(series, t, h)
            pred_z.append(zp)
            dec_errs.append(np.mean((model.decode(zp)[0]
                                     - series[t + h]) ** 2))
            lat_errs.append(np.mean((zp - Z[t + h]) ** 2))
            shuffled_errs.append(np.mean((zp - shuffled[i]) ** 2))
            recon_errs.append(np.mean((model.decode(Z[t])[0]
                                       - series[t]) ** 2))
        pred_z = np.array(pred_z)
        cov = np.cov(pred_z.T)
        eig = np.maximum(np.linalg.eigvalsh(cov), 0)
        eff_rank = float(eig.sum() ** 2 / np.sum(eig ** 2)) \
            if eig.sum() else 0.0
        out[str(h)] = {
            "decoded_mse": float(np.mean(dec_errs)),
            "latent_mse": float(np.mean(lat_errs)),
            "latent_mse_shuffled_control": float(np.mean(shuffled_errs)),
            "reconstruction_mse_at_origins": float(np.mean(recon_errs)),
            "predicted_latent_variance_per_dim":
                [float(v) for v in pred_z.var(axis=0)],
            "predicted_latent_effective_rank": eff_rank,
            "n_origins": len(origins)}
    return out


def baseline_table(series, split, horizons=HORIZONS):
    """persistence / linear / ridge_direct_h MSE per horizon (protocol 2)."""
    table = {m: {} for m in ("persistence", "linear", "ridge_direct_h")}
    for h in horizons:
        origins = [t for t in range(max(split, 4), len(series) - h)]
        if not origins or split - h <= 3:
            for m in table:
                table[m][str(h)] = None
            continue
        a, b = ridge_direct_fit(series, split, h)
        errs = {m: [] for m in table}
        for t in origins:
            v = series[t] - series[t - 1]
            a_prev = v - (series[t - 1] - series[t - 2])
            pred = {"persistence": series[t],
                    "linear": series[t] + h * v,
                    "ridge_direct_h": series[t] + a * (h * v) + b * a_prev}
            for m in table:
                errs[m].append(np.mean((pred[m] - series[t + h]) ** 2))
        for m in table:
            table[m][str(h)] = float(np.mean(errs[m]))
    return table


def summarise(per_clip_tables, horizons=HORIZONS):
    """Mean MSE, nonlinear wins vs each baseline, best-method counts.

    per_clip_tables: clip -> method -> {str(h): mse-or-None}, methods
    include nonlinear_latent plus the three baselines.
    """
    methods = ["persistence", "linear", "ridge_direct_h",
               "nonlinear_latent"]
    mean, wins, best = {}, {}, {}
    for m in methods:
        mean[m] = {}
        for h in horizons:
            vals = [t[m][str(h)] for t in per_clip_tables.values()
                    if t[m][str(h)] is not None]
            mean[m][str(h)] = float(np.mean(vals)) if vals else None
    for base in methods[:3]:
        wins[base] = {}
        for h in horizons:
            pairs = [(t["nonlinear_latent"][str(h)], t[base][str(h)])
                     for t in per_clip_tables.values()
                     if t["nonlinear_latent"][str(h)] is not None
                     and t[base][str(h)] is not None]
            wins[base][str(h)] = {
                "wins": int(sum(a < b for a, b in pairs)),
                "denominator": len(pairs)}
    for h in horizons:
        counts = {}
        for t in per_clip_tables.values():
            cand = [m for m in methods if t[m][str(h)] is not None]
            if cand:
                winner = min(cand, key=lambda m: t[m][str(h)])
                counts[winner] = counts.get(winner, 0) + 1
        best[str(h)] = counts
    return {"mean_mse_by_method_horizon": mean,
            "nonlinear_wins_vs_baseline": wins,
            "best_method_counts_per_horizon": best,
            "denominator_per_horizon": {
                str(h): int(sum(t["linear"][str(h)] is not None
                                for t in per_clip_tables.values()))
                for h in horizons}}


def load_series(clip):
    """Identical series construction to race-4 (protocol section 1)."""
    from ..real_motion.bvh import parse_bvh, extract_positions
    from ..real_motion.run_experiment import JOINTS as CMU_JOINTS
    path = ROOT / f"data/external/cmu/{clip}.bvh"
    bvh = parse_bvh(path.read_text())
    idx = list(range(1, len(bvh.frames), 4))
    pos = extract_positions(bvh, CMU_JOINTS, idx)
    rel = (pos - pos[:, [0], :]).reshape(len(pos), -1)
    return rel, {"bytes": path.stat().st_size,
                 "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                 "bvh_frames": len(bvh.frames),
                 "sampled_frames": len(rel)}


def _merged_table(baselines, evaluation):
    table = dict(baselines)
    table["nonlinear_latent"] = {
        str(h): evaluation[str(h)]["decoded_mse"] for h in HORIZONS}
    return table


def run_experiment():
    protocol = ROOT / "docs/RACE5_PROTOCOL_B.md"
    assert hashlib.sha256(protocol.read_bytes()).hexdigest() \
        == PROTOCOL_SHA, "protocol hash mismatch"
    series_by_clip = {clip: load_series(clip) for clip in CLIPS}
    splits = {c: int(len(s) * 0.6)
              for c, (s, _) in series_by_clip.items()}
    baselines = {c: baseline_table(s, splits[c])
                 for c, (s, _) in series_by_clip.items()}

    # (a) within-clip
    within, within_tables = {}, {}
    for clip in CLIPS:
        series, meta = series_by_clip[clip]
        split = splits[clip]
        t0 = time.perf_counter()
        model = NonlinearLatentPredictor().fit_encoder(series[:split])
        model.fit_predictors([series], [split])
        fit_s = time.perf_counter() - t0
        evaluation = latent_evaluate(model, series, split)
        within_tables[clip] = _merged_table(baselines[clip], evaluation)
        within[clip] = {"evaluation": evaluation,
                        "mse_by_method_horizon": within_tables[clip],
                        "parameters": model.parameter_counts(),
                        "final_train_losses": model.train_losses_,
                        "fit_seconds": fit_s,
                        "split": split, **meta}
        print(clip, len(series), "split", split,
              {str(h): (round(within_tables[clip]["nonlinear_latent"]
                                [str(h)], 4)
                         if within_tables[clip]["nonlinear_latent"]
                         [str(h)] is not None else None)
               for h in HORIZONS})

    # (b) cross-clip pooled: first half sorted train, second half test
    half = len(CLIPS) // 2
    train_clips, test_clips = CLIPS[:half], CLIPS[half:]
    train_series = [series_by_clip[c][0] for c in train_clips]
    train_splits = [splits[c] for c in train_clips]
    pooled_frames = np.concatenate(
        [s[:sp] for s, sp in zip(train_series, train_splits)])
    t0 = time.perf_counter()
    pooled = NonlinearLatentPredictor().fit_encoder(pooled_frames)
    pooled.fit_predictors(train_series, train_splits)
    pooled_fit_s = time.perf_counter() - t0
    cross, cross_tables = {}, {}
    for clip in test_clips:
        series, meta = series_by_clip[clip]
        evaluation = latent_evaluate(pooled, series, splits[clip])
        cross_tables[clip] = _merged_table(baselines[clip], evaluation)
        cross[clip] = {"evaluation": evaluation,
                       "mse_by_method_horizon": cross_tables[clip],
                       "split": splits[clip], **meta}
        print("pooled->", clip,
              {str(h): (round(cross_tables[clip]["nonlinear_latent"]
                               [str(h)], 4)
                         if cross_tables[clip]["nonlinear_latent"]
                         [str(h)] is not None else None)
               for h in HORIZONS})

    return {
        "protocol_sha256": PROTOCOL_SHA,
        "evidence_class": "EXPERIMENTAL EVIDENCE (exact assets/settings)",
        "architecture": "MLP autoencoder 42->32(tanh)->8->32(tanh)->42 "
                        "standardised space; per-horizon latent MLP "
                        "[z,dz] 16->32(tanh)->8 delta prediction vs "
                        "frozen encoder; decoder for decoded-MSE "
                        "reporting only; JEPA-style, not JEPA",
        "training": {"ae_epochs": AE_EPOCHS, "pred_epochs": PRED_EPOCHS,
                     "optimizer": "full-batch Adam lr=0.003 "
                                  "betas=(0.9,0.999) eps=1e-8",
                     "weight_decay": WD, "grad_clip_global_norm": CLIP,
                     "ae_seed": AE_SEED, "predictor_seed": "1000+h",
                     "validation_or_early_stopping": "none"},
        "baseline_parameters": {"persistence": 0, "linear": 0,
                                "ridge_direct_h_per_horizon_per_clip": 2},
        "within_clip": {"per_clip": within,
                        "summary": summarise(within_tables)},
        "cross_clip_pooled": {
            "train_clips": train_clips, "test_clips": test_clips,
            "per_test_clip": cross,
            "summary_on_test_clips": summarise(cross_tables),
            "parameters": pooled.parameter_counts(),
            "final_train_losses": pooled.train_losses_,
            "fit_seconds": pooled_fit_s,
            "asymmetry": "ridge_direct_h baseline is per-test-clip "
                         "fitted; nonlinear latent model is "
                         "pooled-train fitted"},
        "bound": "10 existing CMU clips, action identity unverified, "
                 "chronological 60/40 split, hips-relative file units, "
                 "30fps sampled; BVH is solved mocap, not perception; "
                 "no tuning after scoring",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="examples/race5/latent.json")
    args = ap.parse_args()
    results = run_experiment()
    path = ROOT / args.out
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", path,
          hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
