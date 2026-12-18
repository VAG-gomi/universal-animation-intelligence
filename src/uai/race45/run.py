"""Race45: WTA K=6 + intention + augmentation (internet MSE-freeze
fix). Protocol RACE45_PROTOCOL.md pre-registered sha 2aee6800."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race35.construction import warp_panel
from uai.race36.run import metrics
from uai.race41.run import cell_rgb, POS, G
from uai.race42.run import smoothed_deltas, fg_weights, K, LAM_SPACING, LR, ANCHORS
from uai.race44.run import make_X2d, PERM
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race45")
D, HEADS, BS, KH, EPS_WTA, W_SCORE = 24, 4, 32, 6, 0.05, 0.1
EPOCHS_A, EPOCHS_B = 4, 2
INTENT = {"idle": (.3, .6, .2, 0.), "making_something": (.7, .4, .5, 0.),
          "milestone_level_up": (.9, .2, 1., .5), "waking": (.4, .5, .4, 0.),
          "working": (.6, .5, .3, 0.)}
ARMS = ("wta", "wta_intention", "wta_intention_shuffled", "wta_aug",
        "wta_shuffled_screen")

def intent_vec(arm, loop, train_loops):
    if arm == "wta_intention":
        return np.array(INTENT[loop], np.float32)
    if arm == "wta_intention_shuffled" and loop in train_loops:
        i = train_loops.index(loop)
        return np.array(INTENT[train_loops[(i + 1) % len(train_loops)]], np.float32)
    if arm == "wta_intention_shuffled":  # pure control: shuffled at generation too
        loops = list(INTENT)
        return np.array(INTENT[loops[(loops.index(loop) + 1) % len(loops)]], np.float32)
    return np.zeros(4, np.float32)

def add_intent(X9, vec):
    return np.concatenate([X9, np.tile(vec, (G * G, 1))], 1).astype(np.float32)

def teacher(cache, panels, loops, arm):
    Xs, Ys = [], []
    for n in loops:
        vec = intent_vec(arm, n, loops)
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            _, sm = smoothed_deltas(F)
            rgb = cell_rgb(panels[n][a + 2])
            for t in range(3, 63 - K + 1):
                X = make_X2d(F[t - 1], sm[t - 1], rgb)
                if arm == "wta_shuffled_screen": X = X[PERM]
                Xs.append(add_intent(X, vec))
                Ys.append((np.clip(F[t + K - 1] - F[t - 1], -24, 24) / 8).astype(np.float32))
    return np.stack(Xs), np.stack(Ys)

def rollout_data(p, cache, panels, loops, arm):
    Xs, Ys = [], []
    for n in loops:
        vec = intent_vec(arm, n, loops)
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            _, sm = smoothed_deltas(F)
            rgb = cell_rgb(panels[n][a + 2])
            cum, last_sm = F[2].copy(), sm[2].copy()
            for s in range(3, 63 - K + 1, K):
                X9 = make_X2d(cum, last_sm, rgb)
                if arm == "wta_shuffled_screen": X9 = X9[PERM]
                X = add_intent(X9, vec)
                Xs.append(X)
                Ys.append((np.clip(F[s + K - 1] - cum, -24, 24) / 8).astype(np.float32))
                heads, scores = p.predict_np(X[None])
                inc = np.clip(heads[0, int(np.argmax(scores[0]))] * 8, -24, 24)
                if arm == "wta_shuffled_screen":  # unpermute to screen order
                    inv = np.empty_like(inc); inv[PERM] = inc; inc = inv
                cum = cum + inc; last_sm = inc / K
    return np.stack(Xs), np.stack(Ys)

def generate_head(p, cache, panels, held, arm, head):
    F = cache[(held, 0)].reshape(63, -1, 2).astype(np.float64)
    _, sm = smoothed_deltas(F)
    rgb = cell_rgb(panels[held][2])
    vec = intent_vec(arm, held, [n for n in LOOPS if n != held])
    cum, last_sm, flows = F[2].copy(), sm[2].copy(), []
    for _ in range(60 // K):
        X9 = make_X2d(cum, last_sm, rgb)
        if arm == "wta_shuffled_screen": X9 = X9[PERM]
        heads, _ = p.predict_np(add_intent(X9, vec)[None])
        inc = np.clip(heads[0, head] * 8, -24, 24)
        if arm == "wta_shuffled_screen":
            inv = np.empty_like(inc); inv[PERM] = inc; inc = inv
        step = inc / K
        for j in range(1, K + 1):
            flows.append(cum + step * j)
        cum = cum + inc; last_sm = step
    seed = panels[held][2]
    return np.stack([warp_panel(seed, f.reshape(G, G, 2), block=32) for f in flows])

def first_scores(p, cache, panels, held, arm):
    F = cache[(held, 0)].reshape(63, -1, 2).astype(np.float64)
    _, sm = smoothed_deltas(F)
    rgb = cell_rgb(panels[held][2])
    vec = intent_vec(arm, held, [n for n in LOOPS if n != held])
    X9 = make_X2d(F[2], sm[2], rgb)
    if arm == "wta_shuffled_screen": X9 = X9[PERM]
    _, scores = p.predict_np(add_intent(X9, vec)[None])
    return scores[0]

def augment(X, Y, rng):
    """Per-sample flip/translate/speed. X (N,225,13) Y (N,225,2)."""
    N = len(X)
    Xg = X.reshape(N, G, G, 13).copy(); Yg = Y.reshape(N, G, G, 2).copy()
    for i in range(N):
        if rng.random() < 0.5:  # flip: mirror content, dx sign, POS fixed
            pos = Xg[i, :, :, 7:9].copy()
            Xg[i] = Xg[i, :, ::-1, :]; Yg[i] = Yg[i, :, ::-1, :]
            Xg[i, :, :, 0] *= -1; Xg[i, :, :, 2] *= -1; Yg[i, :, :, 0] *= -1
            Xg[i, :, :, 7:9] = pos
        dy, dx = rng.integers(-1, 2), rng.integers(-1, 2)
        if dx or dy:  # translate content+target, POS fixed
            pos = Xg[i, :, :, 7:9].copy()
            Xg[i] = np.roll(Xg[i], (dy, dx), axis=(0, 1))
            Yg[i] = np.roll(Yg[i], (dy, dx), axis=(0, 1))
            Xg[i, :, :, 7:9] = pos
        s = rng.choice([0.75, 1.0, 1.25])
        if s != 1.0:
            Xg[i, :, :, 0:2] *= s; Yg[i] *= s
    return Xg.reshape(N, G * G, 13), Yg.reshape(N, G * G, 2)

def make_model(seed=42):
    import torch, torch.nn as nn
    torch.set_num_threads(2); torch.manual_seed(seed)
    qy, qx = np.mgrid[0:G, 0:G]
    cx = torch.tensor(qx.ravel()); cy = torch.tensor(qy.ravel())
    dx = (cx[:, None] - cx[None, :]).float(); dy = (cy[:, None] - cy[None, :]).float()
    basis = torch.stack([-dx * dx / 72.0, -dy * dy / 72.0])

    class Block(nn.Module):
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

    class WTA(nn.Module):
        def __init__(s):
            super().__init__()
            s.we = nn.Linear(13, D)
            s.posx = nn.Embedding(G, D); s.posy = nn.Embedding(G, D)
            nn.init.normal_(s.posx.weight, std=0.1); nn.init.normal_(s.posy.weight, std=0.1)
            s.rel = nn.Parameter(torch.zeros(2))
            s.blocks = nn.ModuleList([Block() for _ in range(2)])
            s.lnf = nn.LayerNorm(D)
            s.wh = nn.Linear(D, KH * 2); s.ws = nn.Linear(D, KH)
            s.register_buffer("basis", basis); s.register_buffer("cx", cx)
            s.register_buffer("cy", cy)
        def forward(s, X):
            H = s.we(X) + s.posx(s.cx)[None] + s.posy(s.cy)[None]
            bias = (s.rel[:, None, None] * s.basis).sum(0)
            for b in s.blocks: H = b(H, bias)
            H = s.lnf(H)
            heads = s.wh(H).view(X.shape[0], G * G, KH, 2).permute(0, 2, 1, 3)
            scores = s.ws(H.mean(1))
            return heads, scores
        def predict_np(s, X):
            import torch as th
            with th.no_grad():
                h, sc = s(th.tensor(X))
                return h.numpy(), th.softmax(sc, -1).numpy()
    return WTA()

def train(model, X, Y, epochs, seed=42, aug=False):
    import torch
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    rng = np.random.default_rng(seed); losses = []
    for ep in range(epochs):
        Xe, Ye = augment(X, Y, rng) if aug else (X, Y)
        Xt, Yt, Wt = torch.tensor(Xe), torch.tensor(Ye), torch.tensor(fg_weights(Ye))
        idx = rng.permutation(len(X)); tot = 0.0
        for i in range(0, len(X), BS):
            j = torch.tensor(idx[i:i + BS]); opt.zero_grad()
            heads, scores = model(Xt[j])            # (B,KH,225,2),(B,KH)
            diff = heads - Yt[j].unsqueeze(1)
            w2 = Wt[j].unsqueeze(1).unsqueeze(3)
            per_head = (w2 * diff ** 2).sum((2, 3)) / w2.sum((2, 3))  # (B,KH)
            win = per_head.argmin(1)
            loss = ((1 - EPS_WTA) * per_head.min(1).values
                    + EPS_WTA * per_head.mean(1)).mean()
            wpred = heads[torch.arange(len(j)), win] / K
            tv = Yt[j] / K
            logr = 0.5 * (torch.log((wpred ** 2).mean((1, 2)) + 1e-12)
                          - torch.log((tv ** 2).mean((1, 2)) + 1e-12))
            loss = loss + LAM_SPACING * (logr ** 2).mean()
            loss = loss + W_SCORE * torch.nn.functional.cross_entropy(scores, win)
            loss.backward(); opt.step(); tot += float(loss.detach()) * len(j)
        losses.append(tot / len(X))
    return model, losses

def win_rates(p, X, Y):
    import torch
    wins = np.zeros(KH)
    with torch.no_grad():
        for i in range(0, len(X), 64):
            heads, _ = p(torch.tensor(X[i:i + 64]))
            diff = heads.numpy() - Y[i:i + 64][:, None]
            w = fg_weights(Y[i:i + 64])[:, None, :, None]
            per = (w * diff ** 2).sum((2, 3)) / w.sum((2, 3))
            for k in per.argmin(1): wins[k] += 1
    return (wins / max(wins.sum(), 1)).round(4).tolist()

def train_task(held, arm, cache, panels):
    import torch as th
    ck = os.path.join(OUT, f"ckpt_{held}_{arm}.pt")
    loops = [n for n in LOOPS if n != held]
    X, Y = teacher(cache, panels, loops, arm)
    aug = arm == "wta_aug"
    if os.path.exists(ck):
        p = make_model(); p.load_state_dict(th.load(ck)); p.eval()
        return p, [0.0, 0.0], X, Y
    p = make_model(); p, la = train(p, X, Y, EPOCHS_A, aug=aug)
    Xr, Yr = rollout_data(p, cache, panels, loops, arm)
    p, lb = train(p, np.concatenate([X, Xr]), np.concatenate([Y, Yr]),
                  EPOCHS_B, seed=43, aug=aug)
    th.save(p.state_dict(), ck)
    return p, la + lb, X, Y

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26", f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE45_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k] for k in z.files}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "params": sum(p.numel() for p in make_model().parameters()),
           "K_heads": KH, "eps_wta": EPS_WTA, "epochs": [EPOCHS_A, EPOCHS_B],
           "control_race44_with_fork_mae": 25.9338,
           "external_intelligence_in_loop": False, "folds": {}}
    trained = {}
    for held in LOOPS:
        for arm in ARMS:
            p, l, X, Y = train_task(held, arm, cache, panels)
            trained[(held, arm)] = (p, l, win_rates(p, X, Y))
            print("trained", held, arm, [round(l[0], 5), round(l[-1], 5)],
                  f"{time.time()-t0:.0f}s", flush=True)
    idle_vid = None
    for held in LOOPS:
        seed, actual = panels[held][2], panels[held][3:63]
        F = cache[(held, 0)]
        oracle = np.stack([warp_panel(seed, F[t], block=32) for t in range(3, 63)])
        fold = {"oracle_cum": metrics(oracle, actual),
                "copy": metrics(np.repeat(seed[None], 60, 0), actual)}
        for arm in ARMS:
            p, l, wr = trained[(held, arm)]
            gens, maes = [], []
            for h in range(KH):
                g = generate_head(p, cache, panels, held, arm, h)
                gens.append(g)
                maes.append(round(float(np.abs(g.astype(np.float32)
                                               - actual.astype(np.float32)).mean()), 4))
            best = int(np.argmin(maes))
            top = int(np.argmax(first_scores(p, cache, panels, held, arm)))
            fold[arm] = {"best_of_k": metrics(gens[best], actual), "best_head": best,
                         "top_head": metrics(gens[top], actual), "top_head_idx": top,
                         "per_head_mae": maes, "win_rates": wr,
                         "dead_heads": int(sum(1 for r in wr if r < 0.01)),
                         "train_loss": [round(l[0], 5), round(l[-1], 5)]}
            if held == "idle" and arm == "wta":
                idle_vid = (actual, gens[best], gens[top],
                            np.repeat(seed[None], 60, 0))
            print(held, arm, "best", maes[best], "top", maes[top],
                  "dead", fold[arm]["dead_heads"], flush=True)
        res["folds"][held] = fold
    def mean_arm(arm, sel):
        return {k: round(float(np.mean([res["folds"][h][arm][sel][k]
                for h in LOOPS if res["folds"][h][arm][sel][k] is not None])), 4)
                for k in ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                          "boundary16_median")}
    res["mean"] = {a: {"best_of_k": mean_arm(a, "best_of_k"),
                       "top_head": mean_arm(a, "top_head"),
                       "dead_heads_mean": round(float(np.mean(
                           [res["folds"][h][a]["dead_heads"] for h in LOOPS])), 2)}
                   for a in ARMS}
    for a in ("oracle_cum", "copy"):
        res["mean"][a] = {k: round(float(np.mean(
            [res["folds"][h][a][k] for h in LOOPS
             if res["folds"][h][a][k] is not None])), 4)
            for k in ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                      "boundary16_median")}
    B = res["mean"]["wta"]["best_of_k"]
    res["bars"] = {
        "B1_wta_best_lt_copy": B["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"],
        "B2_wta_best_ratio_0.5_1.5": 0.5 <= B["spacing_ratio"] <= 1.5,
        "B3_wta_best_corr_gt_0.3": (B["spacing_corr"] or 0) > 0.3,
        "B4_wta_best_lt_race44_control": B["mae_vs_actual"] < 25.9338,
        "B5_intention_lt_shuffled": (res["mean"]["wta_intention"]["best_of_k"]["mae_vs_actual"]
            < res["mean"]["wta_intention_shuffled"]["best_of_k"]["mae_vs_actual"]),
        "B6_aug_lt_wta": (res["mean"]["wta_aug"]["best_of_k"]["mae_vs_actual"]
                          < B["mae_vs_actual"]),
        "B7_wta_lt_shuffled_screen": (B["mae_vs_actual"]
            < res["mean"]["wta_shuffled_screen"]["best_of_k"]["mae_vs_actual"])}
    res["step3_pass"] = bool(res["bars"]["B1_wta_best_lt_copy"]
        and res["bars"]["B2_wta_best_ratio_0.5_1.5"]
        and res["bars"]["B3_wta_best_corr_gt_0.3"])
    res["kill_criterion_triggered"] = not res["bars"]["B1_wta_best_lt_copy"]
    actual, gb, gt, copy = idle_vid
    vid = np.concatenate([actual] + [np.clip(np.round(g), 0, 255).astype(np.uint8)
                                     for g in (gb, gt)] + [copy], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "1920x480", "-r", "24", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_wta_best_vs_wta_top_vs_copy_idle_loco.mp4")],
        input=vid.tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "1920x480", "-i", "-", os.path.join(OUT, "mid.png")],
        input=vid[30].tobytes(), check=True)
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"; res["likeness"] = "UNKNOWN owner eyes"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean": res["mean"], "bars": res["bars"],
                      "step3_pass": res["step3_pass"],
                      "kill": res["kill_criterion_triggered"]}, indent=1))

if __name__ == "__main__":
    main()
