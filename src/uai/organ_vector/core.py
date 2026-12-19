"""Unsaturated per-section/per-part v1 organ VECTOR feedback.

Protocol docs/ORGAN_VECTOR_PROTOCOL.md. Each organ emits a separate
(s,j,2) vector; no clip/tanh/sigmoid on signals. Identity observer
applied vector is ZERO (never-gate law, report-only). Held actual
never enters feedback: generated states + training refs + seed only.
"""
import numpy as np
from uai.race47.run import K
from uai.feedback_loop.core import SECTIONS, SEC_LEN
from uai.preunseen.core import ridge_fit, ridge_pred, HazardTracker
from uai.fullstack.core import executive_plan

EPS = 1e-3
CAP = 2
W = {"trace": 0.30, "st": 0.20, "jepa": 0.30, "executive": 0.10}
HORIZONS = (1, 4, 8, 15, 15, 15)


def section_stats(deltas_raw):
    """deltas (60,48) -> mean vec (S,K,2), speed (S,K), coh (S,K),
    com unit (S,2), spacing per step (60,), hold frac per section."""
    d = np.asarray(deltas_raw, float).reshape(60, K, 4)[:, :, :2]
    ds = d.reshape(SECTIONS, SEC_LEN, K, 2)
    mean_vec = ds.mean(1)
    speed = np.linalg.norm(ds, axis=3).mean(1)
    mv_norm = np.linalg.norm(mean_vec, axis=2, keepdims=True)
    cos = (ds * mean_vec[:, None]).sum(3) / (
        np.linalg.norm(ds, axis=3) * mv_norm[:, :, 0][:, None] + EPS)
    coh = cos.mean(1)
    com = d.mean(1)                                   # (60,2)
    com_s = com.reshape(SECTIONS, SEC_LEN, 2).mean(1)
    com_unit = com_s / (np.linalg.norm(com_s, axis=1, keepdims=True) + EPS)
    spacing_t = np.linalg.norm(d, axis=2).mean(1)
    hold = np.array([float((spacing_t[s * SEC_LEN:(s + 1) * SEC_LEN]
                             < 0.1 * max(np.median(spacing_t), EPS)).mean())
                     for s in range(SECTIONS)])
    path = np.linalg.norm(com, axis=1).sum()
    disp = np.linalg.norm(com.sum(0))
    excursion = float(path / (disp + 0.1))
    return {"mean_vec": mean_vec, "speed": speed, "coh": coh,
            "com_unit": com_unit, "spacing_t": spacing_t,
            "hold": hold, "excursion": excursion}


class VectorRefs:
    """Training-loop references + organ constants (LOCO)."""

    def __init__(self, train_segs, jepa_trusts=None):
        speeds, cohs, holds, excs, spacings = [], [], [], [], []
        Xp, Yp = [], []
        for s in train_segs:
            st = section_stats(s.deltas)
            speeds.append(st["speed"]); cohs.append(st["coh"])
            holds.append(st["hold"]); excs.append(np.log(max(st["excursion"], EPS)))
            spacings.append(st["spacing_t"].mean())
            mv = st["mean_vec"].reshape(SECTIONS, -1)     # (S,24)
            Xp.append(mv[:-1]); Yp.append(mv[1:])
        self.ref_speed = np.median(np.concatenate(
            [x.reshape(-1, K) for x in speeds]), axis=0)          # (K,)
        self.ref_coh = np.median(np.concatenate(
            [x.reshape(-1, K) for x in cohs]), axis=0)
        self.ref_hold = float(np.median(np.concatenate(holds)))
        self.ref_log_excursion = float(np.median(excs))
        self.ref_spacing = float(np.median(spacings))
        self.pred_W = ridge_fit(np.concatenate(Xp), np.concatenate(Yp),
                                lam=10.0)
        plan = executive_plan("Miss Shy Lady idle shyly")
        self.plan = plan
        self.fear = float(plan["capacitor"]["fear"])
        self.desire = float(plan["capacitor"]["desire"])
        # UNCLIPPED JEPA horizon trusts (prior loop clipped at 1: inert)
        self.jepa_trusts = (np.ones(SECTIONS) if jepa_trusts is None
                            else np.asarray(jepa_trusts, float))
        assert self.jepa_trusts.shape == (SECTIONS,)


def organ_vectors(states, seg, refs):
    """Separate organ vectors (S,K,2) from generated states only.
    seg supplies seed geometry/delta only (no held future read)."""
    gen_deltas = np.diff(np.asarray(states, float), axis=0)
    st = section_stats(gen_deltas)
    seed_piv = seg.seg[0].reshape(K, 4)[:, :2]
    centre = seed_piv.mean(0)
    inward = centre - seed_piv
    inward /= np.linalg.norm(inward, axis=1, keepdims=True) + EPS
    seed_dir = seg.seed_delta_raw.reshape(K, 4)[:, :2]
    seed_dir = seed_dir / (np.linalg.norm(seed_dir, axis=1, keepdims=True) + EPS)
    mv = st["mean_vec"]
    mv_norm = np.linalg.norm(mv, axis=2, keepdims=True)
    u_gen = np.where(mv_norm > EPS, mv / (mv_norm + EPS),
                     seed_dir[None].repeat(SECTIONS, 0))
    # TRACE: speed error along generated direction (linear, unsaturated)
    trace = (refs.ref_speed[None] - st["speed"])[:, :, None] * u_gen
    # S_t coherence: rotate toward COM direction, perp component only
    com = st["com_unit"][:, None, :].repeat(K, 1)
    perp = com - (com * u_gen).sum(2, keepdims=True) * u_gen
    st_vec = ((refs.ref_coh[None] - st["coh"])[:, :, None]
              * perp * refs.ref_speed[None, :, None])
    # JEPA: ridge section-mean predictor error, trust-weighted
    mv_flat = mv.reshape(SECTIONS, -1)
    pred_next = ridge_pred(refs.pred_W, mv_flat[:-1]).reshape(
        SECTIONS - 1, K, 2)
    jepa = np.zeros((SECTIONS, K, 2))
    jepa[1:] = (pred_next - mv[1:]) * refs.jepa_trusts[1:, None, None]
    # Executive: fear/desire inward, modulated by spacing deviation
    gen_spacing_s0 = st["spacing_t"].reshape(SECTIONS, SEC_LEN).mean(1)
    spacing_dev = (refs.ref_spacing - gen_spacing_s0) / max(refs.ref_spacing, EPS)
    executive = (refs.fear * refs.desire * spacing_dev[:, None, None]
                 * inward[None] * refs.ref_speed[None, :, None])
    identity = np.zeros((SECTIONS, K, 2))   # never-gate: report-only
    # CORA + efficiency multipliers per section (declared, no clip)
    com_s = st["com_unit"]  # per-section excursion from COM path
    dcom = np.diff(np.asarray(states, float), axis=0).reshape(60, K, 4)[:, :, :2].mean(1)
    sec_path = np.linalg.norm(dcom, axis=1).reshape(SECTIONS, SEC_LEN).sum(1)
    sec_disp = np.linalg.norm(dcom.reshape(SECTIONS, SEC_LEN, 2).sum(1), axis=1)
    sec_exc = sec_path / (sec_disp + 0.1)
    cora = np.exp(-0.1 * np.maximum(np.log(np.maximum(sec_exc, EPS))
                                    - refs.ref_log_excursion, 0.0))
    gen_spacing_s = st["spacing_t"].reshape(SECTIONS, SEC_LEN).mean(1)
    eff = 1.0 / (1.0 + gen_spacing_s / max(refs.ref_spacing, EPS))
    field = cora[:, None, None] * eff[:, None, None] * (
        W["trace"] * trace + W["st"] * st_vec
        + W["jepa"] * jepa + W["executive"] * executive + identity)
    return {"trace": trace, "st": st_vec, "jepa": jepa,
            "executive": executive, "identity_applied": identity,
            "cora_mult": cora, "eff_mult": eff,
            "field": field, "stats": st}


def rollout_field(pipe, seg, field, stats=None):
    """Preunseen generator (theta=0) + additive per-(s,j) pivot field.
    Seed context only, mirroring feedback_loop.rollout_theta."""
    ctx = seg.seed_context()
    fear_n = pipe.norm_fear(ctx.fear_raw)
    tr = HazardTracker(ctx.edges, pipe.frag)
    state = ctx.seed_state.copy()
    states, prev_raw = [state.copy()], ctx.seed_delta_raw.copy()
    for t in range(60):
        hz = pipe.hazard_of(tr, prev_raw)
        gate = pipe.gate_of(prev_raw)
        prev_norm = pipe.norm_delta(prev_raw)
        x = pipe.make_input(prev_norm, fear_n, t, gate, hz, True)
        pred = (0.5 * ridge_pred(pipe.ridge_rehearsed, x)[0]
                + 0.5 * pipe.taskvec.predict(prev_norm[None])[0])
        raw = pipe.raw_delta(pred).reshape(K, 4).copy()
        raw[:, :2] = raw[:, :2] + field[t // SEC_LEN]
        if stats is not None:
            stats["clip_bind"] = stats.get("clip_bind", 0) + int(
                (np.abs(raw[:, :2]) > 8.0).sum())
            stats["clip_total"] = stats.get("clip_total", 0) + raw[:, :2].size
        raw[:, :2] = np.clip(raw[:, :2], -8.0, 8.0)   # generator bound,
        raw[:, 2:] = np.clip(raw[:, 2:], -0.05, 0.05)  # inherited, declared
        raw = raw.ravel()
        state = state + raw
        states.append(state.copy())
        prev_raw = raw
    return np.array(states)


def vector_loop(pipe, seg, refs, cap=CAP, field_transform=None):
    """Generate -> organ vectors -> correct field -> replicate."""
    field = np.zeros((SECTIONS, K, 2))
    hist = []
    for it in range(cap + 1):
        states = rollout_field(pipe, seg, field)
        vec = organ_vectors(states, seg, refs)
        hist.append({"iter": it, "field": field, "states": states,
                     "vectors": vec})
        if it < cap:
            inc = vec["field"]
            if field_transform is not None:
                inc = field_transform(inc, states, seg, refs)
            field = field + inc
    return hist
