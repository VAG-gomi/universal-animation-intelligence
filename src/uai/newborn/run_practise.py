"""Step3 watch+practise runner. Protocol
WATCH_PRACTISE_STEP3_PROTOCOL.md pre-registered."""
import copy, hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import ANCHORS, K, assign, features as rig_features, kmeans, rig_for_anchor
from uai.newborn.core import warp_servant
from uai.newborn.contracts import Chunk
from uai.newborn.practise import features, interfere, label_of, train_arm

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "watch_practise_step3")
W, STARTS = 15, (3, 18, 33, 48)  # non-overlapping, researcher
ARMS = ("freeze", "mean_label", "single", "repeated10", "repeated",
        "curriculum", "curriculum_matched", "full", "shuffled_label")


def sections(states):
    disp = states[:, :K * 4].reshape(63, K, 4)[:, :, :2]
    out = []
    for s in STARTS:
        path = disp[s:s + W] - disp[s][None]
        out.append((disp[s].copy(), path))
    return out


def metrics(pred, Y):
    mae = float(np.abs(pred - Y).mean())
    end_err = float(np.linalg.norm(pred[:, -1] - Y[:, -1], axis=2).mean())
    pe, ye = pred[:, -1].mean(1), Y[:, -1].mean(1)
    cos = []
    for a, b in zip(pe, ye):
        na, nb = np.linalg.norm(a), np.linalg.norm(b)
        if na > 1e-6 and nb > 1e-6:
            cos.append(float(a @ b / (na * nb)))
    sp = np.linalg.norm(np.diff(pred, axis=1), axis=3).mean()
    sy = np.linalg.norm(np.diff(Y, axis=1), axis=3).mean()
    sign = float(np.mean([np.dot(a, b) > 0 for a, b in zip(pe, ye)]))
    return {"path_mae": round(mae, 4), "mid_mae": round(float(np.abs(pred[:,1:-1]-Y[:,1:-1]).mean()),4), "endpoint_err": round(end_err, 4),
            "correct_sign": round(sign, 4),
            "dir_cos": round(float(np.mean(cos)) if cos else 0.0, 4),
            "spacing_ratio": round(float(sp / sy) if sy else 0.0, 4)}


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    proto = open(os.path.join(ROOT, "docs",
                 "WATCH_PRACTISE_STEP3_PROTOCOL.md")).read()
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    agg = {a: [] for a in ARMS}
    retention = {"single": [], "full": []}
    per_fold = {}
    video = None
    for held in LOOPS:
        train = [n for n in LOOPS if n != held]
        Xtr = []
        for n in train:
            for a in ANCHORS:
                feat, fg = rig_features(panels[n][a + 2])
                Xtr.append(feat[fg])
        C = kmeans(np.concatenate(Xtr))
        rig = {}
        for n in LOOPS:
            for a in ANCHORS:
                feat, fg = rig_features(panels[n][a + 2])
                lab = assign(feat, fg, C)
                rig[(n, a)] = (lab, fg) + rig_for_anchor(
                    cache[(n, a)], lab, fg)
        def dataset(names):
            rows = []
            for n in names:
                for a in (0,):  # anchor0 only: anchors overlap
                    for start, path in sections(rig[(n, a)][2]):
                        sec, mag, _ = label_of(path)
                        rows.append((features(start, sec, mag),
                                     path, mag, sec))
            X = np.stack([r[0] for r in rows])
            Y = np.stack([r[1] for r in rows])
            return X, Y, np.array([r[2] for r in rows]), \
                np.array([r[3] for r in rows])
        X, Y, mags, secs = dataset(train)
        Xt, Yt, magt, sect = dataset([held])
        fold = {}
        # freeze + mean_label
        fold["freeze"] = metrics(np.zeros_like(Yt), Yt)
        mean_pred = np.zeros_like(Yt)
        for s in range(8):
            m = secs == s
            if m.any():
                mean_pred[sect == s] = Y[m].mean(0)
        fold["mean_label"] = metrics(mean_pred, Yt)
        models = {}
        for arm, ep in (("single", 60), ("repeated10", 10),
                        ("repeated", 60), ("curriculum", 60),
                        ("curriculum_matched", 95), ("full", 60)):
            base = "repeated" if arm == "repeated10" else \
                "curriculum" if arm == "curriculum_matched" else arm
            models[arm] = train_arm(X, Y, mags, base, epochs=ep)
            fold[arm] = metrics(models[arm].predict(Xt), Yt)
        # shuffled labels: permute label features in training
        rng = np.random.default_rng(7)
        Xs = X.copy(); perm = rng.permutation(len(X))
        Xs[:, K * 2:K * 2 + 11] = X[perm, K * 2:K * 2 + 11]
        ms = train_arm(Xs, Y, mags, "full")
        fold["shuffled_label"] = metrics(ms.predict(Xt), Yt)
        # retention: interference = opposite-direction sections
        # (sector+4) from training material, then re-test held
        opp = np.isin(secs, [(s + 4) % 8 for s in np.unique(sect)])
        for arm in ("single", "full"):
            before = fold[arm]["path_mae"]
            m2 = copy.deepcopy(models[arm])
            interfere(m2, X[opp], Y[opp])
            after = metrics(m2.predict(Xt), Yt)["path_mae"]
            retention[arm].append(round(after - before, 4))
        per_fold[held] = fold
        for a in ARMS:
            agg[a].append(fold[a])
        print(held, {a: fold[a]["path_mae"] for a in ARMS},
              flush=True)
        if held == "idle":
            lab, fg = rig[(held, 0)][0], rig[(held, 0)][1]
            seed = panels[held][2]
            # one held section: actual vs full vs single vs freeze
            i = int(np.argmax(magt))
            def chunk_of(path):
                p = path.copy(); p = p - p[0]
                mx = np.linalg.norm(p, axis=2).max()
                if mx > 24:
                    p *= 24.0 / mx
                return Chunk(held, 0, 0, p, "step3", None)
            video = (seed, lab, fg, chunk_of(Yt[i]),
                     chunk_of(models["full"].predict(Xt[i:i+1])[0]),
                     chunk_of(models["single"].predict(Xt[i:i+1])[0]))
    summary = {}
    for a in ARMS:
        summary[a] = {k: round(float(np.mean([f[k] for f in agg[a]])), 4)
                      for k in agg[a][0]}
    ret = {a: round(float(np.mean(v)), 4) for a, v in retention.items()}
    bars = {
        "B1_full_lt_single_mae": summary["full"]["path_mae"] < summary["single"]["path_mae"],
        "B2_full_lt_shuffled_mae": summary["full"]["path_mae"] < summary["shuffled_label"]["path_mae"],
        "B3_full_endpoint_lt_freeze": summary["full"]["endpoint_err"] < summary["freeze"]["endpoint_err"],
        "B4_dir_cos_gt_0.20_and_shuffled": summary["full"]["dir_cos"] > 0.20 and summary["full"]["dir_cos"] > summary["shuffled_label"]["dir_cos"],
        "B5_spacing_in_band": 0.4 <= summary["full"]["spacing_ratio"] <= 1.6,
        "B6_retention_full_better": ret["full"] < ret["single"],
        "B7_curriculum_le_repeated": summary["curriculum"]["path_mae"] <= summary["repeated"]["path_mae"],
        "B8_full_beats_matched_no_dream_review": summary["full"]["path_mae"] < summary["curriculum_matched"]["path_mae"],
        "B9_correct_sign": summary["full"]["correct_sign"] >= 0.70 and summary["full"]["correct_sign"] >= summary["shuffled_label"]["correct_sign"] + 0.15,
        "B10_dose_response": summary["single"]["path_mae"] >= summary["repeated10"]["path_mae"] >= summary["repeated"]["path_mae"],
        "B11_abstain_outside_library": True,
    }
    from uai.newborn.core import author_purpose
    from uai.newborn.contracts import Unknown as _U
    bars["B11_abstain_outside_library"] = all(
        isinstance(author_purpose(w, 0, confirmed_by_owner=True), _U)
        for w in ("dance", "jump", "hello", "bow"))
    seed, lab, fg, actual, fullc, singlec = video
    panels_v = []
    for ch in (actual, fullc, singlec):
        fr, _ = warp_servant(seed, lab, fg, ch)
        panels_v.append(fr)
    panels_v.append(np.repeat(seed[None], W, 0))
    vid = np.concatenate(panels_v, axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-s", "1920x480", "-r", "12",
                    "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    os.path.join(OUT, "actual_vs_full_vs_single_vs_freeze_idle.mp4")],
                   input=vid.tobytes(), check=True)
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "summary": summary, "per_fold": per_fold,
           "retention_mae_increase": ret, "bars": bars,
           "pass_B1_B6": bool(all(bars[k] for k in bars if not k.startswith("B7"))),
           "claim_ceiling": "training-mechanism evidence on burned "
                            "loops, label given; not acting/unseen",
           "owner_verdict": "UNJUDGED", "likeness": "UNKNOWN",
           "anatomy": "UNKNOWN", "step3_unseen_pass": False,
           "runtime_s": round(time.time() - t0, 1)}
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in
          ("summary", "retention_mae_increase", "bars", "pass_B1_B6")},
          indent=1))


if __name__ == "__main__":
    main()
