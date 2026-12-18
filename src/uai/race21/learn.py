"""Race21 learning, machine-only. Owner 100% PASS on 5 avatar loops
unlocks video learning for actual animation.

Law kept: learn ONLY from representations of actual loops (eye S_t +
displacement measurements stored in race20 .uai st.json). No external
intelligence, no image model, no own-output training: replica pixels
are never training targets; generated panels are never fed back.
Seed panel for generation is the declared representation panel0
reconstruction, warped by predicted region-centroid displacement --
codec/measurement bound, not semantic drawing/acting.
"""
import json, os, zipfile
import numpy as np
from ..race11.eye import REGIONS, region_masks, centroid
from ..race19.video import learning_unlocked, VERDICT_FIELDS

LOOPS = ["idle", "making_something", "milestone_level_up",
         "waking", "working"]
FIELDS = VERDICT_FIELDS

def owner_verdict(loop):
    return {"provenance": f"actual_avatar_{loop}",
            "judge": "owner_actual_eyes",
            "owner_words": "100% pass",
            "date": "2026-12-17",
            "fields": {f: "PASS" for f in FIELDS},
            "learning_unlocked": True,
            "scope": "video learning for actual animation; "
                     "codec-measurement bound kept"}

def require_unlocked(verdicts):
    for v in verdicts.values():
        if not learning_unlocked(v):
            raise PermissionError("LEARNING LOCKED: owner PASS all "
                                 "fields required first")
    return True

def load_representation(uai_path):
    """Eye measurements only -- the training material."""
    with zipfile.ZipFile(uai_path) as z:
        st = json.loads(z.read("st.json"))
        man = json.loads(z.read("manifest.json"))
    return st, man

def features(st):
    """(n,19) panel features + (n-1,) spacing from stored eye S_t."""
    rows, last = [], {}
    for p in st["panels"]:
        r = []
        for name in REGIONS:
            reg = p["regions"][name]
            c = reg["centroid_norm"] or last.get(name, [0.5, 0.5])
            last[name] = c
            r += [c[0], c[1], reg["frac"]]
        r += [x / 255.0 for x in p["mean_rgb"]] + [p["edge_frac"]]
        rows.append(r)
    spacing = np.array(st["displacement"]
                       ["spacing_mae_per_transition"], float)
    return np.array(rows, float), spacing

def _design(X, S, mu=None):
    """Predict delta x_{t+1} and spacing_{t+1} from state at t.
    Inputs: centred x_t, delta_t, delta_{t-1}, spacing_t (scaled)."""
    d = np.diff(X, axis=0)
    mu = X.mean(0) if mu is None else mu
    A, Y = [], []
    for t in range(2, len(X) - 1):
        A.append(np.concatenate([X[t] - mu, d[t - 1], d[t - 2],
                                 [S[t - 1] / 10.0, 1.0]]))
        Y.append(np.concatenate([d[t], [S[t] / 10.0]]))
    return np.array(A), np.array(Y), mu

def fit_grammar(train):
    """Ridge displacement/timing grammar. train: {loop:(X,S)}."""
    mu = np.vstack([X for X, _ in train.values()]).mean(0)
    As, Ys = [], []
    for X, S in train.values():
        A, Y, _ = _design(X, S, mu); As.append(A); Ys.append(Y)
    A, Y = np.vstack(As), np.vstack(Ys)
    lam = 1.0
    W = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ Y)
    return {"W": W, "mu": mu, "n_train_transitions": int(len(A)),
            "params": int(W.size), "lambda": lam}

def rollout(model, X, S, start, horizon):
    """Autoregressive predicted panels start+1..start+horizon."""
    W, mu = model["W"], model["mu"]
    hist = [X[start - 1].copy(), X[start].copy()]
    sp = [S[start - 2], S[start - 1]]
    out, sp_out = [], []
    for _ in range(horizon):
        d1 = hist[-1] - hist[-2]
        d0 = hist[-2] - (hist[-3] if len(hist) > 2 else hist[-2])
        a = np.concatenate([hist[-1] - mu, d1, d0,
                            [sp[-1] / 10.0, 1.0]])
        y = a @ W
        nxt = hist[-1] + y[:-1]
        hist.append(nxt); sp.append(max(y[-1], 0.0) * 10.0)
        out.append(nxt); sp_out.append(sp[-1])
    return np.array(out), np.array(sp_out)

def secondary_lags(train):
    """Lag of hair/blush/skirt centroid speed vs cardigan (body)
    speed, pooled over train loops. Positive lag = secondary later."""
    idx = {n: i * 3 for i, n in enumerate(REGIONS)}
    out = {}
    for sec in ("hair", "blush", "skirt"):
        best = None
        for lag in range(-10, 11):
            xs, ys = [], []
            for X, _ in train.values():
                body = np.linalg.norm(np.diff(
                    X[:, idx["cardigan"]:idx["cardigan"] + 2], axis=0),
                    axis=1)
                s = np.linalg.norm(np.diff(
                    X[:, idx[sec]:idx[sec] + 2], axis=0), axis=1)
                if lag >= 0:
                    xs += list(body[:len(body) - lag] if lag else body)
                    ys += list(s[lag:])
                else:
                    xs += list(body[-lag:]); ys += list(s[:len(s) + lag])
            if np.std(xs) > 1e-9 and np.std(ys) > 1e-9:
                r = float(np.corrcoef(xs, ys)[0, 1])
                if best is None or abs(r) > abs(best[1]):
                    best = (lag, r)
        out[sec] = {"best_lag_panels": best[0],
                    "r": round(best[1], 4),
                    "claimed": bool(abs(best[1]) >= 0.3)}
    return out

def timing_grammar(train):
    sp = np.concatenate([S for _, S in train.values()])
    holds = float((sp < 0.35).mean())
    return {"median_spacing": round(float(np.median(sp)), 4),
            "mean_spacing": round(float(sp.mean()), 4),
            "hold_frac": round(holds, 4),
            "spacing_p10_p90": [round(float(np.percentile(sp, 10)), 4),
                                round(float(np.percentile(sp, 90)), 4)]}

def warp_panel(seed, disp_px, centroids_px, sigma=90.0):
    """Gaussian displacement field from predicted region movement.
    Thought verifier adjusts strength outside; this is mathematics."""
    h, w = seed.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fx = np.zeros((h, w), np.float32); fy = np.zeros((h, w), np.float32)
    wsum = np.zeros((h, w), np.float32)
    for (cx, cy), (dx, dy) in zip(centroids_px, disp_px):
        g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2)
                   / (2 * sigma ** 2)).astype(np.float32)
        fx += g * dx; fy += g * dy; wsum += g
    scale = np.minimum(wsum, 1.0)
    fx = fx / np.maximum(wsum, 1e-6) * scale
    fy = fy / np.maximum(wsum, 1e-6) * scale
    # inverse warp: sample seed at (x-dx, y-dy), bilinear, edge clamp
    sx = np.clip(xx - fx, 0, w - 1.001); sy = np.clip(yy - fy, 0, h - 1.001)
    x0, y0 = sx.astype(int), sy.astype(int)
    ax, ay = (sx - x0)[..., None], (sy - y0)[..., None]
    img = seed.astype(np.float32)
    return ((img[y0, x0] * (1 - ax) + img[y0, x0 + 1] * ax) * (1 - ay)
            + (img[y0 + 1, x0] * (1 - ax)
               + img[y0 + 1, x0 + 1] * ax) * ay)

def measure_centroids(panel):
    h, w = panel.shape[:2]; out = {}
    masks = region_masks(panel)
    for name in REGIONS:
        c, _ = centroid(masks[name])
        out[name] = [c[0] / w, c[1] / h] if c else None
    return out

def generate_sequence(seed, pred_X, base_X0, thought_rounds=3):
    """Machine thought: doubt = centroid mismatch of generated vs
    predicted targets; direction = per-region gain; mathematics =
    warp; verifier = re-measure centroids, keep best gain."""
    h, w = seed.shape[:2]
    cents0 = [[base_X0[i * 3] * w, base_X0[i * 3 + 1] * h]
              for i in range(len(REGIONS))]
    panels, log = [], []
    for t in range(len(pred_X)):
        disp = [[(pred_X[t][i * 3] - base_X0[i * 3]) * w,
                 (pred_X[t][i * 3 + 1] - base_X0[i * 3 + 1]) * h]
                for i in range(len(REGIONS))]
        best = None
        for gain in (0.7, 1.0, 1.4)[:thought_rounds]:
            cand = warp_panel(seed, np.array(disp) * gain, cents0)
            meas = measure_centroids(cand)
            err = []
            for i, name in enumerate(REGIONS):
                if meas[name]:
                    err.append(abs(meas[name][0] - pred_X[t][i * 3])
                               + abs(meas[name][1]
                                     - pred_X[t][i * 3 + 1]))
            score = float(np.mean(err)) if err else 9.9
            if best is None or score < best[0]:
                best = (score, gain, cand)
        panels.append(best[2])
        log.append({"panel": t, "verifier_centroid_err": round(best[0], 5),
                    "gain_chosen": best[1]})
    return np.array(panels), log
