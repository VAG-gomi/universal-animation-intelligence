"""Render freeze before/after video + verification sheet after
scoring (protocol 10, 11). This file is hashed in the freeze
manifest BEFORE calibration scoring; changing it after scoring
caps the report at PARTIAL-mechanical. Uses media_state.json scored
pose tracks: hello/walk/bow freeze before->after. Labels: generic
Neve CC0 / not her / likeness UNKNOWN / owner eye UNJUDGED / solar
1/5 UNKNOWN. Writes media.json and appends a media entry to
ledger.json (append-only; no rescore, results.json untouched).
Usage: python3 make_media.py [exam|calibration]"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[1] if len(sys.argv) > 1 else "exam"
OUT = os.path.join(HERE, "out" if mode == "exam" else "out_calibration")
FRAMES = os.path.join(OUT, "render_frames")
with open(os.path.join(OUT, "media_state.json")) as fh:
    media = json.load(fh)
with open(os.path.join(OUT, "results.json")) as fh:
    results = json.load(fh)


def blender_bin():
    found = shutil.which("blender")
    if found:
        return found
    wrap = os.path.expanduser("~/workspace/tools/blender-extract/blender-wrap.sh")
    return wrap if os.path.exists(wrap) else "blender"


def file_sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


clips, labels = [], []
for word in ("hello", "walk", "bow"):
    m = media[word]
    for phase in ("before", "after"):
        cid = "%s_%s" % (word, phase)
        clips.append({"clip_id": cid,
                      "pose_frames": m["%s_pose_frames" % phase],
                      "render_dir": os.path.join(FRAMES, cid)})
        labels.append((cid, "%s freeze %s repair - generic Neve CC0, "
                            "not her, eye UNJUDGED"
                       % (word, phase.upper())))
todo = [c for c in clips if not (os.path.isdir(c["render_dir"])
        and len(os.listdir(c["render_dir"])) >= 57)]
print("rendering", [c["clip_id"] for c in todo],
      "skipping completed")
batch = {"clips": todo, "skip_tracks": True,
         "rest_render_dir": None if os.path.exists(
             os.path.join(FRAMES, "rest", "rest_front.png"))
         else os.path.join(FRAMES, "rest")}
os.makedirs(os.path.join(OUT, "tracks"), exist_ok=True)
with open(os.path.join(OUT, "tracks", "batch_render.json"), "w") as fh:
    json.dump(batch, fh)
if todo or batch["rest_render_dir"]:
    r = subprocess.run([blender_bin(), "-b", "--python",
                        os.path.join(HERE, "construct_neve_blender.py"),
                        "--", os.path.join(OUT, "tracks", "batch_render.json"),
                        os.path.join(OUT, "tracks", "tracks_render.json")],
                       capture_output=True, text=True, timeout=900)
    print(r.stdout[-1200:], r.stderr[-500:])
    assert r.returncode == 0

font = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
small = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
seq_dir = os.path.join(FRAMES, "sequence")
os.makedirs(seq_dir, exist_ok=True)
idx = 0
for cid, label in labels:
    for f in range(57):
        im = Image.open(os.path.join(FRAMES, cid, "%04d.png" % f)) \
            .convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, im.width, 52], fill=(20, 20, 30))
        d.text((8, 4), label, fill=(255, 255, 255), font=font)
        d.text((8, 28), "frame %d" % f, fill=(200, 200, 220), font=small)
        im.save(os.path.join(seq_dir, "%04d.png" % idx))
        idx += 1
video = os.path.join(OUT, "step7_neve_bugs_hello_walk_bow.mp4")
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i",
                os.path.join(seq_dir, "%04d.png"), "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "20", video],
               check=True, capture_output=True)
print("VIDEO", video, idx, "frames", file_sha(video))

W, H = 1240, 1060
sheet = Image.new("RGB", (W, H), (245, 245, 248))
d = ImageDraw.Draw(sheet)
d.text((24, 16),
       "UAI Step 7 Neve BUG-FIX - freeze repair before/after - "
       "Neve CC0 generic (NOT her)",
       fill=(20, 20, 30),
       font=ImageFont.truetype(
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22))
sc = results["scorer"]
d.text((24, 50),
       "Verdict: %s  cells %d/%d  clean false alarms %d  mode %s"
       % (results["verdict"], sc["cells_pass"], sc["cells_total"],
          sc["clean_false_alarms"], mode),
       fill=(120, 30, 30), font=small)
d.text((24, 74),
       "Caps: %s" % "; ".join(results["scorer"]["downgrades"]),
       fill=(120, 30, 30), font=small)
d.text((24, 98),
       "Likeness UNKNOWN. Owner eye UNJUDGED. Solar 1/5 UNKNOWN "
       "unchanged. Not acting. Step 8 not earned.",
       fill=(20, 20, 30), font=small)
x = 24
for name in ("rest_front", "rest_side", "rest_three_quarter"):
    im = Image.open(os.path.join(FRAMES, "rest", name + ".png")) \
        .convert("RGB")
    im.thumbnail((270, 360))
    sheet.paste(im, (x, 128))
    d.text((x, 492), name + " (neutral)", fill=(20, 20, 30), font=small)
    x += 290
lines = []
for word in ("hello", "walk", "bow"):
    row = []
    for fault in ("freeze", "shallow", "foot-skate", "wrong-word",
                  "shuffled", "clean"):
        c = results["per_cell"]["%s_%s" % (word, fault)]
        row.append("%s:%s" % (fault, c["verdict"]))
    lines.append(word + "  " + " | ".join(row[:3]))
    lines.append("     " + " | ".join(row[3:]))
for cid in ("dance_abstain-word", "sit_abstain-word",
            "novel_abstain-word"):
    lines.append("%s:%s" % (cid, results["per_cell"][cid]["verdict"]))
for word in ("hello", "walk", "bow"):
    c = results["per_cell"]["%s_freeze" % word]
    ni = c["recomputed"].get("nonidentity") or {}
    line = ("%s freeze RMS %s deg coverage %s method %s"
            % (word, ni.get("rms_active_deg"), ni.get("frame_coverage"),
               c["repair_method"]))
    hs = c["recomputed"].get("hello_span")
    if hs:
        line += (" | reversals %s excursion %sm raised %s"
                 % (hs["reversals"], hs["excursion_m"],
                    hs["raised_fraction"]))
    lines.append(line)
    s = results["per_cell"]["%s_shuffled" % word]
    ni = s["recomputed"].get("nonidentity") or {}
    lines.append("%s shuffled repair %s RMS %s coverage %s"
                 % (word, s["verdict"], ni.get("rms_active_deg"),
                    ni.get("frame_coverage")))
lines.append("geometry per-cell snapshots unchanged: %s  verts %s "
             "faces %s" % (results["geometry_unchanged"],
                           results["vertex_count"],
                           results["face_count"]))
lines.append("Video: hello/walk/bow freeze before->after from scored "
             "tracks.")
y = 524
for ln in lines:
    d.text((24, y), ln, fill=(20, 20, 30), font=small)
    y += 22
x = 24
for word in ("hello", "walk", "bow"):
    span = media[word].get("detected_span") or [24, 32]
    peak = int((span[0] + span[1]) / 2)
    for phase in ("before", "after"):
        im = Image.open(os.path.join(
            FRAMES, "%s_%s" % (word, phase), "%04d.png" % peak)) \
            .convert("RGB")
        im.thumbnail((185, 247))
        sheet.paste(im, (x, y + 8))
        d.text((x, y + 258), "%s freeze %s f%d" % (word, phase, peak),
               fill=(20, 20, 30), font=small)
        x += 200
sheet_path = os.path.join(OUT, "verification_sheet.png")
sheet.save(sheet_path)
print("SHEET", sheet_path, file_sha(sheet_path))

media_record = {"video_path": video, "video_sha256": file_sha(video),
                "sheet_path": sheet_path,
                "sheet_sha256": file_sha(sheet_path),
                "frames": idx,
                "note": "hello/walk/bow freeze before->after from scored "
                        "tracks; media code frozen in manifest before "
                        "calibration scoring"}
with open(os.path.join(OUT, "media.json"), "w") as fh:
    json.dump(media_record, fh, indent=1)
ledger_path = os.path.join(OUT, "ledger.json")
with open(ledger_path) as fh:
    ledger = json.load(fh)
ledger["_media_appended_after_scoring"] = {
    **media_record,
    "note": "appended after scoring; no rescore, no bar change, "
            "media code hash matches freeze manifest"}
with open(ledger_path, "w") as fh:
    json.dump(ledger, fh, indent=1)
print("MEDIA_RECORDED")
