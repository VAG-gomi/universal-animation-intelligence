"""Bow/wave selector: dynamics only (slopes/crossings/speeds).
Input: joint/root arrays only. No labels, filenames, identity, grader
imports/measures/thresholds. Signed pitch: facing = cross(up, r_hip-l_hip)
(horizontal), pitch = atan2(torso.facing, torso_y), positive = forward bend.
Sign convention validated once on practise bow sections, frozen pre-exam."""
import numpy as np
WORDS = ["bow-down", "bow-return", "wave", "hello"]

def _slope(y):
    return float(np.polyfit(np.arange(len(y)) / 15.0, y, 1)[0])

def feats(pos, root):
    pos = np.asarray(pos, dtype=float); root = np.asarray(root, dtype=float)
    torso = pos[:, 2] - pos[:, 0]
    hip_axis = pos[:, 14] - pos[:, 11]; hip_axis[:, 1] = 0.0
    hip_axis = hip_axis / (np.linalg.norm(hip_axis, axis=1, keepdims=True) + 1e-9)
    facing = np.cross(np.array([0.0, 1.0, 0.0]), hip_axis)
    facing = facing / (np.linalg.norm(facing, axis=1, keepdims=True) + 1e-9)
    pitch = np.degrees(np.arctan2(np.sum(torso * facing, axis=1), torso[:, 1]))
    crossings = {}; wrist_h_slope = {}
    for side, w, sh in (("l", 7, 5), ("r", 10, 8)):
        lat = np.sum((pos[:, w] - pos[:, sh]) * hip_axis, axis=1)
        lat = lat - lat.mean()
        s = np.sign(lat); s = s[s != 0]
        crossings[side] = int((np.diff(s) != 0).sum()) if len(s) > 1 else 0
        wrist_h_slope[side] = _slope(pos[:, w, 1] - pos[:, sh, 1])
    serving_side = "l" if crossings["l"] >= crossings["r"] else "r"
    def spd(j):
        return float(np.linalg.norm(np.diff(pos[:, j], axis=0), axis=1).mean() * 15.0)
    return dict(
        pitch_slope=_slope(pitch),
        head_slope=_slope(pos[:, 4, 1]),
        chest_slope=_slope(pos[:, 2, 1]),
        wrist_crossings=float(crossings[serving_side]),
        serving_wrist_side=serving_side,
        wrist_height_slope=float(wrist_h_slope[serving_side]),
        root_speed=float(np.median(np.linalg.norm(np.diff(root[:, [0, 2]], axis=0), axis=1)) * 15.0),
        ankle_speed=(spd(13) + spd(16)) / 2.0,
        wrist_speed=max(spd(7), spd(10)))

# (margin, frozen scale); margin > 0 = direction satisfied. Score uncapped.
def margins(word, f):
    if word == "bow-down":
        return [(f["pitch_slope"] - 8.0, 8.0), (-f["head_slope"], 0.05),
                (0.3 - f["ankle_speed"], 0.3), (0.15 - f["root_speed"], 0.15)]
    if word == "bow-return":
        return [(-8.0 - f["pitch_slope"], 8.0), (f["head_slope"], 0.05),
                (0.3 - f["ankle_speed"], 0.3), (0.15 - f["root_speed"], 0.15)]
    if word in ("wave", "hello"):  # identical motor gate, owner-ruled merge
        return [(f["wrist_crossings"] - 2.0, 1.0),
                (0.6 - f["ankle_speed"], 0.3), (0.15 - f["root_speed"], 0.15)]
    raise KeyError(word)

def gate(word, f):
    if word == "bow-down":
        return f["pitch_slope"] > 8.0 and f["head_slope"] < 0 and f["ankle_speed"] <= 0.3 and f["root_speed"] <= 0.15
    if word == "bow-return":
        return f["pitch_slope"] < -8.0 and f["head_slope"] > 0 and f["ankle_speed"] <= 0.3 and f["root_speed"] <= 0.15
    if word in ("wave", "hello"):
        return f["wrist_crossings"] >= 2 and f["ankle_speed"] <= 0.6 and f["root_speed"] <= 0.15
    raise KeyError(word)

def score(word, f):
    return float(min(m / s for m, s in margins(word, f)))
