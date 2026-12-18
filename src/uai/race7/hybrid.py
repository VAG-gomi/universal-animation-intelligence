"""Race-7 part A: JEPA short-horizon residual hybrid (direct + latent).

Protocol docs/RACE7_PROTOCOL.md sha256
8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85
pre-registered before scoring; no tuning after scoring; failures kept.

Same 10 CMU clips, hips-relative 42-dim, chronological 60/40 split,
horizons {1,4,8,15}, eval origins as race-5/6. JEPA architecture,
training budget and seed 7 exactly as race-6C: this module reuses
``uai.race6.jepa.JEPA`` unchanged (retrained deterministically per
clip within-clip, once on pooled train clips for the secondary
cross-clip scope) and ``uai.race5.latent.load_series`` /
``baseline_table``. No new JEPA hyper-parameters.

Arms, all fit on the TRAIN split only (protocol section A):
1. ridge_direct_h: race-4/5/6 per-horizon direct ridge (a, b).
2. jepa_decoded: race-6C ridge decoder on the predicted latent.
3. hybrid_blend: direct + w_h * (jepa_decoded - direct), scalar w_h
   per horizon by least squares on train origins, clipped to [0, 1]
   (1 learned parameter per horizon).
4. hybrid_residual_ridge: direct + R_h([z_ctx, z_pred - z_ctx, 1]),
   ridge lambda = 10.0 fixed by protocol, fit to the train residual
   (x_{t+h} - direct) per horizon. Input 33 dims -> 42 outputs =
   1386 learned parameters per horizon.
5. Controls: persistence, linear; shuffled-latent residual control
   (feature rows permuted on train fit AND test apply, seed 11).

Implementation choices fixed before scoring where the protocol is
silent (documented here, not tuned):
- Train origins for the hybrid fits are t in [3, split - h) per clip,
  i.e. exactly the origins ``ridge_direct_fit`` fits on, so the
  target x_{t+h} is always inside the train split. Pooled scope
  concatenates these origins over the pooled train clips; the direct
  predictions inside the pooled train fit use each train clip's own
  (a, b), and direct at pooled test time is per test clip as in
  race-6 (labelled asymmetry). Hybrid weights / residual ridge in
  pooled scope are fit on pooled train clips only.
- z_ctx is the context encoder on the UNMASKED x_t (as at race-6
  eval); z_pred is the JEPA predictor output for horizon h.
- Blend weight: w = <truth-direct, jepa-direct> / ||jepa-direct||^2
  over all train origins and dims, then clipped to [0, 1]; if the
  denominator is 0, w = 0. Both raw and clipped w are reported.
- Residual ridge bias column (the constant 1) is unpenalised,
  following the race-6 ridge-decoder convention; all other columns
  are penalised with lambda = 10.0.
- Shuffled-latent control: the whole 33-dim feature row
  [z_ctx, z_pred-z_ctx, 1] is permuted as a unit (the constant
  column is invariant). One rng stream, seed 11, for the whole run:
  draws in fixed order -- within-clip first (clips in CLIPS order,
  horizons ascending; per horizon the train permutation then the
  test permutation), then pooled (horizons ascending; per horizon
  the pooled-train permutation, then one test permutation per test
  clip in test-clip order). Permutations are drawn even when a
  horizon has no test origins, so the stream order is fixed.
- Hybrid fits use in-sample train predictions (JEPA, decoder and
  direct were all fit on the same train split); this is what the
  protocol specifies ("fit on train origins") and is a stated bound.
- Bars are applied per hybrid arm separately (no post-hoc arm
  promotion): short-horizon requires mean MSE at h=1 AND h=4 <=
  ridge_direct_h mean (within-clip primary); long-horizon retention
  requires h=8 AND h=15 mean <= ridge_direct_h. Pooled numbers are
  secondary/descriptive against the same comparison.
Pure NumPy float64, CPU (JEPA training reused from race-6).
"""
from __future__ import annotations
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np
from ..race3.core import ridge_direct_fit
from ..race5.latent import CLIPS, baseline_table, load_series
from ..race6.jepa import HORIZONS, JEPA

ROOT = Path.home() / "workspace/uai"
PROTOCOL_SHA = ("8641ec0c20a4ca5588241ed987e45a217a0e10b23dc188233"
                "64583b99e3b6e85")
RESIDUAL_LAM = 10.0
SHUFFLE_SEED = 11
LATENT_DIM, INPUT_DIM = 16, 42
FEATURE_DIM = 2 * LATENT_DIM + 1  # 33
ARMS = ("persistence", "linear", "ridge_direct_h", "jepa_decoded",
        "hybrid_blend", "hybrid_residual_ridge",
        "shuffled_latent_residual")
HYBRID_ARMS = ("hybrid_blend", "hybrid_residual_ridge")


def train_origins(split, h):
    """Origins the hybrid fits use: same set ridge_direct_fit fits on."""
    return list(range(3, split - h))


def eval_origins(series_len, split, h):
    """Race-5/6 eval origins."""
    return list(range(max(split, 4), series_len - h))


def direct_predict(series, origins, h, a, b):
    """ridge_direct_h prediction x_t + a*(h*v_t) + b*a_prev."""
    series = np.asarray(series, dtype=float)
    origins = list(origins)
    if not origins:
        return np.empty((0, series.shape[1]))
    x = series[origins]
    v = x - series[[t - 1 for t in origins]]
    a_prev = v - (series[[t - 1 for t in origins]]
                  - series[[t - 2 for t in origins]])
    return x + a * (h * v) + b * a_prev


def residual_features(z_ctx, z_pred):
    """[z_ctx, z_pred - z_ctx, 1]: (N, 16) x2 -> (N, 33)."""
    z_ctx = np.atleast_2d(np.asarray(z_ctx, dtype=float))
    z_pred = np.atleast_2d(np.asarray(z_pred, dtype=float))
    return np.concatenate([z_ctx, z_pred - z_ctx,
                           np.ones((len(z_ctx), 1))], axis=1)


def blend_weight(direct, jepa, truth):
    """Least-squares w for direct + w*(jepa-direct), clipped [0,1].

    Returns (w_raw, w_clipped); w_raw is None if the denominator is 0
    (then w_clipped = 0.0)."""
    d = np.asarray(jepa, dtype=float) - np.asarray(direct, dtype=float)
    r = np.asarray(truth, dtype=float) - np.asarray(direct, dtype=float)
    denom = float(np.sum(d * d))
    if denom == 0.0:
        return None, 0.0
    w_raw = float(np.sum(r * d) / denom)
    return w_raw, float(min(1.0, max(0.0, w_raw)))


def fit_residual_ridge(features, residual, lam=RESIDUAL_LAM):
    """Ridge (N,33)->(N,42), bias column unpenalised (race-6 decoder
    convention). Returns W of shape (33, 42) = 1386 parameters."""
    F = np.atleast_2d(np.asarray(features, dtype=float))
    Y = np.atleast_2d(np.asarray(residual, dtype=float))
    pen = lam * np.eye(F.shape[1])
    pen[-1, -1] = 0.0
    return np.linalg.solve(F.T @ F + pen, F.T @ Y)


def mse(pred, truth):
    pred = np.asarray(pred, dtype=float)
    truth = np.asarray(truth, dtype=float)
    if len(truth) == 0:
        return None
    return float(np.mean((pred - truth) ** 2))


def collect_predictions(model, series, origins, h, a, b):
    """Direct / JEPA-decoded predictions, truth and residual features
    at the given origins. Context unmasked, as race-6 eval."""
    series = np.asarray(series, dtype=float)
    origins = list(origins)
    if not origins:
        empty = np.empty((0, series.shape[1]))
        return {"direct": empty, "jepa": empty.copy(),
                "truth": empty.copy(),
                "features": np.empty((0, FEATURE_DIM)),
                "n_origins": 0}
    z_ctx = model.encode(series[origins])
    z_pred = model.predict_latent(series[origins], h)
    return {"direct": direct_predict(series, origins, h, a, b),
            "jepa": model.decode(z_pred),
            "truth": series[[t + h for t in origins]],
            "features": residual_features(z_ctx, z_pred),
            "n_origins": len(origins)}


def _concat_predictions(pred_list):
    keys = ("direct", "jepa", "truth", "features")
    out = {k: np.concatenate([p[k] for p in pred_list], axis=0)
           for k in keys}
    out["n_origins"] = int(sum(p["n_origins"] for p in pred_list))
    return out


def fit_hybrid(train_pred, rng_shuffle):
    """Fit blend w, residual ridge and shuffled-latent control on
    train predictions. Draws the shuffled TRAIN permutation from
    rng_shuffle (seed-11 stream; see module docstring for order)."""
    w_raw, w = blend_weight(train_pred["direct"], train_pred["jepa"],
                            train_pred["truth"])
    residual = train_pred["truth"] - train_pred["direct"]
    W = fit_residual_ridge(train_pred["features"], residual)
    perm = rng_shuffle.permutation(len(train_pred["features"]))
    W_shuf = fit_residual_ridge(train_pred["features"][perm], residual)
    return {"w_raw": w_raw, "w_clipped": w,
            "residual_W": W, "shuffled_W": W_shuf,
            "n_train_origins": train_pred["n_origins"]}


def apply_hybrid(fit, pred, rng_shuffle):
    """MSE per hybrid/control arm at test predictions. Draws the
    shuffled TEST permutation from rng_shuffle even when there are
    no test origins (fixed stream order)."""
    perm = rng_shuffle.permutation(len(pred["features"]))
    direct, truth = pred["direct"], pred["truth"]
    blend = direct + fit["w_clipped"] * (pred["jepa"] - direct)
    resid = direct + pred["features"] @ fit["residual_W"]
    shuf = direct + pred["features"][perm] @ fit["shuffled_W"]
    return {"hybrid_blend": mse(blend, truth),
            "hybrid_residual_ridge": mse(resid, truth),
            "shuffled_latent_residual": mse(shuf, truth)}


def evaluate_within_clip(model, series, split, rng_shuffle,
                         horizons=HORIZONS):
    """All arms for one clip: hybrid fit on this clip's train origins,
    evaluated at race-5/6 eval origins. Returns (table, detail) where
    table is method -> {str(h): mse-or-None}."""
    baselines = baseline_table(series, split, horizons=horizons)
    table = {arm: {} for arm in ARMS}
    detail = {}
    for h in horizons:
        a, b = ridge_direct_fit(series, split, h)
        train_pred = collect_predictions(
            model, series, train_origins(split, h), h, a, b)
        test_pred = collect_predictions(
            model, series, eval_origins(len(series), split, h), h, a, b)
        fit = fit_hybrid(train_pred, rng_shuffle)
        hybrid_mse = apply_hybrid(fit, test_pred, rng_shuffle)
        for arm in ("persistence", "linear", "ridge_direct_h"):
            table[arm][str(h)] = baselines[arm][str(h)]
        table["jepa_decoded"][str(h)] = mse(test_pred["jepa"],
                                            test_pred["truth"])
        for arm, val in hybrid_mse.items():
            table[arm][str(h)] = val
        detail[str(h)] = {
            "w_raw": fit["w_raw"], "w_clipped": fit["w_clipped"],
            "direct_a": a, "direct_b": b,
            "n_train_origins": fit["n_train_origins"],
            "n_test_origins": test_pred["n_origins"],
            "residual_W_frobenius_norm": float(
                np.linalg.norm(fit["residual_W"])),
            "shuffled_W_frobenius_norm": float(
                np.linalg.norm(fit["shuffled_W"])),
            "train_mse": {
                "ridge_direct_h": mse(train_pred["direct"],
                                      train_pred["truth"]),
                "jepa_decoded": mse(train_pred["jepa"],
                                    train_pred["truth"]),
                "hybrid_blend": mse(
                    train_pred["direct"] + fit["w_clipped"]
                    * (train_pred["jepa"] - train_pred["direct"]),
                    train_pred["truth"]),
                "hybrid_residual_ridge": mse(
                    train_pred["direct"]
                    + train_pred["features"] @ fit["residual_W"],
                    train_pred["truth"])}}
    return table, detail


def parameter_counts(jepa_counts):
    """Exact learned/stored parameter counts per arm.

    JEPA (shared across horizons): context encoder 3792 trainable,
    predictor 2384 trainable, EMA target encoder 3792
    non-trainable, ridge decoder 714, standardisation 42+42 stored.
    Direct: 2 per horizon. Blend adds 1 per horizon; residual ridge
    adds 33*42 = 1386 per horizon (shuffled control identical)."""
    shared = (jepa_counts["context_encoder_trainable"]
              + jepa_counts["predictor_trainable"]
              + jepa_counts["ema_target_encoder_non_trainable"]
              + jepa_counts["ridge_decoder_separate"]
              + jepa_counts["standardisation_mean"]
              + jepa_counts["standardisation_std"])
    n_h = len(HORIZONS)
    return {
        "persistence": {"learned_per_horizon": 0, "total_stored": 0},
        "linear": {"learned_per_horizon": 0, "total_stored": 0},
        "ridge_direct_h": {"learned_per_horizon": 2,
                           "total_stored_all_horizons": 2 * n_h},
        "jepa_decoded": {
            "jepa": jepa_counts,
            "shared_across_horizons_total_stored": shared},
        "hybrid_blend": {
            "learned_per_horizon_incremental": 3,
            "detail": "direct 2 + blend w 1 per horizon, plus shared "
                      "JEPA/decoder/standardisation",
            "total_stored_all_horizons": shared + 3 * n_h},
        "hybrid_residual_ridge": {
            "learned_per_horizon_incremental": 2 + FEATURE_DIM * INPUT_DIM,
            "detail": "direct 2 + residual ridge 33*42=1386 per "
                      "horizon, plus shared JEPA/decoder/"
                      "standardisation",
            "total_stored_all_horizons":
                shared + (2 + FEATURE_DIM * INPUT_DIM) * n_h},
        "shuffled_latent_residual": {
            "learned_per_horizon_incremental": 2 + FEATURE_DIM * INPUT_DIM,
            "detail": "control, identical count to "
                      "hybrid_residual_ridge",
            "total_stored_all_horizons":
                shared + (2 + FEATURE_DIM * INPUT_DIM) * n_h},
        "imported": 0}


def summarise(per_clip_tables, horizons=HORIZONS):
    """Mean MSE per arm/horizon, per-clip wins of each arm vs
    ridge_direct_h, best-method counts, denominators."""
    mean, wins, best = {}, {}, {}
    for arm in ARMS:
        mean[arm] = {}
        for h in horizons:
            vals = [t[arm][str(h)] for t in per_clip_tables.values()
                    if t[arm].get(str(h)) is not None]
            mean[arm][str(h)] = float(np.mean(vals)) if vals else None
    for arm in ARMS:
        if arm == "ridge_direct_h":
            continue
        wins[arm] = {}
        for h in horizons:
            pairs = [(t[arm][str(h)], t["ridge_direct_h"][str(h)])
                     for t in per_clip_tables.values()
                     if t[arm].get(str(h)) is not None
                     and t["ridge_direct_h"].get(str(h)) is not None]
            wins[arm][str(h)] = {
                "wins": int(sum(x < y for x, y in pairs)),
                "ties": int(sum(x == y for x, y in pairs)),
                "denominator": len(pairs)}
    for h in horizons:
        counts = {}
        for t in per_clip_tables.values():
            cand = [arm for arm in ARMS if t[arm].get(str(h)) is not None]
            if cand:
                winner = min(cand, key=lambda arm: t[arm][str(h)])
                counts[winner] = counts.get(winner, 0) + 1
        best[str(h)] = counts
    return {"mean_mse_by_method_horizon": mean,
            "wins_vs_ridge_direct_h": wins,
            "best_method_counts_per_horizon": best,
            "denominator_per_horizon": {
                str(h): int(sum(
                    t["ridge_direct_h"].get(str(h)) is not None
                    for t in per_clip_tables.values()))
                for h in horizons}}


def bars_verdict(summary):
    """Pre-registered bars, per hybrid arm separately. Short: mean
    h=1 AND h=4 <= ridge_direct_h mean. Long retention: h=8 AND
    h=15 mean <= ridge_direct_h mean. No arm promotion."""
    mean = summary["mean_mse_by_method_horizon"]
    direct = mean["ridge_direct_h"]
    out = {}
    for arm in HYBRID_ARMS:
        per_h = {str(h): bool(mean[arm][str(h)] is not None
                              and direct[str(h)] is not None
                              and mean[arm][str(h)] <= direct[str(h)])
                 for h in HORIZONS}
        out[arm] = {
            "mean_le_direct_per_horizon": per_h,
            "short_horizon_bar_h1_and_h4": bool(per_h["1"]
                                                and per_h["4"]),
            "long_horizon_retention_h8_and_h15": bool(per_h["8"]
                                                      and per_h["15"])}
    shuf, resid = mean["shuffled_latent_residual"], \
        mean["hybrid_residual_ridge"]
    out["shuffled_vs_residual"] = {
        str(h): {"shuffled_mean": shuf[str(h)],
                 "residual_mean": resid[str(h)],
                 "shuffled_le_residual": bool(
                     shuf[str(h)] is not None
                     and resid[str(h)] is not None
                     and shuf[str(h)] <= resid[str(h)])}
        for h in HORIZONS}
    return out


def run_experiment():
    protocol = ROOT / "docs/RACE7_PROTOCOL.md"
    assert hashlib.sha256(protocol.read_bytes()).hexdigest() \
        == PROTOCOL_SHA, "protocol hash mismatch"
    series_by_clip = {clip: load_series(clip) for clip in CLIPS}
    splits = {c: int(len(s) * 0.6)
              for c, (s, _) in series_by_clip.items()}
    rng_shuffle = np.random.default_rng(SHUFFLE_SEED)

    # (a) within-clip primary: JEPA retrained per clip, race-6C exact.
    within, within_tables = {}, {}
    jepa_counts = None
    for clip in CLIPS:
        series, meta = series_by_clip[clip]
        split = splits[clip]
        model = JEPA()
        t0 = time.perf_counter()
        model.fit([series], [split])
        model.fit_decoder([series], [split])
        fit_s = time.perf_counter() - t0
        jepa_counts = model.parameter_counts()
        table, detail = evaluate_within_clip(model, series, split,
                                             rng_shuffle)
        within_tables[clip] = table
        within[clip] = {
            "mse_by_method_horizon": table,
            "per_horizon_detail": detail,
            "jepa_parameters": jepa_counts,
            "jepa_train_losses": model.train_losses_,
            "decoder_train_mse": model.decoder_train_mse_,
            "fit_seconds": fit_s, "split": split, **meta}
        print("within", clip,
              {arm: {str(h): (round(table[arm][str(h)], 4)
                              if table[arm][str(h)] is not None
                              else None) for h in HORIZONS}
               for arm in ("ridge_direct_h", "jepa_decoded",
                           "hybrid_blend", "hybrid_residual_ridge",
                           "shuffled_latent_residual")},
              "w", {str(h): round(detail[str(h)]["w_clipped"], 4)
                    for h in HORIZONS})

    # (b) pooled cross-clip secondary: JEPA + hybrid fit on pooled
    # train clips only; direct per test clip as race-6 (labelled).
    half = len(CLIPS) // 2
    train_clips, test_clips = CLIPS[:half], CLIPS[half:]
    train_series = [series_by_clip[c][0] for c in train_clips]
    train_splits = [splits[c] for c in train_clips]
    pooled_model = JEPA()
    t0 = time.perf_counter()
    pooled_model.fit(train_series, train_splits)
    pooled_model.fit_decoder(train_series, train_splits)
    pooled_fit_s = time.perf_counter() - t0
    cross_tables = {c: {arm: {} for arm in ARMS} for c in test_clips}
    cross_detail = {c: {} for c in test_clips}
    pooled_hybrid_fit = {}
    for h in HORIZONS:
        train_pred = _concat_predictions([
            collect_predictions(
                pooled_model, series_by_clip[c][0],
                train_origins(splits[c], h), h,
                *ridge_direct_fit(series_by_clip[c][0], splits[c], h))
            for c in train_clips])
        fit = fit_hybrid(train_pred, rng_shuffle)
        pooled_hybrid_fit[str(h)] = {
            "w_raw": fit["w_raw"], "w_clipped": fit["w_clipped"],
            "n_train_origins_pooled": fit["n_train_origins"],
            "residual_W_frobenius_norm": float(
                np.linalg.norm(fit["residual_W"])),
            "shuffled_W_frobenius_norm": float(
                np.linalg.norm(fit["shuffled_W"]))}
        for clip in test_clips:
            series, _meta = series_by_clip[clip]
            split = splits[clip]
            a, b = ridge_direct_fit(series, split, h)
            test_pred = collect_predictions(
                pooled_model, series,
                eval_origins(len(series), split, h), h, a, b)
            baselines = baseline_table(series, split, horizons=(h,))
            for arm in ("persistence", "linear", "ridge_direct_h"):
                cross_tables[clip][arm][str(h)] = baselines[arm][str(h)]
            cross_tables[clip]["jepa_decoded"][str(h)] = mse(
                test_pred["jepa"], test_pred["truth"])
            for arm, val in apply_hybrid(fit, test_pred,
                                         rng_shuffle).items():
                cross_tables[clip][arm][str(h)] = val
            cross_detail[clip][str(h)] = {
                "direct_a_per_test_clip": a,
                "direct_b_per_test_clip": b,
                "n_test_origins": test_pred["n_origins"]}
        print("pooled h", h, "w",
              round(pooled_hybrid_fit[str(h)]["w_clipped"], 4),
              {c: {arm: (round(cross_tables[c][arm][str(h)], 4)
                         if cross_tables[c][arm][str(h)] is not None
                         else None)
                   for arm in ("ridge_direct_h", "hybrid_blend",
                               "hybrid_residual_ridge",
                               "shuffled_latent_residual")}
               for c in test_clips})
    cross = {clip: {"mse_by_method_horizon": cross_tables[clip],
                    "per_horizon_detail": cross_detail[clip],
                    "split": splits[clip], **series_by_clip[clip][1]}
             for clip in test_clips}
    within_summary = summarise(within_tables)
    cross_summary = summarise(cross_tables)
    return {
        "protocol_sha256": PROTOCOL_SHA,
        "evidence_class": "EXPERIMENTAL EVIDENCE (exact assets/settings)",
        "method": "JEPA exactly as race-6C (context encoder 42->64 "
                  "tanh->16, predictor [z_ctx, horizon one-hot] "
                  "20->64 tanh->16, EMA target decay 0.996, masking "
                  "p=0.30, Adam lr 0.003, epochs 800, batch 64, "
                  "seed 7, ridge decoder lambda 1.0 train-split "
                  "only), retrained deterministically; hybrid_blend "
                  "direct + w_h*(jepa_decoded-direct), w_h least "
                  "squares on train origins clipped [0,1]; "
                  "hybrid_residual_ridge direct + R_h([z_ctx, "
                  "z_pred-z_ctx, 1]), ridge lambda 10.0, bias "
                  "unpenalised; shuffled-latent residual control "
                  "feature rows permuted on train fit AND test "
                  "apply, seed 11 single stream (order in "
                  "hybrid.py docstring)",
        "hybrid_fit": {
            "train_origins": "t in [3, split-h) per clip (same set "
                             "ridge_direct_fit fits on; target "
                             "inside train split)",
            "eval_origins": "t in [max(split,4), T-h) as race-5/6",
            "residual_ridge_lambda": RESIDUAL_LAM,
            "residual_bias_penalised": False,
            "shuffle_seed": SHUFFLE_SEED,
            "in_sample_bound": "hybrid fit on in-sample train "
                               "predictions (JEPA/decoder/direct fit "
                               "on same train split), per protocol"},
        "parameter_counts": parameter_counts(jepa_counts),
        "within_clip": {
            "per_clip": within,
            "summary": within_summary,
            "bars": bars_verdict(within_summary)},
        "cross_clip_pooled": {
            "train_clips": train_clips, "test_clips": test_clips,
            "pooled_hybrid_fit_per_horizon": pooled_hybrid_fit,
            "jepa_parameters": pooled_model.parameter_counts(),
            "jepa_train_losses": pooled_model.train_losses_,
            "decoder_train_mse": pooled_model.decoder_train_mse_,
            "fit_seconds": pooled_fit_s,
            "per_test_clip": cross,
            "summary": cross_summary,
            "bars_secondary_descriptive": bars_verdict(cross_summary),
            "asymmetry": "ridge_direct_h is per-test-clip fitted; "
                         "JEPA and hybrid weights/residual are "
                         "pooled-train fitted"},
        "bound": "10 existing CMU clips, action identity unverified, "
                 "chronological 60/40 split, hips-relative file "
                 "units, 30fps sampled; BVH is solved mocap, not "
                 "perception; single JEPA seed (7); hybrid fit on "
                 "in-sample train predictions; no tuning after "
                 "scoring; negative results kept; no general/pro/"
                 "likeness claim",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="examples/race7/hybrid.json")
    args = ap.parse_args()
    results = run_experiment()
    path = ROOT / args.out
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", path,
          hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
