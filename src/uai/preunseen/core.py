"""Seen-Loop Rehearsal & Attachment Validation layer (pre-unseen).

Protocol: docs/PREUNSEEN_PROTOCOL.md (hashed before scoring).
Connected inside existing UAI organs, not beside them:
 race47 rig (K=12 screen clusters, anatomy UNKNOWN) -> segment deltas
 race48 state_to_flow/flow_spacing -> spacing metrics + warp flow
 race51 fear_vec (seed motion only) -> fear/clock organ
 aigrim_learn DeltaMLP/taskvec/safe_apply -> consolidation organ
 race53 CFHM/MAF/LHE organ shapes, with verifier flaws fixed:
  hazard/gate recomputed from PREDICTED deltas in rollout (no oracle),
  psi-swapped whole-vector control (not mean-psi ~0), copy_true_freeze
  vs mean_delta correctly named, >=20 shuffled draws, nested ledger.
New core: rehearsal training on own issued deltas (efference copy).
Seen/validation only; all 5 loops burned; no unseen claim.
"""
import numpy as np

from uai.race47.run import K, CENTRES
from uai.race48.run import state_to_flow, flow_spacing
from uai.aigrim_learn import DeltaMLP, merge, task_vector, safe_apply

BASE_SEED = 20261219
REHEARSAL_ROUNDS = 3
RIDGE_LAM = 10.0
HAZARD_LAM = 1.0
PSI_SHRINK = 0.5
PROPRIO_K = 0.2
PERTURB_PX = 4.0
PERTURB_STEP = 30
DECAYS = (0.5, 0.8, 0.95)
SELF_DECAY = 0.7
EPS = 1e-9

ROLLOUT_ARMS = ("layer_combined", "layer_no_rehearsal", "layer_no_cfhm",
                "ridge_rehearsed_only", "taskvec_only",
                "persistence_rollout", "mean_delta", "copy_true_freeze",
                "oracle_rig")
ONE_STEP_ARMS = ("layer_combined", "maf_mech", "maf_psi_swapped",
                 "maf_psi_signflip", "oracle_psi", "taskvec",
                 "pooled_mlp", "shuffled_weights", "persistence_onestep",
                 "mean_delta", "copy_true_freeze_onestep")


# ---------- basic helpers ----------
def ridge_fit(X, Y, lam=RIDGE_LAM):
    Xb = np.concatenate([X, np.ones((len(X), 1))], 1)
    A = Xb.T @ Xb + lam * np.eye(Xb.shape[1])
    A[-1, -1] -= lam
    return np.linalg.solve(A, Xb.T @ Y)


def ridge_pred(W, X):
    X = np.atleast_2d(X)
    return np.concatenate([X, np.ones((len(X), 1))], 1) @ W


def auroc(s, y):
    s = np.asarray(s, float).ravel()
    y = np.asarray(y, float).ravel()
    o = np.argsort(s, kind="mergesort")
    r = np.empty(len(s))
    r[o] = np.arange(len(s))
    # average ranks for ties
    ss = s[o]
    i = 0
    ranks_sorted = np.arange(len(s), dtype=float)
    while i < len(s):
        j = i
        while j + 1 < len(s) and ss[j + 1] == ss[i]:
            j += 1
        if j > i:
            ranks_sorted[i:j + 1] = ranks_sorted[i:j + 1].mean()
        i = j + 1
    r[o] = ranks_sorted
    p = y > 0.5
    if not p.any() or not (~p).any():
        return 0.5
    return float((r[p].sum() - p.sum() * (p.sum() - 1) / 2)
                 / (p.sum() * (~p).sum()))


def pivot_speeds(delta_raw):
    """(48,) or (T,48) raw delta -> per-part pivot speed px (K,) / (T,K)."""
    d = np.asarray(delta_raw, float)
    single = d.ndim == 1
    d = np.atleast_2d(d).reshape(-1, K, 4)
    sp = np.linalg.norm(d[:, :, :2], axis=2)
    return sp[0] if single else sp


def mean_spacing(delta_raw):
    return float(pivot_speeds(delta_raw).mean())


def edges_from_seed(lab, fg):
    """Spatial part edges from seed geometry only (protocol §3)."""
    centres = np.array([
        CENTRES[fg & (lab == j)].mean(0) if (fg & (lab == j)).any()
        else [240.0, 240.0] for j in range(K)])
    dist = np.linalg.norm(centres[:, None] - centres[None], axis=2)
    e = np.exp(-dist / 150.0)
    np.fill_diagonal(e, 0.0)
    e /= e.sum(1, keepdims=True) + EPS
    return e


class HazardTracker:
    """CFHM event-history state. update(prev_event) -> features (K,5)
    for predicting the NEXT event; history includes prev event only."""

    def __init__(self, edges, frag):
        self.edges = np.asarray(edges, float)
        self.frag = np.asarray(frag, float)
        self.taps = [np.zeros(K) for _ in DECAYS]
        self.self_hist = np.zeros(K)

    def update(self, event):
        ev = np.asarray(event, float)
        for i, decay in enumerate(DECAYS):
            self.taps[i] = self.taps[i] * decay + ev
        self.self_hist = self.self_hist * SELF_DECAY + ev
        X = np.zeros((K, 5))
        for i in range(3):
            X[:, i] = self.edges @ self.taps[i]
        X[:, 3] = self.frag
        X[:, 4] = self.self_hist
        return X


def hazard_features_from_history(events, edges, frag):
    """Features for next event given past events (list of (K,))."""
    tr = HazardTracker(edges, frag)
    X = np.zeros((K, 5))
    for ev in events:
        X = tr.update(ev)
    return X


class SeedContext:
    """Everything generation may see (protocol §2 whitelist). No future."""
    __slots__ = ("seed_state", "seed_delta_raw", "fear_raw", "edges")

    def __init__(self, seed_state, seed_delta_raw, fear_raw, edges):
        self.seed_state = np.array(seed_state, float)
        self.seed_delta_raw = np.array(seed_delta_raw, float)
        self.fear_raw = np.array(fear_raw, float)
        self.edges = np.array(edges, float)


class Segment:
    """One anchor segment: seed context + true future (scoring only)."""

    def __init__(self, loop, anchor, lab, fg, states63, fear_raw,
                 unknown, viol, tot):
        self.loop = loop
        self.anchor = anchor
        self.lab = lab
        self.fg = fg
        self.states63 = states63
        self.seg = states63[2:63]              # (61,48) t=2..62
        self.deltas = np.diff(self.seg, axis=0)  # (60,48) raw
        self.seed_delta_raw = states63[2] - states63[1]
        self.fear_raw = np.array(fear_raw, float)
        self.edges = edges_from_seed(lab, fg)
        self.unknown = unknown
        self.viol = viol
        self.tot = tot

    def seed_context(self):
        return SeedContext(self.seg[0], self.seed_delta_raw,
                           self.fear_raw, self.edges)


# ---------- pipeline (fit on training loops only) ----------
class Pipeline:
    def __init__(self, train_loops, segs_by_loop):
        assert all(n in segs_by_loop for n in train_loops)
        self.train_loops = list(train_loops)
        self.train_segs = [s for n in train_loops
                           for s in segs_by_loop[n]]
        all_d = np.concatenate([s.deltas for s in self.train_segs])
        self.dmu = all_d.mean(0)
        self.dsd = all_d.std(0) + 1e-9
        fears = np.stack([s.fear_raw for s in self.train_segs])
        self.fmu = fears.mean(0)
        self.fsd = fears.std(0) + 1e-9
        speeds = pivot_speeds(all_d)
        self.q75 = float(np.quantile(speeds.ravel(), 0.75))
        self.frag = (speeds > self.q75).mean(0)
        self.median_spacing = float(np.median(speeds.mean(1)))
        # CFHM hazard ridge (training pairs only)
        Xs, Ys = [], []
        for s in self.train_segs:
            tr = HazardTracker(s.edges, self.frag)
            prevs = [s.seed_delta_raw] + list(s.deltas[:59])
            for t, prev in enumerate(prevs):
                X = tr.update(self.event(prev))
                Xs.append(X)
                Ys.append(self.event(s.deltas[t]))
        self.hazard_W = ridge_fit(np.concatenate(Xs),
                                  np.concatenate(Ys)[:, None],
                                  HAZARD_LAM)
        # Aigrim specialists + pooled (prev-delta only, race52 shape)
        base = DeltaMLP(din=48, hid=64, dout=48, seed=52)
        self.base = base
        specs = []
        for n in train_loops:
            Xn, Yn = self.prev_target_pairs(segs_by_loop[n])
            sp = base.clone_with(base.W)
            sp.train(Xn, Yn)
            specs.append(sp.W)
        tv = safe_apply(base.W,
                        merge([task_vector(base.W, w) for w in specs]),
                        alpha=1.0, params=base.params)
        self.taskvec_alpha = tv["appliedAlpha"]
        self.taskvec = base.clone_with(tv["weights"])
        Xall, Yall = self.prev_target_pairs(self.train_segs)
        pooled = base.clone_with(base.W)
        pooled.train(Xall, Yall)
        self.pooled = pooled
        # ridges: teacher-only, rehearsed, no-cfhm rehearsed
        self.ridge_teacher = self._fit_ridge_rehearsed(
            self.train_segs, rounds=0)
        self.ridge_rehearsed = self._fit_ridge_rehearsed(
            self.train_segs, rounds=REHEARSAL_ROUNDS)
        self.ridge_no_cfhm = self._fit_ridge_rehearsed(
            self.train_segs, rounds=REHEARSAL_ROUNDS, use_cfhm=False)
        # MAF psi per training loop (residual of rehearsed ridge)
        self.psi = {}
        for n in train_loops:
            X, Y, _ = self.teacher_pairs(segs_by_loop[n])
            resid = Y - ridge_pred(self.ridge_rehearsed, X)
            self.psi[n] = PSI_SHRINK * resid.mean(0)

    # --- normalization / events ---
    def norm_delta(self, raw):
        return (np.asarray(raw, float) - self.dmu) / self.dsd

    def raw_delta(self, norm):
        return np.asarray(norm, float) * self.dsd + self.dmu

    def norm_fear(self, raw):
        return (np.asarray(raw, float) - self.fmu) / self.fsd

    def event(self, delta_raw):
        return (pivot_speeds(delta_raw) > self.q75).astype(float)

    def gate_of(self, delta_raw):
        return float(np.clip(mean_spacing(delta_raw)
                             / max(self.median_spacing, EPS), 0.0, 2.0))

    def hazard_of(self, tracker, prev_delta_raw):
        X = tracker.update(self.event(prev_delta_raw))
        return np.clip(ridge_pred(self.hazard_W, X)[:, 0], 0.0, 1.0)

    def make_input(self, prev_norm, fear_norm, t, prev_gate, hazard,
                   use_cfhm=True):
        clock = np.array([np.sin(2 * np.pi * t / 59.0),
                          np.cos(2 * np.pi * t / 59.0), prev_gate])
        parts = [np.asarray(prev_norm, float),
                 np.asarray(fear_norm, float), clock]
        if use_cfhm:
            parts.append(np.asarray(hazard, float))
        return np.concatenate(parts)

    # --- teacher pairs ---
    def prev_target_pairs(self, segs):
        X, Y = [], []
        for s in segs:
            prevs = [s.seed_delta_raw] + list(s.deltas[:59])
            X.append(np.stack([self.norm_delta(p) for p in prevs]))
            Y.append(np.stack([self.norm_delta(d) for d in s.deltas]))
        return np.concatenate(X), np.concatenate(Y)

    def teacher_pairs(self, segs, fear_norms=None, use_cfhm=True):
        """Returns X (n,67|55), Y (n,48) norm, prev_norm (n,48)."""
        Xs, Ys, Ps = [], [], []
        for i, s in enumerate(segs):
            fear_n = (self.norm_fear(s.fear_raw) if fear_norms is None
                      else fear_norms[i])
            tr = HazardTracker(s.edges, self.frag)
            prevs = [s.seed_delta_raw] + list(s.deltas[:59])
            for t, prev in enumerate(prevs):
                hz = self.hazard_of(tr, prev)
                pn = self.norm_delta(prev)
                Xs.append(self.make_input(pn, fear_n, t,
                                          self.gate_of(prev), hz,
                                          use_cfhm))
                Ys.append(self.norm_delta(s.deltas[t]))
                Ps.append(pn)
        return np.array(Xs), np.array(Ys), np.array(Ps)

    def _fit_ridge_rehearsed(self, segs, rounds, fear_norms=None,
                             use_cfhm=True):
        X, Y, _ = self.teacher_pairs(segs, fear_norms, use_cfhm)
        W = ridge_fit(X, Y, RIDGE_LAM)
        all_X, all_Y = [X], [Y]
        for _ in range(rounds):
            rX, rY = [], []
            for i, s in enumerate(segs):
                ctx = s.seed_context()
                fear_n = (None if fear_norms is None else fear_norms[i])
                out = self.rollout(ctx, ridge_W=W, use_cfhm=use_cfhm,
                                   fear_norm_override=fear_n)
                rX.append(out["inputs"])
                rY.append(np.stack([self.norm_delta(d)
                                    for d in s.deltas]))
            all_X.append(np.concatenate(rX))
            all_Y.append(np.concatenate(rY))
            W = ridge_fit(np.concatenate(all_X),
                          np.concatenate(all_Y), RIDGE_LAM)
        return W

    def refit_shuffled_fear(self, fear_norms):
        """Shuffled-fear control: retrain rehearsed ridge (protocol §5)."""
        return self._fit_ridge_rehearsed(self.train_segs,
                                         REHEARSAL_ROUNDS,
                                         fear_norms=fear_norms)

    # --- generation (seed context only; hazard/gate from predicted) ---
    def rollout(self, ctx, ridge_W=None, use_cfhm=True, blend=0.5,
                edges_override=None, fear_norm_override=None,
                fixed_delta_norm=None, perturb=False, proprio=False,
                clean_states=None, steps=60):
        """Autoregressive rollout. fixed_delta_norm: repeat this norm
        delta every step (persistence/mean/copy arms). Returns dict
        states (steps+1,48), deltas_norm, gates, hazards, inputs."""
        if ridge_W is None:
            ridge_W = self.ridge_rehearsed
        fear_n = (self.norm_fear(ctx.fear_raw)
                  if fear_norm_override is None else fear_norm_override)
        edges = ctx.edges if edges_override is None else edges_override
        tr = HazardTracker(edges, self.frag)
        state = ctx.seed_state.copy()
        states = [state.copy()]
        prev_raw = ctx.seed_delta_raw.copy()
        deltas, gates, hazards, inputs = [], [], [], []
        for t in range(steps):
            hz = self.hazard_of(tr, prev_raw)
            gate = self.gate_of(prev_raw)
            prev_norm = self.norm_delta(prev_raw)
            x = self.make_input(prev_norm, fear_n, t, gate, hz, use_cfhm)
            if fixed_delta_norm is not None:
                pred = np.array(fixed_delta_norm, float)
            elif blend == 0.0:
                pred = self.taskvec.predict(prev_norm[None])[0]
            elif blend == 1.0:
                pred = ridge_pred(ridge_W, x)[0]
            else:
                pred = (blend * ridge_pred(ridge_W, x)[0]
                        + (1 - blend)
                        * self.taskvec.predict(prev_norm[None])[0])
            raw = self.raw_delta(pred)
            if perturb and t == PERTURB_STEP:
                raw = raw.copy()
                raw[0::4] += PERTURB_PX
                pred = self.norm_delta(raw)
            if proprio and clean_states is not None and t > PERTURB_STEP:
                raw = raw - PROPRIO_K * (state - clean_states[t])
                pred = self.norm_delta(raw)
            state = state + raw
            states.append(state.copy())
            deltas.append(pred)
            gates.append(gate)
            hazards.append(hz)
            inputs.append(x)
            prev_raw = raw
        return {"states": np.array(states), "deltas_norm": np.array(deltas),
                "gates": np.array(gates), "hazards": np.array(hazards),
                "inputs": np.array(inputs)}

    def cfhm_scores(self, seg, edges_override=None):
        """One-step timing organ: scores (60,K), true next events (60,K).
        History = true prev events (causal); labelled one-step."""
        edges = seg.edges if edges_override is None else edges_override
        tr = HazardTracker(edges, self.frag)
        prevs = [seg.seed_delta_raw] + list(seg.deltas[:59])
        scores = np.stack([self.hazard_of(tr, p) for p in prevs])
        y = np.stack([self.event(d) for d in seg.deltas])
        return scores, y


# ---------- metrics (decomposed) ----------
def direction_cos(pred_norm, true_raw, pipe):
    """Magnitude-weighted + unweighted cos, raw px pivot space."""
    pred_raw = pipe.raw_delta(np.atleast_2d(pred_norm))
    pp = pred_raw.reshape(-1, K, 4)[:, :, :2].reshape(-1, 2)
    tt = np.atleast_2d(true_raw).reshape(-1, K, 4)[:, :, :2].reshape(-1, 2)
    pn = np.linalg.norm(pp, axis=1)
    tn = np.linalg.norm(tt, axis=1)
    cos = (pp * tt).sum(1) / (pn * tn + EPS)
    w = tn
    return {"cos_mag_weighted": float((w * cos).sum() / max(w.sum(), EPS)),
            "cos_unweighted": float(cos.mean())}


def delta_metrics(pred_norm, true_raw, pipe):
    pred_norm = np.atleast_2d(pred_norm)
    true_norm = pipe.norm_delta(np.atleast_2d(true_raw))
    pred_raw = pipe.raw_delta(pred_norm)
    pr = pred_raw.reshape(-1, K, 4)
    tr_ = np.atleast_2d(true_raw).reshape(-1, K, 4)
    m = {"delta_mae_norm": float(np.abs(pred_norm - true_norm).mean()),
         "pivot_mae_px": float(np.abs(pr[:, :, :2]
                                      - tr_[:, :, :2]).mean()),
         "angle_mae_rad": float(np.abs(pr[:, :, 2] - tr_[:, :, 2]).mean()),
         "logscale_mae": float(np.abs(pr[:, :, 3] - tr_[:, :, 3]).mean())}
    m.update(direction_cos(pred_norm, true_raw, pipe))
    return m


def rollout_metrics(gen_states, seg, pipe):
    """Spacing/direction/delta metrics for one segment rollout."""
    gen_flow = state_to_flow(gen_states, seg.lab, seg.fg)
    true_flow = state_to_flow(seg.seg, seg.lab, seg.fg)
    sp_g = flow_spacing(gen_flow, seg.fg)
    sp_t = flow_spacing(true_flow, seg.fg)
    corr = (float(np.corrcoef(sp_g, sp_t)[0, 1])
            if sp_g.std() > 1e-12 and sp_t.std() > 1e-12 else 0.0)
    gen_deltas_raw = np.diff(gen_states, axis=0)
    m = delta_metrics(pipe.norm_delta(gen_deltas_raw), seg.deltas, pipe)
    m.update({"spacing_ratio": float(sp_g.mean() / max(sp_t.mean(), EPS)),
              "spacing_corr": corr,
              "gen_spacing_mean": float(sp_g.mean()),
              "true_spacing_mean": float(sp_t.mean())})
    return m


def mean_dicts(dicts):
    keys = dicts[0].keys()
    return {k: float(np.mean([d[k] for d in dicts])) for k in keys}


def shuffled_weights(W, rng):
    return {k: rng.permutation(v.ravel()).reshape(v.shape)
            for k, v in W.items()}


def derangement(n, rng):
    for _ in range(1000):
        p = rng.permutation(n)
        if np.all(p != np.arange(n)):
            return p
    return np.roll(np.arange(n), 1)
