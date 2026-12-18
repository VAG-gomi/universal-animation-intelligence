"""Placeholder only: avatar static frame, NOT owner gate."""
import base64, io, json, os
import numpy as np
from PIL import Image
from .panel import intake, encode, reconstruct, audit_no_original, score, verdict_template

ROOT = os.path.expanduser("~/workspace/uai")
SRC = os.path.expanduser("~/workspace/avatars/.frames/static-1797025422350540551-1-idle.webp")
OUT = os.path.join(ROOT, "examples/race17")

def b64(a):
    b = io.BytesIO(); Image.fromarray(a.astype(np.uint8)).save(b, "PNG")
    return base64.b64encode(b.getvalue()).decode()

def main():
    os.makedirs(OUT, exist_ok=True)
    a, meta = intake(SRC)
    uai = os.path.join(OUT, "placeholder_panel.uai")
    manifest, st = encode(a, meta, uai, provenance="placeholder_avatar_frame_NOT_OWNER_GATE")
    replica, _, _ = reconstruct(uai)
    shuffled, _, _ = reconstruct(uai, shuffle_seed=17)
    sc = score(a, replica, st)
    shuf_mae = round(float(np.abs(a-shuffled).mean()), 4)
    audit = audit_no_original(uai, a)
    Image.fromarray(a.astype(np.uint8)).save(os.path.join(OUT, "original_placeholder.png"))
    Image.fromarray(replica.astype(np.uint8)).save(os.path.join(OUT, "replica_placeholder.png"))
    results = {"label": "PLACEHOLDER_NOT_OWNER_GATE", "manifest": manifest,
               "st": st, "score": sc, "shuffled_dct_mae": shuf_mae, "audit": audit,
               "bars": {"B1_intake": True, "B2_no_original": audit["pass"],
                        "B3_beats_baselines": sc["mae"] < sc["mean_colour_baseline_mae"] and sc["mae"] < shuf_mae,
                        "B4_st_complete": all(k in st for k in
                            ["regions","identity_anchors","pose_proxy","composition","colour","lines"])},
               "owner_gate": "NOT RUN - awaiting owner photo + actual eyes",
               "learning": "LOCKED"}
    with open(os.path.join(OUT, "results.json"), "w") as f: json.dump(results, f, indent=1)
    with open(os.path.join(OUT, "verdict_template.json"), "w") as f:
        json.dump(verdict_template("owner_photo"), f, indent=1)
    fields = ["identity","composition","colour","line","detail","no_loss"]
    opts = "".join(f'<label>{f} <select id="{f}"><option>UNJUDGED</option>'
                   f'<option>PASS</option><option>FAIL</option></select></label><br>' for f in fields)
    html = f"""<!doctype html><meta charset=utf-8><title>UAI single-panel gate</title>
<h1>1 photo = 1 panel — replication gate</h1>
<p><b>PLACEHOLDER, NOT OWNER GATE.</b> Left original, right replica from
representation only (original not stored). MAE {sc['mae']} PSNR {sc['psnr_db']}dB
vs mean-colour {sc['mean_colour_baseline_mae']}, shuffled {shuf_mae}.
Learning LOCKED until owner eyes PASS every field.</p>
<div style="display:flex;gap:12px;flex-wrap:wrap">
<figure><img width=320 src="data:image/png;base64,{b64(a)}"><figcaption>original</figcaption></figure>
<figure><img width=320 src="data:image/png;base64,{b64(replica)}"><figcaption>replica</figcaption></figure></div>
<h2>Owner-eye verdict</h2>{opts}
<button onclick="dl()">Download verdict JSON</button>
<script>function dl(){{let v={{judge:'owner_actual_eyes',fields:{{}}}};
{fields!r}.forEach(f=>v.fields[f]=document.getElementById(f).value);
v.learning_unlocked=Object.values(v.fields).every(x=>x==='PASS');
let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(v,null,1)],{{type:'application/json'}}));
a.download='verdict.json';a.click()}}</script>"""
    with open(os.path.join(OUT, "demo.html"), "w") as f: f.write(html)
    print(json.dumps({"score": sc, "shuffled_mae": shuf_mae, "audit": audit,
                      "uai_bytes": manifest["uai_bytes"], "bars": results["bars"]}, indent=1))

if __name__ == "__main__":
    main()
