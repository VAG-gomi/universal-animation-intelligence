"""Race34 connected drive. Identity anchor/evaluator constant (never
in dynamics state); drive = TRACE phase retrieval + S_t envelope +
capacitor envelope + physical secondary spring, full delta-coef
channel (no PC projection). See RACE34_PROTOCOL.md."""
import json
import numpy as np
from ..race31.learn import HORIZON, SEED

REGIONS = ["hair", "blush", "cardigan", "skirt", "skin"]


def st_panels(path):
    return json.load(open(path))["panels"]


def st_signature(panels, t):
    """S_t motion signature at panel t (uses t-1,t,t+1 context)."""
    p, q = panels[max(t - 1, 0)], panels[min(t + 1, len(panels) - 1)]
    feats = [panels[t]["M"]["spacing"], panels[t]["M"]["root_dx_px"],
             panels[t]["M"]["root_dy_px"], panels[t]["confidence"],
             panels[t]["unknown"]["unknown_frac"]]
    for r in REGIONS:
        a, b = p["A"]["regions"][r], q["A"]["regions"][r]
        feats += [b["centroid_norm"][0] - a["centroid_norm"][0],
                  b["centroid_norm"][1] - a["centroid_norm"][1],
                  b["area_frac"] - a["area_frac"]]
    return np.array(feats, np.float64)


def seed_st_signature(panels):
    """Seed context panels 0..2 only."""
    return np.mean([st_signature(panels, t) for t in range(SEED + 1)], 0)


def retrieve(train_P, train_st, seed_P, seed_st, use_st=True):
    """TRACE phase retrieval: train segment matching seed motion.
    Returns (loop, start, score). Identity not used."""
    v_seed = ((seed_P[SEED] - seed_P[SEED - 1])
              + 0.5 * (seed_P[SEED - 1] - seed_P[SEED - 2])).reshape(-1)
    v_seed = v_seed / max(np.linalg.norm(v_seed), 1e-9)
    sig_seed = seed_st_signature(seed_st)
    cands = []
    for n, P in train_P.items():
        for s in range(0, 120 - HORIZON):
            v = (P[s + 1] - P[s]).reshape(-1).astype(np.float64)
            cos = float(v @ v_seed / max(np.linalg.norm(v), 1e-9))
            sig = st_signature(train_st[n], s + 1)
            cands.append((n, s, cos, sig))
    sigs = np.stack([c[3] for c in cands])
    mu, sd = sigs.mean(0), sigs.std(0) + 1e-9
    best = None
    for n, s, cos, sig in cands:
        score = cos
        if use_st:
            d = np.linalg.norm((sig - mu) / sd - (sig_seed - mu) / sd)
            score = cos - 0.05 * float(d)
        if best is None or score > best[2]:
            best = (n, s, float(score), float(cos))
    return best  # loop, start, score, coef_cos


def drive_delta(train_P, loop, start):
    """Real cumulative delta trajectory of retrieved segment."""
    P = train_P[loop]
    return (P[start + 1:start + 1 + HORIZON] - P[start][None]).astype(
        np.float32)


def mean_drive(train_P):
    """No-TRACE ablation: mean train cumulative delta from panel SEED."""
    return np.mean([P[SEED + 1:SEED + 1 + HORIZON] - P[SEED][None]
                    for P in train_P.values()], 0).astype(np.float32)


def st_envelope_scale(seed_st, seg_st, start):
    seed_sp = np.median([seed_st[t]["M"]["spacing"]
                         for t in range(SEED + 1)])
    seg_sp = np.median([seg_st[start + t]["M"]["spacing"]
                        for t in range(3)])
    return float(np.clip(seed_sp / max(seg_sp, 1e-9), 0.5, 2.0))


def capacitor_envelope(seed_st):
    """Leak->release envelope; charge rate from seed blush slope +
    spacing (seed panels 0..2 only)."""
    blush = [seed_st[t]["A"]["regions"]["blush"]["area_frac"]
             for t in range(SEED + 1)]
    slope = max(blush[-1] - blush[0], 0.0)
    spacing = np.median([seed_st[t]["M"]["spacing"]
                         for t in range(SEED + 1)])
    charge_rate = 0.04 + 2.0 * slope + 0.008 * spacing
    t_release = float(np.clip(1.0 / max(charge_rate, 1e-6), 6, 54))
    t = np.arange(HORIZON, dtype=np.float64)
    env = 0.45 + 0.55 / (1.0 + np.exp(-(t - t_release) / 6.0))
    return env.astype(np.float32), t_release


def physical_secondary(delta, seed_st, k=0.08, c=0.18):
    """Spring lag in hair/skirt macroblock bands (seed S_t centroids).
    Returns secondary delta to add (lag difference, masked)."""
    NB = delta.shape[1]
    mask = np.zeros((NB, NB, 1), np.float32)
    for region in ("hair", "skirt"):
        cy = seed_st[SEED]["A"]["regions"][region]["centroid_norm"][1]
        row = int(np.clip(cy * NB, 0, NB - 1))
        mask[max(row - 4, 0):row + 5] = 1.0
    x = np.zeros_like(delta[0]); v = np.zeros_like(delta[0])
    out = np.empty_like(delta)
    for t in range(len(delta)):
        v = v + k * (delta[t] - x) - c * v
        x = x + v
        out[t] = 0.5 * (x - delta[t]) * mask
    return out
