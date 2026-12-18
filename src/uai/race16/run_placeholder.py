"""Placeholder run: avatar idle loop. NOT the owner gate."""
import json, os, shutil, subprocess, tempfile
import numpy as np
from PIL import Image
from .gate import intake, encode, reconstruct, audit_no_original_frames, score, verdict_template, learn

ROOT = os.path.expanduser("~/workspace/uai")
OUT = os.path.join(ROOT,"examples/race16"); os.makedirs(OUT,exist_ok=True)

def write_mp4(frames, path, fps=24):
    td = tempfile.mkdtemp()
    for i,f in enumerate(frames):
        Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(f"{td}/{i:04d}.png")
    subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(fps),"-i",f"{td}/%04d.png",
                    "-c:v","libx264","-pix_fmt","yuv420p",path],check=True)
    shutil.rmtree(td)

def main():
    src = os.path.join(ROOT,"examples/race11/frames/idle")
    frames, meta = intake(src)
    uai = os.path.join(OUT,"placeholder_idle.uai")
    manifest = encode(frames, meta, uai, provenance="placeholder_avatar_idle_NOT_OWNER_GATE")
    audit = audit_no_original_frames(uai, frames)
    # NPC: copy .uai alone to isolated dir, reconstruct there
    iso = tempfile.mkdtemp(prefix="npc_")
    iso_uai = os.path.join(iso,"only.uai"); shutil.copy(uai, iso_uai)
    replica, _ = reconstruct(iso_uai)
    shuffled, _ = reconstruct(iso_uai, shuffle_seed=16)
    npc_refuses = False
    try: reconstruct(iso_uai, original_path=src)
    except PermissionError: npc_refuses = True
    s = score(frames, replica); sh = score(frames, shuffled)
    verdict = verdict_template("placeholder_avatar_idle_NOT_OWNER_GATE")
    locked = False
    try: learn(verdict)
    except PermissionError: locked = True
    write_mp4(frames, os.path.join(OUT,"original_placeholder.mp4"))
    write_mp4(replica, os.path.join(OUT,"replica_placeholder.mp4"))
    json.dump(verdict, open(os.path.join(OUT,"verdict_template.json"),"w"), indent=1)
    results = {"provenance":"placeholder_avatar_idle_NOT_OWNER_GATE",
      "protocol_sha256":"c54ce98b110c5955cd7d6acd15d7a533a05880b070f415948014e8c2f99db6b9",
      "meta":meta,"uai_bytes":manifest["uai_bytes"],
      "declared_residuals":manifest["declared_residuals"],
      "residual_raw_bytes":manifest["residual_raw_bytes"],
      "audit":audit,"npc_isolated_reconstruct":True,"npc_refuses_original":npc_refuses,
      "score":s,"shuffled_score":sh,
      "bars":{"B1_intake":True,"B2_no_original_frames":audit["pass"],
              "B3_npc":npc_refuses,"B4_beats_copy":s["mae"]<s["copy_first_mae"],
              "B4_shuffled_worse":sh["mae"]>s["mae"],"B5_learning_locked":locked,
              "B6_demo":True,"B7_provenance":True},
      "owner_gate":"NOT RUN - awaiting owner-provided video + owner actual eyes",
      "learning":"LOCKED"}
    json.dump(results, open(os.path.join(OUT,"results.json"),"w"), indent=1)
    print(json.dumps(results,indent=1))

if __name__ == "__main__": main()
