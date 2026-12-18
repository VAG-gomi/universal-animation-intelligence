"""Confidence-fear fix for UAI acting.

Diagnosis (creator polymath, 2026-12-18): the previous candidate was
better; the only problem was confidence got feared -- the model knew
direction but moved timidly. Root causes: MSE rewards freezing when
the future is multimodal, and the race33 confidence hold froze her
85-87% of frames.

Six fixes, implemented here as one organ:
1. No confidence hold. Confidence is an observer, never a gate.
2. Direction + magnitude loss. Freezing is punished separately, so
   committing beats staying still.
3. Winner-takes-all selector. Commit to one full future; never
   average futures into timid half-motion.
4. Spacing gate. Reject candidates moving below 0.7x real spacing,
   however safe their error looks.
5. Multi-step rollout loss. Train/evaluate on own predictions fed
   back, so confidence survives long acting.
6. Intention input. User direction removes the uncertainty that
   caused the fear; shuffled intention is the pure control.
"""
import numpy as np

SPACING_MIN = 0.7


def direction_magnitude_loss(pred_vel, true_vel):
    """Loss that removes the MSE freeze preference.

    Toy proof: future is left (-1) or right (+1), equally likely.
    MSE: freeze 1.000 < commit 2.000 (freeze wins, fear rewarded).
    This loss: freeze 3.000 > commit 2.000 (commit wins).
    """
    pred = np.asarray(pred_vel, dtype=float)
    true = np.asarray(true_vel, dtype=float)
    mse = np.mean((pred - true) ** 2)
    pred_mag = np.linalg.norm(pred.reshape(len(pred), -1), axis=1)
    true_mag = np.linalg.norm(true.reshape(len(true), -1), axis=1)
    magnitude = np.mean((pred_mag - true_mag) ** 2)
    return float(mse + 2.0 * magnitude)


def observe_confidence(candidates):
    """Confidence as observer only. Returns spread; never freezes."""
    arr = np.asarray(candidates, dtype=float)
    return {"spread": float(np.std(arr)), "hold": False}


def wta_select(candidates, intention=None):
    """Winner-takes-all: commit to the candidate closest to intention.

    Without intention, commit to the candidate with largest movement
    (bravery over timidity). Never averages candidates.
    """
    arr = np.asarray(candidates, dtype=float)
    if intention is not None:
        target = np.asarray(intention, dtype=float)
        dist = np.linalg.norm(arr.reshape(len(arr), -1) - target.reshape(-1), axis=1)
        return arr[int(np.argmin(dist))]
    mags = np.linalg.norm(arr.reshape(len(arr), -1), axis=1)
    return arr[int(np.argmax(mags))]


def spacing_ratio(pred_poses, true_poses):
    pred_v = np.diff(np.asarray(pred_poses, dtype=float), axis=0)
    true_v = np.diff(np.asarray(true_poses, dtype=float), axis=0)
    denom = np.linalg.norm(true_v.reshape(len(true_v), -1), axis=1).mean()
    if denom == 0:
        return 0.0
    return float(np.linalg.norm(pred_v.reshape(len(pred_v), -1), axis=1).mean() / denom)


def spacing_gate(pred_poses, true_poses, minimum=SPACING_MIN):
    """Reject timid candidates however safe their error looks."""
    ratio = spacing_ratio(pred_poses, true_poses)
    return {"spacing_ratio": ratio, "passed": bool(ratio >= minimum)}


def rollout_loss(step_fn, seed_poses, true_poses, intention=None):
    """Multi-step loss: feed own predictions back, score the rollout.

    step_fn(history_poses, intention) -> next pose.
    """
    poses = [np.asarray(p, dtype=float) for p in seed_poses]
    while len(poses) < len(true_poses):
        poses.append(np.asarray(step_fn(poses, intention), dtype=float))
    pred = np.array(poses[: len(true_poses)])
    true = np.asarray(true_poses, dtype=float)
    pred_vel = np.diff(pred, axis=0)
    true_vel = np.diff(true, axis=0)
    return {
        "loss": direction_magnitude_loss(pred_vel, true_vel),
        "spacing": spacing_gate(pred, true),
        "poses": pred,
    }
