"""Race14 arm C: evaluator vs ACTUAL motion grammar only.

Grammar statistics (spacing / hold / anticipation / overshoot /
secondary lag / smoothness / speed autocorrelation) are computed from
actual data only:
  - CMU BVH mocap (data/external/cmu, FK via uai.real_motion.bvh),
    3 s windows at effective 60 fps (stride 2 from 120 fps);
  - avatar S_t region-centroid series (examples/race11, actual
    animation; bound: region centroids, NOT joints), 3 s windows;
  - race13 results.json priors cited (hold_frac / vel_scale), not
    rescored as new data.
Own tool/demo output (race8/9/10) is never used. Simulator acts are
scored against the pooled actual grammar distribution (robust z to
median/IQR) and against shuffled + perturbed negative controls.
Bar B8: mean true-act score > mean shuffled-control score.
No likeness/pro/general claim.
"""
from __future__ import annotations
import glob
import json
import math
import os
import numpy as np

FEATURES = ['spacing_cv', 'hold_frac', 'log_jerk_ratio', 'speed_autocorr1',
            'anticipation_ratio', 'overshoot_ratio', 'secondary_lag_s']
CMU_JOINTS = ['Hips', 'Head', 'LeftHand', 'RightHand', 'LeftFoot',
              'RightFoot']
WINDOW_S = 3.0


def _series_features(X, secondary, fps):
    """Grammar features of one trajectory window.
    X: (T,D) primary points flattened per frame; secondary: (T,) or (T,D)
    distal series for lag. All features scale-normalised."""
    X = np.asarray(X, float)
    if len(X) < 12:
        return None
    d = np.diff(X, axis=0)
    speed = np.linalg.norm(d, axis=1)
    if speed.max() < 1e-12:
        return None
    p90 = np.percentile(speed, 90)
    hold = float(np.mean(speed < 0.10 * p90)) if p90 > 0 else 1.0
    spacing_cv = float(speed.std() / (speed.mean() + 1e-12))
    accel = np.diff(d, axis=0)
    jerk_ratio = float(np.linalg.norm(accel, axis=1).mean()
                       / (speed.mean() + 1e-12))
    if speed.std() > 1e-12:
        autocorr = float(np.corrcoef(speed[:-1], speed[1:])[0, 1])
    else:
        autocorr = 0.0
    # anticipation / overshoot on PC1 projection, start -> extremum axis
    Xc = X - X[0]
    # main direction: start to farthest point
    far = Xc[np.argmax(np.linalg.norm(Xc, axis=1))]
    if np.linalg.norm(far) < 1e-12:
        anticipation = overshoot = 0.0
    else:
        axis = far / np.linalg.norm(far)
        proj = Xc @ axis
        rng = proj.max() - proj.min() + 1e-12
        head = proj[:max(3, len(proj) // 5)]
        anticipation = float(max(0.0, -head.min()) / rng)
        # overshoot: excursion beyond the settled final value, as
        # fraction of range (peak before final quarter vs final value)
        final = proj[-max(3, len(proj) // 10):].mean()
        peak = proj[:3 * len(proj) // 4].max() if len(proj) >= 8 \
            else proj.max()
        overshoot = float(max(0.0, peak - final) / rng)
    # secondary lag: distal speed vs primary speed, lag in seconds
    S = np.asarray(secondary, float)
    if S.ndim == 1:
        s_speed = np.abs(np.diff(S))
    else:
        s_speed = np.linalg.norm(np.diff(S, axis=0), axis=1)
    max_lag = max(1, int(0.35 * fps))
    best_lag, best_r = 0, 0.0
    for lag in range(0, max_lag + 1):
        a = speed[:len(speed) - lag] if lag else speed
        b = s_speed[lag:lag + len(a)]
        if len(a) < 10 or a.std() < 1e-12 or b.std() < 1e-12:
            continue
        r = float(np.corrcoef(a, b)[0, 1])
        if abs(r) > abs(best_r):
            best_lag, best_r = lag, r
    return {'spacing_cv': spacing_cv, 'hold_frac': hold,
            'log_jerk_ratio': math.log(jerk_ratio + 1e-9),
            'speed_autocorr1': autocorr,
            'anticipation_ratio': anticipation,
            'overshoot_ratio': overshoot,
            'secondary_lag_s': best_lag / fps,
            'secondary_lag_r': round(best_r, 3)}


def cmu_grammar(root):
    """Grammar windows from actual CMU mocap. Returns (rows, manifest)."""
    from uai.real_motion.bvh import parse_bvh, extract_positions
    rows, manifest = [], []
    for path in sorted(glob.glob(os.path.join(root, 'data/external/cmu/*.bvh'))):
        bvh = parse_bvh(open(path).read())
        stride = 2                       # 120 -> 60 fps
        idx = list(range(0, bvh.frames.shape[0], stride))
        P = extract_positions(bvh, CMU_JOINTS, idx)   # (T,J,3) file units
        scale = float(np.mean(P[:, 0, 1]))            # mean hip height
        P = P / max(scale, 1e-9)
        fps = bvh.fps / stride
        win = int(WINDOW_S * fps)
        n_win = 0
        for s0 in range(0, len(P) - win + 1, win):
            W = P[s0:s0 + win]
            # primary: hips+head+feet; secondary: hands (distal)
            prim = W[:, [0, 1, 4, 5], :].reshape(win, -1)
            sec = W[:, [2, 3], :].reshape(win, -1)
            f = _series_features(prim, sec, fps)
            if f:
                rows.append(f); n_win += 1
        manifest.append({'clip': os.path.basename(path),
                         'frames': int(bvh.frames.shape[0]),
                         'fps': round(float(bvh.fps), 1),
                         'windows': n_win, 'provenance': 'actual_motion',
                         'source': 'CMU Mocap Database mocap.cs.cmu.edu '
                                   'NSF EIA-0196217 (local, not '
                                   'redistributed)'})
    return rows, manifest


def avatar_grammar(root):
    """Grammar windows from avatar S_t region centroids (actual animation).
    Bound: fg/region centroids are shape-region summaries, not joints."""
    rows, manifest = [], []
    for path in sorted(glob.glob(os.path.join(
            root, 'examples/race11/S_t_*.json'))):
        d = json.load(open(path)); fps = float(d.get('fps', 24))
        frames = d['frames']
        pts = []
        for fr in frames:
            reg = fr['regions']
            row = list(fr['fg_centroid'])
            for name in ('hair', 'cardigan', 'skirt', 'skin'):
                row += list(reg[name]['centroid']) if name in reg \
                    else list(fr['fg_centroid'])
            pts.append(row)
        P = np.array(pts, float)
        h = float(np.mean([fr['bbox'][3] - fr['bbox'][1] for fr in frames]))
        P = P / max(h, 1e-9)
        win = int(WINDOW_S * fps)
        n_win = 0
        for s0 in range(0, len(P) - win + 1, win):
            W = P[s0:s0 + win]
            prim = W[:, [0, 1, 4, 5, 8, 9]]       # fg, cardigan, skin
            sec = W[:, [2, 3]]                    # hair (secondary)
            f = _series_features(prim, sec, fps)
            if f:
                rows.append(f); n_win += 1
        manifest.append({'clip': d['clip'], 'frames': len(frames),
                         'fps': fps, 'windows': n_win,
                         'provenance': 'actual_animation',
                         'source': 'avatar loop S_t region centroids '
                                   '(examples/race11)'})
    return rows, manifest


def grammar_stats(rows):
    stats = {}
    for k in FEATURES:
        v = np.array([r[k] for r in rows], float)
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        stats[k] = {'median': round(float(med), 4),
                    'q1': round(float(q1), 4), 'q3': round(float(q3), 4),
                    'iqr': round(float(q3 - q1), 4),
                    'mean': round(float(v.mean()), 4),
                    'std': round(float(v.std()), 4), 'n': int(len(v))}
    return stats


def score_features(feat, stats):
    """Negative mean clipped robust |z| vs actual grammar. Higher=closer."""
    zs = {}
    for k in FEATURES:
        iqr = max(stats[k]['iqr'], 1e-6)
        z = abs(feat[k] - stats[k]['median']) / (iqr / 1.349)
        zs[k] = round(float(min(z, 8.0)), 3)
    return round(float(-np.mean(list(zs.values()))), 4), zs


def act_trajectory(states, act):
    """Primary joint trajectory + secondary (hair) for one sim act."""
    rows = [s for s in states if s['act'] == act]
    names = ['pelvis', 'torso', 'head', 'wrist_l', 'wrist_r',
             'ankle_l', 'ankle_r']
    X = np.array([[c for j in names for c in s['joints'][j]] for s in rows])
    sec = np.array([s['secondary']['hair_angle'] for s in rows])
    return X, sec, 60.0


def evaluate(states, root, seed=14):
    cmu_rows, cmu_manifest = cmu_grammar(root)
    av_rows, av_manifest = avatar_grammar(root)
    pooled = cmu_rows + av_rows
    stats = grammar_stats(pooled)
    race13 = json.load(open(os.path.join(
        root, 'examples/race13/results.json')))
    prior = race13.get('prior', {})
    rng = np.random.default_rng(seed)
    acts = {}
    for act in ('hears', 'wave', 'bow', 'walk', 'reach'):
        X, sec, fps = act_trajectory(states, act)
        feat = _series_features(X, sec, fps)
        score, zs = score_features(feat, stats)
        controls = {}
        # shuffled: frame permutation (destroys order/spacing/lag)
        sh_scores = []
        for _ in range(20):
            perm = rng.permutation(len(X))
            f = _series_features(X[perm], sec[perm], fps)
            sh_scores.append(score_features(f, stats)[0])
        controls['shuffled'] = {'mean': round(float(np.mean(sh_scores)), 4),
                                'std': round(float(np.std(sh_scores)), 4),
                                'n': len(sh_scores)}
        # perturbed: time-reversed (grammar largely preserved, honest)
        f = _series_features(X[::-1], sec[::-1], fps)
        controls['reversed'] = {'score': score_features(f, stats)[0]}
        # perturbed: constant-spacing resample (linear time warp to
        # uniform arc-length spacing)
        d = np.linalg.norm(np.diff(X, axis=0), axis=1)
        arc = np.concatenate([[0], np.cumsum(d)])
        if arc[-1] > 1e-12:
            tgt = np.linspace(0, arc[-1], len(X))
            Xc = np.stack([np.interp(tgt, arc, X[:, j])
                           for j in range(X.shape[1])], axis=1)
            secc = np.interp(tgt, arc, sec)
            f = _series_features(Xc, secc, fps)
            controls['constant_spacing'] = {
                'score': score_features(f, stats)[0]}
        # perturbed: additive noise at 30% of per-frame step scale
        noise = rng.normal(0, 0.3 * (np.std(np.diff(X, axis=0)) + 1e-9),
                           X.shape)
        f = _series_features(X + noise, sec, fps)
        controls['noisy'] = {'score': score_features(f, stats)[0]}
        acts[act] = {'features': {k: round(float(feat[k]), 4)
                                  for k in FEATURES + ['secondary_lag_r']},
                     'score': score, 'feature_abs_z': zs,
                     'controls': controls,
                     'true_gt_shuffled_mean': bool(
                         score > controls['shuffled']['mean'])}
    true_mean = float(np.mean([a['score'] for a in acts.values()]))
    shuf_mean = float(np.mean([a['controls']['shuffled']['mean']
                               for a in acts.values()]))
    return {
        'grammar_sources': {
            'cmu': {'manifest': cmu_manifest, 'windows': len(cmu_rows),
                    'stats': grammar_stats(cmu_rows) if cmu_rows else {}},
            'avatar': {'manifest': av_manifest, 'windows': len(av_rows),
                       'stats': grammar_stats(av_rows) if av_rows else {}},
            'race13_prior_cited': prior,
            'own_demo_output_used': False,
            'window_s': WINDOW_S,
            'bound': 'avatar S_t = region centroids, not joints; CMU '
                     'windows are unlabelled mocap segments, not matched '
                     'gestures; grammar comparison is distributional, '
                     'not likeness/pro/general quality'},
        'pooled_grammar_stats': stats,
        'acts': acts,
        'true_mean_score': round(true_mean, 4),
        'shuffled_mean_score': round(shuf_mean, 4),
        'B8_true_gt_shuffled_mean': bool(true_mean > shuf_mean),
    }
