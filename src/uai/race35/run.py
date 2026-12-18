"""Race35 run: calibrate identity gate idle, test held loops,
warp construction vs additive ghost. See RACE35_PROTOCOL.md."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race31.learn import SEED, HORIZON
from uai.race6.identity_hand import descriptor_v2, descriptor_v2_distance
from uai.race35.identity_gate import (panel_metrics, local_descriptor,
    calibrate, gate_panel, sequence_metrics, gate_sequence,
    PANEL_COMPONENTS, SEQ_COMPONENTS)
from uai.race35.construction import warp_sequence

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race35")


def load_mp4_panels(path, w=1440, h=480, n=60):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path,
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(n, h, w, 3)
    return frames[:, :, :480], frames[:, :, 480:960], frames[:, :, 960:]


def pose_hand(panels):
    """MediaPipe imported; sample every 5. Returns rates + wrists."""
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    base = os.path.join(ROOT, "data", "external", "mediapipe")
    pose_det = vision.PoseLandmarker.create_from_options(
        vision.PoseLandmarkerOptions(base_options=python.BaseOptions(
            model_asset_path=os.path.join(base,
                "pose_landmarker_lite.task"))))
    hand_det = vision.HandLandmarker.create_from_options(
        vision.HandLandmarkerOptions(base_options=python.BaseOptions(
            model_asset_path=os.path.join(base, "hand_landmarker.task")),
            num_hands=2))
    idx = list(range(0, len(panels), 5))
    pose_hits, hand_hits, wrists = 0, 0, []
    for t in idx:
        img = mp.Image(image_format=mp.ImageFormat.SRGB,
                       data=np.ascontiguousarray(
                           np.clip(panels[t], 0, 255).astype(np.uint8)))
        pr = pose_det.detect(img)
        if pr.pose_landmarks:
            pose_hits += 1
            lm = pr.pose_landmarks[0]
            wrists.append((lm[15].x, lm[15].y))  # left wrist
        hr = hand_det.detect(img)
        if hr.hand_landmarks:
            hand_hits += 1
    return pose_hits / len(idx), hand_hits / len(idx), wrists


def rows_for(panels, seed):
    sl = local_descriptor(seed)
    return [panel_metrics(p, seed, sl) for p in panels]


def seq_eval(panels, seed, cal, seq_cal):
    rows = rows_for(panels, seed)
    pr, hr, wr = pose_hand(panels)
    seq = sequence_metrics(rows, pr, hr, wr)
    panel_verdicts = [gate_panel(r, cal) for r in rows]
    return {"sequence": seq, "gate": gate_sequence(seq, seq_cal),
            "panel_reject_rate": round(float(np.mean(
                [not v["accepted"] for v in panel_verdicts])), 4),
            "panel_reject_reasons_sample":
                [v["reasons"] for v in panel_verdicts if v["reasons"]][:3]}


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE35_PROTOCOL.md")).read()
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "mediapipe_imported_params_not_claimed": True}
    # ---- calibration: idle genuine vs race34 broken gen
    _, broken_full, broken_notrace = load_mp4_panels(os.path.join(
        ROOT, "examples", "race34",
        "actual_vs_full_vs_notrace_idle_loco.mp4"))
    seed_idle = panels["idle"][SEED]
    genuine_idle = panels["idle"][SEED + 1:SEED + 1 + HORIZON]
    g_rows = rows_for(genuine_idle, seed_idle)
    b_rows = rows_for(broken_full, seed_idle) + \
        rows_for(broken_notrace, seed_idle)
    cal = calibrate(g_rows, b_rows)
    res["calibration_panel"] = cal
    print("calibration", json.dumps(cal, indent=1), flush=True)
    # sequence calibration: 1 genuine vs 2 broken sequences
    def seq_of(panels_, seed, rows):
        pr, hr, wr = pose_hand(panels_)
        return sequence_metrics(rows, pr, hr, wr)
    g_seq = seq_of(genuine_idle, seed_idle, g_rows)
    b_seqs = [seq_of(broken_full, seed_idle,
                     rows_for(broken_full, seed_idle)),
              seq_of(broken_notrace, seed_idle,
                     rows_for(broken_notrace, seed_idle))]
    seq_cal = calibrate([g_seq], b_seqs, SEQ_COMPONENTS)
    res["calibration_sequence"] = seq_cal
    res["calibration_sequences"] = {"genuine_idle": g_seq,
                                    "broken": b_seqs}
    print("seq cal", seq_cal, g_seq, b_seqs, flush=True)
    # ---- test held loops: genuine vs synthetic additive ghost
    res["test"] = {}
    old_reject = []
    for held in [n for n in LOOPS if n != "idle"]:
        seed = panels[held][SEED]
        actual = panels[held][SEED + 1:SEED + 1 + HORIZON]
        others = [n for n in LOOPS if n != held]
        mean_delta = np.mean([panels[n][SEED + 1:SEED + 1 + HORIZON]
                              .astype(np.float32)
                              - panels[n][SEED].astype(np.float32)
                              for n in others], 0)
        ghost = np.clip(seed.astype(np.float32) + mean_delta, 0, 255)
        entry = {"genuine": seq_eval(actual, seed, cal, seq_cal),
                 "synthetic_ghost": seq_eval(ghost, seed, cal, seq_cal)}
        # old descriptor_v2 contrast on ghost panels (sample every 5)
        seed_desc = descriptor_v2(Image.fromarray(seed))
        dists = [descriptor_v2_distance(seed_desc, descriptor_v2(
            Image.fromarray(np.clip(ghost[t], 0, 255).astype(
                np.uint8))))["combined"] for t in range(0, HORIZON, 5)]
        entry["old_descriptor_v2_ghost_dist_mean"] = round(
            float(np.mean(dists)), 4)
        entry["old_gate_0.20_reject_rate"] = round(float(np.mean(
            [d > 0.20 for d in dists])), 4)
        old_reject.append(entry["old_gate_0.20_reject_rate"])
        res["test"][held] = entry
        print(held, json.dumps(entry)[:600], flush=True)
    # ---- warp construction idle LOCO (drive = making segment 59,
    # same retrieved drive race34 used for idle full)
    drive = panels["making_something"][60:60 + HORIZON]
    drive_seed = panels["making_something"][59]
    warp = warp_sequence(seed_idle, drive, drive_seed)
    warp_eval = seq_eval(warp, seed_idle, cal, seq_cal)
    def mae_spacing(gen):
        mae = float(np.abs(gen - genuine_idle.astype(np.float32)).mean())
        so = np.abs(np.diff(genuine_idle.astype(np.float32), axis=0)
                    ).mean(axis=(1, 2, 3))
        sr = np.abs(np.diff(gen, axis=0)).mean(axis=(1, 2, 3))
        return {"mae_vs_actual": round(mae, 4),
                "spacing_ratio": round(float(np.median(sr) /
                    max(np.median(so), 1e-9)), 4),
                "spacing_corr": round(float(np.corrcoef(so, sr)[0, 1]), 4)
                if sr.std() > 0 else None}
    additive = broken_full.astype(np.float32)
    res["warp_idle"] = {**mae_spacing(warp), **warp_eval,
        "boundary16_median": round(float(np.median(
            [r["boundary16"] for r in rows_for(warp, seed_idle)])), 4)}
    res["additive_idle_race34"] = {**mae_spacing(additive),
        "boundary16_median": round(float(np.median(
            [r["boundary16"] for r in rows_for(additive, seed_idle)])), 4),
        "gate": gate_sequence(b_seqs[0], seq_cal)}
    res["actual_idle_boundary16_median"] = round(float(np.median(
        [r["boundary16"] for r in g_rows])), 4)
    res["copy_mae_idle"] = round(float(np.abs(
        genuine_idle.astype(np.float32) - seed_idle).mean()), 4)
    held_loops = list(res["test"])
    bars = {
        "B1_genuine_panel_reject_le_0.10": bool(np.mean(
            [res["test"][h]["genuine"]["panel_reject_rate"]
             for h in held_loops]) <= 0.10),
        "B2_broken_panel_reject_ge_0.90": bool(np.mean(
            [res["test"][h]["synthetic_ghost"]["panel_reject_rate"]
             for h in held_loops]) >= 0.90),
        "B3_genuine_sequences_4of4_accepted": bool(all(
            res["test"][h]["genuine"]["gate"]["accepted"]
            for h in held_loops)),
        "B4_broken_sequences_4of4_rejected": bool(all(
            not res["test"][h]["synthetic_ghost"]["gate"]["accepted"]
            for h in held_loops)),
        "B5_old_gate_contrast_nonrejecting": bool(
            np.mean(old_reject) < 0.5),
        "B6_warp_boundary_le_actual_plus_0.05_and_lt_additive": bool(
            res["warp_idle"]["boundary16_median"]
            <= res["actual_idle_boundary16_median"] + 0.05
            and res["warp_idle"]["boundary16_median"]
            < res["additive_idle_race34"]["boundary16_median"]),
        "B7_warp_not_rejected_for_ghost_or_boundary": bool(not any(
            "boundary" in r or "frozen_change" in r
            for r in res["warp_idle"]["gate"]["reasons"])),
    }
    res["bars"] = bars
    res["identity_gate_pass"] = bool(bars["B1_genuine_panel_reject_le_0.10"]
        and bars["B2_broken_panel_reject_ge_0.90"]
        and bars["B3_genuine_sequences_4of4_accepted"]
        and bars["B4_broken_sequences_4of4_rejected"])
    res["step3_pass"] = bool(res["identity_gate_pass"]
        and res["warp_idle"]["mae_vs_actual"] < res["copy_mae_idle"])
    # video actual | warp | additive
    vid = np.concatenate([genuine_idle,
        np.clip(np.round(warp), 0, 255).astype(np.uint8),
        broken_full], axis=2)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1440x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        os.path.join(OUT, "actual_vs_warp_vs_additive_idle_loco.mp4")],
        input=vid.tobytes())
    assert p.returncode == 0
    Image.fromarray(vid[30]).save(os.path.join(OUT, "loco_idle_mid.png"))
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"bars": bars,
        "identity_gate_pass": res["identity_gate_pass"],
        "step3_pass": res["step3_pass"],
        "warp": {k: res["warp_idle"][k] for k in
                 ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                  "boundary16_median", "panel_reject_rate")},
        "warp_gate": res["warp_idle"]["gate"],
        "additive_boundary": res["additive_idle_race34"]
            ["boundary16_median"],
        "actual_boundary": res["actual_idle_boundary16_median"],
        "copy_mae_idle": res["copy_mae_idle"],
        "runtime_s": res["runtime_s"]}, indent=1))


if __name__ == "__main__":
    main()
