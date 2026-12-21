"""Render before/after repair video + verification sheet (after scoring).
Uses media_state.json pose tracks from the scored run; rendering does not
affect scores. Workbench flat texture, Neve CC0 generic model NOT her,
no form fix. Usage: python3 make_media.py [exam|calibration]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[1] if len(sys.argv) > 1 else "exam"
OUT = os.path.join(HERE, "out" if mode == "exam" else "out_calibration")
FRAMES = os.path.join(OUT, "render_frames")
media = json.load(open(os.path.join(OUT, "media_state.json")))
results = json.load(open(os.path.join(OUT, "results.json")))

clips, labels = [], []
for word in ("hello", "walk", "bow"):
    m = media[word]
    for phase in ("before", "after"):
        cid = f"{word}_{phase}"
        clips.append({"clip_id": cid, "pose_frames": m[f"{phase}_pose_frames"],
                      "render_dir": os.path.join(FRAMES, cid)})
        labels.append((cid, f"{word} {phase.upper()} repair ({m['fault']})"))
todo = [c for c in clips if not (os.path.isdir(c["render_dir"])
        and len(os.listdir(c["render_dir"])) >= 57)]
print("rendering", [c["clip_id"] for c in todo], "skipping completed")
batch = {"clips": todo, "skip_tracks": True,
         "rest_render_dir": None if os.path.isdir(os.path.join(FRAMES, "rest"))
         else os.path.join(FRAMES, "rest")}
os.makedirs(os.path.join(OUT, "tracks"), exist_ok=True)
json.dump(batch, open(os.path.join(OUT, "tracks", "batch_render.json"), "w"))
if todo or batch["rest_render_dir"]:
    r = subprocess.run(["blender", "-b", "--python",
                        os.path.join(HERE, "construct_neve_blender.py"), "--",
                        os.path.join(OUT, "tracks", "batch_render.json"),
                        os.path.join(OUT, "tracks", "tracks_render.json")],
                       capture_output=True, text=True, timeout=900)
    print(r.stdout[-1200:], r.stderr[-500:])
    assert r.returncode == 0

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
seq_dir = os.path.join(FRAMES, "sequence")
os.makedirs(seq_dir, exist_ok=True)
idx = 0
for cid, label in labels:
    for f in range(57):
        im = Image.open(os.path.join(FRAMES, cid, f"{f:04d}.png")).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, im.width, 34], fill=(20, 20, 30))
        d.text((10, 6), label, fill=(255, 255, 255), font=font)
        im.save(os.path.join(seq_dir, f"{idx:04d}.png"))
        idx += 1
video = os.path.join(OUT, "step7_neve_hello_walk_bow.mp4")
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i",
                os.path.join(seq_dir, "%04d.png"), "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "20", video],
               check=True, capture_output=True)
print("VIDEO", video, idx, "frames")

peak = {"hello": 30, "walk": 20, "bow": 28}
W, H = 1240, 1020
sheet = Image.new("RGB", (W, H), (245, 245, 248))
d = ImageDraw.Draw(sheet)
d.text((24, 16), "UAI Step 7 verification/repair - Neve CC0 generic model (NOT her, no form fix)",
       fill=(20, 20, 30), font=ImageFont.truetype(
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 23))
sc = results["scorer"]
d.text((24, 50), f"Verdict: {results['verdict']}  cells {sc['cells_pass']}/{sc['cells_total']}  "
                 f"clean false alarms {sc['clean_false_alarms']}", fill=(120, 30, 30), font=small)
d.text((24, 74), "Likeness UNKNOWN. Owner eye UNJUDGED. Solar 1/5 UNKNOWN unchanged. Not acting.",
       fill=(20, 20, 30), font=small)
x = 24
for name in ("rest_front", "rest_side", "rest_three_quarter"):
    im = Image.open(os.path.join(FRAMES, "rest", name + ".png")).convert("RGB")
    im.thumbnail((270, 360))
    sheet.paste(im, (x, 104))
    d.text((x, 468), name + " (neutral)", fill=(20, 20, 30), font=small)
    x += 290
lines = []
for word in ("hello", "walk", "bow"):
    row = []
    for fault in ("freeze", "shallow", "foot-skate", "wrong-word", "shuffled", "clean"):
        c = results["per_cell"][f"{word}_{fault}"]
        row.append(f"{fault}:det={c['detected']} post={c['post_pass']} abst={c['abstained']}")
    lines.append(word + "  " + " | ".join(row[:3]))
    lines.append("     " + " | ".join(row[3:]))
lines.append(f"geometry unchanged: {results['geometry_unchanged']}  verts {results['vertex_count']} faces {results['face_count']}")
lines.append("Repair: track-level, whitelist only, <=3 rounds. Wrong-word/shuffled abstain. Dance/sit/novel abstain (derived).")
y = 500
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
