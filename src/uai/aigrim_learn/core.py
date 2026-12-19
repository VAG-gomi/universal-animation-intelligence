"""Core port. Weight dicts: {name: np.ndarray}. MIT attribution:
mechanisms from VAG-gomi/aigrim src/aigrim.js (rng, WeightSpace,
trainAdam pattern), reimplemented in numpy for UAI rig deltas."""
import numpy as np

def rng(seed):
    """Aigrim xorshift32: same seed, same stream, provable."""
    s = (int(seed) & 0xFFFFFFFF) or 1
    def nxt():
        nonlocal s
        s ^= (s << 13) & 0xFFFFFFFF; s &= 0xFFFFFFFF
        s ^= s >> 17
        s ^= (s << 5) & 0xFFFFFFFF; s &= 0xFFFFFFFF
        return s / 4294967296.0
    return nxt

def _map2(A, B, f):
    return {k: f(A[k], B[k]) for k in A}

def interpolate(A, B, alpha):
    return _map2(A, B, lambda a, b: a + (b - a) * alpha)

def task_vector(base, tuned):
    return _map2(base, tuned, lambda a, b: b - a)

def apply_vector(base, vector, strength=1.0):
    return _map2(base, vector, lambda a, v: a + v * strength)

def merge(models):
    return {k: np.mean([m[k] for m in models], axis=0)
            for k in models[0]}

def prune(weights, fraction=0.5):
    out = {}
    for k, W in weights.items():
        flat = np.sort(np.abs(W).ravel())
        cut = flat[min(len(flat) - 1, int(len(flat) * fraction))]
        out[k] = np.where(np.abs(W) <= cut, 0.0, W)
    return out

def quantize(weights):
    out = {}
    for k, W in weights.items():
        mx = np.abs(W).max() or 1.0
        scale = mx / 127.0
        out[k] = np.round(W / scale) * scale
    return out

def limits(params):
    """Aigrim WeightSpace.limits tiers, verbatim thresholds."""
    if params < 5e6:
        return {"tier": "tiny", "maxAlpha": 0.5,
                "note": "weight edits cannot create knowledge"}
    if params < 5e7:
        return {"tier": "small", "maxAlpha": 0.75}
    if params < 3e9:
        return {"tier": "medium", "maxAlpha": 0.75,
                "sweetSpot": 0.5, "hardStop": 1.25}
    return {"tier": "big", "maxAlpha": 0.5, "sweetSpot": 0.35,
            "hardStop": 1.0}

def safe_apply(base, vector, alpha, params):
    lim = limits(params)
    applied = max(0.0, min(alpha, lim["maxAlpha"]))
    return {"weights": apply_vector(base, vector, applied),
            "requestedAlpha": alpha, "appliedAlpha": applied,
            "clamped": applied != alpha, "limits": lim}

class DeltaMLP:
    """48->64->48 tanh delta predictor, analytic grads + Adam
    (Aigrim trainAdam pattern), deterministic Aigrim-rng init.
    Same init across specialists is what makes weight-space
    merge meaningful (shared basin); shuffled falsifier breaks it."""
    def __init__(self, din=48, hid=64, dout=48, seed=52):
        r = rng(seed)
        def mat(rows, cols, s):
            return np.array([[(r() - .5) * s for _ in range(cols)]
                             for _ in range(rows)])
        self.W = {"W1": mat(hid, din, 0.3), "b1": np.zeros(hid),
                  "W2": mat(dout, hid, 0.1), "b2": np.zeros(dout)}
    @property
    def params(self):
        return sum(w.size for w in self.W.values())
    def forward(self, X):
        H = np.tanh(X @ self.W["W1"].T + self.W["b1"])
        return H @ self.W["W2"].T + self.W["b2"], H
    def predict(self, X):
        return self.forward(np.atleast_2d(X))[0]
    def train(self, X, Y, epochs=300, lr=0.01):
        m = {k: np.zeros_like(v) for k, v in self.W.items()}
        v = {k: np.zeros_like(v) for k, v in self.W.items()}
        n = len(X)
        for step in range(1, epochs + 1):
            P, H = self.forward(X)
            dP = 2.0 * (P - Y) / (n * Y.shape[1])
            g = {"W2": dP.T @ H, "b2": dP.sum(0)}
            dH = (dP @ self.W["W2"]) * (1 - H ** 2)
            g["W1"] = dH.T @ X; g["b1"] = dH.sum(0)
            for k in self.W:
                m[k] = 0.9 * m[k] + 0.1 * g[k]
                v[k] = 0.999 * v[k] + 0.001 * g[k] ** 2
                mh = m[k] / (1 - 0.9 ** step)
                vh = v[k] / (1 - 0.999 ** step)
                self.W[k] -= lr * mh / (np.sqrt(vh) + 1e-8)
        return float(np.mean((self.predict(X) - Y) ** 2))
    def clone_with(self, weights):
        net = DeltaMLP.__new__(DeltaMLP)
        net.W = {k: v.copy() for k, v in weights.items()}
        return net
