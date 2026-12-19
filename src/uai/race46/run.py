"""Race46: snapshot-trace (TinyTunes methods). Dense per-panel
snapshots, displacement ministries + story + reconstruction
gate. Protocol RACE46_PROTOCOL.md pre-registered sha 2f0ae099."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race35.construction import warp_panel
from uai.race36.run import metrics
from uai.race41.run import cell_rgb, POS, G
from uai.race42.run import LAM_SPACING, LR, ANCHORS
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race46")
D, HEADS, BS, S = 24, 4, 32, 8
EPOCHS_A, EPOCHS_B, W_STORY = 4, 2, 0.1
ARMS = ("snapshot_trace", "snapshot_raw", "snapshot_shuffled_time")
CH = {"snapshot_trace": 27, "snapshot_raw": 11,
      "snapshot_shuffled_time": 27}
PERM_T = np.random.default_rng(46).permutation(S)  # shuffled time

def story_of(dl, accel):
    sp = np.linalg.norm(dl, axis=1)
    bed = np.median(dl, axis=0)
    u = dl / np.maximum(sp[:, None], 1e-9)
    coh = float(np.linalg.norm(u[sp > 0.1].mean(0))) if (sp > 0.1).any() else 0.0
    return np.array([sp.mean() / 2, np.percentile(sp, 90) / 4,
                     float((np.exp(-sp / 0.5) > 0.5).mean()),
                     float((np.linalg.norm(accel, axis=1) > 1).mean()),
                     np.linalg.norm(bed) / 2, coh], np.float32)

def snapshot_base(dl, prev_dl, cum, rgb, arm):
    """One snapshot screen (225,C-2): displacement ministries.
    Age/valid appended at window assembly."""
    dl = dl.astype(np.float64); accel = dl - prev_dl
    if arm == "snapshot_raw":
        return np.concatenate([dl / 2, cum / 8, rgb, POS], 1).astype(np.float32)
    sp = np.linalg.norm(dl, axis=1)
    grid = sp.reshape(G, G)
    pad = np.pad(grid, 1, mode="edge")
    neigh = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2]
             + pad[1:-1, 2:]) / 4
    peak = np.clip(sp / (neigh.ravel() + 0.25), 0, 4) / 4
    bed = np.median(dl, axis=0)
    story = story_of(dl, accel)
    return np.concatenate([
        dl / 2, accel / 2, cum / 8, rgb, POS,
        (sp / 2)[:, None], np.exp(-sp / 0.5)[:, None],
        (np.linalg.norm(accel, axis=1)
         / (np.linalg.norm(accel, axis=1) + 1))[:, None],
        peak[:, None], np.tile(bed / 2, (G * G, 1)),
        (dl - bed) / 2, np.tile(story, (G * G, 1))], 1).astype(np.float32)

def build_bank(cache, panels, arm):
    """banks[(loop,anchor)] = (63,225,C-2); stories (63,6);
    targets dl (63,225,2) raw px. Snapshot s = dl into panel s."""
    banks, stories, targets = {}, {}, {}
    for n in LOOPS:
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            dl = np.zeros_like(F); dl[1:] = F[1:] - F[:-1]
            rgb = cell_rgb(panels[n][a + 2])
            bank = np.stack([snapshot_base(
                dl[s], dl[s - 1] if s else dl[s], F[s], rgb, arm)
                for s in range(63)])
            banks[(n, a)] = bank
            stories[(n, a)] = np.stack([story_of(
                dl[s], dl[s] - (dl[s - 1] if s else dl[s]))
                for s in range(63)])
            targets[(n, a)] = dl.astype(np.float32)
    return banks, stories, targets

def window(bank, t, arm):
    """(S,225,C) snapshots t-S..t-1, padded repeat snapshot0,
    valid=0 for padded and snapshot0 (UNKNOWN, never zero)."""
    idx = np.arange(t - S, t)
    X = bank[np.clip(idx, 0, 62)].copy()
    age = np.tile((np.arange(S) / (S - 1)).astype(np.float32)
                  [:, None, None], (1, G * G, 1))
    valid = np.tile((idx >= 1).astype(np.float32)[:, None, None],
                    (1, G * G, 1))
    X = np.concatenate([X, age, valid], 2)
    if arm == "snapshot_shuffled_time":
        Xs = X[PERM_T].copy(); Xs[:, :, -2:] = X[:, :, -2:]; X = Xs
    return X.astype(np.float32)

def samples(banks, stories, targets, loops, arm):
    Xs, Ys, Ss = [], [], []
    for n in loops:
        for a in ANCHORS:
            for t in range(3, 63):
                Xs.append(window(banks[(n, a)], t, arm))
                Ys.append((np.clip(targets[(n, a)][t], -8, 8) / 2)
                          .astype(np.float32))
                Ss.append(stories[(n, a)][t])
    return np.stack(Xs), np.stack(Ys), np.stack(Ss)

def make_model(arm, seed=42):
    import torch, torch.nn as nn
    torch.set_num_threads(2); torch.manual_seed(seed)
    qy, qx = np.mgrid[0:G, 0:G]
    cx = torch.tensor(qx.ravel()); cy = torch.tensor(qy.ravel())
    dx = (cx[:, None] - cx[None, :]).float()
    dy = (cy[:, None] - cy[None, :]).float()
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
            A = torch.nn.functional.scaled_dot_product_attention(
                Q, Kk, V, attn_mask=bias)
            H = H + s.wo(A.transpose(1, 2).reshape(B, N, D))
            return H + s.w2(torch.nn.functional.gelu(s.w1(s.ln2(H))))

    class Snap(nn.Module):
        def __init__(s):
            super().__init__()
            s.tc1 = nn.Conv1d(CH[arm], D, 3, padding=1)
            s.tc2 = nn.Conv1d(D, D, 3, padding=1)
            s.posx = nn.Embedding(G, D); s.posy = nn.Embedding(G, D)
            nn.init.normal_(s.posx.weight, std=0.1)
            nn.init.normal_(s.posy.weight, std=0.1)
            s.rel = nn.Parameter(torch.zeros(2))
            s.blocks = nn.ModuleList([Block() for _ in range(2)])
            s.lnf = nn.LayerNorm(D)
            s.wh = nn.Linear(D, 2); s.ws = nn.Linear(D, 6)
            s.register_buffer("basis", basis)
            s.register_buffer("cx", cx); s.register_buffer("cy", cy)
        def forward(s, X):  # X (B,S,225,C)
            B = X.shape[0]
            H = X.permute(0, 2, 3, 1).reshape(B * G * G, CH[arm], S)
            H = torch.nn.functional.gelu(s.tc1(H))
            H = s.tc2(H)  # (B*225,D,S)
            tok = (H[:, :, -1] + H.mean(2)).view(B, G * G, D)
            tok = tok + s.posx(s.cx)[None] + s.posy(s.cy)[None]
            bias = (s.rel[:, None, None] * s.basis).sum(0)
            for b in s.blocks: tok = b(tok, bias)
            tok = s.lnf(tok)
            return s.wh(tok), s.ws(tok.mean(1))
        def predict_np(s, X):
            import torch as th
            with th.no_grad():
                dl, st = s(th.tensor(X))
                return dl.numpy(), st.numpy()
    return Snap()

def train(model, X, Y, St, epochs, seed=42):
    import torch
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    rng = np.random.default_rng(seed); losses = []
    v = np.linalg.norm(Y * 2, axis=2)
    W = (1.0 + 4.0 * v / (v + 0.25)).astype(np.float32)
    Xt, Yt, Wt, Stt = (torch.tensor(X), torch.tensor(Y),
                       torch.tensor(W), torch.tensor(St))
    for ep in range(epochs):
        idx = rng.permutation(len(X)); tot = 0.0
        for i in range(0, len(X), BS):
            j = torch.tensor(idx[i:i + BS]); opt.zero_grad()
            pred, story = model(Xt[j]); diff = pred - Yt[j]
            w2 = Wt[j].unsqueeze(2).repeat(1, 1, 2)
            loss = (w2 * diff ** 2).sum() / w2.sum()
            logr = 0.5 * (torch.log((pred ** 2).mean((1, 2)) + 1e-12)
                          - torch.log((Yt[j] ** 2).mean((1, 2)) + 1e-12))
            loss = loss + LAM_SPACING * (logr ** 2).mean()
            loss = loss + W_STORY * ((story - Stt[j]) ** 2).mean()
            loss.backward(); opt.step(); tot += float(loss.detach()) * len(j)
        losses.append(tot / len(X))
    return model, losses

def rollout_bank(p, cache, panels, loops, arm, banks):
    """Model-generated snapshot banks on training anchors;
    samples keep true dl targets (rollout-aware phase)."""
    gen_banks = {}
    for n in loops:
        for a in ANCHORS:
            F = cache[(n, a)].reshape(63, -1, 2).astype(np.float64)
            rgb = cell_rgb(panels[n][a + 2])
            bank = banks[(n, a)].copy()
            cum = F[2].copy()
            dl_true = np.zeros_like(F); dl_true[1:] = F[1:] - F[:-1]
            prev_dl = dl_true[2].copy()
            for t in range(3, 63):
                pred, _ = p.predict_np(window(bank, t, arm)[None])
                dl = np.clip(pred[0] * 2, -8, 8).astype(np.float64)
                cum = cum + dl
                bank[t] = snapshot_base(dl, prev_dl, cum, rgb, arm)
                prev_dl = dl
            gen_banks[(n, a)] = bank
    return gen_banks

def generate(p, cache, panels, held, arm, banks, stories):
    F = cache[(held, 0)].reshape(63, -1, 2).astype(np.float64)
    rgb = cell_rgb(panels[held][2])
    bank = banks[(held, 0)].copy()
    cum = F[2].copy(); flows, gate = [], []
    dl_true = np.zeros_like(F); dl_true[1:] = F[1:] - F[:-1]
    prev_dl = dl_true[2].copy()
    for t in range(3, 63):
        pred, story = p.predict_np(window(bank, t, arm)[None])
        gate.append(np.abs(story[0] - stories[(held, 0)][t]).mean())
        dl = np.clip(pred[0] * 2, -8, 8).astype(np.float64)
        cum = cum + dl; flows.append(cum.copy())
        bank[t] = snapshot_base(dl, prev_dl, cum, rgb, arm)
        prev_dl = dl
    seed = panels[held][2]
    gen = np.stack([warp_panel(seed, f.reshape(G, G, 2), block=32)
                    for f in flows])
    return gen, round(float(np.mean(gate)), 4)

def train_task(held, arm, cache, panels, banks, stories, targets):
    import torch as th
    ck = os.path.join(OUT, f"ckpt_{held}_{arm}.pt")
    loops = [n for n in LOOPS if n != held]
    X, Y, St = samples(banks, stories, targets, loops, arm)
    if os.path.exists(ck):
        p = make_model(arm); p.load_state_dict(th.load(ck)); p.eval()
        return p, [0.0, 0.0], len(X)
    p = make_model(arm); p, la = train(p, X, Y, St, EPOCHS_A)
    gb = rollout_bank(p, cache, panels, loops, arm, banks)
    Xr, Yr, Sr = samples(gb, stories, targets, loops, arm)
    p, lb = train(p, np.concatenate([X, Xr]),
                  np.concatenate([Y, Yr]), np.concatenate([St, Sr]),
                  EPOCHS_B, seed=43)
    th.save(p.state_dict(), ck)
    return p, la + lb, len(X)

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE46_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k]
             for k in z.files}
    bank_by_arm = {}
    for arm in ARMS:
        key = "snapshot_raw" if arm == "snapshot_raw" else "snapshot_trace"
        if key not in bank_by_arm:
            bank_by_arm[key] = build_bank(cache, panels, key)
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "owner_idea": "frames as snapshots, many shots trace; "
                         "TinyTunes displacement ministries/story/gate",
           "representation": f"S={S} snapshots x 225 cells; B 27ch "
                             "ministries, C 11ch raw, D shuffled time",
           "params": {a: sum(p.numel() for p in make_model(a).parameters())
                      for a in ARMS},
           "epochs": [EPOCHS_A, EPOCHS_B],
           "refs": {"race44_with_fork_mae": 25.9338,
                    "race45_wta_best_mae": 24.4637, "copy_mae": 22.13,
                    "oracle_mae": 19.2446},
           "external_intelligence_in_loop": False, "folds": {}}
    trained = {}
    for held in LOOPS:
        for arm in ARMS:
            key = "snapshot_raw" if arm == "snapshot_raw" else "snapshot_trace"
            banks, stories, targets = bank_by_arm[key]
            p, l, nx = train_task(held, arm, cache, panels,
                                  banks, stories, targets)
            trained[(held, arm)] = (p, l)
            print("trained", held, arm, [round(l[0], 5), round(l[-1], 5)],
                  f"{time.time()-t0:.0f}s", flush=True)
    idle_vid = None
    for held in LOOPS:
        seed, actual = panels[held][2], panels[held][3:63]
        F = cache[(held, 0)]
        oracle = np.stack([warp_panel(seed, F[t], block=32)
                           for t in range(3, 63)])
        fold = {"oracle_cum": metrics(oracle, actual),
                "copy": metrics(np.repeat(seed[None], 60, 0), actual)}
        gens = {}
        for arm in ARMS:
            key = "snapshot_raw" if arm == "snapshot_raw" else "snapshot_trace"
            banks, stories, _ = bank_by_arm[key]
            g, gate = generate(trained[(held, arm)][0], cache, panels,
                               held, arm, banks, stories)
            gens[arm] = g
            fold[arm] = metrics(g, actual)
            fold[arm]["story_gate_err"] = gate
            fold[arm]["train_loss"] = [
                round(trained[(held, arm)][1][0], 5),
                round(trained[(held, arm)][1][-1], 5)]
        res["folds"][held] = fold
        print(held, json.dumps({a: fold[a]["mae_vs_actual"]
                                for a in ARMS + ("copy",)}), flush=True)
        if held == "idle":
            idle_vid = (actual, gens["snapshot_trace"],
                        gens["snapshot_raw"], np.repeat(seed[None], 60, 0))
    res["mean"] = {}
    for a in ARMS + ("oracle_cum", "copy"):
        res["mean"][a] = {k: round(float(np.mean(
            [res["folds"][h][a][k] for h in LOOPS
             if res["folds"][h][a][k] is not None])), 4)
            for k in ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                      "boundary16_median")}
        if a in ARMS:
            res["mean"][a]["story_gate_err"] = round(float(np.mean(
                [res["folds"][h][a]["story_gate_err"] for h in LOOPS])), 4)
    B, C, Dm = (res["mean"]["snapshot_trace"], res["mean"]["snapshot_raw"],
                res["mean"]["snapshot_shuffled_time"])
    res["bars"] = {
        "B1_trace_mae_lt_copy": B["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"],
        "B2_trace_ratio_0.5_1.5": 0.5 <= B["spacing_ratio"] <= 1.5,
        "B3_trace_corr_gt_0.3": (B["spacing_corr"] or 0) > 0.3,
        "B4_trace_lt_race45_wta": B["mae_vs_actual"] < 24.4637,
        "B5_trace_lt_raw": B["mae_vs_actual"] < C["mae_vs_actual"],
        "B6_trace_lt_shuffled_time": B["mae_vs_actual"] < Dm["mae_vs_actual"],
        "B7_raw_lt_race44_control": C["mae_vs_actual"] < 25.9338}
    res["step3_pass"] = bool(res["bars"]["B1_trace_mae_lt_copy"]
        and res["bars"]["B2_trace_ratio_0.5_1.5"]
        and res["bars"]["B3_trace_corr_gt_0.3"])
    res["kill_criterion_triggered"] = bool(
        B["mae_vs_actual"] >= 25.9338 and C["mae_vs_actual"] >= 25.9338)
    actual, gb, gc, copy = idle_vid
    vid = np.concatenate([actual] + [np.clip(np.round(g), 0, 255)
                                     .astype(np.uint8) for g in (gb, gc)]
                         + [copy], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1920x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_trace_vs_raw_vs_copy_idle_loco.mp4")],
        input=vid.tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1920x480", "-i", "-",
        os.path.join(OUT, "mid.png")], input=vid[30].tobytes(), check=True)
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"; res["likeness"] = "UNKNOWN owner eyes"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean": res["mean"], "bars": res["bars"],
                      "step3_pass": res["step3_pass"],
                      "kill": res["kill_criterion_triggered"]}, indent=1))

if __name__ == "__main__":
    main()
