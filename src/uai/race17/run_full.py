"""Owner panel, machine-only, limits removed: full res/aspect, fine DCT.
No external intelligence, no image generator, no Muse repaint."""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from .panel import intake, encode, reconstruct, audit_no_original, score, verdict_template

SRC = os.path.expanduser("~/workspace/user/files/1002040594_0_relx.jpg")
OUT = os.path.expanduser("~/workspace/uai/examples/race17/toolonly_full")
os.makedirs(OUT, exist_ok=True)

def run(label, size, qdiv):
    a, meta = intake(SRC, size=size)
    uai = os.path.join(OUT, f"owner_panel_{label}.uai")
    manifest, st = encode(a, meta, uai,
        provenance="owner_photo_toolonly_no_external_intelligence", qdiv=qdiv)
    replica, _, _ = reconstruct(uai)
    ow, oh = meta["orig_size"] if size is None else (size, size)
    orig = a[:oh, :ow]
    shuffled, _, _ = reconstruct(uai, shuffle_seed=0)
    return {"label": label, "pixels": [int(ow), int(oh)],
            "aspect_preserved": size is None, "qdiv": qdiv,
            "uai_bytes": manifest["uai_bytes"],
            "nonzero_coefficients": manifest["nonzero_coefficients"],
            "total_coefficients": manifest["total_coefficients"],
            "score_vs_its_own_input": score(orig, replica, st),
            "shuffled_score": score(orig, shuffled, st),
            "audit": audit_no_original(uai, a), "meta": meta,
            "manifest": manifest}, orig, replica, st

rows = []
# current harness limits, reproduced for tradeoff table
r, _, _, _ = run("current_320_qdiv2", 320, 2.0); rows.append(r)
r, _, _, _ = run("full_qdiv8", None, 8.0); rows.append(r)
r, orig, replica, st = run("full_qdiv16", None, 16.0); rows.append(r)

Image.fromarray(orig.astype(np.uint8)).save(os.path.join(OUT, "original_full.png"))
Image.fromarray(replica.astype(np.uint8)).save(os.path.join(OUT, "machine_replica_full.png"))
h, w = orig.shape[:2]
sheet = Image.new("RGB", (w * 2 + 12, h + 36), (20, 20, 20))
sheet.paste(Image.fromarray(orig.astype(np.uint8)), (0, 36))
sheet.paste(Image.fromarray(replica.astype(np.uint8)), (w + 12, 36))
d = ImageDraw.Draw(sheet)
d.text((8, 10), "ORIGINAL 622x981", fill=(255, 255, 255))
d.text((w + 20, 10), "MACHINE REPLICA full-res QDIV=16 (no external intelligence)",
       fill=(255, 255, 255))
sheet.save(os.path.join(OUT, "side_by_side_full.png"))

try:
    reconstruct(os.path.join(OUT, "owner_panel_full_qdiv16.uai"), original_path=SRC)
    npc = "FAIL: original accepted"
except PermissionError as e:
    npc = f"PASS refused: {e}"

results = {"provenance": "owner_photo", "external_intelligence_used": False,
    "image_generator_used": False, "claude_description_repaint": False,
    "limits_removed": {"was": "resize 622x981 -> 320x320 squash, QDIV=2",
        "now": "622x981 preserved, edge-pad to 624x984, crop back; QDIV=16"},
    "tradeoff": [{k: r[k] for k in ("label", "pixels", "aspect_preserved",
        "qdiv", "uai_bytes", "nonzero_coefficients", "total_coefficients",
        "score_vs_its_own_input")} for r in rows],
    "full": rows[-1], "npc_original_refusal": npc,
    "learning": "LOCKED", "verdict": verdict_template("owner_photo_toolonly_full"),
    "honest_bound": "DCT measurement/codec-like reconstruction, not semantic "
        "understanding or drawing; finer quantization stores more measured "
        "detail in a larger declared representation."}
with open(os.path.join(OUT, "results.json"), "w") as f:
    json.dump(results, f, indent=2)
with open(os.path.join(OUT, "verdict.json"), "w") as f:
    json.dump(results["verdict"], f, indent=2)
print(json.dumps(results["tradeoff"], indent=2))
print("npc:", npc)
