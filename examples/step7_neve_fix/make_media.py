"""Render freeze before/after video + verification sheet (after scoring).
Uses media_state.json scored pose tracks: hello freeze, walk freeze,
bow freeze (protocol s9). Rendering does not affect scores. Labels:
generic Neve CC0 / not her / owner eye UNJUDGED. Appends video+sheet
sha256 to results.json and a media entry to ledger.json (no rescore).
Usage: python3 make_media.py [exam|calibration]"""
import hashlib, json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[1] if len(sys.argv) > 1 else "exam"
OUT = os.path.join(HERE, "out" if mode == "exam" else "out_calibration")
FRAMES = os.path.join(OUT, "render_frames")
media = json.load(open(os.path.join(OUT, "media_state.json")))
results = json.load(open(os.path.join(OUT, "results.json")))


def blender_bin():
    found = shutil.which("blender")
    if found:
        return found
    wrap = os.path.expanduser("~/workspace/tools/blender-extract/blender-wrap.sh")
    return wrap if os.path.exists(wrap) else "blender"


def file_sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


clips, labels = [], []
for word in ("hello", "walk", "bow"):
    m = media[word]
    for phase in ("before", "after"):
        cid = f"{word}_{phase}"
        clips.append({"clip_id": cid, "pose_frames": m[f"{phase}_pose_frames"],
                      "render_dir": os.path.join(FRAMES, cid)})
        labels.append((cid, f"{word} freeze {phase.upper()} repair - "
                            f"generic Neve CC0, not her, eye UNJUDGED"))
todo = [c for c in clips if not (os.path.isdir(c["render_dir"])
        and len(os.listdir(c["render_dir"])) >= 57)]
print("rendering", [c["clip_id"] for c in todo], "skipping completed")
batch = {"clips": todo, "skip_tracks": True,
         "rest_render_dir": None if os.path.exists(
             os.path.join(FRAMES, "rest", "rest_front.png"))
         else os.path.join(FRAMES, "rest")}
os.makedirs(os.path.join(OUT, "tracks"), exist_ok=True)
json.dump(batch, open(os.path.join(OUT, "tracks", "batch_render.json"), "w"))
if todo or batch["rest_render_dir"]:
    r = subprocess.run([blender_bin(), "-b", "--python",
                        os.path.join(HERE, "construct_neve_blender.py"), "--",
                        os.path.join(OUT, "tracks", "batch_render.json"),
                        os.path.join(OUT, "tracks", "tracks_render.json")],
                       capture_output=True, text=True, timeout=900)
    print(r.stdout[-1200:], r.stderr[-500:])
    assert r.returncode == 0

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
seq_dir = os.path.join(FRAMES, "sequence")
os.makedirs(seq_dir, exist_ok=True)
idx = 0
for cid, label in labels:
    for f in range(57):
        im = Image.open(os.path.join(FRAMES, cid, f"{f:04d}.png")).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, im.width, 52], fill=(20, 20, 30))
        d.text((8, 4), label, fill=(255, 255, 255), font=font)
        d.text((8, 28), f"frame {f}", fill=(200, 200, 220), font=small)
        im.save(os.path.join(seq_dir, f"{idx:04d}.png"))
        idx += 1
video = os.path.join(OUT, "step7_neve_fix_hello_walk_bow.mp4")
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i",
                os.path.join(seq_dir, "%04d.png"), "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "20", video],
               check=True, capture_output=True)
print("VIDEO", video, idx, "frames", file_sha(video))

W, H = 1240, 1060
sheet = Image.new("RGB", (W, H), (245, 245, 248))
d = ImageDraw.Draw(sheet)
d.text((24, 16), "UAI Step 7 Neve FIX - freeze repair before/after - Neve CC0 generic (NOT her)",
       fill=(20, 20, 30),
       font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22))
sc = results["scorer"]
d.text((24, 50), f"Verdict: {results['verdict']}  cells {sc['cells_pass']}/{sc['cells_total']}  "
                 f"clean false alarms {sc['clean_false_alarms']}  mode {mode}",
       fill=(120, 30, 30), font=small)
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
    for fault in ("freeze", "shallow", "foot-skate", "wrong-word",
                  "shuffled", "clean"):
        c = results["per_cell"][f"{word}_{fault}"]
        row.append(f"{fault}:{c['verdict']}")
    lines.append(word + "  " + " | ".join(row[:3]))
    lines.append("     " + " | ".join(row[3:]))
for word in ("hello", "walk", "bow"):
    c = results["per_cell"][f"{word}_freeze"]
    ni = c.get("nonidentity") or {}
    line = (f"{word} freeze non-identity RMS {ni.get('rms_active_deg')}deg "
            f"coverage {ni.get('frame_coverage')} method {c.get('freeze_method')}")
    if word == "hello" and c.get("hello_freeze_bar"):
        hb = c["hello_freeze_bar"]
        line += (f" | reversals {hb['reversals_in_span']} excursion "
                 f"{hb['lateral_excursion_m']}m raised {hb['raised_fraction']}")
    lines.append(line)
lines.append(f"geometry unchanged: {results['geometry_unchanged']}  "
             f"verts {results['vertex_count']} faces {results['face_count']}")
lines.append("Video: hello/walk/bow freeze before->after from scored tracks.")
y = 500
for ln in lines:
    d.text((24, y), ln, fill=(20, 20, 30), font=small)
    y += 24
x = 24
for word in ("hello", "walk", "bow"):
    span = media[word].get("detected_span") or [24, 32]
    peak = int((span[0] + span[1]) / 2)
    for phase in ("before", "after"):
        im = Image.open(os.path.join(FRAMES, f"{word}_{phase}",
                                     f"{peak:04d}.png")).convert("RGB")
        im.thumbnail((185, 247))
        sheet.paste(im, (x, y + 8))
        d.text((x, y + 258), f"{word} freeze {phase} f{peak}",
               fill=(20, 20, 30), font=small)
        x += 200
sheet_path = os.path.join(OUT, "verification_sheet.png")
sheet.save(sheet_path)
print("SHEET", sheet_path, file_sha(sheet_path))

results["video"] = {"path": video, "sha256": file_sha(video),
                    "sheet_path": sheet_path, "sheet_sha256": file_sha(sheet_path),
                    "note": "hello/walk/bow freeze before->after from scored tracks"}
json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1)
ledger_path = os.path.join(OUT, "ledger.json")
ledger = json.load(open(ledger_path))
ledger["_media_appended_after_scoring"] = {
    "video_path": video, "video_sha256": file_sha(video),
    "sheet_path": sheet_path, "sheet_sha256": file_sha(sheet_path),
    "note": "appended after scoring; no rescore, no bar change"}
json.dump(ledger, open(ledger_path, "w"), indent=1)
print("HASHES_APPENDED")
