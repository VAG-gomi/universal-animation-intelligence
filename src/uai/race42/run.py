"""Race42: resolve race41 audit issues. Protocol RACE42_PROTOCOL.md
pre-registered (sha in results). Cumulative 4-frame target,
anti-shrink spacing loss, foreground weighting, rollout-aware
training, d=24 + LayerNorm, weakened locality bias, dimension
probe redesign (per-cell, loop-blocked, equal budget)."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race35.construction import warp_panel
from uai.race36.run import metrics
from uai.race41.run import cell_rgb, POS, G, T
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race42")
D, FIN, K = 24, 10, 4          # d_model, channels, chunk horizon
LAM_SPACING = 0.05
ANCHORS = [0, 15, 30, 45]
EPOCHS_A, EPOCHS_B, BS, LR = 6, 3, 32, 3e-3

_qy, _qx = np.mgrid[0:G, 0:G]
_q = np.stack([_qx.ravel(), _qy.ravel()], 1).astype(np.float64)
_k = np.concatenate([np.concatenate([_q, np.full((G*G, 1), t)], 1)
                     for t in range(T)])
BIAS = (-((_q[:, None, 0] - _k[None, :, 0]) ** 2 +
           (_q[:, None, 1] - _k[None, :, 1]) ** 2) / 72.0
        - 0.25 * (T - 1 - _k[None, :, 2])).astype(np.float32)


def init_params(seed=42, d=D, fin=FIN):
    rng = np.random.default_rng(seed)
    s = lambda a, b: rng.normal(0, np.sqrt(1.0 / a), (a, b))
    return {"We": s(fin, d).astype(np.float32),
            "be": np.zeros(d, np.float32),
            "Wq": s(d, d).astype(np.float32),
            "Wk": s(d, d).astype(np.float32),
            "Wv": s(d, d).astype(np.float32),
            "Wo": s(d, d).astype(np.float32),
            "lg": np.ones(d, np.float32), "lb": np.zeros(d, np.float32),
            "Wh": s(d, 2).astype(np.float32),   # NOT shrunk (audit)
            "bh": np.zeros(2, np.float32)}


def forward(p, X, bias=BIAS):
    """X (B,675,10) -> increment (B,225,2) scaled /8, cache."""
    d = p["We"].shape[1]
    E = X @ p["We"] + p["be"]
    El = E[:, -G*G:]
    Q, Kk, V = El @ p["Wq"], E @ p["Wk"], E @ p["Wv"]
    S = Q @ Kk.transpose(0, 2, 1) / np.sqrt(d) + bias
    S = S - S.max(-1, keepdims=True)
    A = np.exp(S); A /= A.sum(-1, keepdims=True)
    H = A @ V
    R = H @ p["Wo"] + El
    mu = R.mean(-1, keepdims=True)
    xc = R - mu
    var = (xc ** 2).mean(-1, keepdims=True)
    xhat = xc / np.sqrt(var + 1e-5)
    Rn = xhat * p["lg"] + p["lb"]
    Y = Rn @ p["Wh"] + p["bh"]
    return Y, (X, E, El, Q, Kk, V, A, H, R, xhat, var, Rn)


def loss_grads(p, X, Yt, W, bias=BIAS, lam=LAM_SPACING):
    """Weighted MSE + anti-shrink spacing loss. Yt/W: (B,225,2)/(B,225).
    Velocity = increment/4 (scaled units, ratio is scale-free)."""
    Y, (X_, E, El, Q, Kk, V, A, H, R, xhat, var, Rn) = forward(p, X, bias)
    B = X.shape[0]; d = p["We"].shape[1]
    diff = Y - Yt
    w2 = np.repeat(W[:, :, None], 2, axis=2)
    wsum = w2.sum()
    loss = float((w2 * diff ** 2).sum() / wsum)
    dY = 2 * w2 * diff / wsum
    # anti-shrink spacing term
    pv, tv = Y / K, Yt / K
    rp2 = (pv ** 2).mean(axis=(1, 2)) + 1e-12
    rt2 = (tv ** 2).mean(axis=(1, 2)) + 1e-12
    logr = 0.5 * (np.log(rp2) - np.log(rt2))
    loss += float(lam * (logr ** 2).mean())
    # d/dpv_i lam/B * logr^2 ; d logr/dpv_i = pv_i/(N*rp2)
    N = pv.shape[1] * pv.shape[2]
    dpv = (lam * 2 * logr / B)[:, None, None] * pv / (N * rp2[:, None, None])
    dY = dY + dpv / K
    g = {}
    g["Wh"] = Rn.reshape(-1, d).T @ dY.reshape(-1, 2)
    g["bh"] = dY.sum((0, 1))
    dRn = dY @ p["Wh"].T
    g["lg"] = (dRn * xhat).sum((0, 1))
    g["lb"] = dRn.sum((0, 1))
    dxhat = dRn * p["lg"]
    inv = 1.0 / np.sqrt(var + 1e-5)
    dvar = (dxhat * (R - R.mean(-1, keepdims=True))).sum(-1, keepdims=True) \
        * -0.5 * inv ** 3
    dxc = dxhat * inv + dvar * 2 * (R - R.mean(-1, keepdims=True)) / d
    dR = dxc - dxc.mean(-1, keepdims=True)
    g["Wo"] = H.reshape(-1, d).T @ dR.reshape(-1, d)
    dH = dR @ p["Wo"].T
    dEl = dR.copy()
    dA = dH @ V.transpose(0, 2, 1)
    dV = A.transpose(0, 2, 1) @ dH
    dS = A * (dA - (dA * A).sum(-1, keepdims=True)) / np.sqrt(d)
    dQ = dS @ Kk
    dK = dS.transpose(0, 2, 1) @ Q
    g["Wq"] = El.reshape(-1, d).T @ dQ.reshape(-1, d)
    g["Wk"] = E.reshape(-1, d).T @ dK.reshape(-1, d)
    g["Wv"] = E.reshape(-1, d).T @ dV.reshape(-1, d)
    dE = dK @ p["Wk"].T + dV @ p["Wv"].T
    dE[:, -G*G:] += dQ @ p["Wq"].T + dEl
    g["We"] = X_.reshape(-1, X_.shape[2]).T @ dE.reshape(-1, d)
    g["be"] = dE.sum((0, 1))
    return loss, g


def fg_weights(Yt):
    """Yt scaled increment /8 -> vel px/frame = Yt*8/K."""
    v = np.linalg.norm(Yt * 8.0 / K, axis=2)
    return (1.0 + 4.0 * v / (v + 0.25)).astype(np.float32)


def adam_train(p, X, Y, epochs, seed=42):
    m = {k: np.zeros_like(v) for k, v in p.items()}
    v = {k: np.zeros_like(v) for k, v in p.items()}
    rng = np.random.default_rng(seed); step = 0; losses = []
    W = fg_weights(Y)
    for ep in range(epochs):
        idx = rng.permutation(len(X)); tot = 0.0
        for i in range(0, len(X), BS):
            j = idx[i:i+BS]; step += 1
            loss, g = loss_grads(p, X[j], Y[j], W[j]); tot += loss * len(j)
            for k in p:
                m[k] = 0.9 * m[k] + 0.1 * g[k]
                v[k] = 0.999 * v[k] + 0.001 * g[k] ** 2
                mh = m[k] / (1 - 0.9 ** step)
                vh = v[k] / (1 - 0.999 ** step)
                p[k] -= LR * mh / (np.sqrt(vh) + 1e-8)
        losses.append(tot / len(X))
    return p, losses


# ---- torch implementation (protocol amendment, compute only) ----
def _torch_model(seed=42):
    import torch, torch.nn as nn
    torch.set_num_threads(2)
    torch.manual_seed(seed)
    init = init_params(seed)

    class M(nn.Module):
        def __init__(s):
            super().__init__()
            s.We = nn.Linear(FIN, D); s.Wq = nn.Linear(D, D, bias=False)
            s.Wk = nn.Linear(D, D, bias=False)
            s.Wv = nn.Linear(D, D, bias=False)
            s.Wo = nn.Linear(D, D, bias=False)
            s.ln = nn.LayerNorm(D); s.Wh = nn.Linear(D, 2)
            with torch.no_grad():
                for name in ("We", "Wq", "Wk", "Wv", "Wo", "Wh"):
                    getattr(s, name).weight.copy_(
                        torch.tensor(init[name].T.copy()))
                s.We.bias.zero_(); s.Wh.bias.zero_()
            s.register_buffer("bias", torch.tensor(BIAS))

        def forward(s, X):
            E = s.We(X); El = E[:, -G*G:]
            Q, Kk, V = s.Wq(El), s.Wk(E), s.Wv(E)
            A = torch.softmax(Q @ Kk.transpose(1, 2) / np.sqrt(D)
                              + s.bias, -1)
            R = s.Wo(A @ V) + El
            return s.Wh(s.ln(R))

        def predict_np(s, X):
            import torch as th
            with th.no_grad():
                return s(th.tensor(X)).numpy()
    return M()


def torch_train(model, X, Y, epochs, seed=42):
    import torch
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    rng = np.random.default_rng(seed); losses = []
    W = fg_weights(Y)
    Xt, Yt, Wt = torch.tensor(X), torch.tensor(Y), torch.tensor(W)
    for ep in range(epochs):
        idx = rng.permutation(len(X)); tot = 0.0
        for i in range(0, len(X), BS):
            j = torch.tensor(idx[i:i+BS])
            opt.zero_grad()
            pred = model(Xt[j])
            diff = pred - Yt[j]
            w2 = Wt[j].unsqueeze(2).repeat(1, 1, 2)
            loss = (w2 * diff ** 2).sum() / w2.sum()
            pv, tv = pred / K, Yt[j] / K
            logr = 0.5 * (torch.log((pv ** 2).mean((1, 2)) + 1e-12)
                          - torch.log((tv ** 2).mean((1, 2)) + 1e-12))
            loss = loss + LAM_SPACING * (logr ** 2).mean()
            loss.backward(); opt.step()
            tot += float(loss) * len(j)
        losses.append(tot / len(X))
    return model, losses


def smoothed_deltas(F):
    dl = np.zeros_like(F); dl[1:] = F[1:] - F[:-1]
    sm = np.stack([dl[max(0, i-2):i+1].mean(0) for i in range(len(F))])
    return dl, sm


def make_X(smd, cums, rgb):
    toks = []
    for t in range(T):
        toks.append(np.concatenate([smd[t] / 4, cums[t] / 8, rgb,
                                    POS, np.full((G*G, 1), t - (T-1))], 1))
    return np.concatenate(toks, 0).astype(np.float32)


def teacher_samples(cache, panels, loops, shuffle_time=False):
    Xs, Ys = [], []
    rng = np.random.default_rng(7)
    for n in loops:
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            _, sm = smoothed_deltas(F)
            rgb = cell_rgb(panels[n][a + 2])
            for t in range(3, 63 - K + 1):
                order = [t-3, t-2, t-1]
                if shuffle_time:
                    order = list(rng.permutation(order))
                Xs.append(make_X([sm[i] for i in order],
                                 [F[i] for i in order], rgb))
                inc = np.clip(F[t + K - 1] - F[t - 1], -24, 24)
                Ys.append((inc / 8).astype(np.float32))
    return np.stack(Xs), np.stack(Ys)


def rollout_collect(p, cache, panels, loops, shuffle_time=False):
    """Rollout-aware samples: own predicted cums as context,
    corrective target to true future cum. Train loops only."""
    Xs, Ys = [], []
    rng = np.random.default_rng(11)
    for n in loops:
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            _, sm = smoothed_deltas(F)
            rgb = cell_rgb(panels[n][a + 2])
            hist_s = [sm[0], sm[1], sm[2]]
            hist_c = [F[0], F[1], F[2]]
            cum = F[2].copy()
            for s in range(3, 63 - K + 1, K):
                order = [0, 1, 2]
                if shuffle_time:
                    order = list(rng.permutation(order))
                X = make_X([hist_s[i] for i in order],
                           [hist_c[i] for i in order], rgb)
                Xs.append(X)
                inc_true = np.clip(F[s + K - 1] - cum, -24, 24)
                Ys.append((inc_true / 8).astype(np.float32))
                y = p.predict_np(X[None])
                inc = np.clip(y[0] * 8, -24, 24)
                step = inc / K
                for j in range(1, K + 1):
                    c = cum + step * j
                    hist_c = hist_c[1:] + [c.copy()]
                    hist_s = hist_s[1:] + [step.copy()]
                cum = cum + inc
    return np.stack(Xs), np.stack(Ys)


def generate(p, cache, panels, held):
    F = cache[(held, 0)].reshape(63, -1, 2).astype(np.float64)
    _, sm = smoothed_deltas(F)
    rgb = cell_rgb(panels[held][2])
    hist_s = [sm[0], sm[1], sm[2]]
    hist_c = [F[0], F[1], F[2]]
    cum = F[2].copy(); flows = []
    for _ in range(60 // K):
        X = make_X(hist_s, hist_c, rgb)[None]
        y = p.predict_np(X)
        inc = np.clip(y[0] * 8, -24, 24)
        step = inc / K
        for j in range(1, K + 1):
            c = cum + step * j
            flows.append(c.copy())
            hist_c = hist_c[1:] + [c.copy()]
            hist_s = hist_s[1:] + [step.copy()]
        cum = cum + inc
    seed = panels[held][2]
    return np.stack([warp_panel(seed, f.reshape(G, G, 2), block=32)
                     for f in flows])


# ---- dimension probe redesign -------------------------------------
KEEP = {1: [0, 1, 9], 2: [0, 1, 7, 8], 3: [0, 1, 7, 8, 9],
        4: [0, 1, 4, 5, 6, 7, 8, 9], 5: list(range(10))}
BUDGET = 16


def per_cell_features(X):
    """X (N,675,10) -> dict D -> (N*225, BUDGET) equal-budget
    per-cell features (no pooling). Raw allowed channels across
    3 times + dl interactions, fixed seeded projection to 16."""
    N = len(X)
    cells = X.reshape(N, T, G*G, 10).transpose(0, 2, 1, 3)  # N,225,3,10
    out = {}
    for d, keep in KEEP.items():
        raw = cells[:, :, :, keep].reshape(N, G*G, -1)
        inter = []
        for k in keep:
            if k >= 2:
                inter.append((cells[:, :, :, 0] * cells[:, :, :, k])
                             .reshape(N, G*G, T))
        raw = np.concatenate([raw] + inter, 2) if inter else raw
        rng = np.random.default_rng(100 + d)
        proj = rng.normal(0, 1 / np.sqrt(raw.shape[2]),
                          (raw.shape[2], BUDGET)).astype(np.float32)
        out[d] = (raw @ proj).reshape(N * G*G, BUDGET)
    return out


def _ridge_r2(Ftr, Ytr, Fte, Yte, lam=1.0):
    mu, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
    A = np.concatenate([(Ftr - mu) / sd, np.ones((len(Ftr), 1))], 1)
    Bm = np.concatenate([(Fte - mu) / sd, np.ones((len(Fte), 1))], 1)
    W = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ Ytr)
    pred = Bm @ W
    ss = ((Yte - Yte.mean(0)) ** 2).sum()
    return float(1 - ((Yte - pred) ** 2).sum() / max(ss, 1e-12))


def identify_grouped(feat_by_loop, y_by_loop, frac=0.95):
    """Loop-blocked CV: each loop is test once. feat_by_loop:
    loop -> {D: (rows,BUDGET)}; y_by_loop: loop -> (rows,2)."""
    loops = list(feat_by_loop)
    r2 = {}
    for d in range(1, 6):
        scores = []
        for te in loops:
            Ftr = np.concatenate([feat_by_loop[l][d] for l in loops
                                  if l != te])
            Ytr = np.concatenate([y_by_loop[l] for l in loops if l != te])
            scores.append(_ridge_r2(Ftr, Ytr, feat_by_loop[te][d],
                                    y_by_loop[te]))
        r2[d] = round(float(np.mean(scores)), 4)
    best = max(r2.values())
    if best <= 0:
        return {"r2_by_dimension": r2, "identified_dimension": None,
                "rule": "UNKNOWN: no D explains >0 (loop-blocked, "
                        "per-cell, equal budget 16); no default"}
    identified = next(d for d in range(1, 6) if r2[d] >= frac * best)
    return {"r2_by_dimension": r2, "identified_dimension": identified,
            "rule": "smallest D within 95% of best loop-blocked "
                    "per-cell equal-budget R2; never squeeze below it"}


def synthetic_control(dim, seed=1):
    """Feature-level known-D control: target uses a coordinate
    group only available at >=dim. Groups nested like KEEP."""
    rng = np.random.default_rng(seed)
    groups = {1: [0], 2: [0, 1], 3: [0, 1, 2], 4: [0, 1, 2, 3],
              5: [0, 1, 2, 3, 4]}
    feat_by_loop, y_by_loop = {}, {}
    for li in range(5):
        n = 2000
        coords = rng.normal(0, 1, (n, 5))
        y = np.stack([coords[:, dim - 1],
                      0.5 * coords[:, dim - 1]], 1) \
            + rng.normal(0, 0.05, (n, 2))
        feat_by_loop[f"syn{li}"] = {}
        for d in range(1, 6):
            raw = np.concatenate(
                [coords[:, groups[d]],
                 rng.normal(0, 1, (n, 8))], 1)
            prng = np.random.default_rng(100 + d)
            proj = prng.normal(0, 1 / np.sqrt(raw.shape[1]),
                               (raw.shape[1], BUDGET))
            feat_by_loop[f"syn{li}"][d] = raw @ proj
        y_by_loop[f"syn{li}"] = y
    return identify_grouped(feat_by_loop, y_by_loop)


def dimension_real(cache, panels):
    feat_by_loop, y_by_loop = {}, {}
    for n in LOOPS:
        Xs, Ys = [], []
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            _, sm = smoothed_deltas(F)
            rgb = cell_rgb(panels[n][a + 2])
            for t in range(3, 63 - K + 1, 4):
                Xs.append(make_X([sm[t-3], sm[t-2], sm[t-1]],
                                 [F[t-3], F[t-2], F[t-1]], rgb))
                Ys.append(((F[t + K - 1] - F[t - 1]) / K).astype(np.float32))
        X, Y = np.stack(Xs), np.stack(Ys)
        feat_by_loop[n] = per_cell_features(X)
        y_by_loop[n] = Y.reshape(-1, 2)
    return identify_grouped(feat_by_loop, y_by_loop)


def _train_task(task):
    held, arm = task
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k]
             for k in z.files}
    train_loops = [n for n in LOOPS if n != held]
    shuf = arm == "shuffled_time"
    X, Y = teacher_samples(cache, panels, train_loops, shuf)
    p = _torch_model(42)
    p, losses_a = torch_train(p, X, Y, EPOCHS_A)
    Xr, Yr = rollout_collect(p, cache, panels, train_loops, shuf)
    X2 = np.concatenate([X, Xr]); Y2 = np.concatenate([Y, Yr])
    p, losses_b = torch_train(p, X2, Y2, EPOCHS_B, seed=43)
    import torch as _th
    _th.save(p.state_dict(),
             os.path.join(OUT, f"ckpt_{held}_{arm}.pt"))
    return held, arm, p, losses_a + losses_b, len(X), len(Xr)


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE42_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k]
             for k in z.files}
    dim = {"synthetic": {d: synthetic_control(d) for d in range(1, 6)},
           "real_motion": dimension_real(cache, panels),
           "method": "per-cell, loop-blocked CV, equal budget 16, "
                     "UNKNOWN if best R2<=0"}
    json.dump(dim, open(os.path.join(OUT, "dimension_id.json"), "w"),
              indent=1)
    print("dimension", json.dumps(dim), flush=True)
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "fixes": ["cumulative_K4_target", "anti_shrink_spacing_loss",
                     "foreground_weighting", "rollout_aware_phaseB",
                     "d24_layernorm_head_unshrunk_bias_weakened",
                     "dimension_probe_redesign"],
           "d_model": D, "lam_spacing": LAM_SPACING,
           "epochs": [EPOCHS_A, EPOCHS_B],
           "external_intelligence_in_loop": False,
           "observers_law": "identity/anatomy step1+2 report only",
           "race41_reference": {"mae": 25.686, "spacing_ratio": 0.165,
                                "spacing_corr": -0.092},
           "dimension": dim, "folds": {}}
    tasks = [(h, a) for h in LOOPS for a in ("main", "shuffled_time")]
    trained = {}
    for task in tasks:
        h, a, p, l, nx, nr = _train_task(task)
        trained[(h, a)] = (p, l, nx, nr)
        print("trained", h, a, [round(l[0], 5), round(l[-1], 5)],
              flush=True)
    idle = None
    for held in LOOPS:
        p, losses, nx, nr = trained[(held, "main")]
        ps, losses_s, _, _ = trained[(held, "shuffled_time")]
        seed, actual = panels[held][2], panels[held][3:63]
        F = cache[(held, 0)]
        oracle = np.stack([warp_panel(seed, F[t], block=32)
                           for t in range(3, 63)])
        arms = {"main": generate(p, cache, panels, held),
                "shuffled_time": generate(ps, cache, panels, held),
                "oracle_cum": oracle,
                "copy": np.repeat(seed[None], 60, 0)}
        fold = {a: metrics(g, actual) for a, g in arms.items()}
        fold["train_loss"] = {
            "main": [round(losses[0], 5), round(losses[-1], 5)],
            "shuffled_time": [round(losses_s[0], 5),
                              round(losses_s[-1], 5)],
            "n_teacher": nx, "n_rollout": nr}
        res["folds"][held] = fold
        print(held, json.dumps(fold), flush=True)
        if held == "idle":
            idle = (actual, arms["main"], arms["copy"])
    res["mean"] = {a: {k: round(float(np.mean(
        [res["folds"][h][a][k] for h in LOOPS
         if res["folds"][h][a][k] is not None])), 4)
        for k in ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                  "boundary16_median")}
        for a in ("main", "shuffled_time", "oracle_cum", "copy")}
    m = res["mean"]["main"]
    syn_ok = all(dim["synthetic"][d]["identified_dimension"] == d
                 for d in range(1, 6))
    res["bars"] = {
        "B1_mae_lt_copy": m["mae_vs_actual"] <
            res["mean"]["copy"]["mae_vs_actual"],
        "B2_ratio_0.3_1.5": 0.3 <= m["spacing_ratio"] <= 1.5,
        "B3_corr_gt_0.3": (m["spacing_corr"] or 0) > 0.3,
        "B4_mae_lt_shuffled": m["mae_vs_actual"] <
            res["mean"]["shuffled_time"]["mae_vs_actual"],
        "B5_dimension_synthetic_5of5": bool(syn_ok),
        "B6_ratio_gt_race41": m["spacing_ratio"] > 0.165}
    res["step3_pass"] = bool(res["bars"]["B1_mae_lt_copy"] and
        res["bars"]["B2_ratio_0.3_1.5"] and res["bars"]["B3_corr_gt_0.3"])
    actual, gen, copy = idle
    vid = np.concatenate([actual,
                          np.clip(np.round(gen), 0, 255).astype(np.uint8),
                          copy], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1440x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_main_vs_copy_idle_loco.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30]).save(os.path.join(OUT, "mid.png"))
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"
    res["likeness"] = "UNKNOWN owner eyes"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean": res["mean"], "bars": res["bars"],
                      "step3_pass": res["step3_pass"]}, indent=1))


if __name__ == "__main__":
    main()
