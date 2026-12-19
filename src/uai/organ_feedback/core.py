"""Organ-feedback loop: v1 full-stack organs judge sections, correction
connected. Protocol docs/ORGAN_FEEDBACK_PROTOCOL.md.

Causal: feedback sees generated states/panels + training-loop reference
statistics + hand-set executive law + LOCO JEPA trust + CORA verified
rules only. Held actual never enters feedback. Identity/anatomy
boundary is scoring melt metric only (never-gate law). Efficiency is
timing/cap only. No invented proxy judge.
"""
import numpy as np
from uai.race47.run import K
from uai.race48.run import state_to_flow, flow_spacing
from uai.feedback_loop.core import rollout_theta, default_theta, SECTIONS, SEC_LEN
from uai.fullstack.core import executive_plan, boundary16

ETA = 0.35
CAP = 2
EPS = 1e-9
LOG_GAIN_MAX = np.log(3.0)


def clip_theta2(th):
    th = {k: (v.copy() if isinstance(v, np.ndarray) else float(v))
          for k, v in th.items()}
    th["log_gains"] = np.clip(th["log_gains"], np.log(0.2), LOG_GAIN_MAX)
    th["smoothing"] = float(np.clip(th["smoothing"], 0, 0.8))
    th["spring"] = float(np.clip(th["spring"], 0, 0.2))
    th["gate_sharp"] = float(np.clip(th["gate_sharp"], 0, 2.0))
    th["inward"] = 0.0
    return th


def section_spacing(states, seg):
    """TRACE/S_t M.spacing per section from rig flow (generated only)."""
    fl = state_to_flow(states, seg.lab, seg.fg)
    sp = flow_spacing(fl, seg.fg)              # 60
    return np.array([sp[s * SEC_LEN:(s + 1) * SEC_LEN].mean()
                     for s in range(SECTIONS)]), sp


def true_section_spacing(seg):
    fl = state_to_flow(seg.seg, seg.lab, seg.fg)
    sp = flow_spacing(fl, seg.fg)
    return np.array([sp[s * SEC_LEN:(s + 1) * SEC_LEN].mean()
                     for s in range(SECTIONS)]), sp


class OrganRefs:
    """Training-loop reference statistics + organ constants (LOCO)."""

    def __init__(self, train_segs, jepa_trust=1.0, cora_damping=1.0):
        secs = np.concatenate([true_section_spacing(s)[0]
                               for s in train_segs])
        self.ref_spacing = float(np.median(secs))
        cvs, holds = [], []
        for s in train_segs:
            _, sp = true_section_spacing(s)
            cvs.append(sp.std() / (sp.mean() + EPS))
            holds.append(float((sp < 0.1 * np.median(sp)).mean()))
        self.ref_cv = float(np.median(cvs))
        self.ref_hold = float(np.median(holds))
        plan = executive_plan("Miss Shy Lady idle shyly")
        self.plan = plan
        self.expression_cap = float(plan["capacitor"]["expression_cap"])
        self.fear = float(plan["capacitor"]["fear"])
        self.jepa_trust = float(np.clip(jepa_trust, 0.0, 1.0))
        self.cora_damping = float(cora_damping)


def organ_verdicts(states, seg, refs):
    """Per-section organ findings on generated states only.

    Returns dict of arrays (SECTIONS,): spacing, log_ratio to training
    reference, plus scalars cv/hold/excursion. No held actual used:
    seg supplies only lab/fg geometry + seed unknown fraction.
    """
    sec_sp, sp = section_spacing(states, seg)
    deltas = np.diff(states, axis=0).reshape(60, K, 4)
    piv = deltas[:, :, :2]
    com = piv.mean(1)
    path = np.linalg.norm(com, axis=1).sum()
    disp = np.linalg.norm(com.sum(0))
    return {
        "section_spacing": sec_sp,
        "log_ratio": np.log(max(refs.ref_spacing, EPS)
                            / np.maximum(sec_sp, EPS)),
        "spacing_cv": float(sp.std() / (sp.mean() + EPS)),
        "hold_frac": float((sp < 0.1 * max(np.median(sp), EPS)).mean()),
        "excursion_ratio": float(path / (disp + 0.1)),
        "unknown_frac_seed": float(seg.unknown),
    }


def correct_from_organs(th, verdict, refs, permute=None, sign=1.0,
                        amount_only=False):
    """Declared bounded organ->knob mapping (protocol)."""
    eta = ETA * refs.cora_damping
    log_ratio = np.array(verdict["log_ratio"], float)
    if permute is not None:
        log_ratio = log_ratio[permute]
    if amount_only:
        log_ratio = np.full(SECTIONS, np.abs(log_ratio).mean())
    # JEPA horizon trust scales late sections only (h15)
    trust = np.ones(SECTIONS)
    trust[3:] = refs.jepa_trust
    gain_delta = eta * trust * np.clip(sign * log_ratio, -0.7, 0.7)
    new = clip_theta2(th)
    gains = th["log_gains"] + gain_delta
    # executive expression cap: fear caps total expression gain
    cap = LOG_GAIN_MAX * refs.expression_cap
    new["log_gains"] = np.clip(gains, np.log(0.2), cap)
    cv_excess = max(verdict["spacing_cv"] - refs.ref_cv, 0.0)
    new["smoothing"] = th["smoothing"] + eta * 0.3 * min(cv_excess, 1.0)
    exc_excess = max(np.log(max(verdict["excursion_ratio"], EPS)) - 1.0, 0.0)
    new["spring"] = th["spring"] + eta * 0.05 * min(exc_excess, 1.0)
    hold_excess = max(verdict["hold_frac"] - refs.ref_hold, 0.0)
    new["gate_sharp"] = th["gate_sharp"] + eta * 0.5 * min(hold_excess, 1.0)
    return clip_theta2(new)


def organ_loop(pipe, seg, refs, cap=CAP, permute=None, sign=1.0,
               amount_only=False):
    """Generate -> organs judge -> correct -> replicate, capped."""
    th = clip_theta2(default_theta())
    hist = []
    for it in range(cap + 1):
        states = rollout_theta(pipe, seg, th)
        verdict = organ_verdicts(states, seg, refs)
        hist.append({"iter": it, "theta": th, "states": states,
                     "verdict": verdict})
        if it < cap:
            th = correct_from_organs(th, verdict, refs, permute=permute,
                                     sign=sign, amount_only=amount_only)
    return hist


def boundary_melt(gen_panels, actual_panels):
    """Identity/anatomy scoring melt metric only (not correction)."""
    bg = float(np.median([boundary16(p) for p in gen_panels[::10]]))
    ba = float(np.median([boundary16(p) for p in actual_panels[::10]]))
    return {"boundary_gen": bg, "boundary_actual": ba,
            "boundary_excess": bg - ba}
