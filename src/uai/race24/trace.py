"""Race24 TRACE unlimited: remove race23 limits, machine-only.

Race23 limits removed:
 - grid 12x12 (20px cells) -> multi-scale 12 / 24 / 48 (20/10/5px)
 - search 3x3 (radius1) -> radius 1 / 3 / 6 cells (20/30/30px reach)
 - signature colour+fg+region -> + colour std (texture), edge magnitude,
   edge-orientation histogram, Laplacian texture
 - fixed cost>1.2 UNKNOWN -> adaptive threshold per panel-pair
   clip(median + 4*1.4826*MAD, 0.45, 1.35), absolute ceiling kept so
   shuffled panels cannot adapt their way to TRACED
 - cell-level displacement -> sub-cell: foreground-weighted centroid
   offset inside each cell, displacement from refined token positions
 - occlusion forced/unknown lumped -> OCCLUDED status via forward-
   backward mutual-best failure, small best/second margin, or fg collapse;
   BIRTH/DEATH counts for unmatched target/source tokens
Eye traceability only: what moved where when, confidence+provenance.
No reconstruction, no generation, no external intelligence.
"""
import hashlib, math, time
import numpy as np
from ..race11.eye import region_masks, fg_mask, REGIONS

CONFIGS = {
    "coarse12": {"grid": 12, "radius": 1, "rich": False},
    "medium24": {"grid": 24, "radius": 3, "rich": True},
    "fine48":   {"grid": 48, "radius": 6, "rich": True},
}

def panel_hash(frame):
    return hashlib.sha256(np.asarray(frame, np.uint8).tobytes()).hexdigest()[:16]

def _frame_channels(a):
    """Per-pixel channels aggregated into cell signatures."""
    a = np.asarray(a, float)
    gray = a.mean(axis=2)
    gy, gx = np.gradient(gray)
    mag = np.hypot(gx, gy)
    ang = (np.arctan2(gy, gx) + math.pi) / (2 * math.pi)  # 0..1
    orient = []
    for k in range(4):
        d = np.abs(ang - (k + 0.5) / 4.0)
        orient.append(mag * np.maximum(0.0, 1.0 - d * 4.0))
    lap = np.abs(-4 * gray + np.roll(gray, 1, 0) + np.roll(gray, -1, 0)
                 + np.roll(gray, 1, 1) + np.roll(gray, -1, 1))
    fg = fg_mask(a).astype(float)
    masks = region_masks(a)
    chans = [a[..., 0], a[..., 1], a[..., 2], fg]
    chans += [masks[r].astype(float) for r in REGIONS]
    chans += [mag, lap] + orient
    return np.stack(chans, axis=2), fg  # H,W,15

def _cell_agg(chans, grid):
    H, W, C = chans.shape
    ch, cw = H // grid, W // grid
    x = chans[:grid*ch, :grid*cw].reshape(grid, ch, grid, cw, C)
    mean = x.mean(axis=(1, 3))
    std = x[:, :, :, :, :3].std(axis=(1, 3))
    return mean, std, ch, cw

def prepare(frames, grids=(12, 24, 48)):
    """Tokenize all panels at all scales in one pass. Reusable for
    falsifiers (permuted/reversed/spliced panel order, no re-tokenize)."""
    out = {g: {"sig": [], "fg": [], "pos": []} for g in grids}
    hashes = []
    for a in frames:
        hashes.append(panel_hash(a))
        chans, fg = _frame_channels(a)
        H, W = fg.shape
        ys, xs = np.mgrid[0:H, 0:W]
        for g in grids:
            mean, std, ch, cw = _cell_agg(chans, g)
            # sub-cell fg centroid offset
            fgc = fg[:g*ch, :g*cw].reshape(g, ch, g, cw)
            mass = fgc.sum(axis=(1, 3))
            xc = xs[:g*ch, :g*cw].reshape(g, ch, g, cw)
            yc = ys[:g*ch, :g*cw].reshape(g, ch, g, cw)
            with np.errstate(invalid="ignore", divide="ignore"):
                cx = np.where(mass > 0, (fgc * xc).sum(axis=(1, 3)) / np.maximum(mass, 1e-9),
                              (np.arange(g) * cw + cw / 2)[None, :])
                cy = np.where(mass > 0, (fgc * yc).sum(axis=(1, 3)) / np.maximum(mass, 1e-9),
                              (np.arange(g) * ch + ch / 2)[:, None])
            pos = np.stack([cx, cy], axis=2)
            rich = np.concatenate([
                mean[..., :3] / 50.0,          # colour
                std / 60.0,                    # texture (colour spread)
                mean[..., 3:4] * 1.0,          # fg fraction
                mean[..., 4:9] * 0.8,          # region proxies
                mean[..., 9:10] / 50.0,        # edge magnitude
                mean[..., 10:11] / 50.0,       # laplacian texture
                mean[..., 11:15] / 60.0,       # orientation histogram
            ], axis=2)
            basic = np.concatenate([
                mean[..., :3] / 60.0, mean[..., 3:4] * 1.0,
                mean[..., 4:9] * 1.0], axis=2)
            ctx = sum(np.roll(np.roll(rich, dy, 0), dx, 1)
                      for dy in (-1,0,1) for dx in (-1,0,1)) / 9.0
            out[g]["sig"].append(np.concatenate([rich, 0.7 * ctx], axis=2))
            out[g]["basic"].append(basic) if "basic" in out[g] else out[g].setdefault("basic", [basic])
            out[g]["fg"].append(mean[..., 3])
            out[g]["pos"].append(pos)
    for g in grids:
        for k in ("sig", "basic", "fg", "pos"):
            out[g][k] = np.stack(out[g][k])
    return {"grids": out, "hashes": hashes, "panels": len(frames)}

def adaptive_threshold(costs):
    if len(costs) == 0:
        return 1.2
    med = float(np.median(costs))
    mad = float(np.median(np.abs(costs - med)))
    return float(np.clip(med + 5.0 * 1.4826 * mad, 0.25, 1.35))

def link_pair(prep_g, t, grid, radius, rich=True):
    sig = prep_g["sig" if rich else "basic"]
    A, B = sig[t], sig[t + 1]
    fgA, fgB = prep_g["fg"][t], prep_g["fg"][t + 1]
    posA, posB = prep_g["pos"][t], prep_g["pos"][t + 1]
    G = grid
    best = np.full((G, G), 1e18); second = np.full((G, G), 1e18)
    best_to = np.full((G, G), -1, int)
    rev_best = np.full((G, G), 1e18); rev_from = np.full((G, G), -1, int)
    cell = 240.0 / G
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            # source slice / target slice
            sy0, sy1 = max(0, -dy), min(G, G - dy)
            sx0, sx1 = max(0, -dx), min(G, G - dx)
            ty0, tx0 = sy0 + dy, sx0 + dx
            ty1, tx1 = sy1 + dy, sx1 + dx
            diff = A[sy0:sy1, sx0:sx1] - B[ty0:ty1, tx0:tx1]
            cost = np.sqrt((diff * diff).sum(axis=2)) + 0.02 * cell * math.hypot(dx, dy)
            sub_best = best[sy0:sy1, sx0:sx1]
            better = cost < sub_best
            second[sy0:sy1, sx0:sx1] = np.where(
                better, np.minimum(sub_best, second[sy0:sy1, sx0:sx1]),
                np.minimum(second[sy0:sy1, sx0:sx1], cost))
            tgt_idx = (np.arange(ty0, ty1)[:, None] * G + np.arange(tx0, tx1)[None, :])
            best_to[sy0:sy1, sx0:sx1] = np.where(better, tgt_idx, best_to[sy0:sy1, sx0:sx1])
            best[sy0:sy1, sx0:sx1] = np.minimum(sub_best, cost)
            # reverse best (for occlusion mutual check)
            rsub = rev_best[ty0:ty1, tx0:tx1]
            rbetter = cost < rsub
            src_idx = (np.arange(sy0, sy1)[:, None] * G + np.arange(sx0, sx1)[None, :])
            rev_from[ty0:ty1, tx0:tx1] = np.where(rbetter, src_idx, rev_from[ty0:ty1, tx0:tx1])
            rev_best[ty0:ty1, tx0:tx1] = np.minimum(rsub, cost)
    src_fg = fgA >= 0.08
    costs = best[src_fg]
    thr = adaptive_threshold(costs)
    edges = []
    claimed = set()
    # greedy by ascending cost among mutual candidates first pass,
    # then remaining; one-to-one target claim
    order = np.argsort(np.where(src_fg, best, 1e18), axis=None)
    for flat in order:
        gy, gx = divmod(int(flat), G)
        if not src_fg[gy, gx] or best[gy, gx] >= 1e17:
            continue
        j = int(best_to[gy, gx]); ty, tx = divmod(j, G)
        cost = float(best[gy, gx])
        margin = float(second[gy, gx] - cost)
        mutual = int(rev_from[ty, tx]) == gy * G + gx
        fg_collapse = fgA[gy, gx] - fgB[ty, tx] > 0.45
        if j in claimed:
            status = "OCCLUDED"
        elif cost > thr:
            status = "OCCLUDED" if (fg_collapse or not mutual) else "UNKNOWN"
        elif not mutual or margin < 0.015:
            status = "OCCLUDED" if fg_collapse else "TRACED_AMBIGUOUS"
        else:
            status = "TRACED"
        if status.startswith("TRACED"):
            claimed.add(j)
        dx = float(posB[ty, tx, 0] - posA[gy, gx, 0])
        dy = float(posB[ty, tx, 1] - posA[gy, gx, 1])
        edges.append({"t": t, "from": gy * G + gx, "to": j,
                      "cost": round(cost, 4), "margin": round(margin, 4),
                      "confidence": round(math.exp(-cost), 4),
                      "dx": round(dx, 3), "dy": round(dy, 3),
                      "mutual": bool(mutual), "status": status})
    traced = [e for e in edges if e["status"].startswith("TRACED")]
    tgt_fg = int((fgB >= 0.08).sum())
    stats = {
        "links": len(edges), "traced": len(traced),
        "unknown": sum(1 for e in edges if e["status"] == "UNKNOWN"),
        "occluded": sum(1 for e in edges if e["status"] == "OCCLUDED"),
        "ambiguous": sum(1 for e in edges if e["status"] == "TRACED_AMBIGUOUS"),
        "birth": max(0, tgt_fg - len(claimed)),
        "death": len(edges) - len(traced),
        "threshold": round(thr, 4), "median_cost": round(float(np.median(costs)) if len(costs) else 0,4),
        "mean_cost": round(float(np.mean([e["cost"] for e in edges])) if edges else 0, 4),
        "mean_confidence": round(float(np.mean([e["confidence"] for e in traced])) if traced else 0, 4),
        "mean_displacement_px": round(float(np.mean(
            [math.hypot(e["dx"], e["dy"]) for e in traced])) if traced else 0, 4),
        "mean_dx": round(float(np.mean([e["dx"] for e in traced])) if traced else 0, 4),
    }
    return edges, stats

def trace_prepared(name, prep, order, config="fine48", provenance="actual_animation"):
    cfg = CONFIGS[config]; G = cfg["grid"]
    # build a view in panel order
    view = {k: prep["grids"][G][k][order] for k in ("sig", "basic", "fg", "pos")}
    all_edges, stats = [], []
    chain_of = {}; next_chain = 0
    for t in range(len(order) - 1):
        e, s = link_pair(view, t, G, cfg["radius"], cfg["rich"])
        new_chain = {}
        for x in e:
            if x["from"] not in chain_of:
                chain_of[x["from"]] = next_chain; next_chain += 1
            x["chain"] = chain_of[x["from"]]
            if x["status"].startswith("TRACED"):
                new_chain[x["to"]] = x["chain"]
        chain_of = new_chain
        all_edges += e; stats.append(s)
    tot = max(1, sum(s["links"] for s in stats))
    return {"clip": name, "config": config, "grid": G, "radius": cfg["radius"],
            "provenance": provenance, "panels": len(order),
            "panel_hashes": [prep["hashes"][i] for i in order],
            "organ": "eye_traceability", "not_codec": True,
            "link_stats": stats, "edges": all_edges,
            "summary": {
                "mean_cost": round(float(np.mean([s["mean_cost"] for s in stats])), 4),
                "mean_confidence": round(float(np.mean([s["mean_confidence"] for s in stats])), 4),
                "mean_displacement_px": round(float(np.mean(
                    [s["mean_displacement_px"] for s in stats])), 4),
                "unknown_fraction": round(sum(s["unknown"] for s in stats) / tot, 4),
                "occluded_fraction": round(sum(s["occluded"] for s in stats) / tot, 4),
                "ambiguous_fraction": round(sum(s["ambiguous"] for s in stats) / tot, 4),
                "mean_threshold": round(float(np.mean([s["threshold"] for s in stats])), 4),
                "mean_birth": round(float(np.mean([s["birth"] for s in stats])), 2),
                "mean_death": round(float(np.mean([s["death"] for s in stats])), 2)}}

def falsifiers(prep, other_prep, config="fine48", seed=24):
    n = prep["panels"]; order = list(range(n))
    base = trace_prepared("base", prep, order, config)
    rng = np.random.default_rng(seed)
    shuf = trace_prepared("shuffled", prep, list(rng.permutation(n)), config)
    rev = trace_prepared("reversed", prep, order[::-1], config)
    f = [s["mean_dx"] for s in base["link_stats"]]
    r = [s["mean_dx"] for s in rev["link_stats"]][::-1]
    sign_corr = (float(np.corrcoef(f, [-x for x in r])[0, 1])
                 if np.std(f) > 1e-9 and np.std(r) > 1e-9 else 0.0)
    half = n // 2
    # splice: first half this clip, second half other clip (own prep)
    splice_prep = {"hashes": prep["hashes"][:half] + other_prep["hashes"][half:],
                   "panels": n, "grids": {}}
    for g in prep["grids"]:
        splice_prep["grids"][g] = {
            k: np.concatenate([prep["grids"][g][k][:half],
                               other_prep["grids"][g][k][half:]], axis=0)
            for k in ("sig", "basic", "fg", "pos")}
    splice = trace_prepared("splice", splice_prep, order, config)
    costs = [s["mean_cost"] for s in splice["link_stats"]]
    return {
        "shuffled": {"mean_cost": shuf["summary"]["mean_cost"],
                     "ordered_mean_cost": base["summary"]["mean_cost"],
                     "cost_ratio": round(shuf["summary"]["mean_cost"] /
                                         max(base["summary"]["mean_cost"], 1e-9), 3),
                     "unknown_occluded_fraction": round(
                         shuf["summary"]["unknown_fraction"] +
                         shuf["summary"]["occluded_fraction"], 4),
                     "ordered_unknown_occluded_fraction": round(
                         base["summary"]["unknown_fraction"] +
                         base["summary"]["occluded_fraction"], 4)},
        "reversed": {"displacement_sign_corr": round(sign_corr, 4)},
        "splice_other_loop": {"splice_panel": half,
                              "cost_at_splice": costs[half - 1],
                              "median_cost": round(float(np.median(costs)), 4),
                              "spike_ratio": round(costs[half - 1] /
                                                   max(float(np.median(costs)), 1e-9), 3)}}
