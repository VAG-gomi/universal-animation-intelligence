"""Race24 trace overlay videos: original left, TRACE right.

Machine-only visualization of existing race24 fine48 trace JSON.
No external intelligence, no reconstruction/generation: arrows/trails
only show what the eye traced (what moved, where, when, confidence).
Right panel = dimmed original + displacement arrows (amplified x6,
colour = confidence) + chain trails (last 16 panels) +
OCCLUDED (orange ring) / UNKNOWN (blue dot) marks + confidence header.
"""
import json, math, os, subprocess, sys
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
EX = os.path.join(ROOT, "examples", "race24")
FRAMES = os.path.join(ROOT, "examples", "race11", "frames")
CLIPS = ["idle", "making_something", "milestone_level_up", "waking", "working"]
S = 2                 # 240 -> 480 per panel
W = H = 240 * S
HEAD, FOOT = 44, 34
AMP = 6.0             # arrow amplification (displacement is sub-pixel..few px)
TRAIL = 16
MAX_ARROWS = 240

def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

F1, F2 = font(19), font(15)

def conf_color(c):
    # red (low) -> yellow -> green (high)
    c = max(0.0, min(1.0, c))
    if c < 0.5:
        return (255, int(510 * c), 40)
    return (int(510 * (1 - c)), 230, 60)

def cell_center(idx, G):
    gy, gx = divmod(idx, G)
    cell = 240.0 / G
    return (gx + 0.5) * cell, (gy + 0.5) * cell

def build(name):
    with open(os.path.join(EX, f"trace_{name}_fine48.json")) as f:
        tr = json.load(f)
    G = tr["grid"]
    files = sorted(x for x in os.listdir(os.path.join(FRAMES, name))
                   if x.endswith(".png"))
    assert len(files) == tr["panels"] == 120, (name, len(files))
    frames = [Image.open(os.path.join(FRAMES, name, x)).convert("RGB")
              for x in files]
    by_t = defaultdict(list)
    for e in tr["edges"]:
        by_t[e["t"]].append(e)
    # chain trails: chain -> [(t, x, y)] in 240-scale coords
    trails = defaultdict(list)
    for e in tr["edges"]:
        if e["status"].startswith("TRACED"):
            x, y = cell_center(e["from"], G)
            trails[e["chain"]].append((e["t"], x, y))
    long_chains = {c for c, pts in trails.items() if len(pts) >= 20}
    out = os.path.join(EX, f"trace_overlay_{name}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{2*W}x{HEAD+H+FOOT}", "-r", "24", "-i", "-",
           "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
           "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for t in range(120):
        canvas = Image.new("RGB", (2 * W, HEAD + H + FOOT), (16, 16, 24))
        d = ImageDraw.Draw(canvas, "RGBA")
        orig = frames[t].resize((W, H), Image.LANCZOS)
        canvas.paste(orig, (0, HEAD))
        dim = Image.blend(orig, Image.new("RGB", (W, H), (10, 10, 18)), 0.62)
        canvas.paste(dim, (W, HEAD))
        d = ImageDraw.Draw(canvas, "RGBA")
        # trails (right panel)
        for c in long_chains:
            pts = [(x, y) for (tt, x, y) in trails[c] if t - TRAIL < tt <= t]
            if len(pts) < 3:
                continue
            path = [(W + x * S, HEAD + y * S) for x, y in pts]
            if max(abs(path[i+1][0]-path[i][0]) + abs(path[i+1][1]-path[i][1])
                   for i in range(len(path)-1)) < 1.0:
                continue  # still chain: no trail noise
            d.line(path, fill=(80, 200, 255, 110), width=2)
        # arrows / marks for link t -> t+1 (last panel reuses t-1)
        lt = min(t, 118)
        edges = by_t[lt]
        traced = [e for e in edges if e["status"].startswith("TRACED")
                  and math.hypot(e["dx"], e["dy"]) > 0.08]
        traced.sort(key=lambda e: -math.hypot(e["dx"], e["dy"]))
        for e in traced[:MAX_ARROWS]:
            x, y = cell_center(e["from"], G)
            x0, y0 = W + x * S, HEAD + y * S
            dx, dy = e["dx"] * S * AMP, e["dy"] * S * AMP
            L = math.hypot(dx, dy)
            if L > 46:
                dx, dy = dx * 46 / L, dy * 46 / L
            col = conf_color(e["confidence"])
            d.line([x0, y0, x0 + dx, y0 + dy], fill=col + (235,), width=3)
            ang = math.atan2(dy, dx)
            for da in (2.6, -2.6):
                d.line([x0 + dx, y0 + dy,
                        x0 + dx + 9 * math.cos(ang + da),
                        y0 + dy + 9 * math.sin(ang + da)],
                       fill=col + (235,), width=3)
        marks = {"OCCLUDED": 0, "UNKNOWN": 0}
        for e in edges:
            if e["status"] in marks:
                marks[e["status"]] += 1
                if marks[e["status"]] % 3:
                    continue
            if e["status"] == "OCCLUDED":
                x, y = cell_center(e["from"], G)
                x0, y0 = W + x * S, HEAD + y * S
                d.ellipse([x0-4, y0-4, x0+4, y0+4], outline=(255, 170, 0, 150), width=2)
            elif e["status"] == "UNKNOWN":
                x, y = cell_center(e["from"], G)
                x0, y0 = W + x * S, HEAD + y * S
                d.ellipse([x0-2, y0-2, x0+2, y0+2], fill=(120, 140, 255, 150))
        # header / footer
        st = tr["link_stats"][lt]
        d.text((12, 10), f"ORIGINAL  {name}", font=F1, fill=(255, 255, 255))
        d.text((W + 12, 10), f"TRACE eye  panel {t+1}/120", font=F1, fill=(140, 220, 255))
        conf = st["mean_confidence"]
        bx, bw = W + 302, 96
        d.rectangle([bx, 14, bx + bw, 30], outline=(200, 200, 200))
        d.rectangle([bx, 14, bx + bw * conf, 30], fill=conf_color(conf))
        d.text((bx + bw + 8, 12), f"{conf:.2f}", font=F2, fill=(255, 255, 255))
        d.text((12, HEAD + H + 7),
               f"traced {st['traced']} unk {st['unknown']} occ {st['occluded']} move {st['mean_displacement_px']:.2f}px",
               font=F2, fill=(230, 230, 230))
        d.text((W + 12, HEAD + H + 7),
               "arrow x6  green=sure red=unsure  trail=path",
               font=F2, fill=(200, 210, 230))
        proc.stdin.write(np.asarray(canvas, np.uint8).tobytes())
    proc.stdin.close()
    rc = proc.wait()
    assert rc == 0, (name, rc)
    return out

if __name__ == "__main__":
    names = sys.argv[1:] or CLIPS
    for n in names:
        p = build(n)
        print(p, os.path.getsize(p), flush=True)
