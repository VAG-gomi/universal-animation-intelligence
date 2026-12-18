"""Race19 placeholder: avatar idle panels. NOT owner gate.
Also records owner single-panel PASS (race18) -> panel-only unlock."""
import hashlib, json, os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race19.video import (intake_video, encode_v1, thought_loop,
                              write_v2, reconstruct_v2,
                              audit_no_original, verdict_template,
                              deep_numbers, PANEL_VERDICT_FIELDS, learn)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race19")
SRC = os.path.expanduser(
    "~/workspace/avatars/"
    "avatar-1797025422350540551-1-darkmode-idle-attempt-98faed5014ba.mp4")
PROTOCOL = ("Race19 pre-registered: owner single-panel PASS recorded, "
            "learning panel-only; video=panels; eye per panel + "
            "displacement; panel0 DCT QDIV2 + delta DCT step8 + "
            "residual bank step2 int8; thought doubt=energy*(1+panel+"
            "temporal mismatch), direction worst 10% panel-blocks/iter, "
            "mathematics residual coefficients, verifier quad+std+"
            "temporal displacement vs stored measurements only; stop "
            "score<0.10 or <1% x2 or all or 12 iters; NPC refuse "
            "original; no external intelligence; video learning LOCKED "
            "owner-eye identity/motion/timing/acting/secondary/world/"
            "no-loss all PASS.")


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
    # --- record owner single-panel PASS (panel only) ---
    panel_verdict = {
        "provenance": "owner_photo", "judge": "owner_actual_eyes",
        "fields": {f: "PASS" for f in PANEL_VERDICT_FIELDS},
        "notes": ("Owner 2026-12-17: 'I will passed but your Reading "
                  "will help more' then tapped 'Pass all fields, next "
                  "video panels'. Deep reading MAE 0.1395 after "
                  "thought, exact 73.53%, max diff 6."),
        "learning_unlocked": True,
        "learning_scope": "single panel only; video learning LOCKED",
    }
    for dest in (os.path.join(ROOT, "examples", "race18", "verdict.json"),
                 os.path.join(OUT, "owner_panel_verdict.json")):
        with open(dest, "w") as f:
            json.dump(panel_verdict, f, indent=1)

    frames, meta = intake_video(SRC)
    ow, oh = meta["orig_size"]
    orig = frames[:, :oh, :ow]
    prov = "placeholder_avatar_idle_NOT_OWNER_GATE"
    v1 = os.path.join(OUT, "placeholder_idle_v1.uai")
    v2 = os.path.join(OUT, "placeholder_idle_v2.uai")
    man1 = encode_v1(frames, meta, v1, provenance=prov)
    loop = thought_loop(v1)
    man2 = write_v2(v1, loop, v2)
    replica, man_r, st = reconstruct_v2(v2)
    npc_match = bool(np.allclose(replica, loop["replica_after"],
                                 atol=1e-3))
    npc_refuses = False
    try:
        reconstruct_v2(v2, original_path=SRC)
    except PermissionError:
        npc_refuses = True
    # isolated-dir NPC reconstruct
    with tempfile.TemporaryDirectory() as td:
        iso = os.path.join(td, "only.uai"); shutil.copy(v2, iso)
        r_iso, _, _ = reconstruct_v2(iso)
    iso_match = bool(np.allclose(replica, r_iso, atol=1e-3))
    audit1 = audit_no_original(v1, frames)
    audit2 = audit_no_original(v2, frames)
    # shuffled control: reverse panel order replica scored vs original
    shuffled_mae = float(np.abs(orig - replica[::-1]).mean())
    copy_first_mae = float(np.abs(
        orig - np.repeat(orig[:1], len(orig), axis=0)).mean())

    fps = meta["fps"]
    write_mp4(orig, fps, os.path.join(OUT, "original_placeholder.mp4"))
    write_mp4(replica, fps, os.path.join(OUT, "replica_placeholder.mp4"))
    sbs = np.concatenate([orig, replica], axis=2)
    write_mp4(sbs, fps, os.path.join(OUT, "side_by_side_placeholder.mp4"))
    mid = len(orig) // 2
    Image.fromarray(np.clip(np.round(
        np.concatenate([orig[mid], replica[mid]], axis=1)), 0, 255)
        .astype(np.uint8)).save(os.path.join(OUT, "side_by_side_mid.png"))
    heat = np.clip(np.abs(orig[mid] - replica[mid]) * 10, 0, 255)
    Image.fromarray(heat.astype(np.uint8)).save(
        os.path.join(OUT, "diff_heatmap_x10_mid.png"))

    verdict = verdict_template(prov)
    with open(os.path.join(OUT, "verdict.json"), "w") as f:
        json.dump(verdict, f, indent=1)
    try:
        learn(verdict); locked = False
    except PermissionError:
        locked = True

    results = {
        "protocol": PROTOCOL,
        "protocol_sha256": hashlib.sha256(PROTOCOL.encode()).hexdigest(),
        "provenance": prov, "owner_gate": "NOT RUN - placeholder only",
        "owner_panel_pass": panel_verdict,
        "source_name": meta["source_name"], "meta": meta,
        "external_intelligence_in_loop": False,
        "original_accessed_in_loop": False,
        "v1_bytes": man1["uai_bytes"], "v2_bytes": man2["uai_bytes"],
        "stop_reason": loop["stop_reason"], "thought_log": loop["log"],
        "displacement_eye": st["displacement"],
        "deep_before_thought": deep_numbers(orig, loop["replica_before"]),
        "deep_after_thought": deep_numbers(orig, replica),
        "copy_first_panel_baseline_mae": round(copy_first_mae, 4),
        "shuffled_panel_order_mae": round(shuffled_mae, 4),
        "npc_reconstruct_matches_loop": npc_match,
        "npc_isolated_dir_matches": iso_match,
        "npc_refuses_original": npc_refuses,
        "audit_no_original_v1": audit1, "audit_no_original_v2": audit2,
        "video_learning_locked": locked,
        "bound": ("Declared DCT measurement + block displacement; "
                  "codec-like reconstruction, not semantic drawing/"
                  "acting/understanding. Representation large. "
                  "Numbers do not pass gate; owner eyes do."),
    }
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(results, f, indent=1)
    print(json.dumps({k: results[k] for k in
                      ("meta", "v1_bytes", "v2_bytes", "stop_reason",
                       "deep_before_thought", "deep_after_thought",
                       "copy_first_panel_baseline_mae",
                       "shuffled_panel_order_mae",
                       "npc_reconstruct_matches_loop",
                       "npc_isolated_dir_matches", "npc_refuses_original",
                       "video_learning_locked")}, indent=1))
    print("verifier", loop["log"][0]["verifier"], "->",
          loop["log"][-1].get("verifier_after"))


if __name__ == "__main__":
    main()
