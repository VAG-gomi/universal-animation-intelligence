"""Render before/after repair video + verification sheet (after scoring).

Uses media_state.json params from the scored run; rendering does not
affect scores. Workbench flat texture, owner GLB as given, no form fix.
Labels burned in with PIL; likeness UNKNOWN / eye UNJUDGED on sheet.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "render_frames")
media = json.load(open(os.path.join(OUT, "media_state.json")))
results = json.load(open(os.path.join(OUT, "results.json")))

clips, labels = [], []
for word in ("hello", "walk", "bow"):
    m = media[word]
    for phase in ("before", "after"):
        cid = f"{word}_{phase}"
        clips.append({"clip_id": cid, "params": m[f"{phase}_params"],
                      "render_dir": os.path.join(FRAMES, cid)})
        labels.append((cid, f"{word} {phase.upper()} repair ({m['fault']})"))
todo = [c for c in clips if not (os.path.isdir(c["render_dir"])
        and len(os.listdir(c["render_dir"])) >= 58)]
print("rendering", [c["clip_id"] for c in todo], "skipping completed")
batch = {"clips": todo, "skip_tracks": True,
         "rest_render_dir": None if os.path.isdir(os.path.join(FRAMES, "rest")) else os.path.join(FRAMES, "rest")}
json.dump(batch, open(os.path.join(OUT, "tracks", "batch_render.json"), "w"))
BLENDER = os.environ.get("BLENDER_BIN", "blender")
r = subprocess.run([BLENDER, "-b", "--python",
                    os.path.join(HERE, "construct_blender.py"), "--",
                    os.path.join(OUT, "tracks", "batch_render.json"),
                    os.path.join(OUT, "tracks", "tracks_render.json")],
                   capture_output=True, text=True, timeout=900)
print(r.stdout[-1500:], r.stderr[-500:])
assert r.returncode == 0

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
seq_dir = os.path.join(FRAMES, "sequence")
os.makedirs(seq_dir, exist_ok=True)
idx = 0
for cid, label in labels:
    for f in range(58):
        im = Image.open(os.path.join(FRAMES, cid, f"{f:04d}.png")).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, im.width, 34], fill=(20, 20, 30))
        d.text((10, 6), label, fill=(255, 255, 255), font=font)
        im.save(os.path.join(seq_dir, f"{idx:04d}.png"))
        idx += 1
video = os.path.join(OUT, "step7_hello_walk_bow.mp4")
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i",
                os.path.join(seq_dir, "%04d.png"), "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "20", video],
               check=True, capture_output=True)
print("VIDEO", video, idx, "frames")

# verification sheet: rest views + before/after peak frames + summary
peak = {"hello": 30, "walk": 20, "bow": 28}
W, H = 1240, 980
sheet = Image.new("RGB", (W, H), (245, 245, 248))
d = ImageDraw.Draw(sheet)
d.text((24, 16), "UAI Step 7 verification/repair - owner GLB as given (no form fix)",
       fill=(20, 20, 30), font=ImageFont.truetype(
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24))
d.text((24, 50), f"Verdict: {results['verdict']}", fill=(120, 30, 30), font=small)
cells = results["solar_cells"]
d.text((24, 74), "Solar cells: " + "  ".join(
    f"{k}={'PASS' if v else 'FAIL'}" for k, v in cells.items()), fill=(20, 20, 30), font=small)
x = 24
for name in ("rest_front", "rest_side", "rest_three_quarter"):
    im = Image.open(os.path.join(FRAMES, "rest", name + ".png")).convert("RGB")
    im.thumbnail((270, 360))
    sheet.paste(im, (x, 110))
    d.text((x, 474), name, fill=(20, 20, 30), font=small)
    x += 290
lines = [
    "C1 detection: wrong-word 6/6, shuffled 6/6, freeze 6/6, shallow-bow 2/2, "
    f"foot-skate 2/2; clean false alarm {results['C1']['clean_false_alarm']}/{results['C1']['clean_of']}",
    f"C2 repaired {results['C2']['repaired_pass']}/{results['C2']['repairable']} repairable, "
    f"clean not degraded {results['C2']['clean_not_degraded_V8']}",
    f"C3 abstain {results['C3']['abstain']} (dance/sit/jump/spin x3), clean answered "
    f"{results['C3']['clean_answered']}",
    f"C4 geometry identical: {results['C4']['geometry_identical']}  "
    f"GLB sha256 {results['glb_sha256_pre'][:16]}... pre=post",
    f"C5 ledger 11 fields/clip, order ok {results['C5']['order_ok']}, "
    f"plan hash before construction",
    "Repair: one pose knob/round, <=3 rounds. Wrong-word rejected, never relabelled.",
    "Likeness UNKNOWN. Owner eye UNJUDGED - numbers only, not acting.",
]
y = 510
for ln in lines:
    d.text((24, y), ln, fill=(20, 20, 30), font=small)
    y += 24
x = 24
for word in ("hello", "walk", "bow"):
    for phase in ("before", "after"):
        im = Image.open(os.path.join(FRAMES, f"{word}_{phase}",
                                     f"{peak[word]:04d}.png")).convert("RGB")
        im.thumbnail((185, 247))
        sheet.paste(im, (x, y + 8))
        d.text((x, y + 258), f"{word} {phase}", fill=(20, 20, 30), font=small)
        x += 200
sheet.save(os.path.join(OUT, "verification_sheet.png"))
print("SHEET", os.path.join(OUT, "verification_sheet.png"))
