"""Race44: forever-2D law. With vs without modified fork, strict
2D-screen representation (x,y axes only; successive panels enter
as 2D flow fields). Protocol RACE44_PROTOCOL.md pre-registered."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race35.construction import warp_panel
from uai.race36.run import metrics
from uai.race41.run import cell_rgb, POS, G
from uai.race42.run import smoothed_deltas, fg_weights, K, LAM_SPACING, LR, ANCHORS
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race44")
D, HEADS, BS = 24, 4, 32
EPOCHS_A, EPOCHS_B = 4, 2
PERM = np.random.default_rng(99).permutation(G * G)  # shuffled_screen

def make_X2d(cum, smd, rgb):
    """One 2D screen: (225,9). cum/smd (225,2) fields, rgb (225,3)."""
    return np.concatenate([smd / 4, cum / 8, rgb, POS], 1).astype(np.float32)

def teacher(cache, panels, loops, shuffle_screen=False):
    Xs, Ys = [], []
    for n in loops:
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            _, sm = smoothed_deltas(F)
            rgb = cell_rgb(panels[n][a + 2])
            for t in range(3, 63 - K + 1):
                X = make_X2d(F[t - 1], sm[t - 1], rgb)
                if shuffle_screen: X = X[PERM]
                Xs.append(X)
                Ys.append((np.clip(F[t + K - 1] - F[t - 1], -24, 24) / 8).astype(np.float32))
    return np.stack(Xs), np.stack(Ys)

def rollout(p, cache, panels, loops, shuffle_screen=False):
    Xs, Ys = [], []
    for n in loops:
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            _, sm = smoothed_deltas(F)
            rgb = cell_rgb(panels[n][a + 2])
            cum, last_sm = F[2].copy(), sm[2].copy()
            for s in range(3, 63 - K + 1, K):
                X = make_X2d(cum, last_sm, rgb)
                if shuffle_screen: X = X[PERM]
                Xs.append(X)
                Ys.append((np.clip(F[s + K - 1] - cum, -24, 24) / 8).astype(np.float32))
                inc = np.clip(p.predict_np(X[None])[0] * 8, -24, 24)
                cum = cum + inc; last_sm = inc / K
    return np.stack(Xs), np.stack(Ys)

def generate(p, cache, panels, held, shuffle_screen=False):
    F = cache[(held, 0)].reshape(63, -1, 2).astype(np.float64)
    _, sm = smoothed_deltas(F)
    rgb = cell_rgb(panels[held][2])
    cum, last_sm, flows = F[2].copy(), sm[2].copy(), []
    for _ in range(60 // K):
        X = make_X2d(cum, last_sm, rgb)
        if shuffle_screen: X = X[PERM]
        inc = np.clip(p.predict_np(X[None])[0] * 8, -24, 24)
        step = inc / K
        for j in range(1, K + 1):
            flows.append(cum + step * j)
        cum = cum + inc; last_sm = step
    seed = panels[held][2]
    return np.stack([warp_panel(seed, f.reshape(G, G, 2), block=32) for f in flows])

def make_model(arm, seed=42):
    import torch, torch.nn as nn
    torch.set_num_threads(2); torch.manual_seed(seed)
    qy, qx = np.mgrid[0:G, 0:G]
    cx = torch.tensor(qx.ravel()); cy = torch.tensor(qy.ravel())
    dx = (cx[:, None] - cx[None, :]).float(); dy = (cy[:, None] - cy[None, :]).float()
    basis = torch.stack([-dx * dx / 72.0, -dy * dy / 72.0])
    fixed_bias = basis.sum(0)

    class ForkBlock(nn.Module):
        def __init__(s):
            super().__init__()
            s.ln1 = nn.LayerNorm(D); s.ln2 = nn.LayerNorm(D)
            s.qkv = nn.Linear(D, 3 * D); s.wo = nn.Linear(D, D)
            s.w1 = nn.Linear(D, 2 * D); s.w2 = nn.Linear(2 * D, D)
        def forward(s, H, bias):
            B, N, _ = H.shape; dh = D // HEADS
            QKV = s.qkv(s.ln1(H)).view(B, N, 3, HEADS, dh)
            Q, Kk, V = [QKV[:, :, i].transpose(1, 2) for i in range(3)]
            A = torch.nn.functional.scaled_dot_product_attention(Q, Kk, V, attn_mask=bias)
            H = H + s.wo(A.transpose(1, 2).reshape(B, N, D))
            return H + s.w2(torch.nn.functional.gelu(s.w1(s.ln2(H))))

    class Fork(nn.Module):
        def __init__(s):
            super().__init__()
            s.we = nn.Linear(9, D)
            s.posx = nn.Embedding(G, D); s.posy = nn.Embedding(G, D)
            nn.init.normal_(s.posx.weight, std=0.1); nn.init.normal_(s.posy.weight, std=0.1)
            s.rel = nn.Parameter(torch.zeros(2))
            s.blocks = nn.ModuleList([ForkBlock() for _ in range(2)])
            s.lnf = nn.LayerNorm(D); s.wh = nn.Linear(D, 2)
            s.register_buffer("basis", basis); s.register_buffer("cx", cx); s.register_buffer("cy", cy)
        def forward(s, X):
            H = s.we(X) + s.posx(s.cx)[None] + s.posy(s.cy)[None]
            bias = (s.rel[:, None, None] * s.basis).sum(0)
            for b in s.blocks: H = b(H, bias)
            return s.wh(s.lnf(H))
        def predict_np(s, X):
            import torch as th
            with th.no_grad(): return s(th.tensor(X)).numpy()

    class NoFork(nn.Module):
        def __init__(s):
            super().__init__()
            s.we = nn.Linear(9, D)
            s.wq = nn.Linear(D, D, bias=False); s.wk = nn.Linear(D, D, bias=False)
            s.wv = nn.Linear(D, D, bias=False); s.wo = nn.Linear(D, D, bias=False)
            s.ln = nn.LayerNorm(D); s.wh = nn.Linear(D, 2)
            s.register_buffer("bias", fixed_bias)
        def forward(s, X):
            E = s.we(X)
            A = torch.softmax(s.wq(E) @ s.wk(E).transpose(1, 2) / np.sqrt(D) + s.bias, -1)
            return s.wh(s.ln(s.wo(A @ s.wv(E)) + E))
        def predict_np(s, X):
            import torch as th
            with th.no_grad(): return s(th.tensor(X)).numpy()
    return Fork() if arm in ("with_fork", "shuffled_screen") else NoFork()

def train(model, X, Y, epochs, seed=42):
    import torch
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    rng = np.random.default_rng(seed); losses = []
    Xt, Yt, Wt = torch.tensor(X), torch.tensor(Y), torch.tensor(fg_weights(Y))
    for ep in range(epochs):
        idx = rng.permutation(len(X)); tot = 0.0
        for i in range(0, len(X), BS):
            j = torch.tensor(idx[i:i + BS]); opt.zero_grad()
            pred = model(Xt[j]); diff = pred - Yt[j]
            w2 = Wt[j].unsqueeze(2).repeat(1, 1, 2)
            loss = (w2 * diff ** 2).sum() / w2.sum()
            pv, tv = pred / K, Yt[j] / K
            logr = 0.5 * (torch.log((pv ** 2).mean((1, 2)) + 1e-12)
                          - torch.log((tv ** 2).mean((1, 2)) + 1e-12))
            loss = loss + LAM_SPACING * (logr ** 2).mean()
            loss.backward(); opt.step(); tot += float(loss.detach()) * len(j)
        losses.append(tot / len(X))
    return model, losses

def train_task(held, arm, cache, panels):
    import torch as th
    ck = os.path.join(OUT, f"ckpt_{held}_{arm}.pt")
    loops = [n for n in LOOPS if n != held]
    shuf = arm == "shuffled_screen"
    X, Y = teacher(cache, panels, loops, shuf)
    if os.path.exists(ck):
        p = make_model(arm); p.load_state_dict(th.load(ck)); p.eval()
        return p, [0.0, 0.0], len(X), 0
    p = make_model(arm); p, la = train(p, X, Y, EPOCHS_A)
    Xr, Yr = rollout(p, cache, panels, loops, shuf)
    p, lb = train(p, np.concatenate([X, Xr]), np.concatenate([Y, Yr]), EPOCHS_B, seed=43)
    th.save(p.state_dict(), ck)
    return p, la + lb, len(X), len(Xr)

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26", f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE44_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k] for k in z.files}
    params = {a: sum(p.numel() for p in make_model(a).parameters())
              for a in ("with_fork", "without_fork")}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "law": "forever 2D: axes x,y only; panels enter as 2D fields",
           "representation": "225 screen cells x 9ch (smd2,cum2,rgb3,xy2); no t tokens/emb",
           "params": params, "epochs": [EPOCHS_A, EPOCHS_B],
           "external_intelligence_in_loop": False, "folds": {}}
    arms_list = ("with_fork", "without_fork", "shuffled_screen")
    trained = {}
    for held in LOOPS:
        for arm in arms_list:
            p, l, nx, nr = train_task(held, arm, cache, panels)
            trained[(held, arm)] = (p, l, nx, nr)
            print("trained", held, arm, [round(l[0], 5), round(l[-1], 5)],
                  f"{time.time()-t0:.0f}s", flush=True)
    idle = None
    for held in LOOPS:
        seed, actual = panels[held][2], panels[held][3:63]
        F = cache[(held, 0)]
        oracle = np.stack([warp_panel(seed, F[t], block=32) for t in range(3, 63)])
        gens = {a: generate(trained[(held, a)][0], cache, panels, held,
                            a == "shuffled_screen") for a in arms_list}
        gens["oracle_cum"] = oracle; gens["copy"] = np.repeat(seed[None], 60, 0)
        fold = {a: metrics(g, actual) for a, g in gens.items()}
        fold["train_loss"] = {a: [round(trained[(held, a)][1][0], 5),
                                  round(trained[(held, a)][1][-1], 5)] for a in arms_list}
        res["folds"][held] = fold; print(held, json.dumps(fold), flush=True)
        if held == "idle": idle = (actual, gens["with_fork"], gens["without_fork"], gens["copy"])
    all_arms = arms_list + ("oracle_cum", "copy")
    res["mean"] = {a: {k: round(float(np.mean(
        [res["folds"][h][a][k] for h in LOOPS if res["folds"][h][a][k] is not None])), 4)
        for k in ("mae_vs_actual", "spacing_ratio", "spacing_corr", "boundary16_median")}
        for a in all_arms}
    m, w, s = res["mean"]["with_fork"], res["mean"]["without_fork"], res["mean"]["shuffled_screen"]
    res["bars"] = {
        "B1_fork_mae_lt_copy": m["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"],
        "B2_fork_ratio_0.3_1.5": 0.3 <= m["spacing_ratio"] <= 1.5,
        "B3_fork_corr_gt_0.3": (m["spacing_corr"] or 0) > 0.3,
        "B4_fork_lt_nofork": m["mae_vs_actual"] < w["mae_vs_actual"],
        "B5_fork_lt_shuffled_screen": m["mae_vs_actual"] < s["mae_vs_actual"],
        "B6_nofork_mae_lt_copy": w["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"]}
    res["step3_pass"] = bool((res["bars"]["B1_fork_mae_lt_copy"] and res["bars"]["B2_fork_ratio_0.3_1.5"]
        and res["bars"]["B3_fork_corr_gt_0.3"]) or (res["bars"]["B6_nofork_mae_lt_copy"]
        and 0.3 <= w["spacing_ratio"] <= 1.5 and (w["spacing_corr"] or 0) > 0.3))
    res["fork_verdict"] = bool(res["bars"]["B4_fork_lt_nofork"] and res["bars"]["B5_fork_lt_shuffled_screen"])
    actual, gf, gw, copy = idle
    vid = np.concatenate([actual] + [np.clip(np.round(g), 0, 255).astype(np.uint8)
                                     for g in (gf, gw)] + [copy], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "1920x480", "-r", "24", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_fork_vs_nofork_vs_copy_idle_loco.mp4")],
        input=vid.tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "1920x480", "-i", "-", os.path.join(OUT, "mid.png")],
        input=vid[30].tobytes(), check=True)
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"; res["likeness"] = "UNKNOWN owner eyes"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean": res["mean"], "bars": res["bars"],
                      "step3_pass": res["step3_pass"], "fork_verdict": res["fork_verdict"]}, indent=1))

if __name__ == "__main__":
    main()
