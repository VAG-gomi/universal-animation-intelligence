import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race11.eye import (CLIPS, load_frames, analyze_clip, heldout_warp_test,
                            shuffled_spacing, synthetic_control, describe, block_flow)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
EX = os.path.join(ROOT, "examples", "race11")

def mediapipe_rate(frames_by_clip):
    try:
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        import numpy as np
        model = os.path.join(ROOT, "data/external/mediapipe/pose_landmarker_lite.task")
        opts = vision.PoseLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=model),
            running_mode=vision.RunningMode.IMAGE)
        det = vision.PoseLandmarker.create_from_options(opts)
        out = {}
        for name, frames in frames_by_clip.items():
            hits, total, sample = 0, 0, {}
            for i in range(0, len(frames), 6):
                img = mp.Image(image_format=mp.ImageFormat.SRGB,
                               data=frames[i].astype(np.uint8))
                res = det.detect(img); total += 1
                if res.pose_landmarks:
                    hits += 1
                    lm = res.pose_landmarks[0]
                    sample[str(i)] = [[round(p.x, 3), round(p.y, 3)] for p in lm[:33]]
            out[name] = {"detected": hits, "sampled": total,
                         "rate": round(hits / total, 3), "landmarks_sample": sample}
        return out
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}

def main():
    os.makedirs(EX, exist_ok=True)
    results = {"provenance_law": "actual_animation only; synthetic_control labelled; "
                                 "own demo output forbidden as input",
               "clips": {}, "synthetic_control": synthetic_control()}
    frames_by_clip, inspector = {}, {}
    for name in CLIPS:
        frames = load_frames(os.path.join(EX, "frames", name))
        frames_by_clip[name] = frames
        tl, flows = analyze_clip(name, frames)
        warp_mae, copy_mae = heldout_warp_test(frames)
        shuf = shuffled_spacing(frames)
        tl["heldout"] = {"warp_mae": warp_mae, "copy_mae": copy_mae,
                         "warp_beats_copy": warp_mae < copy_mae}
        tl["shuffled_spacing_mean"] = shuf
        tl["ordered_spacing_mean"] = round(sum(tl["spacing"]) / len(tl["spacing"]), 4)
        tl["shuffled_ratio"] = round(shuf / max(tl["ordered_spacing_mean"], 1e-9), 2)
        tl["description"] = describe(tl)
        with open(os.path.join(EX, f"S_t_{name}.json"), "w") as f:
            json.dump(tl, f)
        inspector[name] = {"spacing": tl["spacing"], "keys": tl["keys"],
                           "breakdowns": tl["breakdowns"], "holds": tl["holds"],
                           "beats": tl["beats"],
                           "flow_sample": {str(i): flows[i] for i in range(0, 119, 6)},
                           "description": tl["description"]}
        results["clips"][name] = {
            k: tl[k] for k in ("provenance", "median_spacing", "ordered_spacing_mean",
                               "shuffled_spacing_mean", "shuffled_ratio", "holds",
                               "keys", "breakdowns", "beats", "secondary_lag",
                               "heldout", "description")}
        results["clips"][name]["frames"] = len(frames)
        print(name, tl["description"])
        print("  heldout warp", warp_mae, "vs copy", copy_mae,
              "| shuffled ratio", tl["shuffled_ratio"], "| lag", tl["secondary_lag"])
    results["mediapipe_pose"] = mediapipe_rate(frames_by_clip)
    print("mediapipe", {k: v.get("rate") for k, v in results["mediapipe_pose"].items()
                        if isinstance(v, dict)})
    print("synthetic", results["synthetic_control"])
    c = results["clips"]
    results["bars"] = {
        "B1_provenance_5x120": all(v["frames"] == 120 and v["provenance"] == "actual_animation"
                                   for v in c.values()) and len(c) == 5,
        "B2_warp_beats_copy_ge4of5": sum(v["heldout"]["warp_beats_copy"] for v in c.values()) >= 4,
        "B3_shuffled_ge3x_5of5": all(v["shuffled_ratio"] >= 3 for v in c.values()),
        "B4_synthetic_err_le1.5": results["synthetic_control"]["error_px"] <= 1.5,
        "B5_keys_2_to_20": all(2 <= len(v["keys"]) <= 20 for v in c.values()),
        "B6_mediapipe_reported": "error" not in results["mediapipe_pose"],
        "B8_lag_claims_gated": all(
            s["claim"] == (abs(s["r"]) >= 0.3)
            for v in c.values() for s in v["secondary_lag"].values()),
    }
    print("BARS", results["bars"])
    with open(os.path.join(EX, "results.json"), "w") as f:
        json.dump(results, f, indent=1)
    with open(os.path.join(EX, "inspector_data.json"), "w") as f:
        json.dump(inspector, f)

if __name__ == "__main__":
    main()
