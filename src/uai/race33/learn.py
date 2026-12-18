"""Race33 confidence-gated velocity dynamics. Move only where inner-
LOCO direction agreement cos>=tau, UNKNOWN hold (0) where low.
Identity constant in seed pixels (race32). See RACE33_PROTOCOL.md."""
import numpy as np
from ..race22.learn import NB, D
from ..race31.learn import HORIZON

TAU = 0.3
NBUCKET = 6
BUCKET = HORIZON // NBUCKET  # 10


def confidence_gate(inner, tau=TAU, shuffled=False, seed=33):
    """inner {loop: {delta, actual}} raw velocity delta coef.
    Returns gate_gain (HORIZON,NB,NB,D) in [0,1], stats dict.
    Per bucket x element: cos direction agreement, gain clipped [0,1];
    cos<tau -> 0 (UNKNOWN hold)."""
    gate = np.zeros((NBUCKET, NB, NB, D), np.float32)
    cos_all = np.zeros((NBUCKET, NB, NB, D), np.float32)
    for b in range(NBUCKET):
        sl = slice(b * BUCKET, (b + 1) * BUCKET)
        num = np.zeros((NB, NB, D)); den_p = np.zeros((NB, NB, D))
        den_a = np.zeros((NB, NB, D))
        for v in inner.values():
            p = v["delta"][sl].astype(np.float64)
            a = v["actual"][sl].astype(np.float64)
            num += (p * a).sum(0); den_p += (p * p).sum(0)
            den_a += (a * a).sum(0)
        cos = num / np.maximum(np.sqrt(den_p * den_a), 1e-12)
        gain = np.clip(num / np.maximum(den_p, 1e-12), 0, 1)
        cos_all[b] = cos.astype(np.float32)
        gate[b] = np.where(cos >= tau, gain, 0.0).astype(np.float32)
    # stats describe the unshuffled gate; shuffling only relocates it
    moved = gate > 0
    stats = {
        "moved_frac": round(float(moved.mean()), 4),
        "unknown_hold_frac": round(float(1 - moved.mean()), 4),
        "mean_cos_moved": round(float(cos_all[moved].mean()), 4)
        if moved.any() else None,
        "mean_gain_moved": round(float(gate[moved].mean()), 4)
        if moved.any() else None,
        "moved_frac_per_bucket": [round(float(moved[b].mean()), 4)
                                  for b in range(NBUCKET)],
        "tau": tau,
    }
    if shuffled:
        rng = np.random.default_rng(seed)
        for b in range(NBUCKET):
            flat = gate[b].reshape(-1)
            gate[b] = flat[rng.permutation(len(flat))].reshape(NB, NB, D)
    full = np.repeat(gate, BUCKET, axis=0)[:HORIZON]
    return full.astype(np.float32), stats


def apply_gate(delta, gate_gain):
    return (delta * gate_gain).astype(np.float32)
