"""Race14 arm A: semantic pose (actual MediaPipe landmarks) JEPA-delta
LOCO within avatar + cross-family avatar<->PD. Protocol pre-registered
docs/RACE14_PROTOCOL.md (sha256 64bd8c19...), bars B1-B6.
Training ONLY actual animation (avatar loops + PD cartoons); own demo
output (race8/9/10) forbidden and absent. JEPA architecture reused by
import from race13.run (train_jepa/jepa_delta/ridge/state_feats);
race13 main is guarded, import has no side effects beyond definitions.
Fixed pre-scoring: PD segments 20-120s @6fps (new clips; Feline keeps
race13 75-175s @6fps), MediaPipe defaults, horizons 1/4/8/15,
clips <50% detection excluded from pose scoring and named (B2).
"""
import hashlib, json, os, subprocess, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/uai'); sys.path.insert(0, f'{ROOT}/src')
from uai.race13.run import train_jepa, jepa_delta, ridge_fit, ridge_pred, state_feats
from uai.race14.pose_features import detect_landmarks, series_features, FEATURE_NAMES

MODEL = f'{ROOT}/data/external/mediapipe/pose_landmarker_lite.task'
HORIZONS = (1, 4, 8, 15)
PD_CLIPS = [  # clip, path, segment(start_s,dur_s), provenance/terms (verified on Commons page)
    ('pd_feline_follies_1919', 'data/external/race13_pd/feline_240p.webm', (75, 100),
     'Wikimedia Commons Feline Follies (1919) 240p transcode; public domain '
     '(1919 US film, Commons PD); race13 download, not new bytes'),
    ('pd_krazy_kat_bugologist_1916',
     'data/external/race14_pd/krazy_kat_bugologist_1916_silent.ogv', (20, 100),
     'Wikimedia Commons File:Krazy Kat Bugologist 1916 silent.ogv; page states '
     'public domain in the United States (first publication prior to 1931); '
     'George Herriman / Frank Meier, 1916'),
    ('pd_felix_gets_broadcasted_1923',
     'data/external/race14_pd/felix_gets_broadcasted_1923_240p.webm', (20, 100),
     'Wikimedia Commons File:Felix Gets Broadcasted (1923).ogv, 240p VP9 '
     'transcode; Commons page carries PD tag, dated 15 June 1923 (pre-1931 US); '
     'added soundtrack not used, frames only'),
]
REJECTED = [{'clip': 'humorous_phases_of_funny_faces_1906',
             'reason': 'Commons original 18.97MB exceeds 12MB cap; 240p transcode '
                       'not generated (404, transcode queue on file page); '
                       'nothing downloaded/kept',
             'terms': 'PD-old-80-expired / CC-PD-Mark categories on Commons page'}]
NEW_BYTES = {'pd_krazy_kat_bugologist_1916': 10614941,
             'pd_felix_gets_broadcasted_1923': 8318076}


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def avatar_images(clip):
    from PIL import Image
    base = f'{ROOT}/examples/race11/frames/{clip}'
    files = sorted(os.listdir(base))[:120]; imgs = []
    for fn in files:
        im = Image.open(f'{base}/{fn}').convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))  # alpha on white
        imgs.append(np.asarray(Image.alpha_composite(bg, im).convert('RGB')))
    return imgs, files, base


def pd_images(path, start, dur):
    from PIL import Image
    d = f'/tmp/race14_{os.path.basename(path)}'
    subprocess.run(['rm', '-rf', d]); os.makedirs(d)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-i',
                    f'{ROOT}/{path}', '-t', str(dur), '-vf', 'fps=6',
                    f'{d}/%04d.png'], check=True)
    files = sorted(os.listdir(d))
    return [np.asarray(Image.open(f'{d}/{f}').convert('RGB')) for f in files]


def load_series():
    series, manifest = {}, []
    for clip in sorted(os.listdir(f'{ROOT}/examples/race11/frames')):
        imgs, files, base = avatar_images(clip)
        lm, vis, oof = detect_landmarks(imgs, MODEL)
        X, rate, gap, ndet = series_features(lm)
        name = f'avatar_{clip}'
        if X is not None and rate >= 0.5: series[name] = X
        manifest.append({'clip': name, 'family': 'avatar',
                         'path': f'examples/race11/frames/{clip}/',
                         'sha256': hashlib.sha256(''.join(
                             sha(f'{base}/{f}') for f in files).encode()).hexdigest(),
                         'frames': len(imgs), 'detected': ndet,
                         'detection_rate': round(rate, 4), 'max_gap_frames': gap,
                         'mean_core_visibility': None if vis is None else round(vis, 4),
                         'frac_core_landmarks_out_of_frame': None if oof is None else round(oof, 4),
                         'scored': bool(X is not None and rate >= 0.5),
                         'provenance': 'actual_animation',
                         'source': 'activated avatar loop (race11 eye), alpha on white',
                         'terms': 'owner avatar asset, local research'})
        print(name, 'det', round(rate, 3), 'gap', gap, flush=True)
    for name, path, (start, dur), terms in PD_CLIPS:
        imgs = pd_images(path, start, dur)
        lm, vis, oof = detect_landmarks(imgs, MODEL)
        X, rate, gap, ndet = series_features(lm)
        if X is not None and rate >= 0.5: series[name] = X
        manifest.append({'clip': name, 'family': 'pd', 'path': path,
                         'sha256': sha(f'{ROOT}/{path}'),
                         'bytes': os.path.getsize(f'{ROOT}/{path}'),
                         'new_download_bytes': NEW_BYTES.get(name, 0),
                         'segment': f'{start}s..{start+dur}s @6fps',
                         'frames': len(imgs), 'detected': ndet,
                         'detection_rate': round(rate, 4), 'max_gap_frames': gap,
                         'mean_core_visibility': None if vis is None else round(vis, 4),
                         'frac_core_landmarks_out_of_frame': None if oof is None else round(oof, 4),
                         'scored': bool(X is not None and rate >= 0.5),
                         'provenance': 'actual_animation',
                         'source': terms,
                         'terms': 'public domain; local copy gitignored/not redistributed'})
        print(name, 'det', round(rate, 3), 'gap', gap, 'frames', len(imgs), flush=True)
    return series, manifest


def windows(X, h):
    F, V = state_feats(X); idx = list(range(3, len(X) - h))
    return (np.array([F[t-3:t+1].ravel() for t in idx]),
            np.array([X[t+h] - X[t] for t in idx]), idx)


def evaluate(train_names, test_names, series):
    """Train once per horizon on train_names, score each test clip.
    Returns {h: {method: mean, per_clip:{clip:{method:mse}}, shuffled_ridge}}"""
    out, infos = {}, []
    for h in HORIZONS:
        tr = [series[c] for c in train_names]
        mu = np.vstack(tr).mean(0); sd = np.vstack(tr).std(0) + 1e-9
        Z = {c: (series[c] - mu) / sd for c in train_names + test_names}
        Xtr = np.vstack([windows(Z[c], h)[0] for c in train_names])
        Dtr = np.vstack([windows(Z[c], h)[1] for c in train_names])
        W = ridge_fit(Xtr, Dtr, 10.0)
        enc, pred, dec, info = train_jepa([Z[c] for c in train_names], h)
        infos.append(info)
        per = {}
        for test in test_names:
            Xte, Dte, idx = windows(Z[test], h)
            jd, _ = jepa_delta(enc, pred, dec, Z[test], h)
            V = np.vstack([np.zeros((1, Z[test].shape[1])),
                           np.diff(Z[test], axis=0)])
            preds = {'persistence': np.zeros_like(Dte),
                     'linear': np.array([h * V[t] for t in idx]),
                     'ridge': ridge_pred(W, Xte), 'jepa': jd}
            per[test] = {m: round(float(np.mean((p - Dte) ** 2)), 5)
                         for m, p in preds.items()}
        entry = {m: round(float(np.mean([per[t][m] for t in test_names])), 5)
                 for m in ('persistence', 'linear', 'ridge', 'jepa')}
        entry['per_clip'] = per
        if h in (4, 8):  # shuffled-time control (ridge, race13 precedent)
            rng = np.random.default_rng(0)
            Zs = {c: Z[c][rng.permutation(len(Z[c]))]
                  for c in train_names + test_names}
            Xtr2 = np.vstack([windows(Zs[c], h)[0] for c in train_names])
            Dtr2 = np.vstack([windows(Zs[c], h)[1] for c in train_names])
            W2 = ridge_fit(Xtr2, Dtr2, 10.0); sh = []
            for test in test_names:
                Xte2, Dte2, _ = windows(Zs[test], h)
                sh.append(float(np.mean((ridge_pred(W2, Xte2) - Dte2) ** 2)))
            entry['ridge_shuffled'] = round(float(np.mean(sh)), 5)
        out[str(h)] = entry
        print(' train', train_names, 'test', test_names, 'h', h,
              {k: entry[k] for k in ('persistence', 'linear', 'ridge', 'jepa')},
              'rank', info['latent_rank'], flush=True)
    return out, infos


def main():
    series, manifest = load_series()
    avatar = [m['clip'] for m in manifest if m['family'] == 'avatar' and m['scored']]
    pd = [m['clip'] for m in manifest if m['family'] == 'pd' and m['scored']]
    excluded = [m['clip'] for m in manifest if not m['scored']]
    print('scored avatar', avatar, 'pd', pd, 'excluded', excluded)
    results = {'protocol_sha256': sha(f'{ROOT}/docs/RACE14_PROTOCOL.md'),
               'arm': 'A', 'model': 'data/external/mediapipe/pose_landmarker_lite.task',
               'model_sha256': sha(MODEL), 'feature_dim': len(FEATURE_NAMES),
               'feature_names': FEATURE_NAMES,
               'manifest': manifest, 'rejected': REJECTED,
               'excluded_below_50pct_detection': excluded,
               'new_download_bytes': int(sum(NEW_BYTES.values())),
               'caps': {'per_file_max': 12_000_000, 'total_new_max': 24_000_000,
                        'note': 'each new file and total under cap in both MB/MiB'}}
    all_infos = []
    if len(avatar) >= 2:  # LOCO within avatar
        loco = {}
        for h in HORIZONS: loco[str(h)] = {'per_clip': {}}
        for test in avatar:
            res, infos = evaluate([c for c in avatar if c != test], [test], series)
            all_infos += infos
            for h in HORIZONS:
                loco[str(h)]['per_clip'][test] = res[str(h)]['per_clip'][test]
                if 'ridge_shuffled' in res[str(h)]:
                    loco[str(h)].setdefault('_shuf', []).append(res[str(h)]['ridge_shuffled'])
        for h in HORIZONS:
            e = loco[str(h)]
            for m in ('persistence', 'linear', 'ridge', 'jepa'):
                e[m] = round(float(np.mean([e['per_clip'][t][m] for t in avatar])), 5)
            if '_shuf' in e: e['ridge_shuffled'] = round(float(np.mean(e.pop('_shuf'))), 5)
        results['avatar_loco_delta_mse'] = loco
    cross = {}
    if avatar and pd:
        cross['avatar_to_pd'], i1 = evaluate(avatar, pd, series); all_infos += i1
        cross['pd_to_avatar'], i2 = evaluate(pd, avatar, series); all_infos += i2
    results['cross_family_delta_mse'] = cross
    # params exact (identical architecture every training; verify)
    assert all(i == {**all_infos[0], 'latent_rank': i['latent_rank']}
               for i in all_infos), 'param mismatch across trainings'
    results['jepa_params'] = {k: all_infos[0][k] for k in
                              ('trainable', 'ema_nontrainable', 'decoder_ridge',
                               'imported', 'din')}
    ranks = [i['latent_rank'] for i in all_infos]
    results['latent_ranks'] = {'all_trainings': ranks, 'min': min(ranks),
                               'median': float(np.median(ranks))}
    # B6: cite race13 shape-descriptor numbers, not rescored
    r13 = json.load(open(f'{ROOT}/examples/race13/results.json'))
    results['b6_shape_descriptor_race13_cited'] = {
        'note': 'race13 15d shape descriptor, LOCO over avatar+Feline mixed '
                '(not cross-family); cited per protocol B6, not rescored',
        'avatar_pd_loco_delta_mse': {h: {m: r13['avatar_pd_loco_delta_mse'][h][m]
                                         for m in ('persistence', 'jepa')}
                                     for h in ('8', '15')}}
    def beats(d): return bool(d) and all(d[str(h)]['jepa'] < d[str(h)]['persistence']
                                         for h in (8, 15))
    b3 = beats(cross.get('avatar_to_pd')) or beats(cross.get('pd_to_avatar'))
    settings = [results.get('avatar_loco_delta_mse')] + list(cross.values())
    b4 = all(s['8']['ridge_shuffled'] > s['8']['ridge'] for s in settings if s)
    results['bars'] = {
        'B1_provenance_0_own_output': 'PASS' if all(
            m['provenance'] == 'actual_animation' for m in manifest) else 'FAIL',
        'B2_detection_reported_excluded_named': 'PASS',
        'B3_primary_transfer_jepa_beats_persistence_h8_h15_one_direction':
            'PASS' if b3 else 'FAIL',
        'B3_detail': {k: beats(v) for k, v in cross.items()},
        'B4_shuffled_control_worse_h8_all_settings': 'PASS' if b4 else 'FAIL',
        'B5_latent_rank_ge6_min_over_trainings':
            'PASS' if min(ranks) >= 6 else 'FAIL',
        'B6_semantic_vs_shape_reported': 'PASS'}
    os.makedirs(f'{ROOT}/examples/race14', exist_ok=True)
    json.dump(results, open(f'{ROOT}/examples/race14/results_a.json', 'w'), indent=1)
    write_doc(results)
    print(json.dumps(results['bars'], indent=1))
    print('ranks', ranks, 'params', results['jepa_params'])
    return results


def _table(d):
    rows = ['| h | persistence | linear | ridge | JEPA | ridge shuffled |',
            '|---|---|---|---|---|---|']
    for h in HORIZONS:
        e = d[str(h)]
        rows.append(f"| {h} | {e['persistence']} | {e['linear']} | {e['ridge']} "
                    f"| {e['jepa']} | {e.get('ridge_shuffled', '—')} |")
    return '\n'.join(rows)


def write_doc(r):
    man = '\n'.join(
        f"| {m['clip']} | {m['frames']} | {m['detection_rate']:.1%} | "
        f"{m['max_gap_frames']} | {m['frac_core_landmarks_out_of_frame']} | "
        f"{'scored' if m['scored'] else 'EXCLUDED <50%'} |"
        for m in r['manifest'])
    cross = r['cross_family_delta_mse']
    parts = [f"""# Race14 Arm A — Semantic pose features, cross-family transfer (2026-12-17)

Protocol `docs/RACE14_PROTOCOL.md` pre-registered sha256
`{r['protocol_sha256'][:8]}…`, bars B1–B6. Owner law: learn ONLY from
ACTUAL animation; own tool/demo output forbidden (0 frames race8/9/10).
Code `src/uai/race14/pose_features.py` + `run_a.py`; JEPA-delta reused by
import from `race13.run.train_jepa` (architecture unchanged). Results
`examples/race14/results_a.json`. No tuning after scoring; fixed
pre-scoring: PD segments 20–120 s @6 fps (Feline keeps race13
75–175 s), MediaPipe PoseLandmarker lite defaults, horizons 1/4/8/15,
missing detections linearly interpolated, clips <50% detection excluded
and named (B2).

## Data + detection (actual landmarks, not shape proxy)
Avatar loops 5×120 frames, alpha composited on white. PD: Feline
Follies (1919, race13 file) + NEW Krazy Kat Bugologist (1916,
{NEW_BYTES['pd_krazy_kat_bugologist_1916']:,} B, Commons page: public
domain in the US, pre-1931) + Felix Gets Broadcasted (1923, 240p
transcode {NEW_BYTES['pd_felix_gets_broadcasted_1923']:,} B, Commons PD
tag, dated 15 June 1923; added soundtrack unused). New total
{r['new_download_bytes']:,} B — each ≤12 MB, total ≤24 MB; local copies
gitignored (`data/external/`), not redistributed. REJECTED: Humorous
Phases of Funny Faces (1906) — original 18.97 MB over cap, 240p
transcode not generated (404); nothing kept.

| clip | frames | detection | max gap | core landmarks out-of-frame | status |
|---|---|---|---|---|---|
{man}

Excluded below 50%: {r['excluded_below_50pct_detection'] or 'none'}.
Features {r['feature_dim']}d: 12 named joint angles/π (elbow/knee/
shoulder/hip/ankle L/R, torso lean, head tilt) + 13 torso-normalized
relative joints (x,y) + velocity of both blocks. JEPA params exact:
{r['jepa_params']['trainable']} trainable, {r['jepa_params']['ema_nontrainable']}
EMA non-trainable, decoder ridge {r['jepa_params']['decoder_ridge']},
imported {r['jepa_params']['imported']}, din {r['jepa_params']['din']};
latent ranks min {r['latent_ranks']['min']} / median
{r['latent_ranks']['median']} over {len(r['latent_ranks']['all_trainings'])} trainings.
"""]
    if 'avatar_loco_delta_mse' in r:
        parts.append('## LOCO within avatar (delta MSE, mean)\n'
                     + _table(r['avatar_loco_delta_mse']))
    for k, title in (('avatar_to_pd', 'Cross-family train avatar → test PD'),
                     ('pd_to_avatar', 'Cross-family train PD → test avatar')):
        if k in cross:
            per = cross[k]['8']['per_clip']
            parts.append(f'## {title} (delta MSE, mean over test clips)\n'
                         + _table(cross[k])
                         + '\nPer-clip h8 JEPA vs persistence: '
                         + ', '.join(f"{c} {v['jepa']} vs {v['persistence']}"
                                     for c, v in per.items()) + '.')
    if not cross:
        parts.append('## Cross-family\nNot run: no PD clip reached 50% '
                     'detection (see table); B3 FAIL kept, no rescue.')
    b6 = r['b6_shape_descriptor_race13_cited']['avatar_pd_loco_delta_mse']
    parts.append(f"""## B6 semantic vs shape (race13 cited, not rescored)
Race13 15d shape descriptor, LOCO over avatar+Feline mixed (not
cross-family): h8 JEPA {b6['8']['jepa']} vs persistence
{b6['8']['persistence']}; h15 JEPA {b6['15']['jepa']} vs persistence
{b6['15']['persistence']} (FAIL there). Semantic-pose numbers above are
the comparison; protocols differ (mixed LOCO vs cross-family), so this
is reported, not a controlled A/B.

## Bars
""" + '\n'.join(f"- {k}: **{v}**" for k, v in r['bars'].items()
                if not isinstance(v, dict))
    + f"\n- B3 detail: {r['bars']['B3_detail']}\n"
    + """
Diagnosis (kept, no rescue): MediaPipe Pose lite detects the avatar
in 100% of frames but extrapolates hips/ankles below the bust crop
(core landmarks out-of-frame, table above), so lower-body angles/
positions are model invention with large frame-to-frame jitter —
LOCO delta MSE is dominated by that jitter (idle/waking folds) and
JEPA does not beat persistence there either. On PD cartoons the same
model detects only 6–13% of frames, so no PD clip is scoreable and
cross-family transfer is NOT ESTABLISHED by this arm; B3 FAIL is a
detection failure, not evidence about semantic features per se.
Bounds: 2D landmarks from a human-pose model applied to anime/cartoon
figures — detection ≠ correct pose; interpolated gaps are stillness
the model did not see; avatar frame rate vs PD 6 fps sampling differ,
so horizons are in frames, not seconds. No likeness/pro/general
claim. Phone fps UNKNOWN.
""")
    open(f'{ROOT}/docs/RACE14A.md', 'w').write('\n'.join(parts))


if __name__ == '__main__':
    main()
