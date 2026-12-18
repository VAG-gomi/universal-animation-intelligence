"""Race35 identity/anatomy gate — narrative fixed per owner ruling.

THE NARRATIVE (what identity means in code, race34 got this wrong):
Identity job = same Miss Shy Lady LOCALLY in every panel: her face,
hair, cardigan, skirt cells, her pose, her hands. It is NOT same
global palette. descriptor_v2 (global histograms/moments, pose
dropped when missing, threshold 0.20 vs seed) scored race34's
broken ghost panels BETTER than the actual video; that narrative
is retired as a gate (kept only as a contrast baseline).

Anatomy job = a body present and moving as a body: pose and hand
detected, wrist/head actually displace when pixels change, no
macroblock boundary breaking. Missing detection is a FINDING
(collapse = reject), never a silently dropped component.

Ghosting = another video's change superimposed on a frozen seed:
pixels change while pose stays frozen, 16px block boundaries
break, local cells scramble. Ghosting is REJECTED with named
reasons. No averaging a local failure away with global similarity.

Thresholds are calibrated (genuine actual vs known broken, idle
only, midpoint rule in RACE35_PROTOCOL.md), never hand-set at a
round number far above broken scores like race34's 0.20.
Likeness remains owner-eye UNKNOWN; this gate rejects ghosting/
breaking/anatomy-collapse, it does not prove she is herself.
MediaPipe pose/hand imported, params not claimed, accuracy UNKNOWN.
"""
import numpy as np

POSE_FLOOR = 0.5    # fixed in protocol: below = anatomy collapse
HAND_FLOOR = 0.3
PANEL_COMPONENTS = ("boundary16", "boundary8", "local_mean",
                    "local_max", "mae_vs_seed", "changed_frac")
SEQ_COMPONENTS = ("frozen_change",)


def boundary_ratio_panel(panel, cell=16):
    """Gradient across cell borders / interior, one panel (H,W,3)."""
    p = panel.astype(np.float64)
    dx = np.abs(np.diff(p, axis=1)).mean(axis=(0, 2))
    dy = np.abs(np.diff(p, axis=0)).mean(axis=(1, 2))
    def ratio(d):
        bnd = np.zeros(len(d), bool); bnd[cell - 1::cell] = True
        return float(d[bnd].mean() / max(d[~bnd].mean(), 1e-9))
    return (ratio(dx) + ratio(dy)) / 2


def local_descriptor(panel, grid=6):
    """Per-cell mean colour + edge density. Local, not global:
    ghost blocks in face/cardigan cells move these cells."""
    p = panel.astype(np.float64)
    h, w = p.shape[:2]
    gray = p.mean(axis=2)
    edge = np.zeros_like(gray)
    edge[:, 1:] += np.abs(np.diff(gray, axis=1))
    edge[1:, :] += np.abs(np.diff(gray, axis=0))
    cells = []
    for i in range(grid):
        for j in range(grid):
            ys, ye = i * h // grid, (i + 1) * h // grid
            xs, xe = j * w // grid, (j + 1) * w // grid
            cells.append(np.concatenate(
                [p[ys:ye, xs:xe].reshape(-1, 3).mean(0) / 255.0,
                 [edge[ys:ye, xs:xe].mean() / 255.0]]))
    return np.array(cells)  # (grid*grid, 4)


def panel_metrics(panel, seed_panel, seed_local=None):
    if seed_local is None:
        seed_local = local_descriptor(seed_panel)
    loc = local_descriptor(panel)
    cell_dist = np.abs(loc - seed_local).mean(axis=1)
    diff = np.abs(panel.astype(np.float64) - seed_panel.astype(np.float64))
    return {
        "boundary16": boundary_ratio_panel(panel, 16),
        "boundary8": boundary_ratio_panel(panel, 8),
        "local_mean": float(cell_dist.mean()),
        "local_max": float(cell_dist.max()),
        "mae_vs_seed": float(diff.mean()),
        "changed_frac": float((diff.mean(axis=2) > 10).mean()),
    }


def calibrate(genuine_rows, broken_rows, components=PANEL_COMPONENTS):
    """Midpoint(genuine p95, broken p5) if separates, else excluded.
    Returns {component: {threshold|None, genuine_p95, broken_p5,
    separates}}."""
    out = {}
    for c in components:
        g = np.array([r[c] for r in genuine_rows], float)
        b = np.array([r[c] for r in broken_rows], float)
        gp, bp = float(np.percentile(g, 95)), float(np.percentile(b, 5))
        sep = bp > gp
        out[c] = {"threshold": round((gp + bp) / 2, 6) if sep else None,
                  "genuine_p95": round(gp, 6), "broken_p5": round(bp, 6),
                  "separates": bool(sep),
                  "genuine_median": round(float(np.median(g)), 6),
                  "broken_median": round(float(np.median(b)), 6)}
    return out


def gate_panel(metrics, calibration):
    """Reject with named reasons; non-separating components unused."""
    reasons = []
    for c, cal in calibration.items():
        if cal["threshold"] is not None and metrics[c] > cal["threshold"]:
            reasons.append(
                f"{c}={metrics[c]:.4f} > calibrated {cal['threshold']:.4f} "
                f"(genuine p95 {cal['genuine_p95']}, broken p5 "
                f"{cal['broken_p5']})")
    return {"accepted": not reasons, "reasons": reasons}


def sequence_metrics(panel_rows, pose_rate, hand_rate, wrist_points):
    """Frozen-change: late pixel change per unit wrist movement.
    Ghosting changes pixels while the wrist never moves."""
    late = panel_rows[len(panel_rows) // 2:]
    mae_late = float(np.median([r["mae_vs_seed"] for r in late]))
    if len(wrist_points) >= 2:
        pts = np.array(wrist_points, float)
        wrist_range = float(np.max(np.linalg.norm(
            pts[:, None, :] - pts[None, :, :], axis=2)))
    else:
        wrist_range = 0.0
    return {"pose_detect_rate": pose_rate, "hand_detect_rate": hand_rate,
            "wrist_range": round(wrist_range, 6),
            "mae_vs_seed_late_median": round(mae_late, 4),
            "frozen_change": round(mae_late / (wrist_range + 0.01), 4)}


def gate_sequence(seq, seq_calibration):
    reasons = []
    if seq["pose_detect_rate"] < POSE_FLOOR:
        reasons.append(f"pose anatomy collapse: detect rate "
                       f"{seq['pose_detect_rate']:.2f} < {POSE_FLOOR}")
    if seq["hand_detect_rate"] < HAND_FLOOR:
        reasons.append(f"hand anatomy collapse: detect rate "
                       f"{seq['hand_detect_rate']:.2f} < {HAND_FLOOR}")
    for c, cal in seq_calibration.items():
        if cal["threshold"] is not None and seq[c] > cal["threshold"]:
            reasons.append(
                f"{c}={seq[c]:.2f} > calibrated {cal['threshold']:.2f} "
                f"(pixels change while wrist frozen = ghosting)")
    return {"accepted": not reasons, "reasons": reasons}


def boundary_excess_rows(rows, seed_panel):
    """Boundary16 excess over the seed panel's own boundary.
    Absolute thresholds false-reject loops whose art naturally
    sits higher (milestone seed 1.20); ghost macroblocks add
    excess on top of whatever the seed already had."""
    seed_b = boundary_ratio_panel(seed_panel, 16)
    return [r["boundary16"] - seed_b for r in rows], seed_b


def gate_sequence_v2(seq, panel_rows, seed_panel, excess_threshold,
                     panel_reject_rate):
    """V2 (RACE35_PROTOCOL_V2_AMENDMENT.md): sequence-level verdict.
    Pose anatomy collapse OR macroblock boundary excess OR majority
    panels boundary-rejected. Hand collapse is a named finding only
    alongside pose collapse (hand alone overlaps genuine/ghost)."""
    excess, seed_b = boundary_excess_rows(panel_rows, seed_panel)
    med_excess = float(np.median(excess))
    reasons = []
    if seq["pose_detect_rate"] < POSE_FLOOR:
        reasons.append(f"pose anatomy collapse: detect rate "
                       f"{seq['pose_detect_rate']:.2f} < {POSE_FLOOR} "
                       f"(body not present/moving as a body)")
        if seq["hand_detect_rate"] < HAND_FLOOR:
            reasons.append(f"hand anatomy collapse alongside pose: "
                           f"{seq['hand_detect_rate']:.2f} < {HAND_FLOOR}")
    if excess_threshold is not None and med_excess > excess_threshold:
        reasons.append(f"macroblock ghost breaking: median boundary16 "
                       f"excess {med_excess:.3f} over seed {seed_b:.3f} "
                       f"> calibrated {excess_threshold:.3f}")
    if panel_reject_rate > 0.5:
        reasons.append(f"majority panels boundary-rejected: "
                       f"{panel_reject_rate:.2f} > 0.5")
    return {"accepted": not reasons, "reasons": reasons,
            "median_boundary16_excess": round(med_excess, 4),
            "seed_boundary16": round(seed_b, 4)}
