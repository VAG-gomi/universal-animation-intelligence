"""Race20 run: race19 gate on all 5 actual avatar loops (darkmode,
activated avatar -1) + compact v3 size optimisation.
NOT owner gate: owner video still needed, verdicts UNJUDGED,
video learning LOCKED, panel learning unlocked only."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race19.video import (intake_video, encode_v1, thought_loop,
                              write_v2, audit_no_original,
                              verdict_template, deep_numbers, learn)
from uai.race20.compact import write_v3_compact, reconstruct_v3

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race20")
LOOPS = {
 "idle": "avatar-1797025422350540551-1-darkmode-idle-attempt-98faed5014ba.mp4",
 "making_something": "avatar-1797025422350540551-1-darkmode-making_something-attempt-29bb13d326ba.mp4",
 "milestone_level_up": "avatar-1797025422350540551-1-darkmode-milestone_level_up-attempt-0ee8f3f7c246.mp4",
 "waking": "avatar-1797025422350540551-1-darkmode-waking-attempt-d223e8add96f.mp4",
 "working": "avatar-1797025422350540551-1-darkmode-working-attempt-8135b03c927d.mp4",
}
PROTOCOL = ("Race20: owner challenged pause, continue autonomously; "
 "race19 video-panel gate on all 5 actual avatar loops, machine "
 "thought inside, no external intelligence; deep numbers each; "
 "compact v3 size optimisation (drop verifier targets from replica "
 "file, coeff-plane lzma, packed mask, budget_drop arms 0/1/2); "
 "side-by-side videos; verdicts UNJUDGED, owner gate needs his "
 "video; panel learning unlocked only, video learning LOCKED.")

def write_mp4(frames, fps, path):
    h, w = frames.shape[1], frames.shape[2]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps),
           "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "18", path]
    p = subprocess.run(cmd, input=np.clip(np.round(frames), 0, 255)
                       .astype(np.uint8).tobytes())
    assert p.returncode == 0, path

def main():
    os.makedirs(OUT, exist_ok=True)
    all_res = {"protocol": PROTOCOL,
               "protocol_sha256": hashlib.sha256(
                   PROTOCOL.encode()).hexdigest(),
               "provenance": "actual_avatar_loops_NOT_OWNER_GATE",
               "owner_gate": "NOT RUN - needs owner video",
               "external_intelligence_in_loop": False,
               "learning": "panel only unlocked; video LOCKED",
               "loops": {}}
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for name, fn in LOOPS.items():
        if only and name != only:
            continue
        t0 = time.time()
        src = os.path.expanduser("~/workspace/avatars/" + fn)
        frames, meta = intake_video(src)
        ow, oh = meta["orig_size"]; orig = frames[:, :oh, :ow]
        prov = f"actual_avatar_{name}_NOT_OWNER_GATE"
        with tempfile.TemporaryDirectory() as td:
            v1 = os.path.join(td, "v1.uai"); v2 = os.path.join(td, "v2.uai")
            man1 = encode_v1(frames, meta, v1, provenance=prov)
            loop = thought_loop(v1)
            man2 = write_v2(v1, loop, v2)
            arms = {}
            replica_lossless = None
            cache = {}
            for drop, topk in ((0, None), (1, None), (2, None),
                               (0, 32), (0, 16)):
                tag = f"budget_drop_{drop}" if not topk else f"budget_topk_{topk}"
                v3 = os.path.join(td, f"v3_{tag}.uai")
                man3 = write_v3_compact(v1, loop, v3, budget_drop=drop,
                                        budget_topk=topk,
                                        pack_cache=cache)
                rep, _, _ = reconstruct_v3(v3)
                arms[tag] = {
                    "bytes": man3["uai_bytes"],
                    "dropped_coefs": man3["compact"]["budget_dropped_coefs"],
                    "deep": deep_numbers(orig, rep),
                    "identical_to_thought_replica": bool(
                        np.allclose(rep, loop["replica_after"], atol=1e-3))}
                if drop == 0 and not topk:
                    replica_lossless = rep
                    audit = audit_no_original(v3, frames)
                if drop == 1:  # keep optimised deliverable
                    shutil.copy(v3, os.path.join(
                        OUT, f"{name}_v3_budget1.uai"))
                os.remove(v3)  # /tmp is 512M tmpfs; arms measured
            # NPC checks on kept budget file
            kept = os.path.join(OUT, f"{name}_v3_budget1.uai")
            refuses = False
            try:
                reconstruct_v3(kept, original_path=src)
            except PermissionError:
                refuses = True
            with tempfile.TemporaryDirectory() as td2:
                iso = os.path.join(td2, "only.uai"); shutil.copy(kept, iso)
                r_iso, _, st = reconstruct_v3(iso)
            rep_budget, _, _ = reconstruct_v3(kept)
            iso_match = bool(np.allclose(rep_budget, r_iso, atol=1e-3))
        replica = replica_lossless
        fps = meta["fps"]
        write_mp4(np.concatenate([orig, replica], axis=2), fps,
                  os.path.join(OUT, f"side_by_side_{name}.mp4"))
        mid = len(orig) // 2
        Image.fromarray(np.clip(np.round(np.concatenate(
            [orig[mid], replica[mid]], axis=1)), 0, 255).astype(np.uint8)
            ).save(os.path.join(OUT, f"side_by_side_{name}_mid.png"))
        verdict = verdict_template(prov)
        with open(os.path.join(OUT, f"verdict_{name}.json"), "w") as f:
            json.dump(verdict, f, indent=1)
        try:
            learn(verdict); locked = False
        except PermissionError:
            locked = True
        res = {
            "source_name": fn, "meta": meta,
            "v1_bytes": man1["uai_bytes"], "v2_bytes": man2["uai_bytes"],
            "v3_arms": arms,
            "size_reduction_v2_to_v3_lossless_pct": round(
                100 * (1 - arms["budget_drop_0"]["bytes"]
                       / man2["uai_bytes"]), 2),
            "size_reduction_v2_to_v3_budget1_pct": round(
                100 * (1 - arms["budget_drop_1"]["bytes"]
                       / man2["uai_bytes"]), 2),
            "stop_reason": loop["stop_reason"],
            "verifier_before": loop["log"][0]["verifier"],
            "verifier_after": loop["log"][-1].get("verifier_after"),
            "thought_iters": len(loop["log"]) - 1,
            "selected_frac": round(float(loop["selected"].mean()), 4),
            "displacement_eye": {k: st["displacement"][k] for k in
                                 ("median_spacing", "hold_frac")},
            "deep_before_thought": deep_numbers(
                orig, loop["replica_before"]),
            "deep_after_thought": deep_numbers(orig, replica),
            "copy_first_panel_baseline_mae": round(float(np.abs(
                orig - np.repeat(orig[:1], len(orig), axis=0)).mean()), 4),
            "shuffled_panel_order_mae": round(float(
                np.abs(orig - replica[::-1]).mean()), 4),
            "npc_refuses_original": refuses,
            "npc_isolated_dir_matches": iso_match,
            "audit_no_original_v3": audit,
            "video_learning_locked": locked,
            "verdict_fields": verdict["fields"],
            "runtime_s": round(time.time() - t0, 1),
        }
        all_res["loops"][name] = res
        with open(os.path.join(OUT, f"results_{name}.json"), "w") as f:
            json.dump(res, f, indent=1)
        merged = dict(all_res); merged["loops"] = {}
        for ln in LOOPS:
            rp = os.path.join(OUT, f"results_{ln}.json")
            if os.path.exists(rp):
                merged["loops"][ln] = json.load(open(rp))
        with open(os.path.join(OUT, "results.json"), "w") as f:
            json.dump(merged, f, indent=1)
        print(name, "v2", man2["uai_bytes"],
              "v3lossless", arms["budget_drop_0"]["bytes"],
              "v3b1", arms["budget_drop_1"]["bytes"],
              "v3b2", arms["budget_drop_2"]["bytes"],
              "v3topk32", arms["budget_topk_32"]["bytes"],
              "v3topk16", arms["budget_topk_16"]["bytes"],
              "MAE", res["deep_before_thought"]["mae"], "->",
              res["deep_after_thought"]["mae"],
              "b1MAE", arms["budget_drop_1"]["deep"]["mae"],
              "b2MAE", arms["budget_drop_2"]["deep"]["mae"],
              "topk32MAE", arms["budget_topk_32"]["deep"]["mae"],
              "topk16MAE", arms["budget_topk_16"]["deep"]["mae"],
              "exact", res["deep_after_thought"]["exact_pixel_frac"],
              "spacing_corr", res["deep_after_thought"]["spacing_corr"],
              "verifier", res["verifier_before"]["score"], "->",
              res["verifier_after"]["score"], flush=True)
    print("DONE")

if __name__ == "__main__":
    main()
