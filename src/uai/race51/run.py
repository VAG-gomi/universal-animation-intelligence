"""Race51: fear-to-body + camera clock + direction/magnitude
loss, neuron-attached to warp. Protocol RACE51_PROTOCOL.md
pre-registered sha 70b5549e. LOCO unseen, 5 loops only."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
try:
    import PIL  # noqa
except ImportError:  # torch venv lacks PIL; eye.py imports it
    import types
    _pil = types.ModuleType("PIL"); _pil.Image = object
    sys.modules["PIL"] = _pil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import (G, K, ANCHORS, CENTRES, features,
                            kmeans, assign, rig_for_anchor)
from uai.race48.run import state_to_flow, flow_spacing

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race51")
EPOCHS, HID, LR, SEED = 100, 64, 3e-3, 51
EPS = 1e-6

def fear_vec(states, lab, fg):
    """Seed motion only (t=0..2): inward, downward, shrink, speed.
    Part pivots from states; centroid from part centres."""
    piv = states[:3].reshape(3, K, 4)[:, :, :2]      # (3,K,2)
    vel = (piv[2] - piv[0]) / 2.0                     # (K,2)
    centres = np.zeros((K, 2))
    for j in range(K):
        m = fg & (lab == j)
        centres[j] = CENTRES[m].mean(0) if m.any() else [240, 240]
    body = centres.mean(0)
    to_body = body - centres
    to_body /= (np.linalg.norm(to_body, axis=1, keepdims=True) + EPS)
    inward = float((vel * to_body).sum(1).mean())
    downward = float(vel[:, 1].mean())
    speed = float(np.linalg.norm(vel, axis=1).mean())
    spread0 = np.linalg.norm(piv[0] + centres - body, axis=1).mean()
    spread2 = np.linalg.norm(piv[2] + centres - body, axis=1).mean()
    shrink = float(spread0 - spread2)
    return np.array([inward, downward, shrink, speed], np.float64)

def warp_torch(seed, flow15):
    """Backward warp own pixels, bilinear. seed (480,480,3) uint8,
    flow15 (225,2) px displacement vs seed."""
    import torch, torch.nn.functional as F
    fl = torch.tensor(flow15.reshape(G, G, 2), dtype=torch.float32)
    fl = fl.permute(2, 0, 1)[None]
    fl = F.interpolate(fl, size=(480, 480), mode="bilinear",
                       align_corners=True)[0].permute(1, 2, 0).numpy()
    xs, ys = np.meshgrid(np.arange(480, dtype=np.float32),
                         np.arange(480, dtype=np.float32))
    gx = ((xs - fl[:, :, 0]) / 479.0) * 2 - 1
    gy = ((ys - fl[:, :, 1]) / 479.0) * 2 - 1
    grid = torch.tensor(np.stack([gx, gy], -1)[None], dtype=torch.float32)
    img = torch.tensor(seed, dtype=torch.float32).permute(2, 0, 1)[None]
    out = F.grid_sample(img, grid, mode="bilinear",
                        padding_mode="border", align_corners=True)
    return out[0].permute(1, 2, 0).numpy()

def build_model():
    import torch, torch.nn as nn
    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.gru = nn.GRU(48 + 4 + 3, HID, batch_first=True)
            self.head = nn.Linear(HID, 48)
            self.gate = nn.Linear(HID, 1)
            self.film = nn.Linear(4, K * 2)   # fear -> per-part scale/shift
            with torch.no_grad():
                self.film.weight.mul_(0.1); self.film.bias.zero_()
                self.head.weight.mul_(0.1); self.head.bias.zero_()
        def step(self, x, fear, h):
            out, h = self.gru(x[:, None, :], h)
            z = out[:, 0]
            delta = self.head(z).view(-1, K, 4)
            fs = self.film(fear).view(-1, K, 2)
            delta = delta * (1 + 0.5 * torch.tanh(fs[:, :, :1])) \
                + 0.1 * fs[:, :, 1:]
            g = 2 * torch.sigmoid(self.gate(z))       # (B,1) clock
            return (delta.reshape(-1, 48) * g), g[:, 0], h
    return Net()

def train_arm(arm, segs, fears, gates_tgt, dmu, dsd, fmu, fsd):
    """Batched over segments. segs: list (61,48). Returns model."""
    import torch
    torch.manual_seed(SEED); np.random.seed(SEED)
    net = build_model()
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    D = torch.tensor(np.stack([((np.diff(s, axis=0) - dmu) / dsd)
                               for s in segs]).astype(np.float32))
    Fv = np.stack([((f - fmu) / fsd) for f in fears]).astype(np.float32)
    if arm == "mse_control":
        Fv = np.zeros_like(Fv)
    fear = torch.tensor(Fv)
    GT = torch.tensor(np.stack([g[1:60] for g in gates_tgt])
                      .astype(np.float32))
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, EPOCHS)
    B = len(segs)
    for ep in range(EPOCHS):
        opt.zero_grad()
        h = None; prev_g = torch.zeros(B)
        preds, gates = [], []
        for t in range(59):
            prog = t / 59.0
            clock = torch.zeros(B, 3)
            if arm != "mse_control":
                clock[:, 0] = np.sin(2*np.pi*prog)
                clock[:, 1] = np.cos(2*np.pi*prog)
                clock[:, 2] = prev_g.detach()
            x = torch.cat([D[:, t], fear, clock], 1)
            pred, g, h = net.step(x, fear, h)
            prev_g = g; preds.append(pred); gates.append(g)
        pred = torch.stack(preds, 1); gate = torch.stack(gates, 1)
        true = D[:, 1:]
        if arm == "mse_control":
            loss = ((pred - true) ** 2).mean()
        else:
            mse = ((pred - true) ** 2).mean()
            pp = pred.view(B, 59, K, 4)[:, :, :, :2].reshape(-1, 2)
            tt = true.view(B, 59, K, 4)[:, :, :, :2].reshape(-1, 2)
            cos = (pp * tt).sum(1) / (pp.norm(dim=1) *
                                      tt.norm(dim=1) + 1e-6)
            dir_l = (1 - cos).mean()
            mag_l = (torch.log(pp.norm(dim=1) + 1e-3) -
                     torch.log(tt.norm(dim=1) + 1e-3)).abs().mean()
            loss = mse + dir_l + 0.5 * mag_l \
                + 0.1 * ((gate - GT) ** 2).mean()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5.0)
        opt.step(); sched.step()
    return net

def generate(net, arm, seed_states, fear, dmu, dsd, fmu, fsd):
    """Autoregressive 60 steps from seed delta. Returns states
    (61,48) t=2..62 and gates (60,)."""
    import torch
    net.eval()
    fv = np.zeros(4, np.float32) if arm == "mse_control" \
        else ((fear - fmu) / fsd).astype(np.float32)
    fear_t = torch.tensor(fv)[None]
    d0 = ((seed_states[2] - seed_states[1]) - dmu) / dsd
    prev = torch.tensor(d0.astype(np.float32))[None]
    h = None; prev_g = torch.zeros(1)
    states = [seed_states[2].copy()]; gates = []
    with torch.no_grad():
        for t in range(60):
            prog = t / 59.0
            clock = torch.tensor([[np.sin(2*np.pi*prog),
                                   np.cos(2*np.pi*prog), 0.0]],
                                 dtype=torch.float32)
            if arm == "mse_control":
                clock = torch.zeros(1, 3)
            else:
                clock[0, 2] = prev_g
            x = torch.cat([prev, fear_t, clock], 1)
            pred, g, h = net.step(x, fear_t, h)
            prev_g = g; gates.append(float(g[0]))
            delta = pred[0].numpy() * dsd + dmu
            states.append(states[-1] + delta)
            prev = pred
    return np.stack(states), np.array(gates)

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs",
                              "RACE51_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    arms = ("main", "mse_control", "shuffled_pure", "copy",
            "oracle_rig")
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "exam": "LOCO unseen; fear+camera-clock+dir/mag loss; "
                   "anatomy UNKNOWN; replication != unseen",
           "external_intelligence_in_loop": False, "folds": {}}
    idle_vid = None
    for held in LOOPS:
        train = [n for n in LOOPS if n != held]
        Xtr = []
        for n in train:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                Xtr.append(feat[fg])
        C = kmeans(np.concatenate(Xtr))
        rig = {}
        for n in LOOPS:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                lab = assign(feat, fg, C)
                rig[(n, a)] = (lab, fg) + rig_for_anchor(
                    cache[(n, a)], lab, fg)
        tr_segs = [rig[(n, a)][2][2:63] for n in train for a in ANCHORS]
        tr_fears = [fear_vec(rig[(n, a)][2], rig[(n, a)][0],
                             rig[(n, a)][1])
                    for n in train for a in ANCHORS]
        all_d = np.concatenate([np.diff(s, axis=0) for s in tr_segs])
        dmu, dsd = all_d.mean(0), all_d.std(0) + 1e-9
        fmu = np.stack(tr_fears).mean(0)
        fsd = np.stack(tr_fears).std(0) + 1e-9
        # clock gate targets from training spacing median
        tr_spacing = []
        for (n, a), s in zip([(n, a) for n in train for a in ANCHORS],
                             tr_segs):
            fl = state_to_flow(s, rig[(n, a)][0], rig[(n, a)][1])
            tr_spacing.append(flow_spacing(fl, rig[(n, a)][1]))
        med_sp = float(np.median(np.concatenate(tr_spacing)))
        gates_tgt = [np.clip(np.concatenate([[med_sp], sp]) / med_sp,
                             0, 2) for sp in tr_spacing]
        rng = np.random.default_rng(SEED)
        perm = rng.permutation(len(tr_segs))
        models = {}
        models["main"] = train_arm("main", tr_segs, tr_fears,
                                   gates_tgt, dmu, dsd, fmu, fsd)
        models["mse_control"] = train_arm("mse_control", tr_segs,
                                          tr_fears, gates_tgt,
                                          dmu, dsd, fmu, fsd)
        models["shuffled_pure"] = train_arm(
            "main", tr_segs, [tr_fears[i] for i in perm],
            [gates_tgt[i] for i in perm], dmu, dsd, fmu, fsd)
        held_fears = [fear_vec(rig[(held, a)][2], rig[(held, a)][0],
                               rig[(held, a)][1]) for a in ANCHORS]
        hperm = rng.permutation(len(ANCHORS))
        mae = {k: [] for k in arms}
        sp_ratio = {k: [] for k in arms[:3]}
        sp_corr = {k: [] for k in arms[:3]}
        dir_cos = {k: [] for k in arms[:3]}
        gate_corr = {k: [] for k in ("main", "shuffled_pure")}
        gate_lo, gate_hi = [], []
        for ai, a in enumerate(ANCHORS):
            lab, fg, states = rig[(held, a)][:3]
            seed = panels[held][a + 2]
            actual = panels[held][a + 3:a + 63].astype(np.float32)
            true_fl = state_to_flow(states[2:63], lab, fg)
            true_sp = flow_spacing(true_fl, fg)
            gen_states = {}
            gen_states["main"], g_main = generate(
                models["main"], "main", states, held_fears[ai],
                dmu, dsd, fmu, fsd)
            gen_states["mse_control"], _ = generate(
                models["mse_control"], "mse_control", states,
                held_fears[ai], dmu, dsd, fmu, fsd)
            gen_states["shuffled_pure"], g_shuf = generate(
                models["shuffled_pure"], "main", states,
                held_fears[hperm[ai]], dmu, dsd, fmu, fsd)
            gen_states["oracle_rig"] = states[2:63]
            for arm in arms:
                if arm == "copy":
                    mae[arm].append(float(np.abs(
                        seed.astype(np.float32)[None] - actual).mean()))
                    continue
                fl = state_to_flow(gen_states[arm], lab, fg)
                gen = np.stack([warp_torch(seed, fl[t + 1])
                                for t in range(60)])
                mae[arm].append(float(np.abs(gen - actual).mean()))
                if held == "idle" and a == 0 and arm in (
                        "main", "mse_control", "shuffled_pure"):
                    if idle_vid is None:
                        idle_vid = {"actual": actual, "seed": seed}
                    idle_vid[arm] = gen
                if arm in sp_ratio:
                    sp = flow_spacing(fl, fg)
                    sp_ratio[arm].append(float(sp.mean() /
                                               (true_sp.mean() + EPS)))
                    sp_corr[arm].append(float(np.corrcoef(
                        sp, true_sp)[0, 1]) if sp.std() > EPS else 0.0)
                    pv = np.diff(gen_states[arm], axis=0).reshape(
                        60, K, 4)[:, :, :2].reshape(-1, 2)
                    tv = np.diff(states[2:63], axis=0).reshape(
                        60, K, 4)[:, :, :2].reshape(-1, 2)
                    cos = (pv * tv).sum(1) / (
                        np.linalg.norm(pv, axis=1) *
                        np.linalg.norm(tv, axis=1) + EPS)
                    dir_cos[arm].append(float(cos.mean()))
            for arm, g in (("main", g_main),
                           ("shuffled_pure", g_shuf)):
                gate_corr[arm].append(float(np.corrcoef(
                    g, true_sp)[0, 1]) if g.std() > EPS else 0.0)
            q1, q3 = np.quantile(true_sp, [0.25, 0.75])
            gate_lo.append(float(g_main[true_sp <= q1].mean()))
            gate_hi.append(float(g_main[true_sp >= q3].mean()))
        fold = {
            "warp_mae": {k: round(float(np.mean(v)), 4)
                         for k, v in mae.items()},
            "spacing_ratio": {k: round(float(np.mean(v)), 4)
                              for k, v in sp_ratio.items()},
            "spacing_corr": {k: round(float(np.mean(v)), 4)
                             for k, v in sp_corr.items()},
            "direction_cosine": {k: round(float(np.mean(v)), 4)
                                 for k, v in dir_cos.items()},
            "gate_spacing_corr": {k: round(float(np.mean(v)), 4)
                                  for k, v in gate_corr.items()},
            "gate_hold_quartile": round(float(np.mean(gate_lo)), 4),
            "gate_snap_quartile": round(float(np.mean(gate_hi)), 4),
        }
        res["folds"][held] = fold
        print(held, json.dumps(fold), flush=True)
    def mean_of(sec, key):
        return round(float(np.mean(
            [res["folds"][h][sec][key] for h in LOOPS])), 4)
    res["mean"] = {
        "warp_mae": {k: mean_of("warp_mae", k) for k in arms},
        "spacing_ratio": {k: mean_of("spacing_ratio", k)
                          for k in arms[:3]},
        "spacing_corr": {k: mean_of("spacing_corr", k)
                         for k in arms[:3]},
        "direction_cosine": {k: mean_of("direction_cosine", k)
                             for k in arms[:3]},
        "gate_spacing_corr": {k: mean_of("gate_spacing_corr", k)
                              for k in ("main", "shuffled_pure")},
        "gate_hold_quartile": round(float(np.mean(
            [res["folds"][h]["gate_hold_quartile"] for h in LOOPS])), 4),
        "gate_snap_quartile": round(float(np.mean(
            [res["folds"][h]["gate_snap_quartile"] for h in LOOPS])), 4),
    }
    m = res["mean"]
    bars = {
        "B1_main_mae_lt_copy": m["warp_mae"]["main"] < m["warp_mae"]["copy"],
        "B2_main_mae_lt_mse": m["warp_mae"]["main"] < m["warp_mae"]["mse_control"],
        "B3_main_mae_lt_shuffled": m["warp_mae"]["main"] < m["warp_mae"]["shuffled_pure"],
        "B4_spacing_ratio_0.5_1.5": 0.5 <= m["spacing_ratio"]["main"] <= 1.5,
        "B5_spacing_corr_gt_0.3": m["spacing_corr"]["main"] > 0.3,
        "B6_direction_pos_and_gt_shuffled": (
            m["direction_cosine"]["main"] > 0 and
            m["direction_cosine"]["main"] >
            m["direction_cosine"]["shuffled_pure"]),
        "B7_gate_corr_gt_0.2_and_gt_shuffled": (
            m["gate_spacing_corr"]["main"] > 0.2 and
            m["gate_spacing_corr"]["main"] >
            m["gate_spacing_corr"]["shuffled_pure"]),
        "B8_snap_gate_gt_hold_gate":
            m["gate_snap_quartile"] > m["gate_hold_quartile"],
    }
    res["bars"] = {k: bool(v) for k, v in bars.items()}
    res["race51_pass"] = bool(all(bars.values()))
    res["kill_triggered"] = bool(not bars["B3_main_mae_lt_shuffled"]
                                 or not bars["B6_direction_pos_and_gt_shuffled"])
    res["step3_unseen_pass"] = bool(res["race51_pass"])
    res["likeness"] = "UNKNOWN - owner eyes"
    res["runtime_s"] = round(time.time() - t0, 1)
    # video actual | main | mse_control | shuffled | copy (idle)
    cols = [idle_vid["actual"], idle_vid["main"],
            idle_vid["mse_control"], idle_vid["shuffled_pure"],
            np.repeat(idle_vid["seed"][None].astype(np.float32), 60, 0)]
    vid = np.concatenate([np.clip(c, 0, 255).astype(np.uint8)
                          for c in cols], axis=2)
    raw = os.path.join(OUT, "vid.raw")
    vid.tofile(raw)
    out_mp4 = os.path.join(OUT, "actual_vs_main_vs_mse_vs_shuffled_vs_copy_idle_loco.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt",
                    "rgb24", "-s", f"{vid.shape[2]}x{vid.shape[1]}",
                    "-r", "24", "-i", raw, "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", out_mp4],
                   check=True, capture_output=True)
    os.remove(raw)
    # mid frame png via ffmpeg
    subprocess.run(["ffmpeg", "-y", "-i", out_mp4, "-vf",
                    "select='eq(n\\,30)'", "-vframes", "1",
                    os.path.join(OUT, "mid.png")],
                   check=True, capture_output=True)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res["mean"], indent=1))
    print("bars", res["bars"], "PASS", res["race51_pass"],
          "kill", res["kill_triggered"], "runtime", res["runtime_s"])

if __name__ == "__main__":
    main()
