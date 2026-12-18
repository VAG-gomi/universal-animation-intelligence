"""Race32 step3 fix: seed-relative delta dynamics, identity offset
constant separate channel. Identity lives in seed panel pixels, never
projected into dynamics. Motion state d_t = proj(P_t - P_seed),
d_seed = 0, velocity from seed context. See RACE32_PROTOCOL.md."""
import numpy as np
from ..race22.learn import NB, D, attention
from ..race31.learn import PCModel, K, HORIZON, SEED

RIDGE = 10.0


class DeltaDynamics:
    """v' = A v + B d ; d' = d + v'. Trained on train-loop PC scores
    with seed-relative origins o in 0..58, horizons 1..60."""

    def __init__(self, model: PCModel, velocity_only=False):
        self.model = model
        self.velocity_only = velocity_only
        Xs, Ys = [], []
        for n in model.loops:
            x = model.scores[n].astype(np.float64)  # (120,K)
            v = np.diff(x, axis=0)                  # v[t]=x[t+1]-x[t]
            for o in range(0, 59):
                for h in range(0, HORIZON):
                    t = o + h
                    if t + 1 >= len(x):
                        break
                    d = x[t] - x[o]
                    vv = x[t] - x[t - 1] if t > 0 else v[0]
                    Xs.append(np.concatenate([vv, d]))
                    Ys.append(x[t + 1] - x[t])
        X = np.array(Xs); Y = np.array(Ys)
        if velocity_only:
            X = X[:, :K]
        # ridge solve Y = X @ W
        W = np.linalg.solve(X.T @ X + RIDGE * np.eye(X.shape[1]),
                            X.T @ Y)
        self.W = W.astype(np.float32)
        self.clip_d = np.percentile(
            np.abs(np.vstack([model.scores[n] for n in model.loops])),
            99.5, axis=0).astype(np.float32) * 2

    def rollout_delta_scores(self, v_seed, horizon=HORIZON):
        d = np.zeros(K, np.float32)
        v = v_seed.astype(np.float32).copy()
        out = []
        for _ in range(horizon):
            feat = v if self.velocity_only else np.concatenate([v, d])
            v = (feat @ self.W).astype(np.float32)
            d = np.clip(d + v, -self.clip_d, self.clip_d)
            out.append(d.copy())
        return np.array(out)

    def delta_coef(self, d_scores):
        d = d_scores @ self.model.comps
        return d.reshape(len(d_scores), NB, NB, D).astype(np.float32)


def seed_velocity(model, P_held):
    """proj(P_2 - P_1) in motion PC basis. Identity offset excluded:
    difference of two panels of same loop cancels identity/framing."""
    return ((P_held[SEED] - P_held[SEED - 1]).reshape(-1)
            @ model.comps.T).astype(np.float32)


def inner_delta_residuals(train_P, velocity_only=False):
    """Inner-LOCO: each train loop held once, delta-dynamics model on
    other train loops. Returns per inner-held: raw main delta coef,
    actual delta coef (P_t - P_seed), residual = actual - raw."""
    out = {}
    for held in sorted(train_P):
        sub = {n: p for n, p in train_P.items() if n != held}
        m = PCModel(sub)
        dyn = DeltaDynamics(m, velocity_only=velocity_only)
        P = train_P[held]
        dsc = dyn.rollout_delta_scores(seed_velocity(m, P))
        delta = dyn.delta_coef(dsc)
        actual = (P[SEED + 1:SEED + 1 + HORIZON] - P[SEED][None]
                  ).astype(np.float32)
        out[held] = {"delta": delta, "actual": actual,
                     "resid": (actual - delta).astype(np.float32)}
    return out


def horizon_gains(inner):
    """g_h in [0,1] pooled inner folds: <pred,actual>/<pred,pred>."""
    num = np.zeros(HORIZON); den = np.zeros(HORIZON)
    for v in inner.values():
        p = v["delta"].reshape(HORIZON, -1).astype(np.float64)
        a = v["actual"].reshape(HORIZON, -1).astype(np.float64)
        num += (p * a).sum(1); den += (p * p).sum(1)
    return np.clip(num / np.maximum(den, 1e-9), 0, 1).astype(np.float32)


def apply_gain(delta, gains):
    return (delta * gains[:, None, None, None]).astype(np.float32)


def gained_inner(inner, gains):
    """Residuals after gain, for attention/helper fitting."""
    out = {}
    for n, v in inner.items():
        gd = apply_gain(v["delta"], gains)
        out[n] = {"delta": gd, "actual": v["actual"],
                  "resid": (v["actual"] - gd).astype(np.float32),
                  "seed_resid": np.zeros((NB, NB, D), np.float32)}
    return out


def fit_attention_beta(inner_g):
    """Diagonal Wv on residual delta (resid_0 = 0 at seed)."""
    allf = np.concatenate([v["delta"].reshape(-1, D)
                           for v in inner_g.values()])
    scale = np.maximum(allf.std(0), 1e-3).astype(np.float32)
    num = np.zeros(D); den = np.zeros(D)
    for v in inner_g.values():
        r = np.concatenate([np.zeros((1, NB, NB, D), np.float32),
                            v["resid"]], 0)
        rd = np.diff(r, axis=0)
        d = v["delta"]
        for t in range(2, HORIZON):
            att, _, _ = attention(d[t], d[t - 1], d[t - 2], scale)
            att = att * scale
            num += (att * rd[t]).sum(axis=(0, 1))
            den += (att * att).sum(axis=(0, 1))
    beta = np.clip(num / np.maximum(den, 1e-9), -1, 1).astype(np.float32)
    return beta, scale


def attention_correction(delta, beta, scale):
    corr = np.zeros_like(delta)
    acc = np.zeros((NB, NB, D), np.float32)
    for t in range(len(delta)):
        if t >= 2:
            att, _, _ = attention(delta[t], delta[t - 1], delta[t - 2],
                                  scale)
            acc = acc + beta * att * scale
        corr[t] = acc
    return corr


class HorizonHelper:
    """Helper learns rebuild-error bias per horizon from inner-LOCO
    residuals: mean residual trajectory projected to residual-PC
    KR=64 channels (denoised), correction added to main delta.
    Shuffled control permutes horizon order of the correction."""
    KR = 64

    def __init__(self, inner_g):
        seqs = [v["resid"].reshape(HORIZON, -1) for v in inner_g.values()]
        Xall = np.concatenate(seqs).astype(np.float64)
        G = Xall @ Xall.T
        evals, evecs = np.linalg.eigh(G)
        idx = np.argsort(evals)[::-1]
        evals = np.maximum(evals[idx], 0); evecs = evecs[:, idx]
        kr = min(self.KR, len(evals))
        comps = ((evecs[:, :kr].T @ Xall)
                 / np.maximum(np.sqrt(evals[:kr]), 1e-9)[:, None]
                 ).astype(np.float32)
        mean_traj = np.mean(seqs, axis=0)          # (60, NB*NB*D)
        self.corr = ((mean_traj @ comps.T) @ comps).reshape(
            HORIZON, NB, NB, D).astype(np.float32)

    def correction(self, shuffled=False, seed=32):
        if not shuffled:
            return self.corr
        idx = np.random.default_rng(seed).permutation(HORIZON)
        return self.corr[idx]
