"""Race18 run: owner photo, machine-only self-thought correction.
Loop uses representation only; original touched at intake (eye) and
afterwards only for deep-numbers scoring/report images."""
import hashlib, json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race17.panel import intake, audit_no_original, verdict_template
from uai.race18.thought import (encode_v1, thought_loop, write_v2,
                                reconstruct_v2)

SRC = os.path.expanduser("~/workspace/user/files/1002040594_0_relx.jpg")
OUT = os.path.expanduser("~/workspace/uai/examples/race18")
os.makedirs(OUT, exist_ok=True)

PROTOCOL = ("Race18 protocol pre-registered before run: base QDIV=2 "
            "full-res; eye measurements quadrant-means+block-std+"
            "residual-energy doubt map; residual bank qstep=1; doubt "
            "ranks unselected blocks by energy*(1+mismatch); direction "
            "worst 10% tranche/iter; mathematics adds residual "
            "coefficients; verifier re-measures replica vs stored "
            "measurements only; stop score<0.10 or <1% improvement x2 "
            "or all blocks or 12 iters; no original in loop; no "
            "external intelligence; learning locked owner-eye all-pass.")


def deep(original, replica):
    o = np.clip(np.round(original), 0, 255)
    r = np.clip(np.round(replica), 0, 255)
    d = np.abs(o - r)
    mse = float(((o - r) ** 2).mean())
    return {
        "mae": round(float(d.mean()), 4),
        "mae_per_channel": [round(float(d[:, :, c].mean()), 4)
                            for c in range(3)],
        "psnr_db": round(float(10 * np.log10(255 ** 2 / mse)), 3)
        if mse > 0 else None,
        "exact_pixel_frac": round(float((d.max(axis=2) == 0).mean()), 4),
        "pct_diff_le_1": round(float((d <= 1).mean()), 4),
        "pct_diff_le_2": round(float((d <= 2).mean()), 4),
        "pct_diff_gt_5": round(float((d > 5).mean()), 6),
        "pct_diff_gt_10": round(float((d > 10).mean()), 6),
        "max_diff": int(d.max()),
    }


def save_png(arr, name):
    p = os.path.join(OUT, name)
    Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8)).save(p)
    return p


def main():
    a, meta = intake(SRC, size=None)
    ow, oh = meta["orig_size"]
    original = a[:oh, :ow]
    v1 = os.path.join(OUT, "owner_panel_thought_v1.uai")
    manifest1, _ = encode_v1(a, meta, v1)
    loop = thought_loop(v1)  # representation only from here
    v2 = os.path.join(OUT, "owner_panel_thought_v2.uai")
    manifest2 = write_v2(v1, loop, v2)
    npc_replica, _, _ = reconstruct_v2(v2)
    npc_match = bool(np.allclose(npc_replica, loop["replica_after"],
                                 atol=1e-4))
    try:
        reconstruct_v2(v2, original_path=SRC)
        npc_refusal = False
    except PermissionError:
        npc_refusal = True
    audit1 = audit_no_original(v1, a)
    audit2 = audit_no_original(v2, a)

    before, after = loop["replica_before"], loop["replica_after"]
    save_png(original, "original.png")
    save_png(before, "replica_before_thought.png")
    save_png(after, "replica_after_thought.png")
    # side-by-side: original | before | after
    trio = np.concatenate([np.clip(np.round(original), 0, 255),
                           np.clip(np.round(before), 0, 255),
                           np.clip(np.round(after), 0, 255)], axis=1)
    save_png(trio, "side_by_side_before_after.png")
    for name, rep in (("before", before), ("after", after)):
        heat = np.clip(np.abs(np.clip(np.round(original), 0, 255)
                              - np.clip(np.round(rep), 0, 255)) * 10,
                       0, 255)
        save_png(heat, f"diff_heatmap_x10_{name}.png")

    results = {
        "protocol": PROTOCOL,
        "protocol_sha256": hashlib.sha256(PROTOCOL.encode()).hexdigest(),
        "source": os.path.basename(SRC), "orig_size": meta["orig_size"],
        "external_intelligence_in_loop": False,
        "original_accessed_in_loop": False,
        "v1_bytes": manifest1["uai_bytes"], "v2_bytes": manifest2["uai_bytes"],
        "stop_reason": loop["stop_reason"],
        "thought_log": loop["log"],
        "deep_before_thought": deep(original, before),
        "deep_after_thought": deep(original, after),
        "npc_reconstruct_matches_loop": npc_match,
        "npc_refuses_original": npc_refusal,
        "audit_no_original_v1": audit1, "audit_no_original_v2": audit2,
        "learning": "LOCKED until owner actual eyes PASS all fields",
        "bound": ("Correction uses only detail measured/stored at "
                  "intake (declared residual bank + eye measurements); "
                  "thought allocates it doubt-first, invents nothing; "
                  "codec-like measurement reconstruction, not semantic "
                  "understanding/drawing."),
    }
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(results, f, indent=1)
    with open(os.path.join(OUT, "verdict.json"), "w") as f:
        json.dump(verdict_template(), f, indent=1)
    print(json.dumps({k: results[k] for k in
                      ("stop_reason", "v1_bytes", "v2_bytes",
                       "deep_before_thought", "deep_after_thought",
                       "npc_reconstruct_matches_loop",
                       "npc_refuses_original")}, indent=1))
    for row in loop["log"]:
        print(row)


if __name__ == "__main__":
    main()
