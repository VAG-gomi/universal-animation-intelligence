"""Race11 EYE TOOL: watch ACTUAL animation, extract its reality.

Provenance law: input is actual_animation (owner-approved avatar
loops) or labelled synthetic_control. Never own demo output.
No learning here: eye first, learning later from actual animation.
"""
import json, math, os
import numpy as np
from PIL import Image

CLIPS = ["idle", "making_something", "milestone_level_up", "waking", "working"]
REGIONS = ["hair", "blush", "cardigan", "skirt", "skin"]

def load_frames(d):
    files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    return [np.asarray(Image.open(os.path.join(d, f)).convert("RGB"), dtype=np.float32)
            for f in files]

def fg_mask(a):
    return (255.0 - a).max(axis=2) > 28

def region_masks(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = a.shape[0]; upper = np.zeros_like(r, bool); upper[:h//2] = True
    lum = a.mean(axis=2)
    return {
        "hair": (lum < 70) & (np.abs(r - b) < 45),
        "blush": upper & (r > 185) & (r - g > 38) & (r - b > 25),
        "cardigan": (r > 150) & (r - b > 25) & (r - b < 85) & (g - b > 8) & (lum > 140),
        "skirt": (~upper) & (((b > r + 12) & (lum < 130)) | ((r > 110) & (r - g > 55) & (lum < 170))),
        "skin": upper & (r > 205) & (g > 165) & (r - b > 18) & (r - b < 70),
    }

def centroid(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) < 8:
        return None, int(len(xs))
    return [float(xs.mean()), float(ys.mean())], int(len(xs))

def block_flow(prev, cur, block=16, search=8):
    """Block-matching displacement field, vectorized shift search."""
    pg = prev.mean(axis=2); cg = cur.mean(axis=2)
    fg = fg_mask(prev) | fg_mask(cur)
    H, W = pg.shape; nb = H // block
    fg_blocks = fg[:nb*block, :nb*block].reshape(nb, block, nb, block).mean(axis=(1, 3))
    best_err = np.full((nb, nb), 1e18); best_dx = np.zeros((nb, nb), int)
    best_dy = np.zeros((nb, nb), int)
    padded = np.pad(cg, search, mode="edge")
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            shifted = padded[search+dy:search+dy+H, search+dx:search+dx+W]
            diff = np.abs(shifted[:nb*block, :nb*block] - pg[:nb*block, :nb*block])
            err = diff.reshape(nb, block, nb, block).mean(axis=(1, 3))
            better = err < best_err
            best_err = np.where(better, err, best_err)
            best_dx = np.where(better, dx, best_dx)
            best_dy = np.where(better, dy, best_dy)
    vecs = []
    for by in range(nb):
        for bx in range(nb):
            if fg_blocks[by, bx] < 0.25:
                continue
            vecs.append({"x": bx*block + block//2, "y": by*block + block//2,
                         "dx": int(best_dx[by, bx]), "dy": int(best_dy[by, bx]),
                         "err": round(float(best_err[by, bx]), 2)})
    return vecs

def warp(prev, vecs, block=16):
    """Predict cur: bilinear-interpolated displacement field, backward warp."""
    H, W = prev.shape[:2]
    gx = np.zeros((H, W)); gy = np.zeros((H, W)); gw = np.zeros((H, W))
    for v in vecs:
        x0, x1 = max(0, v["x"]-block), min(W, v["x"]+block)
        y0, y1 = max(0, v["y"]-block), min(H, v["y"]+block)
        wy = 1 - np.abs(np.arange(y0, y1) - v["y"]) / block
        wx = 1 - np.abs(np.arange(x0, x1) - v["x"]) / block
        w = np.outer(wy, wx)
        gx[y0:y1, x0:x1] += w * v["dx"]; gy[y0:y1, x0:x1] += w * v["dy"]
        gw[y0:y1, x0:x1] += w
    m = gw > 1e-6
    gx[m] /= gw[m]; gy[m] /= gw[m]
    ys, xs = np.mgrid[0:H, 0:W]
    sx = np.clip(xs - gx, 0, W - 1.001); sy = np.clip(ys - gy, 0, H - 1.001)
    x0 = sx.astype(int); y0 = sy.astype(int); fx = sx - x0; fy = sy - y0
    out = np.empty_like(prev)
    for c in range(3):
        ch = prev[..., c]
        out[..., c] = (ch[y0, x0] * (1-fx) * (1-fy) + ch[y0, x0+1] * fx * (1-fy) +
                       ch[y0+1, x0] * (1-fx) * fy + ch[y0+1, x0+1] * fx * fy)
    return out

def descriptor(frame_rec):
    v = []
    for name in REGIONS:
        c = frame_rec["regions"][name]["centroid"] or [120.0, 120.0]
        v += [c[0] / 240, c[1] / 240]
    v += [frame_rec["fg_area"] / 57600, frame_rec["bbox"][0] / 240,
          frame_rec["bbox"][1] / 240, frame_rec["bbox"][2] / 240,
          frame_rec["bbox"][3] / 240]
    return np.array(v)

def lag_corr(a, b, max_lag=12):
    a = np.asarray(a, float); b = np.asarray(b, float)
    if a.std() < 1e-9 or b.std() < 1e-9:
        return None, 0.0
    best = (None, 0.0)
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            x, y = a[:len(a)-lag or None], b[lag:]
        else:
            x, y = a[-lag:], b[:len(b)+lag]
        if len(x) < 20:
            continue
        r = float(np.corrcoef(x, y)[0, 1])
        if abs(r) > abs(best[1]):
            best = (lag, r)
    return best

def analyze_clip(name, frames, provenance="actual_animation"):
    recs, flows = [], []
    for i, a in enumerate(frames):
        fg = fg_mask(a); ys, xs = np.nonzero(fg)
        regs = {}
        for rn, m in region_masks(a).items():
            c, n = centroid(m & fg)
            regs[rn] = {"centroid": [round(v, 2) for v in c] if c else None, "pixels": n}
        recs.append({"t": i, "provenance": provenance,
                     "fg_area": int(fg.sum()),
                     "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                     "fg_centroid": [round(float(xs.mean()), 2), round(float(ys.mean()), 2)],
                     "regions": regs,
                     "blush_pixels": regs["blush"]["pixels"]})
    spacing = []
    for i in range(len(frames) - 1):
        vecs = block_flow(frames[i], frames[i+1])
        flows.append(vecs)
        mags = [math.hypot(v["dx"], v["dy"]) for v in vecs] or [0.0]
        spacing.append(round(float(np.mean(mags)), 4))
    med = float(np.median(spacing)) if spacing else 0.0
    holds = [i for i, s in enumerate(spacing) if s < 0.25 * med]
    # keys: descriptor curvature maxima, min separation 8
    D = np.array([descriptor(r) for r in recs])
    vel = np.linalg.norm(np.diff(D, axis=0), axis=1)
    curv = np.zeros(len(D))
    curv[1:-1] = np.linalg.norm(D[2:] - 2 * D[1:-1] + D[:-2], axis=1)
    order = np.argsort(-curv); keys = []
    for idx in order:
        if all(abs(int(idx) - k) >= 8 for k in keys) and curv[idx] > 0:
            keys.append(int(idx))
        if len(keys) >= 12:
            break
    keys = sorted(keys)
    breakdowns = []
    for k0, k1 in zip(keys, keys[1:]):
        if k1 - k0 < 3:
            continue
        devs = []
        for t in range(k0 + 1, k1):
            interp = D[k0] + (D[k1] - D[k0]) * (t - k0) / (k1 - k0)
            devs.append((float(np.linalg.norm(D[t] - interp)), t))
        breakdowns.append(max(devs)[1])
    # secondary lag: region centroid speed series
    def speed(region):
        pts = [r["regions"][region]["centroid"] or [120, 120] for r in recs]
        return [math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1])
                for i in range(len(pts)-1)]
    face_speed = [(s1 + s2) / 2 for s1, s2 in zip(speed("blush"), speed("skin"))]
    hair_lag, hair_r = lag_corr(face_speed, speed("hair"))
    skirt_lag, skirt_r = lag_corr(speed("cardigan"), speed("skirt"))
    # beats: spacing crossing median with velocity-direction change
    beats = []
    for i in range(2, len(spacing) - 2):
        if (spacing[i-1] - med) * (spacing[i] - med) < 0 and spacing[i] > med:
            if not beats or i - beats[-1] >= 10:
                beats.append(i)
    root_motion = [round(math.hypot(recs[i+1]["fg_centroid"][0]-recs[i]["fg_centroid"][0],
                                    recs[i+1]["fg_centroid"][1]-recs[i]["fg_centroid"][1]), 3)
                   for i in range(len(recs)-1)]
    return {"clip": name, "provenance": provenance, "fps": 24,
            "frames": recs, "spacing": spacing, "median_spacing": round(med, 4),
            "holds": holds, "keys": keys, "breakdowns": breakdowns,
            "beats": beats, "root_motion": root_motion,
            "secondary_lag": {
                "hair_vs_face": {"lag_frames": hair_lag, "r": round(hair_r, 3),
                                 "claim": bool(abs(hair_r) >= 0.3)},
                "skirt_vs_cardigan": {"lag_frames": skirt_lag, "r": round(skirt_r, 3),
                                      "claim": bool(abs(skirt_r) >= 0.3)}},
            "descriptor_velocity": [round(float(v), 5) for v in vel]}, flows

def heldout_warp_test(frames):
    """Predict odd frame t from t-1 via flow; compare copy t-1. fg MAE."""
    warp_err, copy_err = [], []
    for t in range(1, len(frames) - 1, 4):
        vecs = block_flow(frames[t-1], frames[t])
        pred = warp(frames[t-1], vecs)
        fg = fg_mask(frames[t]) | fg_mask(frames[t-1])
        warp_err.append(float(np.abs(pred - frames[t])[fg].mean()))
        copy_err.append(float(np.abs(frames[t-1] - frames[t])[fg].mean()))
    return round(float(np.mean(warp_err)), 3), round(float(np.mean(copy_err)), 3)

def shuffled_spacing(frames, seed=11):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(frames))
    vals = []
    for i in range(0, 40, 2):
        vecs = block_flow(frames[idx[i]], frames[idx[i+1]])
        vals.append(np.mean([math.hypot(v["dx"], v["dy"]) for v in vecs] or [0]))
    return round(float(np.mean(vals)), 4)

def synthetic_control():
    # textured square: uniform fill has aperture problem (any shift matches)
    rng = np.random.default_rng(7)
    tex = rng.integers(0, 160, (64, 64, 3)).astype(float)
    a = np.full((240, 240, 3), 255.0); b = np.full((240, 240, 3), 255.0)
    a[80:144, 80:144] = tex; b[81:145, 83:147] = tex
    vecs = block_flow(a, b)
    moving = [v for v in vecs if 80 <= v["x"] <= 144 and 80 <= v["y"] <= 144]
    dx = float(np.median([v["dx"] for v in moving])); dy = float(np.median([v["dy"] for v in moving]))
    return {"provenance": "synthetic_control", "true": [3, 1], "recovered": [dx, dy],
            "error_px": round(math.hypot(dx-3, dy-1), 3)}

def describe(tl):
    """Motion description reconstructed FROM measurements only."""
    sp = tl["spacing"]; peak = int(np.argmax(sp))
    reg_move = {}
    for rn in REGIONS:
        pts = [r["regions"][rn]["centroid"] for r in tl["frames"] if r["regions"][rn]["centroid"]]
        if len(pts) > 2:
            reg_move[rn] = round(sum(math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1])
                                     for i in range(len(pts)-1)), 1)
    dom = max(reg_move, key=reg_move.get) if reg_move else "none"
    blush = [r["blush_pixels"] for r in tl["frames"]]
    return (f"{tl['clip']}: median spacing {tl['median_spacing']}px/f, peak at frame {peak}, "
            f"holds {len(tl['holds'])}/{len(sp)} frame-pairs, keys {tl['keys']}, "
            f"dominant moving region {dom} (path {reg_move.get(dom)}px), "
            f"blush pixels {min(blush)}->{max(blush)}, root motion mean "
            f"{round(float(np.mean(tl['root_motion'])),3)}px/f, beats at {tl['beats']}.")
