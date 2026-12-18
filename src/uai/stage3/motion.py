"""Stage 3.2 Motion representation + small learned predictor (synthetic only).

Experiment: at equal coefficient budget, compare sparse-keyframe, Fourier and
polynomial representations on synthetic trajectory families, disjoint seeds.
Learned component: ridge autoregression (closed form, stdlib). Parameter count
is exact from instantiated weights. It is claimed ONLY where it beats both
persistence and linear-extrapolation baselines on held-out data.
"""
from __future__ import annotations
import math, random
from typing import Any

FAMILIES = ("linear", "sine", "arc", "hold_step")

def trajectory(family: str, seed: int, n: int = 64) -> list[tuple[float, float]]:
    rng = random.Random(seed); ph = rng.uniform(0, 6.28); amp = rng.uniform(0.3, 0.6)
    if family == "linear":
        vx, vy = rng.uniform(0.02, 0.05), rng.uniform(-0.02, 0.02)
        return [(vx * t, vy * t) for t in range(n)]
    if family == "sine": return [(0.02 * t, amp * math.sin(0.18 * t + ph)) for t in range(n)]
    if family == "arc": return [(0.02 * t, amp * math.sin(math.pi * t / max(n - 1, 1))) for t in range(n)]
    if family == "hold_step":
        return [(0.0, 0.0) if t < n // 3 else (amp, amp * 0.5) if t < 2 * n // 3 else (amp * 1.5, 0.0)
                for t in range(n)]
    raise ValueError(family)

def _mse(a, b): return sum((x1-x2)**2 + (y1-y2)**2 for (x1,y1),(x2,y2) in zip(a,b)) / max(len(a),1)

def _keyframe_recon(traj, budget):
    n = len(traj); idx = sorted({round(i*(n-1)/max(budget-1,1)) for i in range(budget)})
    out = []
    for t in range(n):
        lo = max([i for i in idx if i <= t], default=idx[0]); hi = min([i for i in idx if i >= t], default=idx[-1])
        u = 0.0 if hi == lo else (t-lo)/(hi-lo)
        out.append((traj[lo][0]*(1-u)+traj[hi][0]*u, traj[lo][1]*(1-u)+traj[hi][1]*u))
    return out

def _fourier_recon(traj, budget):
    n = len(traj); keep = max(budget//2, 1); out = [[0.0,0.0] for _ in range(n)]
    for dim in range(2):
        vals = [p[dim] for p in traj]
        coeffs = []
        for k in range(n):
            re = sum(vals[t]*math.cos(2*math.pi*k*t/n) for t in range(n))/n
            im = -sum(vals[t]*math.sin(2*math.pi*k*t/n) for t in range(n))/n
            coeffs.append((abs(re)+abs(im), k, re, im))
        for _, k, re, im in sorted(coeffs, reverse=True)[:keep]:
            for t in range(n):
                out[t][dim] += re*math.cos(2*math.pi*k*t/n) - im*math.sin(2*math.pi*k*t/n)
    return [(x,y) for x,y in out]

def _poly_recon(traj, budget):
    n = len(traj); deg = max(budget//2 - 1, 0); out = [[0.0,0.0] for _ in range(n)]
    ts = [t/(n-1) for t in range(n)]
    for dim in range(2):
        # normal equations via ridge solver below
        X = [[t**p for p in range(deg+1)] for t in ts]; y = [p[dim] for p in traj]
        w = _ridge(X, y, 1e-8)
        for i,t in enumerate(ts): out[i][dim] = sum(w[p]*t**p for p in range(deg+1))
    return [(x,y) for x,y in out]

def _ridge(X, y, lam=1e-3):
    d = len(X[0]); A = [[sum(X[r][i]*X[r][j] for r in range(len(X))) + (lam if i==j else 0.0)
                          for j in range(d)] for i in range(d)]
    b = [sum(X[r][i]*y[r] for r in range(len(X))) for i in range(d)]
    for i in range(d):  # Gaussian elimination
        piv = max(range(i,d), key=lambda r: abs(A[r][i])); A[i],A[piv]=A[piv],A[i]; b[i],b[piv]=b[piv],b[i]
        for r in range(i+1,d):
            f = A[r][i]/A[i][i]
            for c in range(i,d): A[r][c] -= f*A[i][c]
            b[r] -= f*b[i]
    w = [0.0]*d
    for i in reversed(range(d)): w[i] = (b[i]-sum(A[i][c]*w[c] for c in range(i+1,d)))/A[i][i]
    return w

def representation_experiment(budget: int = 8, seeds=range(100,108)) -> dict[str, Any]:
    methods = {"sparse_keyframe": _keyframe_recon, "fourier": _fourier_recon, "polynomial": _poly_recon}
    results = {}
    for fam in FAMILIES:
        scores = {m: [] for m in methods}
        for s in seeds:
            traj = trajectory(fam, s)
            for m, fn in methods.items(): scores[m].append(_mse(fn(traj,budget), traj))
        mean = {m: sum(v)/len(v) for m,v in scores.items()}
        results[fam] = {"mean_mse": mean, "winner": min(mean, key=mean.get)}
    # negative control: shuffled trajectory must reconstruct worse (sine)
    traj = trajectory("sine", 999); sh = traj[:]; random.Random(1).shuffle(sh)
    results["negative_control_shuffled_sine"] = {
        "fourier_mse_ordered": _mse(_fourier_recon(traj,budget), traj),
        "fourier_mse_shuffled": _mse(_fourier_recon(sh,budget), sh)}
    return {"budget_coefficients": budget, "families": results,
            "evidence_class": "EXPERIMENTAL EVIDENCE (synthetic only)",
            "bound": "no real motion data; budget=8 keyframe points(16 scalars) vs 4 complex Fourier coeffs/dim(16 scalars) vs poly deg3(8 scalars); non-periodic ramps disadvantage Fourier"}

class RidgePredictor:
    """Autoregression on last `window` positions -> next position. Learned."""
    def __init__(self, window: int = 4, lam: float = 1e-3):
        self.window, self.lam, self.weights = window, lam, None
    @property
    def parameter_count(self):  # exact, from instantiated architecture
        return 2 * (2*self.window + 1)  # per output dim: window*(x,y)+bias
    def fit(self, trajs):
        X, Y = [], []
        for traj in trajs:
            for t in range(self.window, len(traj)):
                X.append([1.0]+[c for p in traj[t-self.window:t] for c in p]); Y.append(traj[t])
        self.weights = [_ridge(X, [y[d] for y in Y], self.lam) for d in range(2)]
        return self
    def predict_one(self, history):
        x = [1.0]+[c for p in history[-self.window:] for c in p]
        return tuple(sum(w[i]*x[i] for i in range(len(x))) for w in self.weights)

def predictor_experiment() -> dict[str, Any]:
    train = [trajectory(f, s) for f in ("sine","arc") for s in range(200,216)]
    test = {f: [trajectory(f, s) for s in range(300,308)] for f in FAMILIES}  # disjoint seeds
    model = RidgePredictor().fit(train)
    out = {}
    for fam, trajs in test.items():
        errs = {"ridge_learned": [], "persistence": [], "linear_extrapolation": []}
        for traj in trajs:
            for t in range(4, len(traj)):
                errs["ridge_learned"].append(_mse([model.predict_one(traj[:t])],[traj[t]]))
                errs["persistence"].append(_mse([traj[t-1]],[traj[t]]))
                errs["linear_extrapolation"].append(_mse([(2*traj[t-1][0]-traj[t-2][0],
                                                           2*traj[t-1][1]-traj[t-2][1])],[traj[t]]))
        mean = {k: sum(v)/len(v) for k,v in errs.items()}
        out[fam] = {"mean_mse": mean, "learned_beats_both_baselines":
                    mean["ridge_learned"] < min(mean["persistence"], mean["linear_extrapolation"])}
    return {"model": "ridge autoregression window=4", "trainable_parameters": model.parameter_count,
            "non_trainable_parameters": 0, "total_parameters": model.parameter_count,
            "imported_parameters": 0, "training_data": "synthetic sine/arc seeds 200-215",
            "test_data": "synthetic disjoint seeds 300-307, all families",
            "results": out, "evidence_class": "EXPERIMENTAL EVIDENCE (synthetic only)",
            "bound": "learned claim only per-family where beats both baselines; not motion intelligence"}
