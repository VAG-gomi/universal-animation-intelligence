"""Combined UAI organs, polished: TRACE -> anchor -> delta -> selector
-> camera timing -> warp own pixels -> evaluator. No freeze gates,
no hidden caps. Identity is observer/anchor, never motion."""
import numpy as np

def trace(frames):
    speed = np.abs(np.diff(frames, axis=0)).mean(axis=tuple(range(1, frames.ndim)))
    return {"speed": speed, "holds": int((speed < 0.5).sum())}

def delta_modes(loops, k=8):
    deltas = np.vstack([np.diff(v, axis=0).reshape(len(v)-1, -1) for v in loops])
    mean = deltas.mean(0)
    _, S, Vt = np.linalg.svd(deltas - mean, full_matrices=False)
    return mean, Vt[:k], (S[:k]**2) / (S**2).sum()

def camera_timing(speed):
    return np.clip(0.16 / (1 + speed * 80), 0.03, 0.16)
