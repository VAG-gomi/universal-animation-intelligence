"""Bow/wave grader: levels + packet fields only. No selector imports,
no slopes/derivatives/crossings/speeds/scores. Signed pitch level uses
facing = cross(up, r_hip-l_hip), positive = forward bend (own code)."""
import numpy as np
JOINTS = ['hips','spine','chest','neck','head','l_shoulder','l_elbow','l_wrist',
          'r_shoulder','r_elbow','r_wrist','l_hip','l_knee','l_ankle',
          'r_hip','r_knee','r_ankle']

def levels(pos, root, packet):
    pos = np.asarray(pos, dtype=float); root = np.asarray(root, dtype=float)
    first, last = slice(0, 5), slice(10, 15)
    med = lambda y, s: float(np.median(y[s]))
    torso = pos[:, 2] - pos[:, 0]
    hip_axis = pos[:, 14] - pos[:, 11]; hip_axis[:, 1] = 0.0
    hip_axis = hip_axis / (np.linalg.norm(hip_axis, axis=1, keepdims=True) + 1e-9)
    facing = np.cross(np.array([0.0, 1.0, 0.0]), hip_axis)
    facing = facing / (np.linalg.norm(facing, axis=1, keepdims=True) + 1e-9)
    pitch = np.degrees(np.arctan2(np.sum(torso * facing, axis=1), torso[:, 1]))
    wrist_level = {}; wrist_range = {}
    for side, w, sh in (("l", 7, 5), ("r", 10, 8)):
        wrist_level[side] = med(pos[:, w, 1] - pos[:, sh, 1], last)
        lat = np.sum((pos[:, w] - pos[:, sh]) * hip_axis, axis=1)
        wrist_range[side] = float(lat.max() - lat.min())
    serving_side = "l" if wrist_level["l"] >= wrist_level["r"] else "r"
    # packet serving/forbidden fields actually read (grep audit)
    serving = [JOINTS.index(j) for j in packet["serving"] if j in JOINTS]
    forbidden = [JOINTS.index(j) for j in packet["forbidden"] if j in JOINTS]
    exc = lambda js: float(np.mean([np.std(pos[:, j]) for j in js])) if js else 0.0
    ratio = exc(serving) / (exc(forbidden) + 1e-9) if forbidden else 1.0
    return dict(
        pitch_level_delta=med(pitch, last) - med(pitch, first),
        pitch_level_first=med(pitch, first), pitch_level_last=med(pitch, last),
        head_level_delta=med(pos[:, 4, 1], last) - med(pos[:, 4, 1], first),
        root_level_delta=float(np.median(np.linalg.norm(
            np.median(root[last][:, [0, 2]], axis=0) -
            np.median(root[first][:, [0, 2]], axis=0)))),
        wrist_level_last=float(wrist_level[serving_side]),
        wrist_serving_side=serving_side,
        wrist_lateral_range=float(wrist_range[serving_side]),
        serving_forbidden_ratio=float(ratio))

def check(word, pos, root, packet):
    L = levels(pos, root, packet)
    if word == "bow-down":
        ok = (L["pitch_level_delta"] >= 8 and L["head_level_delta"] < 0
              and L["pitch_level_last"] <= 80 and abs(L["root_level_delta"]) <= 0.06)
    elif word == "bow-return":
        ok = (L["pitch_level_delta"] <= -8 and L["head_level_delta"] > 0
              and L["pitch_level_first"] > L["pitch_level_last"]
              and abs(L["root_level_delta"]) <= 0.06)
    elif word in ("wave", "hello"):
        ok = (L["wrist_level_last"] > 0 and L["wrist_lateral_range"] >= 0.08
              and L["serving_forbidden_ratio"] >= 1)
    else:
        ok = False
    return bool(ok), {k: (round(float(v), 4) if isinstance(v, (int, float)) else v)
                      for k, v in L.items()}
