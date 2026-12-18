"""Race35 construction: move her own pixels, never add a ghost.

Law (owner, race34 deep read): generated panel = seed pixels
RESAMPLED by a displacement field (warp). Additive delta of
another video on a frozen seed is banned construction — it is
literally another video ghosting over her. Warp can still be
wrong acting unseen; no-ghost is not correctness. But every
output colour is her own seed colour moved, so identity cells
travel with the body instead of being painted over.
"""
import numpy as np


def block_flow(src, dst, block=16, search=24):
    """Displacement per block: where src block content went in dst.
    Template match (SAD) on gray, search +-search px. Returns
    (nb_y, nb_x, 2) float field of (dx, dy) in pixels."""
    import cv2  # imported library, template matching only
    s = src.astype(np.float32).mean(axis=2)
    d = dst.astype(np.float32).mean(axis=2)
    h, w = s.shape
    nby, nbx = h // block, w // block
    flow = np.zeros((nby, nbx, 2), np.float64)
    for i in range(nby):
        for j in range(nbx):
            y0, x0 = i * block, j * block
            tpl = s[y0:y0 + block, x0:x0 + block]
            ya, yb = max(y0 - search, 0), min(y0 + search + block, h)
            xa, xb = max(x0 - search, 0), min(x0 + search + block, w)
            res = cv2.matchTemplate(d[ya:yb, xa:xb], tpl,
                                    cv2.TM_SQDIFF)
            _, _, loc, _ = cv2.minMaxLoc(res)
            flow[i, j] = (xa + loc[0] - x0, ya + loc[1] - y0)
    return flow


def smooth_flow(flow, passes=2):
    f = flow.copy()
    for _ in range(passes):
        p = np.pad(f, ((1, 1), (1, 1), (0, 0)), mode="edge")
        f = (p[1:-1, 1:-1] * 2 + p[:-2, 1:-1] + p[2:, 1:-1]
             + p[1:-1, :-2] + p[1:-1, 2:]) / 6.0
    return f


def warp_panel(seed_panel, flow, block=16):
    """Backward warp: output pixel (x,y) samples seed at
    (x-dx, y-dy) bilinear. Output colours are seed colours moved;
    no additive term exists in this construction."""
    h, w = seed_panel.shape[:2]
    nby, nbx = flow.shape[:2]
    # upsample block flow to pixel flow (bilinear over block centres)
    ys = (np.arange(h) + 0.5) / block - 0.5
    xs = (np.arange(w) + 0.5) / block - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, nby - 1)
    x0 = np.clip(np.floor(xs).astype(int), 0, nbx - 1)
    y1 = np.clip(y0 + 1, 0, nby - 1); x1 = np.clip(x0 + 1, 0, nbx - 1)
    fy = np.clip(ys - np.floor(ys), 0, 1)[:, None, None]
    fx = np.clip(xs - np.floor(xs), 0, 1)[None, :, None]
    pf = (flow[y0][:, x0] * (1 - fy) * (1 - fx)
          + flow[y0][:, x1] * (1 - fy) * fx
          + flow[y1][:, x0] * fy * (1 - fx)
          + flow[y1][:, x1] * fy * fx)  # (h,w,2)
    sx = np.clip(np.arange(w)[None, :] - pf[:, :, 0], 0, w - 1)
    sy = np.clip(np.arange(h)[:, None] - pf[:, :, 1], 0, h - 1)
    x_lo = np.floor(sx).astype(int); y_lo = np.floor(sy).astype(int)
    x_hi = np.clip(x_lo + 1, 0, w - 1); y_hi = np.clip(y_lo + 1, 0, h - 1)
    wx = (sx - x_lo)[..., None]; wy = (sy - y_lo)[..., None]
    img = seed_panel.astype(np.float64)
    out = (img[y_lo, x_lo] * (1 - wx) * (1 - wy)
           + img[y_lo, x_hi] * wx * (1 - wy)
           + img[y_hi, x_lo] * (1 - wx) * wy
           + img[y_hi, x_hi] * wx * wy)
    return out.astype(np.float32)


def warp_sequence(seed_panel, drive_panels, drive_seed_panel):
    """Warp seed by flow(drive_seed -> drive_panel t) each t."""
    out = []
    for t in range(len(drive_panels)):
        flow = smooth_flow(block_flow(drive_seed_panel,
                                      drive_panels[t]))
        out.append(warp_panel(seed_panel, flow))
    return np.stack(out)
