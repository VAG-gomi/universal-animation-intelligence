"""First lesson: reach the mark. Protocol NEWBORN_CORE_PROTOCOL.md
(verifier-amended). LOCO, recorded chunks, independently measured
endpoint, goal-swap + part-label controls, honest FAIL."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import (ANCHORS, CENTRES, K, assign, features,
                            kmeans, rig_for_anchor)
from uai.newborn.contracts import Chunk, Ledger, Unknown
from uai.newborn.core import (author_purpose, choose_chunk,
                              measure_endpoint, warp_servant)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "newborn")
W, STRIDE, MAG = 16, 4, 12.0
WORDS = ["reach_up", "reach_down", "reach_left", "reach_right"]
OPP = {"reach_up": "reach_down", "reach_down": "reach_up",
       "reach_left": "reach_right", "reach_right": "reach_left"}


def part_centroids(lab, fg):
    C = np.zeros((K, 2))
    for j in range(K):
        m = fg & (lab == j)
        C[j] = CENTRES[m].mean(0) if m.any() else CENTRES.mean(0)
    return C


def chunks_from(states, loop, anchor, cents):
    disp = states[:, :K * 4].reshape(63, K, 4)[:, :, :2]
    out = []
    for s in range(3, 63 - W + 1, STRIDE):
        path = disp[s:s + W] - disp[s][None]
        out.append(Chunk(loop, anchor, s, path,
                         f"max_end_{np.linalg.norm(path[-1],axis=1).max():.1f}px",
                         cents))
    return out


def measured_end(seed, lab, fg, lead, chunk):
    """Warp final state only, measure from pixels (M1)."""
    if isinstance(chunk, Unknown):
        return None, None
    end_chunk = Chunk(chunk.source_loop, chunk.anchor, chunk.start_t,
                      np.stack([np.zeros((K, 2)), chunk.end_disp]),
                      chunk.end_label, chunk.part_centroids)
    frames, rep = warp_servant(seed, lab, fg, end_chunk)
    return measure_endpoint(seed, frames[-1], lab, fg, lead), rep


def score(end, target):
    if end is None:
        return False, float(np.linalg.norm(target))
    err = float(np.linalg.norm(end - target))
    return bool(err < float(np.linalg.norm(end + target))), err


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    proto = open(os.path.join(
        ROOT, "docs", "NEWBORN_CORE_PROTOCOL.md")).read()
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    ledger = Ledger()
    arm_names = ("true", "shuffled_goal", "shuffled_parts", "copy")
    arms = {a: {"correct": [], "err": [], "abstain": 0}
            for a in arm_names}
    per_fold, coverage, lead_share, other_motion = {}, [], [], []
    rng = np.random.default_rng(19)
    video = None
    measurer_noise = {}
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
        library = []
        for n in train:
            for a in ANCHORS:
                lab, fg = rig[(n, a)][0], rig[(n, a)][1]
                library += chunks_from(rig[(n, a)][2], n, a,
                                       part_centroids(lab, fg))
        assert all(ch.source_loop != held for ch in library)
        fold_correct = []
        for a in ANCHORS:
            lab, fg = rig[(held, a)][0], rig[(held, a)][1]
            counts = np.bincount(lab[fg], minlength=K)
            lead = int(np.argmax(counts))
            lead_share.append(float(counts[lead] / max(fg.sum(), 1)))
            cents = part_centroids(lab, fg)
            seed = panels[held][a + 2]
            if held == "idle" and a == 0:
                # measurer noise floor: copy + synthetic shift
                measurer_noise["copy_px"] = [
                    round(float(v), 3) for v in
                    measure_endpoint(seed, seed, lab, fg, lead)]
                shifted = np.roll(seed, -12, axis=0)
                measurer_noise["synthetic_up12_px"] = [
                    round(float(v), 3) for v in
                    measure_endpoint(seed, shifted, lab, fg, lead)]
            for word in WORDS:
                pkt = author_purpose(word, lead, MAG, W,
                                     confirmed_by_owner=True)
                target = np.array(pkt.target_disp)
                ledger = ledger.append((held, a, word,
                                        pkt.packet_hash[:12]))
                coverage.append(any(
                    np.linalg.norm(ch.end_disp[lead] - target) <= 6.0
                    and np.linalg.norm(ch.part_centroids[lead]
                                       - cents[lead]) <= 64.0
                    for ch in library))
                got = choose_chunk(pkt, library,
                                   lead_centroid=cents[lead])
                if not isinstance(got, Unknown):
                    other = np.delete(got.end_disp, lead, axis=0)
                    other_motion.append(float(
                        np.linalg.norm(other, axis=1).mean()))
                end, _ = measured_end(seed, lab, fg, lead, got)
                c, e = score(end, target)
                arms["true"]["correct"].append(c)
                arms["true"]["err"].append(e)
                arms["true"]["abstain"] += isinstance(got, Unknown)
                fold_correct.append(c)
                # shuffled goal: opposite-pair swap (M6)
                spkt = author_purpose(OPP[word], lead, MAG, W,
                                      confirmed_by_owner=True)
                sgot = choose_chunk(spkt, library,
                                    lead_centroid=cents[lead])
                end, _ = measured_end(seed, lab, fg, lead, sgot)
                c, e = score(end, target)
                arms["shuffled_goal"]["correct"].append(c)
                arms["shuffled_goal"]["err"].append(e)
                arms["shuffled_goal"]["abstain"] += \
                    isinstance(sgot, Unknown)
                # shuffled part labels (M4)
                if isinstance(got, Unknown):
                    arms["shuffled_parts"]["correct"].append(False)
                    arms["shuffled_parts"]["err"].append(MAG)
                    arms["shuffled_parts"]["abstain"] += 1
                else:
                    perm = rng.permutation(K)
                    pchunk = Chunk(got.source_loop, got.anchor,
                                   got.start_t, got.path[:, perm],
                                   got.end_label, got.part_centroids)
                    end, _ = measured_end(seed, lab, fg, lead, pchunk)
                    c, e = score(end, target)
                    arms["shuffled_parts"]["correct"].append(c)
                    arms["shuffled_parts"]["err"].append(e)
                c, e = score(np.zeros(2), target)
                arms["copy"]["correct"].append(c)
                arms["copy"]["err"].append(e)
                if held == "idle" and a == 0 and word == "reach_up":
                    video = (seed, lab, fg, got, sgot, lead)
        per_fold[held] = round(float(np.mean(fold_correct)), 4)
        print(held, "library", len(library),
              "true_correct", per_fold[held], flush=True)
    summary = {a: {"correct_rate": round(float(np.mean(v["correct"])), 4),
                   "median_err_px": round(float(np.median(v["err"])), 4),
                   "mean_err_px": round(float(np.mean(v["err"])), 4),
                   "abstain": int(v["abstain"]),
                   "n": len(v["correct"])}
               for a, v in arms.items()}
    probes = {w: isinstance(author_purpose(w, 0, confirmed_by_owner=True),
                            Unknown) for w in ("dance", "jump")}
    bars = {
        "B1_true_correct_ge_0.75":
            summary["true"]["correct_rate"] >= 0.75,
        "B2_true_median_err_lt_6px":
            summary["true"]["median_err_px"] < 6.0,
        "B3_shuffled_goal_correct_le_0.35":
            summary["shuffled_goal"]["correct_rate"] <= 0.35,
        "B4_true_gt_shuffled_plus_0.20":
            summary["true"]["correct_rate"]
            > summary["shuffled_goal"]["correct_rate"] + 0.20,
        "B5_part_shuffle_worse":
            summary["shuffled_parts"]["correct_rate"]
            < summary["true"]["correct_rate"] - 0.10,
        "B6_dance_jump_abstain_contract": all(probes.values()),
    }
    seed, lab, fg, got, sgot, lead = video
    panels_v = [np.repeat(seed[None], W, 0)]
    warp_reports = {}
    for name, ch in (("true", got), ("shuffled_goal", sgot)):
        if isinstance(ch, Unknown):
            panels_v.append(np.repeat(seed[None], W, 0))
            warp_reports[name] = "abstain"
        else:
            fr, rep = warp_servant(seed, lab, fg, ch)
            panels_v.append(fr); warp_reports[name] = rep
    panels_v.append(panels_v[1][::-1].copy())
    vid = np.concatenate(panels_v, axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-s", "1920x480", "-r", "12",
                    "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    os.path.join(OUT, "copy_vs_true_vs_shuffled_vs_reverse_idle.mp4")],
                   input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[-1]).save(os.path.join(OUT, "end.png"))
    res = {
        "protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
        "claim_ceiling": "Exam B goal-conditioned retrieval + warp "
                         "endpoint control only; not acting/purpose/"
                         "newborn learning; step3 FAIL stands",
        "summary": summary, "per_fold_true_correct": per_fold,
        "coverage_oracle_frac": round(float(np.mean(coverage)), 4),
        "lead_fg_share_mean": round(float(np.mean(lead_share)), 4),
        "other_part_motion_mean_px": round(
            float(np.mean(other_motion)), 4) if other_motion else None,
        "measurer_noise": measurer_noise,
        "bars": bars, "pass": bool(all(bars.values())),
        "abstain_probes_contract_test": probes,
        "warp_reports_idle_up": warp_reports,
        "ledger_entries": len(ledger.entries),
        "owner_verdict": "UNJUDGED - blind goal-ID owed",
        "likeness": "UNKNOWN", "anatomy": "UNKNOWN",
        "step3_unseen_pass": False,
        "runtime_s": round(time.time() - t0, 1),
    }
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
