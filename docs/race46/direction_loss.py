"""Race46 deterministic reference: direction + magnitude loss.

Why: plain MSE rewards freezing when the future direction is uncertain
(the average of left and right is still). This reference separates
*which way* (cosine direction) from *how much* (log magnitude ratio),
so a frozen prediction on a moving target is penalised explicitly.

Pure numpy, no torch. This is the reference the torch version must
match exactly (GRIM method: reference first, fast path verified).
"""
import numpy as np

EPS = 1e-8
STILL = 1e-6  # target norm below this counts as intentionally still


def direction_magnitude_loss(pred_delta, target_delta,
                             w_dir=1.0, w_mag=0.5, w_still=1.0):
    """pred/target: (..., D) motion deltas. Returns scalar loss + parts."""
    p = np.asarray(pred_delta, dtype=np.float64)
    t = np.asarray(target_delta, dtype=np.float64)
    if p.shape != t.shape:
        raise ValueError(f"shape mismatch {p.shape} vs {t.shape}")
    p_norm = np.linalg.norm(p, axis=-1)
    t_norm = np.linalg.norm(t, axis=-1)
    moving = t_norm > STILL

    parts = {"direction": 0.0, "magnitude": 0.0, "stillness": 0.0,
             "moving_frac": float(moving.mean()) if moving.size else 0.0}
    if moving.any():
        denom = p_norm * t_norm
        cos = np.where(denom > EPS, np.sum(p * t, axis=-1) / np.maximum(denom, EPS), 0.0)
        cos = np.clip(cos, -1.0, 1.0)
        # Frozen pred (p_norm~0) on moving target: cos~0 -> direction
        # loss 1.0, never the free pass MSE gives it.
        parts["direction"] = float(np.mean((1.0 - cos)[moving]))
        log_ratio = np.log((p_norm + EPS) / (t_norm + EPS))
        # Bounded 0..1: freeze saturates at 1 instead of exploding
        # through log(EPS), so opposite-direction stays the worst case.
        parts["magnitude"] = float(np.mean(1.0 - np.exp(-log_ratio[moving] ** 2)))
    if (~moving).any():
        # Intentionally still target: any predicted motion is error.
        parts["stillness"] = float(np.mean(p_norm[~moving] ** 2))
    total = (w_dir * parts["direction"] + w_mag * parts["magnitude"]
             + w_still * parts["stillness"])
    return float(total), parts


def mse(pred_delta, target_delta):
    p = np.asarray(pred_delta, dtype=np.float64)
    t = np.asarray(target_delta, dtype=np.float64)
    return float(np.mean((p - t) ** 2))
