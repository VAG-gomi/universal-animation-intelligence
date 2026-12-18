"""Race23 EYE TRACEABILITY algorithm. Separate organ from codec.

Organ A (race17-20): single-frame/panel reconstruction = codec/measurement.
  It answers: can stored measurements rebuild pixels? NOT understanding.
Organ B (this): eye traceability. It answers only: what moved, where,
  when, how far, with what confidence/provenance -- pointable in time.
  No reconstruction, no generation, no semantic identity claim beyond
  measured region/token continuity. UNKNOWN is a first-class output.

Algorithm TRACE:
 1. Tokenize each panel into grid cells; signature = mean colour,
    foreground fraction, region-mask fractions (hair/blush/cardigan/
    skirt/skin proxies from race11, labelled proxies not semantics).
 2. Link token t -> t+1 by min cost in 3x3 neighbourhood:
    cost = colour_dist/60 + 0.45*cell_distance + region_dist.
    confidence = exp(-cost). cost>1.2 or empty cell => UNKNOWN
    (birth/death/occlusion), never forced identity.
 3. Chains follow links = trace identities over time (provenance:
    panel index + sha256 of panel bytes on every node).
 4. Region tracks: centroid/area/bbox per panel, displacement,
    speed, expression = blush area series, secondary lag gated |r|>=0.3.
 5. Queries: top movers in any interval [t0,t1] (pointable answer).
Falsifiers: shuffled panels must break links (cost up); reversed time
 must flip displacement sign; splicing another loop must spike cost at
 splice. If not, trace claim is falsified.
Machine-only: numpy/PIL arithmetic. No external intelligence.
"""
import hashlib, math
import numpy as np
from ..race11.eye import region_masks, fg_mask, REGIONS, lag_corr

GRID = 12
COST_UNKNOWN = 1.2

def panel_hash(frame):
    return hashlib.sha256(np.asarray(frame, np.uint8).tobytes()).hexdigest()[:16]

def tokenize(frame, grid=GRID):
    a = np.asarray(frame, float); H, W = a.shape[:2]; ch, cw = H//grid, W//grid
    fg = fg_mask(a); masks = region_masks(a)
    toks = []
    for gy in range(grid):
        for gx in range(grid):
            sl = (slice(gy*ch, (gy+1)*ch), slice(gx*cw, (gx+1)*cw))
            f = float(fg[sl].mean())
            toks.append({"gx": gx, "gy": gy,
                         "x": gx*cw + cw/2, "y": gy*ch + ch/2,
                         "color": a[sl].reshape(-1, 3).mean(0),
                         "fg": f,
                         "regions": np.array([float(masks[r][sl].mean()) for r in REGIONS])})
    return toks

def link_cost(a, b):
    return (float(np.linalg.norm(a["color"] - b["color"])) / 60.0
            + 0.45 * math.hypot(a["gx"]-b["gx"], a["gy"]-b["gy"])
            + float(np.abs(a["regions"] - b["regions"]).sum()))

def link_panels(ta, tb, grid=GRID):
    """Greedy min-cost links t->t+1; returns edges + stats."""
    edges, used = [], set()
    cands = []
    for i, a in enumerate(ta):
        if a["fg"] < 0.08:
            continue
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                gx, gy = a["gx"]+dx, a["gy"]+dy
                if 0 <= gx < grid and 0 <= gy < grid:
                    j = gy*grid + gx
                    if tb[j]["fg"] >= 0.03:
                        cands.append((link_cost(a, tb[j]), i, j))
    for cost, i, j in sorted(cands):
        if i in used or j in {e["to"] for e in edges}:
            continue
        used.add(i)
        a, b = ta[i], tb[j]
        edges.append({"from": i, "to": j, "cost": round(cost, 4),
                      "confidence": round(math.exp(-cost), 4),
                      "dx": round(b["x"]-a["x"], 1), "dy": round(b["y"]-a["y"], 1),
                      "status": "UNKNOWN" if cost > COST_UNKNOWN else "TRACED"})
    traced = [e for e in edges if e["status"] == "TRACED"]
    return edges, {
        "links": len(edges), "traced": len(traced),
        "unknown": len(edges) - len(traced),
        "mean_cost": round(float(np.mean([e["cost"] for e in edges])) if edges else 0, 4),
        "mean_confidence": round(float(np.mean([e["confidence"] for e in traced])) if traced else 0, 4),
        "mean_displacement_px": round(float(np.mean(
            [math.hypot(e["dx"], e["dy"]) for e in traced])) if traced else 0, 3)}

def region_tracks(frames):
    tracks = {r: [] for r in REGIONS}
    for t, a in enumerate(frames):
        fg = fg_mask(a)
        for r, m in region_masks(a).items():
            mm = m & fg; ys, xs = np.nonzero(mm)
            if len(xs) < 8:
                tracks[r].append({"t": t, "status": "UNKNOWN", "pixels": int(len(xs))})
            else:
                tracks[r].append({"t": t, "status": "TRACED",
                    "centroid": [round(float(xs.mean()), 2), round(float(ys.mean()), 2)],
                    "pixels": int(len(xs)),
                    "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]})
    out = {}
    for r, tr in tracks.items():
        disp, speeds = [], []
        for i in range(len(tr)-1):
            if tr[i]["status"] == tr[i+1]["status"] == "TRACED":
                dx = tr[i+1]["centroid"][0]-tr[i]["centroid"][0]
                dy = tr[i+1]["centroid"][1]-tr[i]["centroid"][1]
                disp.append([round(dx, 3), round(dy, 3)]); speeds.append(math.hypot(dx, dy))
            else:
                disp.append(None); speeds.append(None)
        known = [s for s in speeds if s is not None]
        out[r] = {"track": tr, "displacement": disp,
                  "unknown_panels": sum(1 for x in tr if x["status"] == "UNKNOWN"),
                  "mean_speed_px": round(float(np.mean(known)), 4) if known else None,
                  "total_path_px": round(float(np.sum(known)), 2) if known else None,
                  "area_first": tr[0]["pixels"], "area_last": tr[-1]["pixels"],
                  "area_cv": round(float(np.std([x["pixels"] for x in tr]) /
                                         max(1.0, np.mean([x["pixels"] for x in tr]))), 3),
                  "reliability": "UNKNOWN_PROXY" if (known and float(np.mean(known)) > 3.0) else "TRACED_PROXY",
                  "area_min": min(x["pixels"] for x in tr),
                  "area_max": max(x["pixels"] for x in tr)}
    return out

def trace_clip(name, frames, provenance="actual_animation"):
    toks = [tokenize(f) for f in frames]
    all_edges, stats = [], []
    chain_of = {}; next_chain = 0
    for t in range(len(frames)-1):
        e, s = link_panels(toks[t], toks[t+1])
        new_chain = {}
        for x in e:
            x["t"] = t
            if x["from"] not in chain_of:
                chain_of[x["from"]] = next_chain; next_chain += 1
            x["chain"] = chain_of[x["from"]]
            if x["status"] == "TRACED":
                new_chain[x["to"]] = x["chain"]
        chain_of = new_chain
        all_edges += e; stats.append(s)
    regions = region_tracks(frames)
    # secondary lag, gated
    def speed(r):
        return [math.hypot(*d) if d else 0.0 for d in regions[r]["displacement"]]
    lag = {}
    for a, b in (("cardigan", "hair"), ("cardigan", "skirt"), ("skin", "blush")):
        l, r = lag_corr(speed(a), speed(b))
        lag[f"{b}_vs_{a}"] = {"lag_frames": l, "r": round(r, 3),
                              "claim": bool(abs(r) >= 0.3),
                              "status": "TRACED" if abs(r) >= 0.3 else "UNKNOWN"}
    return {"clip": name, "provenance": provenance, "fps": 24,
            "panels": len(frames),
            "panel_hashes": [panel_hash(f) for f in frames],
            "organ": "eye_traceability", "not_codec": True,
            "link_stats": stats, "edges": all_edges, "regions": regions,
            "expression_blush_pixels": [x["pixels"] for x in regions["blush"]["track"]],
            "secondary_lag": lag,
            "summary": {
                "mean_cost": round(float(np.mean([s["mean_cost"] for s in stats])), 4),
                "mean_confidence": round(float(np.mean([s["mean_confidence"] for s in stats])), 4),
                "mean_displacement_px": round(float(np.mean([s["mean_displacement_px"] for s in stats])), 3),
                "unknown_link_fraction": round(
                    sum(s["unknown"] for s in stats) / max(1, sum(s["links"] for s in stats)), 4)}}

def top_movers(trace, t0, t1, k=5):
    """Pointable query: what moved most between panels t0..t1, where."""
    agg = {}
    for e in trace["edges"]:
        if t0 <= e["t"] < t1 and e["status"] == "TRACED":
            a = agg.setdefault(e.get("chain", e["from"]), {"chain": e.get("chain"), "token": e["from"], "dx": 0.0, "dy": 0.0,
                                           "path_px": 0.0, "steps": 0})
            a["dx"] += e["dx"]; a["dy"] += e["dy"]
            a["path_px"] += math.hypot(e["dx"], e["dy"]); a["steps"] += 1
    out = sorted(agg.values(), key=lambda x: -x["path_px"])[:k]
    for a in out:
        a["gx"], a["gy"] = a["token"] % GRID, a["token"] // GRID
        a["path_px"] = round(a["path_px"], 2)
    return {"interval_panels": [t0, t1], "top_movers": out,
            "regions": {r: {"mean_speed_px": v["mean_speed_px"],
                            "unknown_panels": v["unknown_panels"]}
                        for r, v in trace["regions"].items()}}

def falsifiers(frames, other_frames, seed=23):
    base = trace_clip("base", frames)
    rng = np.random.default_rng(seed)
    shuf = [frames[i] for i in rng.permutation(len(frames))]
    st = trace_clip("shuffled", shuf)
    rev = trace_clip("reversed", frames[::-1])
    # displacement sign flip: region hair dx series corr fwd vs reversed-negated
    def dxs(tr):
        # region hair dx (sub-cell); fall back to token-edge mean dx
        out = [d[0] if d else 0.0 for d in tr["regions"]["hair"]["displacement"]]
        if float(np.std(out)) < 1e-9:
            out = []
            for t in range(tr["panels"] - 1):
                es = [e["dx"] for e in tr["edges"] if e["t"] == t and e["status"] == "TRACED"]
                out.append(float(np.mean(es)) if es else 0.0)
        return out
    f, r = dxs(base), dxs(rev)[::-1]
    sign_corr = float(np.corrcoef(f, [-x for x in r])[0, 1]) if np.std(f) > 0 else 0.0
    half = len(frames)//2
    splice = trace_clip("splice", frames[:half] + other_frames[half:])
    costs = [s["mean_cost"] for s in splice["link_stats"]]
    return {
        "shuffled": {"mean_cost": st["summary"]["mean_cost"],
                     "ordered_mean_cost": base["summary"]["mean_cost"],
                     "cost_ratio": round(st["summary"]["mean_cost"] /
                                         max(base["summary"]["mean_cost"], 1e-9), 3),
                     "unknown_fraction": st["summary"]["unknown_link_fraction"],
                     "ordered_unknown_fraction": base["summary"]["unknown_link_fraction"]},
        "reversed": {"displacement_sign_corr": round(sign_corr, 4)},
        "splice_other_loop": {"splice_panel": half,
                              "cost_at_splice": costs[half-1],
                              "median_cost": round(float(np.median(costs)), 4),
                              "spike_ratio": round(costs[half-1] /
                                                   max(float(np.median(costs)), 1e-9), 3)}}
