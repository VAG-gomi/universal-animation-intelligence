"""Dimension identification 1D-5D (owner law: future limitation
1D to 5D enough, model need identify dimensions).

Axes, in order: 1D=t (sequence), 2D=x,y (space), 3D=x,y,t,
4D=x,y,t,channel (flow+colour), 5D=x,y,t,channel,phase/identity
(cumulative pose anchor). The model must IDENTIFY which dimension
the data actually lives in and never squeeze below it (race40's
failure: 2D body motion squeezed to 1D panel tokens).

Identification method (deterministic, no external intelligence):
axis-shuffle sensitivity of a ridge probe predicting next delta-flow
from context tokens. For each candidate dimension D, features are
restricted to that dimension's axes; probe R2 on held windows picks
the smallest D within 95% of the 5D R2. Synthetic controls with
known dimension validate the identifier itself.
"""
import numpy as np

AXES = {1: ("t",), 2: ("x", "y"), 3: ("x", "y", "t"),
        4: ("x", "y", "t", "channel"),
        5: ("x", "y", "t", "channel", "phase")}
# token channel layout from race41.make_X:
# [ddx,ddy, cumx,cumy, R,G,B, x,y, dt]  (10 channels)
# axis -> channel indices kept when restricted to that dimension
KEEP = {
    1: [0, 1, 9],                    # t only: motion magnitude over time
    2: [0, 1, 7, 8],                 # x,y field, no time order
    3: [0, 1, 7, 8, 9],              # x,y,t
    4: [0, 1, 4, 5, 6, 7, 8, 9],     # + channel (colour)
    5: list(range(10)),              # + phase (cumulative pose)
}

def _probe_r2(Xtr, Ytr, Xte, Yte, keep, lam=1.0):
    """Ridge probe on mean+std pooled token features restricted to
    `keep` channels. Returns R2 (can be negative)."""
    def feat(X):
        A = X[:, :, keep]
        inter = [(X[:, :, 0] * X[:, :, k]).mean(1, keepdims=True)
                 for k in keep]
        inter += [(X[:, :, 0] * X[:, :, 7] * X[:, :, 9]).mean(1, keepdims=True)] \
            if 9 in keep and 7 in keep else []
        return np.concatenate([A.mean(1), A.std(1)] + inter, 1)
    Ftr, Fte = feat(Xtr), feat(Xte)
    mu, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
    Ftr = np.concatenate([(Ftr - mu) / sd, np.ones((len(Ftr), 1))], 1)
    Fte = np.concatenate([(Fte - mu) / sd, np.ones((len(Fte), 1))], 1)
    ytr = Ytr.reshape(len(Ytr), -1).mean(1)
    yte = Yte.reshape(len(Yte), -1).mean(1)
    W = np.linalg.solve(Ftr.T @ Ftr + lam * np.eye(Ftr.shape[1]),
                        Ftr.T @ ytr)
    pred = Fte @ W
    ss = ((yte - yte.mean()) ** 2).sum()
    return float(1 - ((yte - pred) ** 2).sum() / max(ss, 1e-12))

def identify_dimension(X, Y, frac=0.95, seed=42):
    """X (N,675,10) context tokens, Y (N,225,2) next delta.
    Returns dict: r2 per D, identified D (smallest within frac of 5D),
    axes. Deterministic 75/25 split."""
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(X)); cut = int(0.75 * len(X))
    tr, te = idx[:cut], idx[cut:]
    r2 = {d: round(_probe_r2(X[tr], Y[tr], X[te], Y[te], KEEP[d]), 4)
          for d in range(1, 6)}
    best = r2[5]
    if best <= 0:
        # audit fix: with negative 5D R2 the frac rule can never
        # trigger and silently defaulted to 5 (waking/working folds);
        # a probe that explains nothing identifies UNKNOWN, not 5D.
        return {"r2_by_dimension": r2, "identified_dimension": None,
                "axes": [],
                "rule": "UNKNOWN: 5D probe R2 <= 0, dimension not "
                        "identified; never squeeze below identified D"}
    identified = 5
    for d in range(1, 6):
        if r2[d] >= frac * best:
            identified = d; break
    return {"r2_by_dimension": r2, "identified_dimension": identified,
            "axes": list(AXES[identified]),
            "rule": "smallest D with probe R2 >= 0.95 * 5D R2; "
                    "never squeeze below identified D"}

def synthetic_control(dim, n=400, seed=1):
    """Known-dimension synthetic: target depends only on axes of
    `dim`. Returns identify_dimension result; identifier should
    recover <= dim (parsimony) and not need more."""
    rng = np.random.default_rng(seed)
    G = 225
    X = np.zeros((n, 3 * G, 10), np.float32)
    # base channels: x,y grid, dt, colour, phase random
    qy, qx = np.mgrid[0:15, 0:15]
    pos = np.stack([qx.ravel() / 7 - 1, qy.ravel() / 7 - 1], 1)
    for t in range(3):
        X[:, t*G:(t+1)*G, 7:9] = pos
        X[:, t*G:(t+1)*G, 9] = t - 2
    X[:, :, 4:7] = rng.normal(0, 1, (n, 3 * G, 3))
    X[:, :, 2:4] = rng.normal(0, 1, (n, 3 * G, 2))
    a = rng.normal(0, 1, n)          # time signal
    b = rng.normal(0, 1, n)          # spatial signal
    c = rng.normal(0, 1, n)          # channel signal
    e = rng.normal(0, 1, n)          # phase signal
    X[:, :, 0] = a[:, None] * 0.1
    if dim == 1:
        y = a
    elif dim == 2:
        X[:, :, 0] = (b[:, None] * pos[None, :, 0].repeat(3, 0)
                      if False else b[:, None] * np.tile(pos[:, 0], 3))
        y = b
    elif dim == 3:
        X[:, :, 0] = a[:, None] * np.tile(pos[:, 0], 3) * np.repeat([-1.0, 0.0, 1.0], G)
        y = a
    elif dim == 4:
        X[:, :, 0] = c[:, None] * X[:, :, 4]
        y = c
    else:
        X[:, :, 0] = e[:, None] * X[:, :, 2]
        y = e
    X[:, :, 0] += rng.normal(0, 0.01, X[:, :, 0].shape)
    Y = np.repeat(y[:, None, None], G, 1).repeat(2, 2).astype(np.float32)
    Y = Y + rng.normal(0, 0.01, Y.shape)
    return identify_dimension(X, Y)
