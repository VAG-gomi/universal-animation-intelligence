"""Feedback reply loop: generate sections -> proxy judge -> correct ->
replicate, capped 3 iterations. Judge = Muse proxy diagnostic trained
on owner-approved actual sections vs owner-rejected failure modes;
NOT owner eye. Judge/correction never see held true future."""
import numpy as np
from uai.race47.run import K
from uai.preunseen.core import ridge_fit, ridge_pred, auroc, pivot_speeds

EPS = 1e-9
SECTIONS = 6
SEC_LEN = 10
CAP = 3
ETA = 0.6
FEATURES = ("log_spacing", "spacing_cv", "hold_frac", "snap_frac",
            "log_jerk", "coherence", "log_excursion", "return_ratio",
            "inward_bias", "downward_bias", "participation_entropy",
            "log_max_speed")
# knob x feature signed effect (approx Jacobian, fixed pre-scoring)
# knobs: log_gain, smoothing, spring, gate_sharp, inward
M = np.array([
    [1.0, 0.2, -0.6, 0.6, 0.5, 0.0, 0.0, 0.2, 0.0, 0.0, 0.0, 0.8],
    [-0.2, -0.5, 0.2, -0.4, -1.0, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0, -0.3],
    [-0.2, 0.0, 0.2, -0.2, -0.2, 0.0, 0.5, -1.0, 0.0, 0.0, 0.0, 0.0],
    [0.1, 0.8, 0.6, 0.8, 0.4, 0.0, 0.2, 0.0, 0.0, 0.0, 0.0, 0.4],
    [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0]])


def section_features(deltas_raw, seed_state):
    """deltas (T,48) raw, seed_state (48,). No future beyond section."""
    d = np.asarray(deltas_raw, float).reshape(-1, K, 4)
    piv = d[:, :, :2]                              # T,K,2
    sp = np.linalg.norm(piv, axis=2)               # T,K
    spacing_t = sp.mean(1)
    jerk = (np.linalg.norm(np.diff(piv, axis=0), axis=2).mean()
            if len(d) > 1 else 0.0)
    mean_dir = piv.mean(1, keepdims=True)
    cos = (piv * mean_dir).sum(2) / (sp * np.linalg.norm(mean_dir, axis=2)
                                     + EPS)
    com_delta = piv.mean(1)                        # T,2
    path = np.linalg.norm(com_delta, axis=1).sum()
    disp = np.linalg.norm(com_delta.sum(0))
    seed_piv = np.asarray(seed_state, float).reshape(K, 4)[:, :2]
    centre = seed_piv.mean(0)
    inward_dir = centre - seed_piv
    inward_dir /= np.linalg.norm(inward_dir, axis=1, keepdims=True) + EPS
    inward = (piv * inward_dir[None]).sum(2).mean() / (sp.mean() + EPS)
    shares = sp.mean(0)
    shares = shares / (shares.sum() + EPS)
    ent = -(np.clip(shares, EPS, None)
            * np.log(np.clip(shares, EPS, None))).sum() / np.log(K)
    return np.array([
        np.log(spacing_t.mean() + 1e-3),
        spacing_t.std() / (spacing_t.mean() + EPS),
        float((sp < 0.1).mean()),
        float((sp > 2.0).mean()),
        np.log(jerk + 1e-3),
        float(cos.mean()),
        np.log((path + 1e-3) / (disp + 0.1)),
        float(disp / (path + EPS)),
        float(inward),
        float(piv[:, :, 1].mean() / (sp.mean() + EPS)),
        float(ent),
        np.log(sp.max() + 1e-3)])


def bad_transforms(deltas_raw, rng):
    d = np.asarray(deltas_raw, float)
    T = len(d)
    jig = np.zeros_like(d)
    amp = max(pivot_speeds(d).mean(), 0.1)
    for j in range(K):
        ph, ang = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
        jig[:, j * 4] = amp * np.sin(1.57 * np.arange(T) + ph) * np.cos(ang)
        jig[:, j * 4 + 1] = amp * np.sin(1.57 * np.arange(T) + ph) * np.sin(ang)
    return {"freeze": np.zeros_like(d),
            "persistence": np.repeat(d[:1], T, 0),
            "shuffled_time": d[rng.permutation(T)],
            "reversed": d[::-1].copy(),
            "shrink_0.1": 0.1 * d,
            "overmove_2.5": 2.5 * d,
            "jiggle": jig}


def sections_of(deltas_raw, seed_state):
    return [section_features(deltas_raw[s * SEC_LEN:(s + 1) * SEC_LEN],
                             seed_state) for s in range(SECTIONS)]


class Judge:
    """Ridge proxy judge. weights optionally permuted (shuffled control)."""

    def __init__(self, train_segs, seed=7, permute=False):
        rng = np.random.default_rng(seed)
        X, y = [], []
        for seg in train_segs:
            for f in sections_of(seg.deltas, seg.seg[0]):
                X.append(f); y.append(1.0)
            for bad in bad_transforms(seg.deltas, rng).values():
                for f in sections_of(bad, seg.seg[0]):
                    X.append(f); y.append(0.0)
        X, y = np.array(X), np.array(y)
        assert np.all(np.isfinite(X)), "non-finite judge features"
        self.good_mu = X[y > 0.5].mean(0)
        self.sd = X[y > 0.5].std(0) + 1e-9
        self.mu = self.good_mu
        Z = ((X - self.good_mu) / self.sd) ** 2   # quadratic band judge
        W = ridge_fit(Z, y[:, None], lam=10.0)
        self.w = W[:-1, 0].copy()
        self.b = float(W[-1, 0])
        if permute:
            self.w = rng.permutation(self.w)
        self.train_auroc = auroc(self.score(X), y)

    def score(self, feats):
        F = np.atleast_2d(feats)
        return (((F - self.good_mu) / self.sd) ** 2) @ self.w + self.b


def default_theta():
    return {"log_gains": np.zeros(SECTIONS), "smoothing": 0.0,
            "spring": 0.0, "gate_sharp": 0.0, "inward": 0.0}


def clip_theta(th):
    th = {k: (v.copy() if isinstance(v, np.ndarray) else float(v))
          for k, v in th.items()}
    th["log_gains"] = np.clip(th["log_gains"], np.log(0.2), np.log(6.0))
    th["smoothing"] = float(np.clip(th["smoothing"], 0, 0.8))
    th["spring"] = float(np.clip(th["spring"], 0, 0.2))
    th["gate_sharp"] = float(np.clip(th["gate_sharp"], 0, 2.0))
    th["inward"] = float(np.clip(th["inward"], -0.2, 0.2))
    return th


def rollout_theta(pipe, seg, th):
    """Preunseen generator + correction knobs. Seed context only."""
    ctx = seg.seed_context()
    from uai.preunseen.core import HazardTracker
    fear_n = pipe.norm_fear(ctx.fear_raw)
    tr = HazardTracker(ctx.edges, pipe.frag)
    state, seed_state = ctx.seed_state.copy(), ctx.seed_state.copy()
    states, prev_raw = [state.copy()], ctx.seed_delta_raw.copy()
    seed_piv = seed_state.reshape(K, 4)[:, :2]
    centre = seed_piv.mean(0)
    inward_dir = centre - seed_piv
    inward_dir /= np.linalg.norm(inward_dir, axis=1, keepdims=True) + EPS
    for t in range(60):
        hz = pipe.hazard_of(tr, prev_raw)
        gate = pipe.gate_of(prev_raw)
        prev_norm = pipe.norm_delta(prev_raw)
        x = pipe.make_input(prev_norm, fear_n, t, gate, hz, True)
        pred = (0.5 * ridge_pred(pipe.ridge_rehearsed, x)[0]
                + 0.5 * pipe.taskvec.predict(prev_norm[None])[0])
        raw = pipe.raw_delta(pred)
        s = t // SEC_LEN
        r = raw.reshape(K, 4).copy()
        r[:, :2] *= np.exp(th["log_gains"][s])   # pivot gain only;
        r[:, 2:] *= np.exp(0.25 * th["log_gains"][s])  # angle/scale damped
        g = np.clip(np.linalg.norm(r[:, :2], axis=1).mean()
                    / max(pipe.median_spacing, EPS), 0, 2)
        r[:, :2] *= np.exp(th["gate_sharp"] * (g - 1.0) * 0.5)
        r[:, :2] += th["inward"] * inward_dir
        r[:, :2] -= th["spring"] * (state.reshape(K, 4)[:, :2] - seed_piv)
        r[:, :2] = np.clip(r[:, :2], -8.0, 8.0)
        r[:, 2:] = np.clip(r[:, 2:], -0.05, 0.05)
        raw = r.ravel()
        if t > 0:
            raw = (1 - th["smoothing"]) * raw + th["smoothing"] * prev_raw
        state = state + raw
        states.append(state.copy())
        prev_raw = raw
    return np.array(states)


def correct_theta(th, judge, gen_deltas, seed_state):
    """One feedback correction from judge only (no true future)."""
    feats = np.array(sections_of(gen_deltas, seed_state))
    dev = (feats - judge.good_mu) / judge.sd          # 6 x 12
    w_norm = judge.w / (np.abs(judge.w).max() + EPS)
    # desired feature change: toward good, weighted by judge caring
    want = -dev * np.abs(w_norm)[None]                # 6 x 12
    knob_delta = ETA * (M @ want.mean(0))             # 5
    # per-section gain from section spacing deviation, judge-signed
    gain_delta = ETA * want[:, 0]
    new = clip_theta(th)
    new["log_gains"] = np.clip(th["log_gains"] + np.clip(gain_delta, -.7, .7),
                               np.log(0.2), np.log(6.0))
    new["smoothing"] = th["smoothing"] + float(np.clip(knob_delta[1], -.3, .3)) * 0.3
    new["spring"] = th["spring"] + float(np.clip(knob_delta[2], -.3, .3)) * 0.05
    new["gate_sharp"] = th["gate_sharp"] + float(np.clip(knob_delta[3], -.5, .5))
    new["inward"] = th["inward"] + float(np.clip(knob_delta[4], -.3, .3)) * 0.05
    return clip_theta(new), feats


def feedback_loop(pipe, seg, judge, cap=CAP):
    """Returns history list of (theta, states, judge_score_mean)."""
    th = default_theta()
    hist = []
    for it in range(cap + 1):
        states = rollout_theta(pipe, seg, th)
        gen_deltas = np.diff(states, axis=0)
        feats = np.array(sections_of(gen_deltas, seg.seg[0]))
        hist.append({"iter": it, "theta": {k: (v.tolist() if isinstance(v, np.ndarray) else v)
                                           for k, v in th.items()},
                     "states": states,
                     "judge_score": float(judge.score(feats).mean()),
                     "section_scores": judge.score(feats).tolist()})
        if it < cap:
            th, _ = correct_theta(th, judge, gen_deltas, seg.seg[0])
    return hist
