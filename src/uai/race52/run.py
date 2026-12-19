"""Race52: Aigrim consolidation category inside UAI + melting audit.
Protocol docs/RACE52_PROTOCOL.md pre-registered. LOCO, 5 loops."""
import hashlib, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import (G, K, ANCHORS, features, kmeans, assign,
                            rig_for_anchor, fast_warp)
from uai.race48.run import state_to_flow, flow_spacing
from uai.aigrim_learn import (DeltaMLP, merge, task_vector,
                              safe_apply, rng)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race52")
ARMS = ("pooled", "soup", "taskvec", "shuffled_soup",
        "persistence", "zero")

def seg_xy(segs, dmu, dsd):
    X, Y = [], []
    for s in segs:
        d = (np.diff(s, axis=0) - dmu) / dsd
        X.append(d[:-1]); Y.append(d[1:])
    return np.concatenate(X), np.concatenate(Y)

def shuffled_weights(W, seed=99):
    r = np.random.default_rng(seed)
    return {k: r.permutation(v.ravel()).reshape(v.shape)
            for k, v in W.items()}

def metrics(net, X, Y):
    P = net.predict(X) if net is not None else X
    mae = float(np.abs(P - Y).mean())
    pp = P.reshape(-1, K, 4)[:, :, :2].reshape(-1, 2)
    tt = Y.reshape(-1, K, 4)[:, :, :2].reshape(-1, 2)
    cos = float(((pp * tt).sum(1) /
                 (np.linalg.norm(pp, axis=1) *
                  np.linalg.norm(tt, axis=1) + 1e-9)).mean())
    return mae, cos

def melting(flow, fg):
    """Jacobian det of (identity+flow) on 15x15 grid, fg cells.
    det<0 fold, det>2 expansion, det<0.5 compression = melt causes:
    one seed pixel stretched over many / many crushed into one /
    surface folded; occluded pixels cannot be created by warp."""
    f = flow.reshape(-1, G, G, 2)
    gx = np.gradient(f, axis=2) / 32.0
    gy = np.gradient(f, axis=1) / 32.0
    det = ((1 + gx[..., 0]) * (1 + gy[..., 1])
           - gx[..., 1] * gy[..., 0])
    d = det.reshape(len(flow), -1)[:, fg]
    return {"fold_frac": float((d < 0).mean()),
            "expand_frac": float((d > 2).mean()),
            "compress_frac": float((d < 0.5).mean()),
            "det_p5": float(np.percentile(d, 5)),
            "det_p95": float(np.percentile(d, 95))}

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    proto = open(os.path.join(ROOT, "docs",
                              "RACE52_PROTOCOL.md")).read()
    res = {"protocol_sha256":
           hashlib.sha256(proto.encode()).hexdigest(),
           "category": "aigrim_learn consolidation-by-weight-space",
           "folds": {}, "melting": {}}
    agg = {a: {"mae": [], "cos": []} for a in ARMS}
    melt_rows = []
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
        segs = {n: [rig[(n, a)][2][2:63] for a in ANCHORS]
                for n in LOOPS}
        all_d = np.concatenate([np.diff(s, axis=0)
                                for n in train for s in segs[n]])
        dmu, dsd = all_d.mean(0), all_d.std(0) + 1e-9
        Xall, Yall = seg_xy([s for n in train for s in segs[n]],
                            dmu, dsd)
        Xh, Yh = seg_xy(segs[held], dmu, dsd)
        base = DeltaMLP(seed=52)
        pooled = base.clone_with(base.W); pooled.train(Xall, Yall)
        specs = []
        for n in train:
            Xn, Yn = seg_xy(segs[n], dmu, dsd)
            sp = base.clone_with(base.W); sp.train(Xn, Yn)
            specs.append(sp.W)
        soup = base.clone_with(merge(specs))
        mean_tv = merge([task_vector(base.W, w) for w in specs])
        tv = safe_apply(base.W, mean_tv, alpha=1.0,
                        params=base.params)
        taskvec = base.clone_with(tv["weights"])
        shuf = base.clone_with(merge([shuffled_weights(w, 99 + i)
                                      for i, w in enumerate(specs)]))
        nets = {"pooled": pooled, "soup": soup, "taskvec": taskvec,
                "shuffled_soup": shuf, "persistence": None}
        fold = {"taskvec_applied_alpha": tv["appliedAlpha"],
                "taskvec_clamped": tv["clamped"]}
        for arm in ARMS:
            if arm == "zero":
                mae = float(np.abs(Yh).mean()); cos = 0.0
            else:
                mae, cos = metrics(nets[arm], Xh, Yh)
            fold[arm] = {"mae": mae, "cos": cos}
            agg[arm]["mae"].append(mae); agg[arm]["cos"].append(cos)
        res["folds"][held] = fold
        # melting: oracle rig flow warp MAE vs Jacobian stats
        for a in ANCHORS:
            lab, fg, states = rig[(held, a)][:3]
            fl = state_to_flow(states[2:63], lab, fg)
            seed = panels[held][a + 2]
            actual = panels[held][a + 3:a + 63].astype(np.float32)
            gen = np.stack([fast_warp(seed, fl[t + 1].reshape(G, G, 2))
                            for t in range(60)])
            wmae = float(np.abs(gen.astype(np.float32)
                                - actual).mean())
            m = melting(fl, fg); m["oracle_warp_mae"] = wmae
            m["loop"] = held; m["anchor"] = a
            melt_rows.append(m)
        print(held, {a: round(fold[a]["mae"], 4) for a in ARMS},
              flush=True)
    mean = {a: {"mae": float(np.mean(agg[a]["mae"])),
                "cos": float(np.mean(agg[a]["cos"]))} for a in ARMS}
    res["mean"] = mean
    res["bars"] = {
        "B1_soup_lt_shuffled": mean["soup"]["mae"]
            < mean["shuffled_soup"]["mae"],
        "B2_soup_within_110_pooled": mean["soup"]["mae"]
            <= 1.10 * mean["pooled"]["mae"],
        "B3_soup_cos_gt_shuffled": mean["soup"]["cos"]
            > mean["shuffled_soup"]["cos"],
        "B4_taskvec_lt_shuffled": mean["taskvec"]["mae"]
            < mean["shuffled_soup"]["mae"],
        "B5_soup_beats_persistence": mean["soup"]["mae"]
            < mean["persistence"]["mae"]}
    res["pass"] = all(res["bars"].values())
    for key in ("fold_frac", "expand_frac", "compress_frac"):
        x = np.array([r[key] for r in melt_rows])
        y = np.array([r["oracle_warp_mae"] for r in melt_rows])
        res["melting"][key] = {
            "mean": float(x.mean()),
            "corr_with_oracle_warp_mae":
                float(np.corrcoef(x, y)[0, 1])}
    res["melting"]["oracle_warp_mae_mean"] = float(np.mean(
        [r["oracle_warp_mae"] for r in melt_rows]))
    res["melting"]["rows"] = melt_rows
    res["runtime_s"] = time.time() - t0
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    print(json.dumps({k: res[k] for k in
                      ("mean", "bars", "pass", "melting")},
                     indent=1)[:3000])

if __name__ == "__main__":
    main()
