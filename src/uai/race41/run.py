"""Race41: AIGRIM-form attention over true 2D (x,y,t) tokens.
Protocol RACE41_PROTOCOL.md pre-registered; no tuning after scoring.
No 1D squeeze: 675 tokens/sample (15x15 cells x 3 times), continuous
delta-flow head, manual backprop (gradchecked in tests)."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race35.construction import warp_panel
from uai.race36.run import metrics
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race41")
G, T, D, FIN = 15, 3, 16, 10
ANCHORS = [0, 15, 30, 45]

# fixed 2D locality bias: queries latest cells, keys all (x,y,t)
_qy, _qx = np.mgrid[0:G, 0:G]
_q = np.stack([_qx.ravel(), _qy.ravel()], 1).astype(np.float64)
_k = np.concatenate([np.concatenate([_q, np.full((G*G, 1), t)], 1)
                     for t in range(T)])
BIAS = (-((_q[:, None, 0] - _k[None, :, 0]) ** 2 +
           (_q[:, None, 1] - _k[None, :, 1]) ** 2) / 18.0
        - 0.5 * (T - 1 - _k[None, :, 2])).astype(np.float32)

def init_params(seed=42, d=D, fin=FIN):
    rng = np.random.default_rng(seed)
    s = lambda a, b: rng.normal(0, np.sqrt(1.0 / a), (a, b))
    return {"We": s(fin, d).astype(np.float32), "be": np.zeros(d, np.float32), "Wq": s(d, d).astype(np.float32),
            "Wk": s(d, d).astype(np.float32), "Wv": s(d, d).astype(np.float32), "Wo": s(d, d).astype(np.float32),
            "Wh": (s(d, 2) * 0.1).astype(np.float32), "bh": np.zeros(2, np.float32)}

def forward(p, X, bias=BIAS):
    """X (B,675,10) -> Y (B,225,2), cache for backprop."""
    B = X.shape[0]; d = p["We"].shape[1]
    E = X @ p["We"] + p["be"]                       # (B,N,d)
    El = E[:, -G*G:]                                # latest cells
    Q, K, V = El @ p["Wq"], E @ p["Wk"], E @ p["Wv"]
    S = Q @ K.transpose(0, 2, 1) / np.sqrt(d) + bias
    S = S - S.max(-1, keepdims=True)
    A = np.exp(S); A /= A.sum(-1, keepdims=True)
    H = A @ V                                       # (B,225,d)
    R = H @ p["Wo"] + El
    Y = R @ p["Wh"] + p["bh"]
    return Y, (X, E, El, Q, K, V, A, H, R)

def loss_grads(p, X, Yt, bias=BIAS):
    Y, (X_, E, El, Q, K, V, A, H, R) = forward(p, X, bias)
    B = X.shape[0]; d = p["We"].shape[1]
    diff = Y - Yt
    loss = float((diff ** 2).mean())
    dY = 2 * diff / diff.size
    g = {}
    g["Wh"] = R.reshape(-1, d).T @ dY.reshape(-1, 2)
    g["bh"] = dY.sum((0, 1))
    dR = dY @ p["Wh"].T
    g["Wo"] = H.reshape(-1, d).T @ dR.reshape(-1, d)
    dH = dR @ p["Wo"].T
    dEl = dR.copy()
    dA = dH @ V.transpose(0, 2, 1)
    dV = A.transpose(0, 2, 1) @ dH
    dS = A * (dA - (dA * A).sum(-1, keepdims=True)) / np.sqrt(d)
    dQ = dS @ K
    dK = dS.transpose(0, 2, 1) @ Q
    g["Wq"] = El.reshape(-1, d).T @ dQ.reshape(-1, d)
    g["Wk"] = E.reshape(-1, d).T @ dK.reshape(-1, d)
    g["Wv"] = E.reshape(-1, d).T @ dV.reshape(-1, d)
    dE = dK @ p["Wk"].T + dV @ p["Wv"].T
    dE[:, -G*G:] += dQ @ p["Wq"].T + dEl
    g["We"] = X_.reshape(-1, X_.shape[2]).T @ dE.reshape(-1, d)
    g["be"] = dE.sum((0, 1))
    return loss, g

def train(X, Y, epochs=8, bs=32, lr=3e-3, seed=42):
    p = init_params(seed)
    m = {k: np.zeros_like(v) for k, v in p.items()}
    v = {k: np.zeros_like(v) for k, v in p.items()}
    rng = np.random.default_rng(seed); step = 0; losses = []
    for ep in range(epochs):
        idx = rng.permutation(len(X)); tot = 0.0
        for i in range(0, len(X), bs):
            j = idx[i:i+bs]; step += 1
            loss, g = loss_grads(p, X[j], Y[j]); tot += loss * len(j)
            for k in p:
                m[k] = 0.9 * m[k] + 0.1 * g[k]
                v[k] = 0.999 * v[k] + 0.001 * g[k] ** 2
                mh = m[k] / (1 - 0.9 ** step); vh = v[k] / (1 - 0.999 ** step)
                p[k] -= lr * mh / (np.sqrt(vh) + 1e-8)
        losses.append(tot / len(X))
    return p, losses

def cell_rgb(panel):
    """(480,480,3) -> (225,3) cell means in [-1,1]."""
    c = panel.reshape(G, 32, G, 32, 3).mean((1, 3)).reshape(-1, 3)
    return c / 127.5 - 1.0

POS = np.stack([_qx.ravel() / 7 - 1, _qy.ravel() / 7 - 1], 1)

def make_X(deltas, cums, rgb):
    """deltas/cums: list of T (225,2) arrays oldest->latest."""
    toks = []
    for t in range(T):
        toks.append(np.concatenate([deltas[t] / 4, cums[t] / 8, rgb,
                                    POS, np.full((G*G, 1), t - (T-1))], 1))
    return np.concatenate(toks, 0).astype(np.float32)  # (675,10)

def samples(cache, panels, loops, shuffle_time=False):
    Xs, Ys = [], []
    rng = np.random.default_rng(7)
    for n in loops:
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            dl = np.zeros_like(F); dl[1:] = F[1:] - F[:-1]
            rgb = cell_rgb(panels[n][a + 2])
            for t in range(3, 63, 2):
                order = [t-3, t-2, t-1]
                if shuffle_time:
                    order = list(rng.permutation(order))
                Xs.append(make_X([dl[i] for i in order],
                                 [F[i] for i in order], rgb))
                Ys.append((dl[t] / 4).astype(np.float32))
    return np.stack(Xs), np.stack(Ys)

def generate(p, cache, panels, held):
    F = cache[(held, 0)].reshape(63, -1, 2).astype(np.float64)
    dl = np.zeros_like(F); dl[1:] = F[1:] - F[:-1]
    rgb = cell_rgb(panels[held][2])
    hist_d = [dl[0], dl[1], dl[2]]; hist_c = [F[0], F[1], F[2]]
    cum = F[2].copy(); flows = []
    for _ in range(60):
        X = make_X(hist_d, hist_c, rgb)[None]
        y, _ = forward(p, X)
        step = np.clip(y[0] * 4, -6, 6)
        cum = cum + step; flows.append(cum.copy())
        hist_d = hist_d[1:] + [step]; hist_c = hist_c[1:] + [cum.copy()]
    seed = panels[held][2]
    return np.stack([warp_panel(seed, f.reshape(G, G, 2), block=32)
                     for f in flows])


def _train_task(task):
    held, arm = task
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k]
             for k in z.files}
    X, Y = samples(cache, panels, [n for n in LOOPS if n != held],
                   shuffle_time=(arm == "shuffled_time"))
    p, losses = train(X, Y)
    np.savez(os.path.join(OUT, f"ckpt_{held}_{arm}.npz"),
             **p, losses=np.array(losses))
    return held, arm, p, losses

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE41_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k]
             for k in z.files}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "tokens_per_sample": int(T * G * G), "token_axes": "x,y,t",
           "channels": FIN, "d_model": D,
           "external_intelligence_in_loop": False,
           "observers_law": "identity/anatomy step1+2 report only",
           "race40_1d_reference": {"mae": 24.762, "spacing_ratio": 0.0},
           "folds": {}}
    idle = None
    from multiprocessing import Pool
    tasks = [(h, a) for h in LOOPS for a in ("attn2d", "shuffled_time")]
    with Pool(4) as pool:
        trained = {(h, a): (p, l) for h, a, p, l in pool.map(_train_task, tasks)}
    for held in LOOPS:
        p, losses = trained[(held, "attn2d")]
        ps, losses_s = trained[(held, "shuffled_time")]
        seed, actual = panels[held][2], panels[held][3:63]
        F = cache[(held, 0)]
        oracle = np.stack([warp_panel(seed, F[t], block=32)
                           for t in range(3, 63)])
        arms = {"attn2d": generate(p, cache, panels, held),
                "shuffled_time": generate(ps, cache, panels, held),
                "oracle_delta": oracle,
                "copy": np.repeat(seed[None], 60, 0)}
        fold = {a: metrics(g, actual) for a, g in arms.items()}
        fold["train_loss"] = {"attn2d": [round(losses[0], 5),
                                         round(losses[-1], 5)],
                              "shuffled_time": [round(losses_s[0], 5),
                                                round(losses_s[-1], 5)]}
        res["folds"][held] = fold
        print(held, json.dumps(fold), flush=True)
        if held == "idle": idle = (actual, arms["attn2d"], arms["copy"])
    res["mean"] = {a: {k: round(float(np.mean(
        [res["folds"][h][a][k] for h in LOOPS
         if res["folds"][h][a][k] is not None])), 4)
        for k in ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                  "boundary16_median")}
        for a in ("attn2d", "shuffled_time", "oracle_delta", "copy")}
    m = res["mean"]["attn2d"]
    res["bars"] = {
        "B1_mae_lt_copy": m["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"],
        "B2_ratio_0.3_1.5": 0.3 <= m["spacing_ratio"] <= 1.5,
        "B3_corr_gt_0.3": (m["spacing_corr"] or 0) > 0.3,
        "B4_mae_lt_shuffled": m["mae_vs_actual"] < res["mean"]["shuffled_time"]["mae_vs_actual"]}
    res["step3_pass"] = bool(res["bars"]["B1_mae_lt_copy"] and
        res["bars"]["B2_ratio_0.3_1.5"] and res["bars"]["B3_corr_gt_0.3"])
    actual, gen, copy = idle
    vid = np.concatenate([actual, np.clip(np.round(gen), 0, 255).astype(np.uint8),
                          copy], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1440x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_2dattn_vs_copy_idle_loco.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30]).save(os.path.join(OUT, "mid.png"))
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"; res["likeness"] = "UNKNOWN owner eyes"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean": res["mean"], "bars": res["bars"],
                      "step3_pass": res["step3_pass"]}, indent=1))

if __name__ == "__main__":
    main()
