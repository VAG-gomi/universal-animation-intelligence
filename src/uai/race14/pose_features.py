"""Race14 arm A: semantic pose features from ACTUAL MediaPipe Pose landmarks.

Features per frame (fixed pre-scoring, docs/RACE14_PROTOCOL.md):
  named joint angles / pi, torso-normalized relative joint positions,
  and the per-frame velocity (first difference) of both blocks.
Missing detections are linearly interpolated (rate + max gap reported by
caller); clips <50% detection are excluded from scoring by caller (B2).
No own-demo data: inputs are avatar loop frames + PD animation frames only.
"""
import math
import numpy as np

# MediaPipe Pose 33-landmark indices
NOSE, L_EAR, R_EAR = 0, 7, 8
L_SH, R_SH, L_EL, R_EL, L_WR, R_WR = 11, 12, 13, 14, 15, 16
L_HIP, R_HIP, L_KNEE, R_KNEE, L_ANK, R_ANK = 23, 24, 25, 26, 27, 28
L_FOOT, R_FOOT = 31, 32

REL_JOINTS = [NOSE, L_SH, R_SH, L_EL, R_EL, L_WR, R_WR,
              L_HIP, R_HIP, L_KNEE, R_KNEE, L_ANK, R_ANK]
REL_NAMES = ['nose', 'l_shoulder', 'r_shoulder', 'l_elbow', 'r_elbow',
             'l_wrist', 'r_wrist', 'l_hip', 'r_hip', 'l_knee', 'r_knee',
             'l_ankle', 'r_ankle']
ANGLE_NAMES = ['l_elbow', 'r_elbow', 'l_knee', 'r_knee',
               'l_shoulder', 'r_shoulder', 'l_hip', 'r_hip',
               'l_ankle', 'r_ankle', 'torso_lean', 'head_tilt']
FEATURE_NAMES = (ANGLE_NAMES
                 + [f'{n}_{ax}' for n in REL_NAMES for ax in ('x', 'y')])
FEATURE_NAMES = FEATURE_NAMES + [f'vel_{n}' for n in FEATURE_NAMES]
CORE_VIS = [L_SH, R_SH, L_EL, R_EL, L_HIP, R_HIP, L_KNEE, R_KNEE]


def _angle(a, b, c):
    """Angle at b between a-b and c-b, in [0, pi]."""
    v1, v2 = a - b, c - b
    n = np.linalg.norm(v1) * np.linalg.norm(v2)
    if n < 1e-9:
        return 0.0
    return float(math.acos(np.clip(np.dot(v1, v2) / n, -1.0, 1.0)))


def frame_features(lm):
    """lm: (33,2) image-normalized landmarks -> (76,) semantic features
    without velocity block (38,); velocity appended by series_features."""
    sh_mid = (lm[L_SH] + lm[R_SH]) / 2
    hip_mid = (lm[L_HIP] + lm[R_HIP]) / 2
    torso = np.linalg.norm(sh_mid - hip_mid) + 1e-9
    ear_mid = (lm[L_EAR] + lm[R_EAR]) / 2
    up = np.array([0.0, -1.0])  # image y grows downward
    angles = [
        _angle(lm[L_SH], lm[L_EL], lm[L_WR]),
        _angle(lm[R_SH], lm[R_EL], lm[R_WR]),
        _angle(lm[L_HIP], lm[L_KNEE], lm[L_ANK]),
        _angle(lm[R_HIP], lm[R_KNEE], lm[R_ANK]),
        _angle(lm[L_HIP], lm[L_SH], lm[L_EL]),
        _angle(lm[R_HIP], lm[R_SH], lm[R_EL]),
        _angle(lm[L_SH], lm[L_HIP], lm[L_KNEE]),
        _angle(lm[R_SH], lm[R_HIP], lm[R_KNEE]),
        _angle(lm[L_KNEE], lm[L_ANK], lm[L_FOOT]),
        _angle(lm[R_KNEE], lm[R_ANK], lm[R_FOOT]),
        _angle(sh_mid + up, hip_mid, sh_mid),          # torso vs vertical
        _angle(lm[NOSE], ear_mid, sh_mid),             # head vs neck line
    ]
    rel = (lm[REL_JOINTS] - hip_mid) / torso           # torso-normalized
    return np.concatenate([np.array(angles) / math.pi, rel.ravel()])


def series_features(landmarks):
    """landmarks: list of (33,2) arrays or None per frame.
    Returns (X (T,76) or None, detection_rate, max_gap, n_detected).
    X is None when nothing was detected."""
    T = len(landmarks)
    det = [i for i, lm in enumerate(landmarks) if lm is not None]
    rate = len(det) / T if T else 0.0
    if not det:
        return None, rate, T, 0
    gaps = [det[0], T - 1 - det[-1]] + [b - a - 1 for a, b in zip(det, det[1:])]
    base = np.full((T, len(ANGLE_NAMES) + 2 * len(REL_JOINTS)), np.nan)
    for i in det:
        base[i] = frame_features(landmarks[i])
    t = np.arange(T)
    for j in range(base.shape[1]):                     # linear interp gaps
        base[:, j] = np.interp(t, det, base[det, j])
    vel = np.vstack([np.zeros((1, base.shape[1])), np.diff(base, axis=0)])
    return np.hstack([base, vel]), rate, int(max(gaps)), len(det)


def detect_landmarks(images_rgb, model_path):
    """Run MediaPipe PoseLandmarker (IMAGE mode, default thresholds,
    num_poses=1) on a list of HxWx3 uint8 RGB arrays.
    Returns (landmarks list of (33,2)|None, mean core visibility|None,
    fraction of core landmarks outside the [0,1]^2 frame among detected
    frames|None) — diagnostic: detection can be extrapolation below a
    bust crop, which is not observed pose."""
    import mediapipe as mp
    opts = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=model_path),
        running_mode=mp.tasks.vision.RunningMode.IMAGE, num_poses=1)
    landmarks, vis, oof = [], [], []
    with mp.tasks.vision.PoseLandmarker.create_from_options(opts) as lmkr:
        for img in images_rgb:
            res = lmkr.detect(mp.Image(image_format=mp.ImageFormat.SRGB,
                                       data=np.ascontiguousarray(img)))
            if res.pose_landmarks:
                pose = res.pose_landmarks[0]
                landmarks.append(np.array([[p.x, p.y] for p in pose], float))
                vis.append(float(np.mean([pose[i].visibility
                                           for i in CORE_VIS])))
                core = landmarks[-1][CORE_VIS]
                oof.append(float(np.mean(np.any((core < 0) | (core > 1),
                                                 axis=1))))
            else:
                landmarks.append(None)
    return (landmarks, (float(np.mean(vis)) if vis else None),
            (float(np.mean(oof)) if oof else None))
