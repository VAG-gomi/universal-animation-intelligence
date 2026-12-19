"""Race50: motion graph whole rig path retrieval by Laban
intention (Exam B, domain step 4).
Protocol RACE50_PROTOCOL.md pre-registered sha e78b5c43.
Exam B: seed snapshots + Laban intention descriptor only;
no goal keyframe, no held future in generation. Descriptor
from held whole path = director intention proxy (declared).
Warp MAE diagnostic only, not a bar. Anatomy UNKNOWN."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race36.run import metrics
from uai.race47.run import (G, K, ANCHORS, features, kmeans,
                            assign, rig_for_anchor, fast_warp)
from uai.race48.run import state_to_flow, flow_spacing
from uai.race49.run import biomech

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race50")
EPS = 1e-9
BOUNDS = (0, 15, 30, 45)
EFFORT_IDX = [0, 1, 2, 3, 9]   # Weight Time Space Flow Hold

def laban_descriptor(D):
    """Delta path (T,48) -> 10-number Laban intention
    descriptor (protocol order). Proxies, not certification."""
    D = np.asarray(D, dtype=np.float64)
    piv = D.reshape(len(D), K, 4)[:, :, :2]          # (T,K,2)
    vel = np.diff(piv, axis=0)
    step_speed = np.linalg.norm(vel, axis=2).mean(1)  # (T-1,)
    accel = np.diff(vel, axis=0)
    weight = np.log1p(np.linalg.norm(accel, axis=2).mean())
    time_p = np.log((step_speed.max() + EPS) /
                    (step_speed.mean() + EPS))
    com = piv.mean(1)
    com_path = float(np.linalg.norm(np.diff(com, axis=0),
                                    axis=1).sum())
    space = float(np.linalg.norm(com[-1] - com[0]) /
                  (com_path + EPS))
    jerk = np.abs(np.diff(D, n=3, axis=0)).mean() \
        if len(D) > 3 else 0.0
    flow = np.log1p(100.0 * jerk)
    excursion = np.log1p(com_path)
    reach = np.log1p(np.linalg.norm(piv - piv[0][None],
                                    axis=2).max(0).mean())
    step_rms = np.sqrt((np.diff(D, axis=0) ** 2).mean(1))
    spacing = np.log1p(step_rms.mean())
    rms_t = np.sqrt((D ** 2).mean(1))
    ret = float(rms_t[-1] / (rms_t.max() + EPS))
    ang_speed = np.abs(np.diff(D[:, 2::4], axis=0)).mean()
    piv_speed = np.linalg.norm(vel, axis=2).mean()
    secondary = np.log((ang_speed + EPS) / (piv_speed + EPS))
    hold = float((step_rms < 0.2 * step_rms.mean()).mean()) \
        if step_rms.mean() > EPS else 1.0
    return np.array([weight, time_p, space, flow, excursion,
                     reach, spacing, ret, secondary, hold])

def make_chunks(lib_deltas, step_sd):
    """Library delta paths -> chunk instances (protocol:
    bounds 0/15/30/45, shape starts at zero)."""
    chunks = []
    for si, D in enumerate(lib_deltas):
        for ci, b in enumerate(BOUNDS):
            shape = D[b:b + 16] - D[b]
            chunks.append({
                "seg": si, "chunk": ci, "shape": shape,
                "start_vel_z": (shape[1] - shape[0]) / step_sd,
                "end_vel_z": (shape[-1] - shape[-2]) / step_sd,
                "effort": laban_descriptor(shape)[EFFORT_IDX],
            })
    return chunks

def compose(chunk_ids, chunks):
    """4 chunk ids -> delta path (61,48), position-continuous
    by cumulative offset; points are real chunk points."""
    pts = [np.zeros(48)]
    offset = np.zeros(48)
    for cid in chunk_ids:
        shape = chunks[cid]["shape"]
        pts.extend(list(offset[None] + shape[1:]))
        offset = offset + shape[-1]
    return np.stack(pts)

def graph_search(chunks, query_desc, seg_mu, seg_sd,
                 chunk_eff_mu, chunk_eff_sd, step_sd,
                 delta_sd, seed_vel, beam_width=300):
    """Beam search over motion graph (protocol cost).
    Returns (delta (61,48), info dict)."""
    query_eff_z = (query_desc[EFFORT_IDX] - chunk_eff_mu) \
        / chunk_eff_sd
    eff_dist = np.array([
        float(np.sqrt(np.mean(
            ((c["effort"] - chunk_eff_mu) / chunk_eff_sd
             - query_eff_z) ** 2))) for c in chunks])
    # beam item: (partial_cost, chunk_ids, end_vel_z, seam_sum)
    beam = [(0.0, (), seed_vel / step_sd, 0.0)]
    for depth in range(4):
        cand = []
        for cost, ids, prev_vel_z, seam_sum in beam:
            used = set(ids)
            for cid, c in enumerate(chunks):
                if cid in used:
                    continue
                if depth == 3 and len(ids) == 3 and all(
                        chunks[i]["seg"] == c["seg"] for i in ids):
                    continue    # whole-segment replay forbidden
                seam = float(np.sqrt(np.mean(
                    (c["start_vel_z"] - prev_vel_z) ** 2)))
                cand.append((cost + seam + 0.5 * eff_dist[cid],
                             ids + (cid,), c["end_vel_z"],
                             seam_sum + seam))
        cand.sort(key=lambda x: x[0])
        beam, per_last = [], {}
        for item in cand:
            last = item[1][-1]
            if per_last.get(last, 0) >= 30:
                continue
            per_last[last] = per_last.get(last, 0) + 1
            beam.append(item)
            if len(beam) >= beam_width:
                break
    best = None
    for cost, ids, _, seam_sum in beam:
        delta = compose(ids, chunks)
        desc_z = (laban_descriptor(delta) - seg_mu) / seg_sd
        query_z = (query_desc - seg_mu) / seg_sd
        intention = float(np.sqrt(np.mean(
            (desc_z - query_z) ** 2)))
        ret = float(np.sqrt(np.mean((delta[-1] / delta_sd) ** 2)))
        adj = sum(1 for a, b in zip(ids, ids[1:])
                  if chunks[a]["seg"] == chunks[b]["seg"])
        total = seam_sum / 4.0 + intention + 0.5 * ret \
            + 0.1 * adj
        if best is None or total < best[0]:
            best = (total, delta, ids, seam_sum / 4.0,
                    intention, ret)
    total, delta, ids, mean_seam, intention, ret = best
    info = {
        "chunk_ids": [int(i) for i in ids],
        "source_segs": [int(chunks[i]["seg"]) for i in ids],
        "distinct_segs": int(len({chunks[i]["seg"]
                                  for i in ids})),
        "mean_seam_mismatch": round(float(mean_seam), 4),
        "search_intention_dist": round(float(intention), 4),
        "return_rms_norm": round(float(ret), 4),
        "total_cost": round(float(total), 4),
    }
    return delta, info

def seam_ratio(delta, step_sd):
    """Mean seam velocity-jump RMS / mean step RMS,
    normalised dims, seams at delta indices 15/30/45."""
    steps = np.diff(delta, axis=0) / step_sd
    step_rms = np.sqrt((steps ** 2).mean(1))
    jumps = [float(np.sqrt(np.mean(
        (steps[s] - steps[s - 1]) ** 2))) for s in (15, 30, 45)]
    return float(np.mean(jumps) / max(step_rms.mean(), EPS))

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs",
                              "RACE50_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "exam": "B generation, LOCO intention-descriptor "
                   "proxy; seed+descriptor only, no goal, no "
                   "held future in generation; warp MAE "
                   "diagnostic only, not a bar; anatomy UNKNOWN",
           "external_intelligence_in_loop": False, "folds": {}}
    arms = ("graph_laban", "graph_shuffled", "whole_nn",
            "mean_path", "copy", "oracle_rig")
    gen_arms = tuple(a for a in arms if a != "copy")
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
        train_segs = [(n, a) for n in train for a in ANCHORS]
        lib_deltas = [rig[s][2][2:63] - rig[s][2][2]
                      for s in train_segs]
        lib_desc = np.stack([laban_descriptor(D)
                             for D in lib_deltas])
        seg_mu = lib_desc.mean(0)
        seg_sd = lib_desc.std(0) + EPS
        lib_desc_z = (lib_desc - seg_mu) / seg_sd
        step_sd = np.concatenate(
            [np.diff(D, axis=0) for D in lib_deltas]).std(0) + EPS
        delta_sd = np.concatenate(lib_deltas).std(0) + EPS
        chunks = make_chunks(lib_deltas, step_sd)
        chunk_eff = np.stack([c["effort"] for c in chunks])
        chunk_eff_mu = chunk_eff.mean(0)
        chunk_eff_sd = chunk_eff.std(0) + EPS
        mean_delta = np.mean(lib_deltas, axis=0)
        warp_mae = {k: [] for k in arms}
        sp_ratio = {k: [] for k in gen_arms}
        sp_corr = {k: [] for k in gen_arms}
        com_ratio = {k: [] for k in gen_arms}
        intent_dist = {k: [] for k in gen_arms}
        seam_r = {k: [] for k in gen_arms}
        novelty_rmse = {k: [] for k in gen_arms}
        viol = {k: [] for k in gen_arms}
        ret_ratio = {k: [] for k in gen_arms}
        bio = {k: [] for k in gen_arms}
        bio_actual, graph_infos, distinct = [], [], []
        for a in ANCHORS:
            lab, fg, states = rig[(held, a)][:3]
            y0 = states[2]
            held_delta = states[2:63] - y0
            query = laban_descriptor(held_delta)
            query_z = (query - seg_mu) / seg_sd
            dist_lib = np.linalg.norm(lib_desc_z - query_z[None],
                                      axis=1)
            nn = int(np.argmin(dist_lib))
            far = int(np.argmax(dist_lib))
            seed_vel = states[2] - states[1]
            g_delta, g_info = graph_search(
                chunks, query, seg_mu, seg_sd, chunk_eff_mu,
                chunk_eff_sd, step_sd, delta_sd, seed_vel)
            s_delta, s_info = graph_search(
                chunks, lib_desc[far], seg_mu, seg_sd,
                chunk_eff_mu, chunk_eff_sd, step_sd, delta_sd,
                seed_vel)
            graph_infos.append({
                "anchor": a,
                "graph": g_info, "shuffled": s_info,
                "graph_sources": [
                    f"{train_segs[chunks[i]['seg']][0]}@"
                    f"{train_segs[chunks[i]['seg']][1]}:"
                    f"{chunks[i]['chunk']}"
                    for i in g_info["chunk_ids"]],
                "whole_nn_source":
                    f"{train_segs[nn][0]}@{train_segs[nn][1]}",
                "shuffled_query_source":
                    f"{train_segs[far][0]}@{train_segs[far][1]}",
            })
            distinct.append(g_info["distinct_segs"])
            deltas = {
                "graph_laban": g_delta,
                "graph_shuffled": s_delta,
                "whole_nn": lib_deltas[nn],
                "mean_path": mean_delta,
                "oracle_rig": held_delta,
            }
            seed = panels[held][a + 2]
            actual = panels[held][a + 3:a + 63].astype(np.float32)
            disp = cache[(held, a)] - cache[(held, a)][2][None]
            actual_sp = flow_spacing(disp[2:63], fg)
            actual_bio = biomech(states[2:63])
            bio_actual.append(actual_bio)
            for name, delta in deltas.items():
                gen_states = y0[None] + delta
                flow = state_to_flow(gen_states[1:], lab, fg)
                gen = np.stack([fast_warp(
                    seed, flow[t].reshape(G, G, 2)).astype(np.float32)
                    for t in range(60)])
                warp_mae[name].append(float(
                    np.abs(gen - actual).mean()))
                gen_sp = flow_spacing(
                    np.concatenate([np.zeros((1, G * G, 2)), flow]),
                    fg)
                sp_ratio[name].append(float(
                    gen_sp.mean() / max(actual_sp.mean(), EPS)))
                if gen_sp.std() > EPS and actual_sp.std() > EPS:
                    sp_corr[name].append(float(np.corrcoef(
                        actual_sp, gen_sp)[0, 1]))
                b = biomech(gen_states)
                bio[name].append(b)
                com_ratio[name].append(float(
                    b["com_path"] / max(actual_bio["com_path"], EPS)))
                desc_z = (laban_descriptor(delta) - seg_mu) / seg_sd
                intent_dist[name].append(float(np.sqrt(np.mean(
                    (desc_z - query_z) ** 2))))
                seam_r[name].append(seam_ratio(delta, step_sd))
                novelty_rmse[name].append(float(min(
                    np.sqrt(np.mean(
                        ((delta - lib) / delta_sd) ** 2))
                    for lib in lib_deltas)))
                viol[name].append(b["joint_violation_frac"])
                ret_ratio[name].append(float(
                    laban_descriptor(delta)[7]))
                if held == "idle" and a == 0:
                    if name == "graph_laban":
                        idle_graph = gen
                    elif name == "graph_shuffled":
                        idle_shuf = gen
                    elif name == "whole_nn":
                        idle_nn = gen
            warp_mae["copy"].append(float(np.abs(
                seed.astype(np.float32)[None] - actual).mean()))
            if held == "idle" and a == 0:
                idle_vid = (seed, idle_graph, idle_shuf, idle_nn)
        def bio_mean(rows):
            out = {}
            for k in rows[0]:
                vals = [r[k] for r in rows if r[k] is not None]
                out[k] = round(float(np.mean(vals)), 4) \
                    if vals else None
            return out
        fold = {
            "warp_mae_diagnostic": {
                k: round(float(np.mean(v)), 4)
                for k, v in warp_mae.items()},
            "spacing_ratio": {k: round(float(np.mean(v)), 4)
                              for k, v in sp_ratio.items()},
            "spacing_corr": {k: (round(float(np.mean(v)), 4)
                                 if v else None)
                             for k, v in sp_corr.items()},
            "com_path_ratio": {k: round(float(np.mean(v)), 4)
                               for k, v in com_ratio.items()},
            "intention_dist": {k: round(float(np.mean(v)), 4)
                               for k, v in intent_dist.items()},
            "seam_ratio": {k: round(float(np.mean(v)), 4)
                           for k, v in seam_r.items()},
            "novelty_min_lib_rmse": {
                k: round(float(np.mean(v)), 4)
                for k, v in novelty_rmse.items()},
            "joint_violation_frac": {
                k: round(float(np.mean(v)), 4)
                for k, v in viol.items()},
            "return_ratio": {k: round(float(np.mean(v)), 4)
                             for k, v in ret_ratio.items()},
            "distinct_segs_graph": round(float(np.mean(distinct)), 4),
            "biomech": {k: bio_mean(v) for k, v in bio.items()},
            "biomech_actual": bio_mean(bio_actual),
            "graph_infos": graph_infos,
        }
        res["folds"][held] = fold
        print(held, "sp_ratio", fold["spacing_ratio"]["graph_laban"],
              "com_ratio", fold["com_path_ratio"]["graph_laban"],
              "intent", fold["intention_dist"],
              "mae_diag", fold["warp_mae_diagnostic"]["graph_laban"],
              flush=True)
    def mean_of(section, key):
        return round(float(np.mean(
            [res["folds"][h][section][key] for h in LOOPS])), 4)
    res["mean"] = {
        "warp_mae_diagnostic": {
            k: mean_of("warp_mae_diagnostic", k) for k in arms},
        "spacing_ratio": {k: mean_of("spacing_ratio", k)
                          for k in gen_arms},
        "spacing_corr": {k: mean_of("spacing_corr", k)
                         for k in gen_arms},
        "com_path_ratio": {k: mean_of("com_path_ratio", k)
                           for k in gen_arms},
        "intention_dist": {k: mean_of("intention_dist", k)
                           for k in gen_arms},
        "seam_ratio": {k: mean_of("seam_ratio", k)
                       for k in gen_arms},
        "novelty_min_lib_rmse": {
            k: mean_of("novelty_min_lib_rmse", k) for k in gen_arms},
        "joint_violation_frac": {
            k: mean_of("joint_violation_frac", k) for k in gen_arms},
        "return_ratio": {k: mean_of("return_ratio", k)
                         for k in gen_arms},
        "distinct_segs_graph": round(float(np.mean(
            [res["folds"][h]["distinct_segs_graph"]
             for h in LOOPS])), 4),
    }
    bio_keys = res["folds"][LOOPS[0]]["biomech_actual"].keys()
    def fold_bio_mean(get):
        out = {}
        for bk in bio_keys:
            vals = [get(h)[bk] for h in LOOPS if get(h)[bk] is not None]
            out[bk] = round(float(np.mean(vals)), 4) if vals else None
        return out
    res["mean"]["biomech"] = {
        k: fold_bio_mean(lambda h, k=k: res["folds"][h]["biomech"][k])
        for k in gen_arms}
    res["mean"]["biomech_actual"] = fold_bio_mean(
        lambda h: res["folds"][h]["biomech_actual"])
    m = res["mean"]
    bars = {
        "B1_spacing_ratio_in_0.5_1.5": bool(
            0.5 <= m["spacing_ratio"]["graph_laban"] <= 1.5),
        "B2_com_path_ratio_in_0.5_1.5": bool(
            0.5 <= m["com_path_ratio"]["graph_laban"] <= 1.5),
        "B3_intention_lt_shuffled": bool(
            m["intention_dist"]["graph_laban"]
            < m["intention_dist"]["graph_shuffled"]),
        "B4_intention_lt_mean_path": bool(
            m["intention_dist"]["graph_laban"]
            < m["intention_dist"]["mean_path"]),
        "B5_seam_ratio_lt_2": bool(
            m["seam_ratio"]["graph_laban"] < 2.0),
        "B6_novelty": bool(
            m["distinct_segs_graph"] >= 2
            and m["novelty_min_lib_rmse"]["graph_laban"] > 0.05),
        "B7_violations_return": bool(
            m["joint_violation_frac"]["graph_laban"] < 0.05
            and m["return_ratio"]["graph_laban"] < 0.8),
    }
    res["bars"] = bars
    res["examB_mechanism_pass"] = bool(
        bars["B1_spacing_ratio_in_0.5_1.5"]
        and bars["B2_com_path_ratio_in_0.5_1.5"]
        and bars["B3_intention_lt_shuffled"]
        and bars["B5_seam_ratio_lt_2"]
        and bars["B6_novelty"]
        and bars["B7_violations_return"])
    res["kill_triggered"] = bool(
        (not bars["B1_spacing_ratio_in_0.5_1.5"]
         and not bars["B2_com_path_ratio_in_0.5_1.5"])
        or not bars["B3_intention_lt_shuffled"])
    res["step3_free_unseen_pass"] = False
    res["likeness"] = "UNKNOWN - owner eyes"
    seed, graph_gen, shuf_gen, nn_gen = idle_vid
    vid = np.concatenate([
        np.repeat(seed[None], 60, 0),
        np.clip(np.round(graph_gen), 0, 255).astype(np.uint8),
        np.clip(np.round(shuf_gen), 0, 255).astype(np.uint8),
        np.clip(np.round(nn_gen), 0, 255).astype(np.uint8)],
        axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1920x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "copy_vs_graph_vs_shuffled_vs_whole_nn_idle.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30]).save(os.path.join(OUT, "mid.png"))
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    print(json.dumps({"mean": m, "bars": bars,
                      "examB_mechanism_pass":
                          res["examB_mechanism_pass"],
                      "kill_triggered": res["kill_triggered"],
                      "runtime_s": res["runtime_s"]}, indent=1))

if __name__ == "__main__":
    main()
