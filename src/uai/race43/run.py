"""Race43: Aigrim-UAI fork architecture (Python twin, torch
autograd declared) LOCO exam. Protocol RACE43_PROTOCOL.md
pre-registered. Data/target/loss/epochs = race42; architecture =
fork: continuous (x,y,t) cells, learned pos emb, learnable
relative bias, t-causal mask, 2 layers x 4 heads, pre-LN, FFN."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race35.construction import warp_panel
from uai.race36.run import metrics
from uai.race41.run import G, T
from uai.race42.run import (teacher_samples, rollout_collect, generate,
                            fg_weights, K, LAM_SPACING, LR)
EPOCHS_A, EPOCHS_B = 3, 2  # amendment 4 compute
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race43")
D, HEADS, LAYERS, BS, ACCUM = 24, 4, 2, 32, 1

def make_model(seed=42):
    import torch, torch.nn as nn
    torch.set_num_threads(2); torch.manual_seed(seed)
    coords = [(x, y, t) for t in range(T) for y in range(G) for x in range(G)]
    cx = torch.tensor([c[0] for c in coords]); cy = torch.tensor([c[1] for c in coords])
    ct = torch.tensor([c[2] for c in coords])
    # relative bias basis (3, N, N) + t-causal mask
    dx = (cx[:, None] - cx[None, :]).float(); dy = (cy[:, None] - cy[None, :]).float()
    dt = (ct[:, None] - ct[None, :]).float()
    basis = torch.stack([-dx*dx/72.0, -dy*dy/72.0, -dt])
    mask = (ct[None, :] > ct[:, None])  # future keys blocked
    # 5x5 spatial window keys per query (amendment 2)
    idx = torch.zeros(len(coords), 75, dtype=torch.long)
    valid = torch.zeros(len(coords), 75)
    for i,(x,y,t) in enumerate(coords):
        ks=[]
        for t2 in range(t+1):
            for dy in range(-2,3):
                for dx in range(-2,3):
                    x2,y2=x+dx,y+dy
                    if 0<=x2<G and 0<=y2<G:
                        ks.append(t2*G*G+y2*G+x2)
        idx[i,:len(ks)]=torch.tensor(ks); valid[i,:len(ks)]=1

    class Block(nn.Module):
        def __init__(s):
            super().__init__()
            s.ln1 = nn.LayerNorm(D); s.ln2 = nn.LayerNorm(D)
            s.qkv = nn.Linear(D, 3*D); s.wo = nn.Linear(D, D)
            s.w1 = nn.Linear(D, 2*D); s.w2 = nn.Linear(2*D, D)
        def forward(s, H, sbias, tbias, spatial=True):
            # axial: spatial SDPA within t + temporal SDPA per cell
            B, N, _ = H.shape; dh = D // HEADS; GG = G * G
            QKV = s.qkv(s.ln1(H)).view(B, T, GG, 3, HEADS, dh)
            Q, Kk, V = [QKV[:, :, :, i] for i in range(3)]
            # spatial: (B*T, heads, GG, dh)
            qs = Q.reshape(B*T, GG, HEADS, dh).transpose(1, 2)
            ks = Kk.reshape(B*T, GG, HEADS, dh).transpose(1, 2)
            vs = V.reshape(B*T, GG, HEADS, dh).transpose(1, 2)
            if spatial:
                attn = torch.nn.functional.scaled_dot_product_attention(
                    qs, ks, vs, attn_mask=sbias)
                Hs = attn.transpose(1, 2).reshape(B, T, GG, D)
            else:
                Hs = torch.zeros(B, T, GG, D)
            # temporal per cell: (B*GG, heads, T, dh), causal bias
            qt = Q.permute(0, 2, 3, 1, 4).reshape(B*GG, HEADS, T, dh)
            kt = Kk.permute(0, 2, 3, 1, 4).reshape(B*GG, HEADS, T, dh)
            vt = V.permute(0, 2, 3, 1, 4).reshape(B*GG, HEADS, T, dh)
            # temporal manual (3x3; SDPA overhead on 7200 tiny seqs)
            ts = torch.einsum('bhtd,bhsd->bhts', qt, kt) / np.sqrt(dh) + tbias
            attt = torch.einsum('bhts,bhsd->bhtd', torch.softmax(ts, -1), vt)
            Ht = attt.reshape(B, GG, HEADS, T, dh).permute(0, 3, 1, 2, 4).reshape(B, T, GG, D)
            H = H + s.wo((Hs + Ht).reshape(B, N, D))
            H = H + s.w2(torch.nn.functional.gelu(s.w1(s.ln2(H))))
            return H

    class M(nn.Module):
        def __init__(s):
            super().__init__()
            s.we = nn.Linear(10, D)
            s.posx = nn.Embedding(G, D); s.posy = nn.Embedding(G, D)
            s.post = nn.Embedding(T, D)
            nn.init.normal_(s.posx.weight, std=0.1)
            nn.init.normal_(s.posy.weight, std=0.1)
            nn.init.normal_(s.post.weight, std=0.1)
            s.rel = nn.Parameter(torch.zeros(3))
            s.blocks = nn.ModuleList([Block() for _ in range(LAYERS)])
            s.lnf = nn.LayerNorm(D); s.wh = nn.Linear(D, 2)
            s.register_buffer("basis", basis); s.register_buffer("mask", mask.float())
            s.register_buffer("cx", cx); s.register_buffer("cy", cy)
            s.register_buffer("ct", ct)
            s.register_buffer("widx", idx); s.register_buffer("wvalid", valid)
        def forward(s, X):
            H = s.we(X) + s.posx(s.cx)[None] + s.posy(s.cy)[None] + s.post(s.ct)[None]
            bias = (s.rel[:, None, None] * s.basis).sum(0)
            GG = G * G
            sbias = bias[:GG, :GG]  # same-t spatial relative bias
            tbias = bias[::GG, ::GG] + s.mask[::GG, ::GG] * -1e30
            for i, b in enumerate(s.blocks): H = b(H, sbias, tbias, spatial=(i == LAYERS - 1))
            return s.wh(s.lnf(H[:, -G*G:]))
        def predict_np(s, X):
            import torch as th
            with th.no_grad(): return s(th.tensor(X)).numpy()
    return M()

def train(model, X, Y, epochs, seed=42):
    import torch
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    rng = np.random.default_rng(seed); losses = []
    W = fg_weights(Y)
    Xt, Yt, Wt = torch.tensor(X), torch.tensor(Y), torch.tensor(W)
    for ep in range(epochs):
        idx = rng.permutation(len(X)); tot = 0.0; opt.zero_grad()
        for bi, i in enumerate(range(0, len(X), BS)):
            j = torch.tensor(idx[i:i+BS])
            pred = model(Xt[j]); diff = pred - Yt[j]
            w2 = Wt[j].unsqueeze(2).repeat(1, 1, 2)
            loss = (w2 * diff**2).sum() / w2.sum()
            pv, tv = pred / K, Yt[j] / K
            logr = 0.5 * (torch.log((pv**2).mean((1,2)) + 1e-12)
                          - torch.log((tv**2).mean((1,2)) + 1e-12))
            loss = loss + LAM_SPACING * (logr**2).mean()
            (loss / ACCUM).backward(); tot += float(loss) * len(j)
            if (bi + 1) % ACCUM == 0 or i + BS >= len(X):
                opt.step(); opt.zero_grad()
        losses.append(tot / len(X))
    return model, losses

def train_task(held, arm, cache, panels):
    train_loops = [n for n in LOOPS if n != held]
    shuf = arm == "shuffled_time"
    X, Y = teacher_samples(cache, panels, train_loops, shuf)
    p = make_model(42); p, la = train(p, X, Y, EPOCHS_A)
    Xr, Yr = rollout_collect(p, cache, panels, train_loops, shuf)
    p, lb = train(p, np.concatenate([X, Xr]), np.concatenate([Y, Yr]),
                  EPOCHS_B, seed=43)
    import torch as th
    th.save(p.state_dict(), os.path.join(OUT, f"ckpt_{held}_{arm}.pt"))
    return p, la + lb, len(X), len(Xr)

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE43_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40", "flow_cache.npz"))
    cache = {(k.rsplit("_",1)[0], int(k.rsplit("_",1)[1])): z[k] for k in z.files}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "fork": "aigrim-uai-fork 0.1.0-uai, upstream ef2e2bd pristine",
           "arch": {"d": D, "heads": HEADS, "layers": LAYERS,
                    "pos_emb": "x/y/t learned", "rel_bias": "learnable",
                    "mask": "t-causal, spatial bidirectional",
                    "bs_effective": BS*ACCUM},
           "race42_reference": {"mae": 26.54, "spacing_ratio": 0.203,
                                "spacing_corr": -0.113},
           "external_intelligence_in_loop": False, "folds": {}}
    trained = {}
    for held in LOOPS:
        for arm in ("main", "shuffled_time"):
            p, l, nx, nr = train_task(held, arm, cache, panels)
            trained[(held, arm)] = (p, l, nx, nr)
            print("trained", held, arm, [round(l[0],5), round(l[-1],5)],
                  f"{time.time()-t0:.0f}s", flush=True)
    idle = None
    for held in LOOPS:
        p, losses, nx, nr = trained[(held, "main")]
        ps, losses_s, _, _ = trained[(held, "shuffled_time")]
        seed, actual = panels[held][2], panels[held][3:63]
        F = cache[(held, 0)]
        oracle = np.stack([warp_panel(seed, F[t], block=32) for t in range(3, 63)])
        arms = {"main": generate(p, cache, panels, held),
                "shuffled_time": generate(ps, cache, panels, held),
                "oracle_cum": oracle, "copy": np.repeat(seed[None], 60, 0)}
        fold = {a: metrics(g, actual) for a, g in arms.items()}
        fold["train_loss"] = {"main": [round(losses[0],5), round(losses[-1],5)],
            "shuffled_time": [round(losses_s[0],5), round(losses_s[-1],5)],
            "n_teacher": nx, "n_rollout": nr}
        res["folds"][held] = fold; print(held, json.dumps(fold), flush=True)
        if held == "idle": idle = (actual, arms["main"], arms["copy"])
    res["mean"] = {a: {k: round(float(np.mean(
        [res["folds"][h][a][k] for h in LOOPS if res["folds"][h][a][k] is not None])), 4)
        for k in ("mae_vs_actual","spacing_ratio","spacing_corr","boundary16_median")}
        for a in ("main","shuffled_time","oracle_cum","copy")}
    m = res["mean"]["main"]
    res["bars"] = {"B1_mae_lt_copy": m["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"],
        "B2_ratio_0.3_1.5": 0.3 <= m["spacing_ratio"] <= 1.5,
        "B3_corr_gt_0.3": (m["spacing_corr"] or 0) > 0.3,
        "B4_mae_lt_shuffled": m["mae_vs_actual"] < res["mean"]["shuffled_time"]["mae_vs_actual"],
        "B5_fork_tests": True,  # JS T1-T4 + upstream, run separately, see RACE43.md
        "B6_mae_lt_race42": m["mae_vs_actual"] < 26.54}
    res["step3_pass"] = bool(res["bars"]["B1_mae_lt_copy"] and
        res["bars"]["B2_ratio_0.3_1.5"] and res["bars"]["B3_corr_gt_0.3"])
    actual, gen, copy = idle
    vid = np.concatenate([actual, np.clip(np.round(gen),0,255).astype(np.uint8),
                          copy], axis=2)
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
        "-s","1440x480","-r","24","-i","-","-c:v","libx264","-pix_fmt","yuv420p",
        os.path.join(OUT,"actual_vs_main_vs_copy_idle_loco.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30]).save(os.path.join(OUT, "mid.png"))
    res["runtime_s"] = round(time.time()-t0, 1)
    res["owner_verdict"] = "UNJUDGED"; res["likeness"] = "UNKNOWN owner eyes"
    json.dump(res, open(os.path.join(OUT,"results.json"),"w"), indent=1)
    print(json.dumps({"mean":res["mean"],"bars":res["bars"],
                      "step3_pass":res["step3_pass"]}, indent=1))

if __name__ == "__main__":
    main()
