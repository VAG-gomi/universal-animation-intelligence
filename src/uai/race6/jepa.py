"""Race-6 part C: JEPA proper (masked latent, EMA target, anti-collapse).

Protocol docs/RACE6_PROTOCOL.md sha256
56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c
pre-registered before scoring; no tuning after scoring.

Architecture (protocol section C): context encoder E 42->64 tanh->16,
predictor P [z_ctx, horizon one-hot (4)] 20->64 tanh->16, target
encoder E_ema = EMA(E, decay 0.996) stop-grad. Loss = latent MSE
(P(E(masked x_t), h), sg(E_ema(x_{t+h}))) + 1.0 * VICReg variance
hinge (per-dim std >= 1) + 0.04 * covariance penalty, both on the
z_ctx batch. Adam lr 0.003, epochs 800, batch 64, seed 7, horizons
{1,4,8,15}. NO decoder in training; decoded MSE only via a ridge
decoder fit on the TRAIN split with the frozen encoder.

Implementation choices fixed before scoring where the protocol is
silent (documented here, not tuned):
- Input standardised with train-split mean/std (as race-5); masked
  joint groups are set to 0 in standardised space (= train mean).
  Joint groups = 14 joints x 3 dims; each group masked independently
  with probability 0.30 per example (expected 30%).
- One epoch = one shuffled pass over train origins t (t+1 < split);
  per origin per epoch, h is sampled uniformly from horizons with
  t+h < split (target always inside the train split).
- Variance hinge = mean over dims of relu(1 - std_d),
  std_d = sqrt(var_d + 1e-4). Covariance penalty =
  (1/D) * sum of squared off-diagonal entries of the batch covariance
  (1/(N-1) normalisation), VICReg form.
- Adam betas (0.9, 0.999), eps 1e-8; no weight decay, no grad clip
  (none specified). Xavier-uniform init, rng seed 7 (encoder then
  predictor); the same rng stream then drives shuffling / horizon /
  mask draws. Ablations consume identical draws (mask drawn but not
  applied in no-masking) so budgets and sampling match.
- EMA updated after every optimiser step. No-EMA ablation: target =
  current context encoder, stop-grad.
- Ridge decoder: [z, 1] -> x (raw hips-relative units), lambda 1.0,
  bias unpenalised, fit on target-encoder latents of train frames
  (predicted z lives in target-latent space) -> train frames.
- Evaluation origins as race-5: t in [max(split,4), T-h). Context at
  eval is the UNMASKED x_t through E. Latent MSE is against
  E_ema(x_{t+h}) (E itself in the no-EMA ablation), plus a shuffled
  control (permuted targets, rng seed 7). Anti-collapse bar
  (effective rank > 2 and mean per-dim std > 0.1) applied to context
  z over test frames t >= split; train-frame stats also reported.
Pure NumPy float64, CPU, manual backprop.
"""
from __future__ import annotations
import argparse, copy, hashlib, json, time
from pathlib import Path
import numpy as np
from ..race5.latent import CLIPS, baseline_table, load_series

ROOT = Path.home() / "workspace/uai"
PROTOCOL_SHA = ("56d434b6e343a69b668514984d082936c73ab4c018c59fe885de"
                "366e6cbe600c")
HORIZONS = (1, 4, 8, 15)
INPUT_DIM, HIDDEN_DIM, LATENT_DIM = 42, 64, 16
EPOCHS, BATCH, LR, SEED = 800, 64, 0.003, 7
EMA_DECAY, MASK_PROB = 0.996, 0.30
VAR_COEFF, COV_COEFF = 1.0, 0.04
DECODER_LAM = 1.0
RANK_BAR, STD_BAR = 2.0, 0.1
VARIANTS = ("jepa", "no_ema", "no_var_cov", "no_masking")


def _init_mlp(rng, dims):
    W, b = [], []
    for fan_in, fan_out in zip(dims, dims[1:]):
        limit = np.sqrt(6.0 / (fan_in + fan_out))  # Xavier uniform
        W.append(rng.uniform(-limit, limit, (fan_in, fan_out)))
        b.append(np.zeros(fan_out))
    return W, b


def _forward(W, b, X):
    acts = [X]
    for i in range(len(W)):
        pre = acts[-1] @ W[i] + b[i]
        acts.append(np.tanh(pre) if i < len(W) - 1 else pre)
    return acts


def _backward(W, acts, delta_out):
    """Grads for tanh-hidden/linear-output MLP given dL/d(output)."""
    gW = [None] * len(W)
    gb = [None] * len(W)
    delta = delta_out
    for i in reversed(range(len(W))):
        gW[i] = acts[i].T @ delta
        gb[i] = delta.sum(axis=0)
        if i > 0:
            delta = (delta @ W[i].T) * (1.0 - acts[i] ** 2)
    grad_input = delta @ W[0].T
    return gW, gb, grad_input


def vicreg_loss_and_grad(z, var_coeff=VAR_COEFF, cov_coeff=COV_COEFF):
    """Variance hinge + covariance penalty on batch z (N, D)."""
    n, d = z.shape
    if n < 2:
        return 0.0, 0.0, np.zeros_like(z)
    c = z - z.mean(axis=0)
    var = np.mean(c ** 2, axis=0)
    std = np.sqrt(var + 1e-4)
    hinge = np.maximum(0.0, 1.0 - std)
    var_loss = float(np.mean(hinge))
    cov = (c.T @ c) / (n - 1)
    off = cov - np.diag(np.diag(cov))
    cov_loss = float(np.sum(off ** 2) / d)
    # d var_loss / d z
    dstd = np.where(std < 1.0, -1.0 / d, 0.0)
    dvar = dstd / (2.0 * std)
    grad_c = (2.0 / n) * c * dvar[None, :] * var_coeff
    # d cov_loss / d z
    g_cov = (2.0 / d) * off
    grad_c = grad_c + cov_coeff * (c @ (g_cov + g_cov.T) / (n - 1))
    grad_z = grad_c - grad_c.mean(axis=0)  # centring Jacobian
    return var_loss, cov_loss, grad_z


def mask_joint_groups(Xs, rng, prob=MASK_PROB):
    """Mask whole 3-dim joint groups (Bernoulli prob per group)."""
    n, dim = Xs.shape
    groups = dim // 3
    keep = (rng.random((n, groups)) >= prob).astype(float)
    return Xs * np.repeat(keep, 3, axis=1)


def effective_rank(z):
    if len(z) < 2:
        return 0.0
    cov = np.cov(np.atleast_2d(z).T)
    eig = np.maximum(np.linalg.eigvalsh(cov), 0)
    return float(eig.sum() ** 2 / np.sum(eig ** 2)) if eig.sum() else 0.0


def latent_stats(z):
    z = np.atleast_2d(np.asarray(z, dtype=float))
    std = z.std(axis=0)
    rank = effective_rank(z)
    return {"effective_rank": rank,
            "per_dim_std": [float(v) for v in std],
            "mean_std": float(std.mean()),
            "min_std": float(std.min()),
            "n": int(len(z)),
            "anti_collapse_pass": bool(rank > RANK_BAR
                                       and std.mean() > STD_BAR)}


class JEPA:
    """Protocol section C. Constructor overrides exist for synthetic
    tests only; experiment defaults are the protocol values."""

    def __init__(self, input_dim=INPUT_DIM, hidden_dim=HIDDEN_DIM,
                 latent_dim=LATENT_DIM, horizons=HORIZONS,
                 epochs=EPOCHS, batch=BATCH, lr=LR, seed=SEED,
                 ema_decay=EMA_DECAY, mask_prob=MASK_PROB,
                 var_coeff=VAR_COEFF, cov_coeff=COV_COEFF,
                 use_ema=True, use_var_cov=True, use_masking=True,
                 decoder_lam=DECODER_LAM):
        self.input_dim, self.hidden_dim = input_dim, hidden_dim
        self.latent_dim, self.horizons = latent_dim, tuple(horizons)
        self.epochs, self.batch, self.lr, self.seed = \
            epochs, batch, lr, seed
        self.ema_decay, self.mask_prob = ema_decay, mask_prob
        self.var_coeff, self.cov_coeff = var_coeff, cov_coeff
        self.use_ema, self.use_var_cov = use_ema, use_var_cov
        self.use_masking, self.decoder_lam = use_masking, decoder_lam
        self.train_losses_ = {}

    # ---- forward pieces ----
    def _encode_std(self, Xs, target=False):
        W, b = (self.ema_W_, self.ema_b_) if target and self.use_ema \
            else (self.enc_W_, self.enc_b_)
        return _forward(W, b, Xs)[-1]

    def encode(self, X, target=False):
        Xs = (np.atleast_2d(np.asarray(X, dtype=float)) - self.mean_) \
            / self.std_
        return self._encode_std(Xs, target=target)

    def predict_latent(self, X, h):
        z = self.encode(X)
        return self._predict_from_z(z, np.full(len(z),
                                               self.horizons.index(h)))

    def _predict_from_z(self, z, horizon_idx):
        onehot = np.zeros((len(z), len(self.horizons)))
        onehot[np.arange(len(z)), horizon_idx] = 1.0
        return _forward(self.pred_W_, self.pred_b_,
                        np.concatenate([z, onehot], axis=1))[-1]

    def decode(self, Z):
        Z = np.atleast_2d(np.asarray(Z, dtype=float))
        aug = np.concatenate([Z, np.ones((len(Z), 1))], axis=1)
        return aug @ self.decoder_W_

    # ---- loss / grads (target stop-grad) ----
    def loss_and_grads(self, X_ctx_std, horizon_idx, X_tgt_std):
        enc_acts = _forward(self.enc_W_, self.enc_b_, X_ctx_std)
        z = enc_acts[-1]
        onehot = np.zeros((len(z), len(self.horizons)))
        onehot[np.arange(len(z)), horizon_idx] = 1.0
        pred_acts = _forward(self.pred_W_, self.pred_b_,
                             np.concatenate([z, onehot], axis=1))
        pred = pred_acts[-1]
        target = self._encode_std(X_tgt_std, target=True)  # stop-grad
        diff = pred - target
        latent_mse = float(np.mean(diff ** 2))
        var_loss, cov_loss, grad_z_vic = vicreg_loss_and_grad(
            z, self.var_coeff, self.cov_coeff)
        if self.use_var_cov:
            total = latent_mse + self.var_coeff * var_loss \
                + self.cov_coeff * cov_loss
        else:
            total, grad_z_vic = latent_mse, np.zeros_like(z)
        g_pred_W, g_pred_b, grad_pred_in = _backward(
            self.pred_W_, pred_acts, 2.0 * diff / diff.size)
        grad_z = grad_pred_in[:, :self.latent_dim] + grad_z_vic
        g_enc_W, g_enc_b, _ = _backward(self.enc_W_, enc_acts, grad_z)
        parts = {"total": float(total), "latent_mse": latent_mse,
                 "variance_hinge": var_loss, "covariance": cov_loss}
        return parts, (g_enc_W, g_enc_b), (g_pred_W, g_pred_b)

    # ---- training ----
    def fit(self, series_list, splits):
        train_frames = np.concatenate(
            [s[:sp] for s, sp in zip(series_list, splits)])
        self.mean_ = train_frames.mean(axis=0)
        std = train_frames.std(axis=0)
        self.std_ = np.where(std < 1e-8, 1.0, std)
        std_series = [(s - self.mean_) / self.std_
                      for s in series_list]
        origins = [(ci, t) for ci, sp in enumerate(splits)
                   for t in range(0, sp - 1)]
        rng = np.random.default_rng(self.seed)
        self.enc_W_, self.enc_b_ = _init_mlp(
            rng, [self.input_dim, self.hidden_dim, self.latent_dim])
        self.pred_W_, self.pred_b_ = _init_mlp(
            rng, [self.latent_dim + len(self.horizons),
                  self.hidden_dim, self.latent_dim])
        self.ema_W_ = copy.deepcopy(self.enc_W_)
        self.ema_b_ = copy.deepcopy(self.enc_b_)
        params = self.enc_W_ + self.enc_b_ \
            + self.pred_W_ + self.pred_b_
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        step = 0
        last_parts, last_n = None, 0
        for _epoch in range(self.epochs):
            order = rng.permutation(len(origins))
            epoch_parts, epoch_n = None, 0
            for start in range(0, len(order), self.batch):
                batch_idx = order[start:start + self.batch]
                X_ctx, X_tgt, h_idx = [], [], []
                for oi in batch_idx:
                    ci, t = origins[oi]
                    valid = [i for i, h in enumerate(self.horizons)
                             if t + h < splits[ci]]
                    hi = valid[rng.integers(len(valid))]
                    X_ctx.append(std_series[ci][t])
                    X_tgt.append(std_series[ci][t + self.horizons[hi]])
                    h_idx.append(hi)
                X_ctx = np.array(X_ctx)
                masked = mask_joint_groups(X_ctx, rng, self.mask_prob)
                if self.use_masking:
                    X_ctx = masked
                parts, (g_eW, g_eb), (g_pW, g_pb) = \
                    self.loss_and_grads(X_ctx, np.array(h_idx),
                                        np.array(X_tgt))
                grads = g_eW + g_eb + g_pW + g_pb
                step += 1
                for i in range(len(params)):
                    m[i] = 0.9 * m[i] + 0.1 * grads[i]
                    v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
                    m_hat = m[i] / (1 - 0.9 ** step)
                    v_hat = v[i] / (1 - 0.999 ** step)
                    params[i] -= self.lr * m_hat \
                        / (np.sqrt(v_hat) + 1e-8)
                if self.use_ema:
                    d = self.ema_decay
                    for i in range(len(self.enc_W_)):
                        self.ema_W_[i] = d * self.ema_W_[i] \
                            + (1 - d) * self.enc_W_[i]
                        self.ema_b_[i] = d * self.ema_b_[i] \
                            + (1 - d) * self.enc_b_[i]
                w = len(batch_idx)
                epoch_parts = {k: val * w for k, val in parts.items()} \
                    if epoch_parts is None else {
                        k: epoch_parts[k] + val * w
                        for k, val in parts.items()}
                epoch_n += w
            last_parts = {k: val / epoch_n
                          for k, val in epoch_parts.items()}
            last_n = epoch_n
        self.train_losses_ = {"final_epoch_mean": last_parts,
                              "origins_per_epoch": int(last_n),
                              "optimiser_steps": int(step)}
        return self

    def fit_decoder(self, series_list, splits):
        """Ridge [z_target,1]->x on TRAIN frames only (frozen encoder)."""
        frames = np.concatenate(
            [s[:sp] for s, sp in zip(series_list, splits)])
        Z = self.encode(frames, target=True)
        aug = np.concatenate([Z, np.ones((len(Z), 1))], axis=1)
        pen = self.decoder_lam * np.eye(aug.shape[1])
        pen[-1, -1] = 0.0  # bias unpenalised
        self.decoder_W_ = np.linalg.solve(aug.T @ aug + pen,
                                          aug.T @ frames)
        self.decoder_train_mse_ = float(
            np.mean((aug @ self.decoder_W_ - frames) ** 2))
        return self

    def parameter_counts(self):
        enc = int(sum(w.size + b.size
                      for w, b in zip(self.enc_W_, self.enc_b_)))
        pred = int(sum(w.size + b.size
                       for w, b in zip(self.pred_W_, self.pred_b_)))
        dec = int(self.decoder_W_.size) \
            if hasattr(self, "decoder_W_") else \
            int((self.latent_dim + 1) * self.input_dim)
        return {"context_encoder_trainable": enc,
                "predictor_trainable": pred,
                "trainable_total": enc + pred,
                "ema_target_encoder_non_trainable": enc if self.use_ema
                else 0,
                "ridge_decoder_separate": dec,
                "standardisation_mean": int(self.mean_.size)
                if hasattr(self, "mean_") else self.input_dim,
                "standardisation_std": int(self.std_.size)
                if hasattr(self, "std_") else self.input_dim,
                "imported": 0}


def evaluate(model, series, split, horizons=HORIZONS):
    """Decoded/latent MSE + shuffled control + collapse stats."""
    rng = np.random.default_rng(SEED)
    out = {}
    for h in horizons:
        origins = [t for t in range(max(split, 4), len(series) - h)]
        if not origins:
            out[str(h)] = {"decoded_mse": None, "latent_mse": None,
                           "latent_mse_shuffled_control": None,
                           "decoded_mse_oracle_target_latent": None,
                           "n_origins": 0}
            continue
        pred_z = model.predict_latent(series[origins], h)
        target_z = model.encode(series[[t + h for t in origins]],
                                target=True)
        shuffled = target_z[rng.permutation(len(target_z))]
        truth = series[[t + h for t in origins]]
        out[str(h)] = {
            "decoded_mse": float(np.mean(
                (model.decode(pred_z) - truth) ** 2)),
            "latent_mse": float(np.mean((pred_z - target_z) ** 2)),
            "latent_mse_shuffled_control": float(np.mean(
                (pred_z - shuffled) ** 2)),
            "decoded_mse_oracle_target_latent": float(np.mean(
                (model.decode(target_z) - truth) ** 2)),
            "n_origins": len(origins)}
    return {"per_horizon": out,
            "context_z_test_frames": latent_stats(
                model.encode(series[split:])),
            "context_z_train_frames": latent_stats(
                model.encode(series[:split])),
            "target_z_test_frames": latent_stats(
                model.encode(series[split:], target=True))}


def summarise(per_clip_tables, horizons=HORIZONS, focus="jepa"):
    methods = list(next(iter(per_clip_tables.values())).keys())
    mean, wins, best = {}, {}, {}
    for meth in methods:
        mean[meth] = {}
        for h in horizons:
            vals = [t[meth][str(h)] for t in per_clip_tables.values()
                    if t[meth].get(str(h)) is not None]
            mean[meth][str(h)] = float(np.mean(vals)) if vals else None
    for base in methods:
        if base == focus:
            continue
        wins[base] = {}
        for h in horizons:
            pairs = [(t[focus][str(h)], t[base][str(h)])
                     for t in per_clip_tables.values()
                     if t[focus].get(str(h)) is not None
                     and t[base].get(str(h)) is not None]
            wins[base][str(h)] = {
                "wins": int(sum(a < b for a, b in pairs)),
                "denominator": len(pairs)}
    for h in horizons:
        counts = {}
        for t in per_clip_tables.values():
            cand = [meth for meth in methods
                    if t[meth].get(str(h)) is not None]
            if cand:
                winner = min(cand, key=lambda meth: t[meth][str(h)])
                counts[winner] = counts.get(winner, 0) + 1
        best[str(h)] = counts
    return {"mean_mse_by_method_horizon": mean,
            f"{focus}_wins_vs_baseline": wins,
            "best_method_counts_per_horizon": best,
            "denominator_per_horizon": {
                str(h): int(sum(t[focus].get(str(h)) is not None
                                for t in per_clip_tables.values()))
                for h in horizons}}


def _variant_kwargs(variant):
    return {"jepa": {},
            "no_ema": {"use_ema": False},
            "no_var_cov": {"use_var_cov": False},
            "no_masking": {"use_masking": False}}[variant]


def _train_variant(variant, series_list, splits):
    model = JEPA(**_variant_kwargs(variant))
    t0 = time.perf_counter()
    model.fit(series_list, splits)
    model.fit_decoder(series_list, splits)
    return model, time.perf_counter() - t0


def _ablation_summary(per_clip, horizons=HORIZONS):
    per_clip_eval = {c: v["evaluation"] for c, v in per_clip.items()}
    out = {"mean_decoded_mse": {}, "mean_latent_mse": {},
           "mean_latent_mse_shuffled_control": {}}
    for h in horizons:
        for key, field in (("mean_decoded_mse", "decoded_mse"),
                           ("mean_latent_mse", "latent_mse"),
                           ("mean_latent_mse_shuffled_control",
                            "latent_mse_shuffled_control")):
            vals = [e["per_horizon"][str(h)][field]
                    for e in per_clip_eval.values()
                    if e["per_horizon"][str(h)][field] is not None]
            out[key][str(h)] = float(np.mean(vals)) if vals else None
    stats = [e["context_z_test_frames"] for e in per_clip_eval.values()]
    out["context_z_test_mean_effective_rank"] = float(
        np.mean([s["effective_rank"] for s in stats]))
    out["context_z_test_mean_std"] = float(
        np.mean([s["mean_std"] for s in stats]))
    out["anti_collapse_pass_count"] = int(
        sum(s["anti_collapse_pass"] for s in stats))
    out["anti_collapse_denominator"] = len(stats)
    return out


def run_experiment():
    protocol = ROOT / "docs/RACE6_PROTOCOL.md"
    assert hashlib.sha256(protocol.read_bytes()).hexdigest() \
        == PROTOCOL_SHA, "protocol hash mismatch"
    series_by_clip = {clip: load_series(clip) for clip in CLIPS}
    splits = {c: int(len(s) * 0.6)
              for c, (s, _) in series_by_clip.items()}
    baselines = {c: baseline_table(s, splits[c], horizons=HORIZONS)
                 for c, (s, _) in series_by_clip.items()}
    race5 = json.loads((ROOT / "examples/race5/latent.json")
                       .read_text())

    def race5_table(scope, clip):
        per = race5["within_clip"]["per_clip"][clip] \
            if scope == "within" else \
            race5["cross_clip_pooled"]["per_test_clip"][clip]
        return {str(h): per["mse_by_method_horizon"]
                ["nonlinear_latent"][str(h)] for h in HORIZONS}

    results = {}
    # (a) within-clip, all variants (main + ablations, same budget)
    within = {v: {} for v in VARIANTS}
    within_tables = {}
    for variant in VARIANTS:
        for clip in CLIPS:
            series, meta = series_by_clip[clip]
            model, fit_s = _train_variant(variant, [series],
                                          [splits[clip]])
            ev = evaluate(model, series, splits[clip])
            within[variant][clip] = {
                "evaluation": ev,
                "parameters": model.parameter_counts(),
                "train_losses": model.train_losses_,
                "decoder_train_mse": model.decoder_train_mse_,
                "fit_seconds": fit_s, "split": splits[clip], **meta}
            if variant == "jepa":
                table = dict(baselines[clip])
                table["race5_nonlinear_latent"] = \
                    race5_table("within", clip)
                table["jepa"] = {str(h): ev["per_horizon"][str(h)]
                                 ["decoded_mse"] for h in HORIZONS}
                within_tables[clip] = table
                within[variant][clip]["mse_by_method_horizon"] = table
            print(variant, clip,
                  {str(h): (round(ev["per_horizon"][str(h)]
                                  ["decoded_mse"], 4)
                            if ev["per_horizon"][str(h)]["decoded_mse"]
                            is not None else None) for h in HORIZONS},
                  "rank", round(ev["context_z_test_frames"]
                                ["effective_rank"], 2),
                  "meanstd", round(ev["context_z_test_frames"]
                                   ["mean_std"], 3))

    # (b) pooled cross-clip: first half sorted train, second half test
    half = len(CLIPS) // 2
    train_clips, test_clips = CLIPS[:half], CLIPS[half:]
    train_series = [series_by_clip[c][0] for c in train_clips]
    train_splits = [splits[c] for c in train_clips]
    pooled = {v: {} for v in VARIANTS}
    pooled_meta, cross_tables = {}, {}
    for variant in VARIANTS:
        model, fit_s = _train_variant(variant, train_series,
                                      train_splits)
        pooled_meta[variant] = {
            "parameters": model.parameter_counts(),
            "train_losses": model.train_losses_,
            "decoder_train_mse": model.decoder_train_mse_,
            "fit_seconds": fit_s}
        for clip in test_clips:
            series, meta = series_by_clip[clip]
            ev = evaluate(model, series, splits[clip])
            pooled[variant][clip] = {"evaluation": ev,
                                     "split": splits[clip], **meta}
            if variant == "jepa":
                table = dict(baselines[clip])
                table["race5_nonlinear_latent"] = \
                    race5_table("cross", clip)
                table["jepa"] = {str(h): ev["per_horizon"][str(h)]
                                 ["decoded_mse"] for h in HORIZONS}
                cross_tables[clip] = table
                pooled[variant][clip]["mse_by_method_horizon"] = table
            print("pooled", variant, "->", clip,
                  {str(h): (round(ev["per_horizon"][str(h)]
                                  ["decoded_mse"], 4)
                            if ev["per_horizon"][str(h)]["decoded_mse"]
                            is not None else None) for h in HORIZONS})

    return {
        "protocol_sha256": PROTOCOL_SHA,
        "evidence_class": "EXPERIMENTAL EVIDENCE (exact assets/settings)",
        "architecture": "JEPA: context encoder 42->64 tanh->16, "
                        "predictor [z_ctx, horizon one-hot] 20->64 "
                        "tanh->16, EMA target encoder decay 0.996 "
                        "stop-grad, joint-group masking p=0.30, loss "
                        "latent MSE + 1.0 variance hinge + 0.04 "
                        "covariance on z_ctx; no decoder in training; "
                        "ridge decoder (lambda 1.0) fit train-split "
                        "only for decoded-MSE reporting",
        "training": {"epochs": EPOCHS, "batch": BATCH,
                     "optimizer": "minibatch Adam lr=0.003 "
                                  "betas=(0.9,0.999) eps=1e-8",
                     "seed": SEED, "ema_decay": EMA_DECAY,
                     "mask_prob_per_joint_group": MASK_PROB,
                     "var_coeff": VAR_COEFF, "cov_coeff": COV_COEFF,
                     "horizons": list(HORIZONS),
                     "weight_decay": "none", "grad_clip": "none",
                     "validation_or_early_stopping": "none"},
        "anti_collapse_bar": {"effective_rank_gt": RANK_BAR,
                              "mean_std_gt": STD_BAR,
                              "applied_to": "context z, test frames"},
        "baseline_parameters": {"persistence": 0, "linear": 0,
                                "ridge_direct_h_per_horizon_per_clip": 2},
        "within_clip": {
            "per_variant_per_clip": within,
            "summary_jepa_vs_baselines": summarise(within_tables),
            "ablation_summary": {v: _ablation_summary(within[v])
                                 for v in VARIANTS}},
        "cross_clip_pooled": {
            "train_clips": train_clips, "test_clips": test_clips,
            "per_variant": pooled_meta,
            "per_variant_per_test_clip": pooled,
            "summary_jepa_vs_baselines": summarise(cross_tables),
            "ablation_summary": {v: _ablation_summary(pooled[v])
                                 for v in VARIANTS},
            "asymmetry": "ridge_direct_h baseline is per-test-clip "
                         "fitted; JEPA model is pooled-train fitted"},
        "bound": "10 existing CMU clips, action identity unverified, "
                 "chronological 60/40 split, hips-relative file units, "
                 "30fps sampled; BVH is solved mocap, not perception; "
                 "no tuning after scoring; negative results kept",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="examples/race6/jepa.json")
    args = ap.parse_args()
    results = run_experiment()
    path = ROOT / args.out
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", path,
          hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
