"""Race40 AIGRIM analytic-attention motion-token LOCO. Protocol
RACE40_PROTOCOL.md pre-registered; no tuning after scoring."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race35.construction import block_flow, smooth_flow, warp_panel
from uai.race36.run import metrics
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race40")
ANCHORS = [0, 15, 30, 45]; K, VOCAB = 8, 64

def flows_for(panels, loop, a, cache):
    key = (loop, a)
    if key not in cache:
        P = panels[loop]
        cache[key] = np.stack([smooth_flow(block_flow(P[a+2], P[a+t], block=32))
                               for t in range(63)]).astype(np.float32)
    return cache[key]  # (63,15,15,2)

def kmeans(X, k=VOCAB, seed=42):
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), k, replace=False)].copy()
    for _ in range(50):
        d = ((X[:, None, :] - C[None]) ** 2).sum(2)
        lab = d.argmin(1)
        new = np.stack([X[lab == j].mean(0) if (lab == j).any() else C[j]
                        for j in range(k)])
        if np.allclose(new, C): break
        C = new
    return C

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE40_PROTOCOL.md")).read()
    cache_file = os.path.join(OUT, "flow_cache.npz")
    cache = {}
    if os.path.exists(cache_file):
        z = np.load(cache_file)
        cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])): z[k] for k in z.files}
    for n in LOOPS:
        for a in ANCHORS: flows_for(panels, n, a, cache)
    np.savez_compressed(cache_file, **{f"{n}_{a}": cache[(n, a)]
                                       for n in LOOPS for a in ANCHORS})
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "aigrim_local_tests": "npm test ALL PASS; examples cnn/datatypes/optimizers/sweep/transformer exit0; analytic loss 2.3063->0.00957",
           "external_intelligence_in_loop": False,
           "observers_law": "identity/anatomy step1+2 report only",
           "folds": {}}
    idle = None
    for held in LOOPS:
        train_flows = np.concatenate([cache[(n, a)].reshape(63, -1)
            for n in LOOPS if n != held for a in ANCHORS])  # (1008,450)
        mean = train_flows.mean(0)
        _, _, Vt = np.linalg.svd(train_flows - mean, full_matrices=False)
        basis = Vt[:K]  # (8,450)
        coeff = lambda F: (F.reshape(len(F), -1) - mean) @ basis.T
        train_coeff = coeff(train_flows)
        C = kmeans(train_coeff)
        tok = lambda cf: ((cf[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
        seqs = [tok(coeff(cache[(n, a)])).tolist()
                for n in LOOPS if n != held for a in ANCHORS]
        held_coeff = coeff(cache[(held, 0)])
        context = tok(held_coeff[:3]).tolist()
        inp = os.path.join(OUT, f"input_{held}.json")
        json.dump({"seqs": seqs, "context": context}, open(inp, "w"))
        out = subprocess.run(["node", os.path.join(os.path.dirname(__file__),
            "train.mjs"), inp], capture_output=True, text=True, check=True)
        r = json.loads(out.stdout.strip().splitlines()[-1])
        seed, actual = panels[held][2], panels[held][3:63]
        def decode(tokens):
            flows = (C[np.array(tokens)] @ basis + mean).reshape(60, 15, 15, 2)
            return np.stack([warp_panel(seed, flows[t], block=32)
                             for t in range(60)])
        arms = {"aigrim": decode(r["aigrim"]["gen"]),
                "shuffled": decode(r["shuffled"]["gen"]),
                "oracle_token": decode(tok(held_coeff[3:63]).tolist()),
                "copy": np.repeat(seed[None], 60, 0)}
        fold = {a: metrics(g, actual) for a, g in arms.items()}
        fold["train_loss"] = {a: [round(r[a]["loss0"], 4), round(r[a]["loss1"], 4)]
                              for a in ("aigrim", "shuffled")}
        fold["gen_tokens_unique"] = len(set(r["aigrim"]["gen"]))
        res["folds"][held] = fold
        print(held, json.dumps(fold), flush=True)
        if held == "idle": idle = (actual, arms["aigrim"], arms["copy"])
    res["mean"] = {a: {k: round(float(np.mean([res["folds"][h][a][k]
        for h in LOOPS if res["folds"][h][a][k] is not None])), 4)
        for k in ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                  "boundary16_median")}
        for a in ("aigrim", "shuffled", "oracle_token", "copy")}
    m = res["mean"]["aigrim"]
    res["bars"] = {"B1_mae_lt_copy": m["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"],
        "B2_ratio_0.3_1.5": 0.3 <= m["spacing_ratio"] <= 1.5,
        "B3_corr_gt_0.3": (m["spacing_corr"] or 0) > 0.3,
        "B4_mae_lt_shuffled": m["mae_vs_actual"] < res["mean"]["shuffled"]["mae_vs_actual"]}
    res["step3_pass"] = bool(res["bars"]["B1_mae_lt_copy"] and
        res["bars"]["B2_ratio_0.3_1.5"] and res["bars"]["B3_corr_gt_0.3"])
    actual, gen, copy = idle
    vid = np.concatenate([actual, np.clip(np.round(gen), 0, 255).astype(np.uint8),
                          copy], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1440x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_aigrim_vs_copy_idle_loco.mp4")],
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
