"""Newborn UAI core from zero. One core: PURPOSE, two consumers.

Consumer 1 author_purpose: word -> PurposePacket | Unknown.
Consumer 2 choose_chunk:   packet + recorded library -> Chunk | Unknown.
Servants: warp (hands, own pixels), identity report (never gate).
No predictors, no feedback gain, no organs deciding purpose.
"""
import numpy as np
from .contracts import (Chunk, ContractViolation, PurposePacket,
                        Unknown, ensures, requires)

# Words with no purpose-labelled recorded movement in library:
# abstain, never confident invention (kill criterion 7).
OUTSIDE_LIBRARY = {"dance", "jump", "hello", "bow",
                   "simple dance", "saying hello"}
REACH_WORDS = {"reach_up": (0.0, -1.0), "reach_down": (0.0, 1.0),
               "reach_left": (-1.0, 0.0), "reach_right": (1.0, 0.0)}
SAFE_WARP_PX = 24.0
END_TOL_PX = 6.0


def author_purpose(word, lead_part, magnitude_px=12.0,
                   timing_steps=16, confirmed_by_owner=False):
    """requires word confirmed; ensures packet frozen or Unknown."""
    w = word.strip().lower()
    if w in OUTSIDE_LIBRARY:
        return Unknown(f"'{w}' outside recorded library: "
                       "no purpose-labelled chunk can serve it")
    requires(w in REACH_WORDS, f"word '{w}' has no authored purpose")
    requires(confirmed_by_owner,
             "owner confirms packet meaning before generation")
    ux, uy = REACH_WORDS[w]
    pkt = PurposePacket(
        word=w, lead_part=int(lead_part),
        target_disp=(ux * magnitude_px, uy * magnitude_px),
        timing_steps=int(timing_steps),
        stop="lead part arrives at mark, then holds",
        wrongness="arrives at opposite mark, melts, or freezes",
        owner_test="blind: which mark was requested?",
        confirmed_by_owner=True)
    ensures(bool(pkt.packet_hash), "packet frozen before generation")
    return pkt


def choose_chunk(purpose, library, end_tol_px=END_TOL_PX,
                 lead_centroid=None, start_gate_px=64.0):
    """requires purpose packet + non-empty recorded library.
    ensures chosen chunk end serves target within tol, or Unknown.
    Cost: end error + small other-part motion (serving parts may
    follow; forbidden = wild other-part excursion)."""
    requires(isinstance(purpose, PurposePacket),
             "choose_chunk needs a PurposePacket, not Unknown")
    requires(len(library) > 0, "recorded library non-empty")
    target = np.array(purpose.target_disp)
    best, best_cost, best_err = None, np.inf, np.inf
    for ch in library:
        requires(isinstance(ch, Chunk), "library holds recorded chunks")
        if ch.path.shape[0] != purpose.timing_steps:
            continue
        if ch.max_disp > SAFE_WARP_PX:
            continue  # warp contract eligibility, never violate
        if lead_centroid is not None and ch.part_centroids is not None:
            # M5 start-state gate: same screen region, declared
            if np.linalg.norm(ch.part_centroids[purpose.lead_part]
                              - np.array(lead_centroid)) > start_gate_px:
                continue
        end = ch.end_disp[purpose.lead_part]
        err = float(np.linalg.norm(end - target))
        other = np.delete(ch.end_disp, purpose.lead_part, axis=0)
        other_motion = float(np.linalg.norm(other, axis=1).mean()) \
            if len(other) else 0.0
        cost = err + 0.10 * other_motion
        if cost < best_cost:
            best, best_cost, best_err = ch, cost, err
    if best is None or best_err > end_tol_px:
        return Unknown(
            f"no recorded chunk reaches mark within {end_tol_px}px "
            f"(best end error {best_err:.2f}px): abstain")
    ensures(np.linalg.norm(
        best.end_disp[purpose.lead_part] - target) <= end_tol_px,
        "chosen chunk end serves purpose target")
    return best


def warp_servant(seed, lab, fg, chunk):
    """Hands only: warp her own pixels by chunk part paths.
    requires safe range; ensures own-pixel remap; identity is
    reported, never gated (no raise on identity, by contract)."""
    requires(isinstance(chunk, Chunk), "warp needs a recorded chunk")
    requires(chunk.max_disp <= SAFE_WARP_PX,
             f"chunk within safe warp range {SAFE_WARP_PX}px")
    requires(seed.shape == (480, 480, 3), "seed panel 480x480")
    import cv2
    G = 15
    frames = []
    for t in range(chunk.path.shape[0]):
        flow = np.zeros((G * G, 2))
        flow[fg] = chunk.path[t][lab[fg]]
        pf = cv2.resize(flow.reshape(G, G, 2).astype(np.float32),
                        (480, 480), interpolation=cv2.INTER_LINEAR)
        xs, ys = np.meshgrid(np.arange(480, dtype=np.float32),
                             np.arange(480, dtype=np.float32))
        frames.append(cv2.remap(
            seed, xs - pf[:, :, 0], ys - pf[:, :, 1],
            cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    frames = np.stack(frames)
    ensures(frames.shape[1:] == seed.shape, "frames keep seed shape")
    report = {  # observer only; never gates construction
        "identity_gate_applied": False,
        "warp_mae_vs_seed": float(
            np.abs(frames.astype(np.float32)
                   - seed.astype(np.float32)).mean()),
        "max_disp_px": chunk.max_disp,
    }
    return frames, report


def measure_endpoint(seed, final, lab, fg, lead):
    """Independent endpoint measurer (verifier M1): optical flow
    seed->final pixels, median over lead-part cells. Never sees
    chunk, packet, or applied flow."""
    import cv2
    a = cv2.cvtColor(seed, cv2.COLOR_RGB2GRAY)
    b = cv2.cvtColor(final, cv2.COLOR_RGB2GRAY)
    flow = cv2.calcOpticalFlowFarneback(
        a, b, None, 0.5, 3, 21, 3, 5, 1.2, 0)
    cell = flow.reshape(15, 32, 15, 32, 2).mean((1, 3)).reshape(-1, 2)
    m = fg & (lab == lead)
    requires(m.any(), "lead part has cells to measure")
    return np.median(cell[m], axis=0)
