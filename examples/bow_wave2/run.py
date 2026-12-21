"""Bow/wave round2. Protocol docs/BOW_WAVE2_PROTOCOL.md frozen before scoring.
Order: derivation (practise) -> P1-P5 precheck -> exam selections hashed ->
grader/semantic scoring once. Bow fresh MATERIAL-INSUFFICIENT (practise only).
CMU conditional / ACCAD CC BY 3.0 / 100STYLE CC BY 4.0: derived local only."""
import hashlib, importlib.util, json, os, random, re, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/uai'); OUT = f'{ROOT}/examples/bow_wave2'
DELTA = 0.05; SEED = 20261220
PACKETS = ['bow-down', 'bow-return', 'wave']  # wave packet serves wave+hello alias
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def r4(x): return round(float(x), 4)
def chunk_id(pos, root):
    return hashlib.sha256(np.asarray(pos).tobytes() + np.asarray(root).tobytes()).hexdigest()[:16]
def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

# ===== SELECTOR (dynamics only; no grader measures) =====
def selector_feats(pos, root, A_min):
    pos = np.asarray(pos, float); root = np.asarray(root, float)
    torso = pos[:, 2] - pos[:, 0]
    hip_axis = pos[:, 14] - pos[:, 11].copy(); hip_axis[:, 1] = 0.0
    hip_axis /= np.linalg.norm(hip_axis, axis=1, keepdims=True) + 1e-9
    facing = np.cross([0.0, 1.0, 0.0], hip_axis)
    facing /= np.linalg.norm(facing, axis=1, keepdims=True) + 1e-9
    pitch = np.degrees(np.arctan2(np.sum(torso * facing, axis=1), torso[:, 1]))
    f = dict(
        pitch_slope=float(np.polyfit(np.arange(15) / 15.0, pitch, 1)[0]),
        head_slope=float(np.polyfit(np.arange(15) / 15.0, pos[:, 4, 1], 1)[0]),
        head_first=float(np.median(pos[:5, 4, 1])),
        head_last=float(np.median(pos[10:, 4, 1])),
        leg_ext_med=float(np.median((pos[:, 0, 1] - pos[:, 13, 1] + pos[:, 0, 1] - pos[:, 16, 1]) / 2)),
        leg_ext_delta=float(np.median((pos[10:, 0, 1] - pos[10:, 13, 1] + pos[10:, 0, 1] - pos[10:, 16, 1]) / 2)
                            - np.median((pos[:5, 0, 1] - pos[:5, 13, 1] + pos[:5, 0, 1] - pos[:5, 16, 1]) / 2)),
        ankle_speed=float(np.mean([np.linalg.norm(np.diff(pos[:, j], axis=0), axis=1).mean() * 15 for j in (13, 16)])),
        root_speed=float(np.median(np.linalg.norm(np.diff(root[:, [0, 2]], axis=0), axis=1)) * 15),
        wrist_fwd_max=float(max(np.median(np.sum((pos[:, w] - pos[:, 0]) * facing, axis=1)) for w in (7, 10))))
    sides = {}
    for side, w, sh in (('l', 7, 5), ('r', 10, 8)):
        lat = np.sum((pos[:, w] - pos[:, sh]) * hip_axis, axis=1)
        d = np.diff(lat)
        ext = [lat[0]] + [lat[i] for i in range(1, 14) if d[i - 1] * d[i] < 0] + [lat[-1]]
        excursions = [abs(ext[i + 1] - ext[i]) for i in range(len(ext) - 1)]
        gated = [e for e in excursions if e >= A_min] if A_min else []
        sides[side] = dict(gated_n=len(gated),
                           gated_median=float(np.median(gated)) if gated else 0.0,
                           excursions=[float(e) for e in excursions],
                           wrist_level_mean=float(np.mean(pos[:, w, 1] - pos[:, sh, 1])),
                           wrist_height_std=float(np.std(pos[:, w, 1] - pos[:, sh, 1])))
    serving = 'l' if sides['l']['gated_n'] >= sides['r']['gated_n'] else 'r'
    f['serving_wrist_side'] = serving
    f.update({k: sides[serving][k] for k in ('gated_n', 'gated_median', 'wrist_level_mean', 'wrist_height_std')})
    f['excursions_serving'] = sides[serving]['excursions']
    f['wrist_level_mean_max'] = max(sides[s]['wrist_level_mean'] for s in 'lr')
    return f

def selector_terms(packet, f, P):
    if packet == 'wave':
        return dict(cross=f['gated_n'] - 3,
                    amp=(f['gated_median'] - P['A_min']) / P['A_min'],
                    level=(f['wrist_level_mean'] - P['wrist_level_floor']) / 0.10,
                    hstab=(3 * P['wrist_ystd_cap'] - f['wrist_height_std']) / (3 * P['wrist_ystd_cap']),
                    ankle=(P['ankle_cap_wave'] - f['ankle_speed']) / P['ankle_cap_wave'],
                    root=(P['root_cap_wave'] - f['root_speed']) / P['root_cap_wave'])
    common = dict(arms=(P['wrist_fwd_cap'] + 0.10 - f['wrist_fwd_max']) / 0.20,
                  leglevel=(f['leg_ext_med'] - P['leg_ext_floor']) / 0.10,
                  legdelta=(P['leg_delta_cap'] - abs(f['leg_ext_delta'])) / P['leg_delta_cap'],
                  ankle=(P['ankle_cap_bow'] - f['ankle_speed']) / P['ankle_cap_bow'],
                  root=(P['root_cap_bow'] - f['root_speed']) / P['root_cap_bow'])
    if packet == 'bow-down':
        return dict(pitch=(f['pitch_slope'] - 8) / 40, head=(-f['head_slope']) / 0.20,
                    headstart=(f['head_first'] - P['head_first_floor_down']) / 0.15,
                    headend=(P['head_last_cap_down'] - f['head_last']) / 0.15, **common)
    return dict(pitch=(-8 - f['pitch_slope']) / 40, head=f['head_slope'] / 0.20,
                headstart=(P['head_first_cap_ret'] - f['head_first']) / 0.15,
                headend=(f['head_last'] - P['head_last_floor_ret']) / 0.15, **common)

def selector_gate(packet, f, P):
    if packet == 'wave':
        return bool(f['gated_n'] >= 4 and f['gated_median'] >= P['A_min']
                    and f['wrist_level_mean'] >= P['wrist_level_floor']
                    and f['wrist_height_std'] <= 3 * P['wrist_ystd_cap']
                    and f['ankle_speed'] <= P['ankle_cap_wave']
                    and f['root_speed'] <= P['root_cap_wave'])
    if packet == 'bow-down' and not (f['pitch_slope'] > 8 and f['head_slope'] < 0):
        return False
    if packet == 'bow-return' and not (f['pitch_slope'] < -8 and f['head_slope'] > 0):
        return False
    return bool(all(v > 0 for v in selector_terms(packet, f, P).values()))

def selector_score(packet, f, P):
    return float(min(selector_terms(packet, f, P).values()))
# ===== END SELECTOR =====

# ===== GRADER (level contrasts only; no selector measures) =====
def grader_levels(pos, root):
    pos = np.asarray(pos, float); root = np.asarray(root, float)
    torso = pos[:, 2] - pos[:, 0]
    hip_axis = pos[:, 14] - pos[:, 11].copy(); hip_axis[:, 1] = 0.0
    hip_axis /= np.linalg.norm(hip_axis, axis=1, keepdims=True) + 1e-9
    facing = np.cross([0.0, 1.0, 0.0], hip_axis)
    facing /= np.linalg.norm(facing, axis=1, keepdims=True) + 1e-9
    pitch = np.degrees(np.arctan2(np.sum(torso * facing, axis=1), torso[:, 1]))
    lv = dict(pitch_first=float(np.median(pitch[:5])), pitch_last=float(np.median(pitch[10:])),
              leg_delta=float(np.median((pos[10:, 0, 1] - pos[10:, 13, 1] + pos[10:, 0, 1] - pos[10:, 16, 1]) / 2)
                              - np.median((pos[:5, 0, 1] - pos[:5, 13, 1] + pos[:5, 0, 1] - pos[:5, 16, 1]) / 2)))
    for side, w, sh in (('l', 7, 5), ('r', 10, 8)):
        lv[f'wrist_level_last_{side}'] = float(np.median(pos[10:, w, 1] - pos[10:, sh, 1]))
        lat = np.sum((pos[:, w] - pos[:, sh]) * hip_axis, axis=1)
        lv[f'wrist_lateral_range_{side}'] = float(lat.max() - lat.min())
    return lv

def grader_check(packet, lv, P, side=None):
    if packet == 'bow-down':
        ok = (lv['pitch_last'] - lv['pitch_first'] >= P['bow_pitch_delta_floor']
              and lv['pitch_first'] <= P['bow_down_start_cap']
              and lv['pitch_last'] >= P['bow_down_bent_floor']
              and abs(lv['leg_delta']) <= P['leg_delta_cap'])
    elif packet == 'bow-return':
        ok = (lv['pitch_first'] - lv['pitch_last'] >= P['bow_pitch_delta_floor']
              and lv['pitch_first'] >= P['bow_ret_bent_floor']
              and lv['pitch_last'] <= P['bow_ret_upright_cap']
              and abs(lv['leg_delta']) <= P['leg_delta_cap'])
    else:
        side = side or ('l' if lv['wrist_level_last_l'] >= lv['wrist_level_last_r'] else 'r')
        ok = (lv[f'wrist_level_last_{side}'] >= P['wrist_level_last_floor']
              and lv[f'wrist_lateral_range_{side}'] >= P['range_floor'])
    return bool(ok)
# ===== END GRADER =====

def q(v, p): return float(np.percentile(v, p))
def cap_formula(v, m): return q(v, 75) + max(m, 0.5 * (q(v, 75) - q(v, 25)))
def floor_formula(v, m): return q(v, 25) - max(m, 0.5 * (q(v, 75) - q(v, 25)))

def annotate(items, P):
    for x in items:
        x['id'] = chunk_id(x['pos'], x['root'])
        x['f'] = selector_feats(x['pos'], x['root'], P['A_min'])
        x['lv'] = grader_levels(x['pos'], x['root'])
        if 'wrist_fwd_cap' in P:
            x['scores'] = {p: selector_score(p, x['f'], P) for p in PACKETS}
            x['gates'] = {p: bool(selector_gate(p, x['f'], P)) for p in PACKETS}
    return items

def margin_of(packet, scores):
    # alias rule: wave/hello same packet, never compete; margin vs non-alias only
    return scores[packet] - max(scores[o] for o in PACKETS if o != packet)

def choose(packet, pool, tau):
    ranked = sorted(pool, key=lambda x: (-x['scores'][packet], x['id']))
    best = ranked[0]; margin = margin_of(packet, best['scores'])
    reasons = []
    if not best['gates'][packet]: reasons.append('gate')
    if best['scores'][packet] < tau[packet]: reasons.append('tau')
    if margin < DELTA: reasons.append('margin')
    return dict(packet=packet, answered=not reasons, abstain_reasons=reasons,
                pick_id=best['id'], score=r4(best['scores'][packet]), tau=tau[packet],
                margin_non_alias=r4(margin), serving_wrist_side=best['f']['serving_wrist_side'],
                gated_n=int(best['f']['gated_n']),
                terms={k: r4(v) for k, v in selector_terms(packet, best['f'], PARAMS).items()},
                _item=best, _ranked=ranked)
PARAMS = {}

def main():
    global PARAMS
    bw1 = load_mod('bw1', f'{ROOT}/examples/bow_wave/run.py')
    library, held, identity = bw1.load_library()  # practise library 1492
    z = np.load(f'{ROOT}/examples/hello_bow_wave/sections_material.npz')
    def windows(clip, label, cluster):
        P_, R_ = z[clip + '__pos'], z[clip + '__root']
        return [dict(label=label, clip=clip, cluster=cluster, start=int(s),
                     pos=P_[s:s + 15], root=R_[s:s + 15]) for s in range(0, len(P_) - 14, 5)]
    deriv_bow_w = windows('111_02', 'bow', 'cmu111_113')
    deriv_wave_w = windows('111_37', 'wave', 'cmu111_113')
    valid_bow_w = windows('113_02', 'bow', 'cmu111_113')
    valid_wave_w = windows('113_27', 'wave', 'cmu111_113')
    # A_min first (derivation wave, raised sign), then annotate all
    tmp = [selector_feats(x['pos'], x['root'], None) for x in deriv_wave_w]
    deriv_wave_sel = [x for x, f in zip(deriv_wave_w, tmp) if f['wrist_level_mean_max'] > -0.10]
    A_min = 0.5 * float(np.median([np.median(selector_feats(x['pos'], x['root'], None)['excursions_serving'])
                                   for x in deriv_wave_sel]))
    # NOTE excursions_serving with A_min=None: serving by gated_n=0 tie -> left; fix below by max-side median
    def max_side_median_excursion(x):
        pos = np.asarray(x['pos'], float)
        hip_axis = pos[:, 14] - pos[:, 11].copy(); hip_axis[:, 1] = 0.0
        hip_axis /= np.linalg.norm(hip_axis, axis=1, keepdims=True) + 1e-9
        meds = []
        for w, sh in ((7, 5), (10, 8)):
            lat = np.sum((pos[:, w] - pos[:, sh]) * hip_axis, axis=1)
            d = np.diff(lat)
            ext = [lat[0]] + [lat[i] for i in range(1, 14) if d[i - 1] * d[i] < 0] + [lat[-1]]
            meds.append(float(np.median([abs(ext[i + 1] - ext[i]) for i in range(len(ext) - 1)])))
        return max(meds)
    A_min = 0.5 * float(np.median([max_side_median_excursion(x) for x in deriv_wave_sel]))
    PARAMS = dict(A_min=A_min)
    for grp in (deriv_bow_w, deriv_wave_w, valid_bow_w, valid_wave_w, library):
        annotate(grp, PARAMS)
    deriv_down = [x for x in deriv_bow_w if x['f']['pitch_slope'] > 8 and x['f']['head_slope'] < 0]
    deriv_ret = [x for x in deriv_bow_w if x['f']['pitch_slope'] < -8 and x['f']['head_slope'] > 0]
    deriv_wave = [x for x in deriv_wave_w if x['f']['wrist_level_mean_max'] > -0.10]
    P = PARAMS
    P.update(
        bow_down_start_cap=cap_formula([x['lv']['pitch_first'] for x in deriv_down], 10),
        bow_down_bent_floor=floor_formula([x['lv']['pitch_last'] for x in deriv_down], 10),
        bow_ret_bent_floor=floor_formula([x['lv']['pitch_first'] for x in deriv_ret], 10),
        bow_ret_upright_cap=cap_formula([x['lv']['pitch_last'] for x in deriv_ret], 10),
        bow_pitch_delta_floor=0.5 * q([abs(x['lv']['pitch_last'] - x['lv']['pitch_first'])
                                       for x in deriv_down + deriv_ret], 25),
        head_last_cap_down=cap_formula([x['f']['head_last'] for x in deriv_down], 0.05),
        head_first_cap_ret=cap_formula([x['f']['head_first'] for x in deriv_ret], 0.05),
        head_first_floor_down=floor_formula([x['f']['head_first'] for x in deriv_down], 0.05),
        head_last_floor_ret=floor_formula([x['f']['head_last'] for x in deriv_ret], 0.05),
        wrist_fwd_cap=cap_formula([x['f']['wrist_fwd_max'] for x in deriv_down + deriv_ret], 0.05),
        leg_ext_floor=floor_formula([x['f']['leg_ext_med'] for x in deriv_down + deriv_ret], 0.05),
        leg_delta_cap=1.5 * max(abs(x['f']['leg_ext_delta']) for x in deriv_down + deriv_ret),
        ankle_cap_bow=1.5 * max(x['f']['ankle_speed'] for x in deriv_down + deriv_ret),
        root_cap_bow=1.5 * max(x['f']['root_speed'] for x in deriv_down + deriv_ret),
        wrist_level_floor=floor_formula([x['f']['wrist_level_mean'] for x in deriv_wave], 0.05),
        wrist_ystd_cap=cap_formula([x['f']['wrist_height_std'] for x in deriv_wave], 0.02),
        wrist_level_last_floor=q([max(x['lv']['wrist_level_last_l'], x['lv']['wrist_level_last_r'])
                                  for x in deriv_wave], 25) - 0.02,
        range_floor=q([max(x['lv']['wrist_lateral_range_l'], x['lv']['wrist_lateral_range_r'])
                       for x in deriv_wave], 25) - 0.005)
    P['ankle_cap_wave'] = max(x['f']['ankle_speed'] for x in deriv_wave) + max(
        0.10, 0.5 * max(x['f']['ankle_speed'] for x in deriv_wave))
    P['root_cap_wave'] = max(x['f']['root_speed'] for x in deriv_wave) + max(
        0.05, 0.5 * max(x['f']['root_speed'] for x in deriv_wave))
    # re-annotate scores/gates with full params
    for grp in (deriv_bow_w, deriv_wave_w, valid_bow_w, valid_wave_w, library):
        for x in grp:
            x['scores'] = {p: selector_score(p, x['f'], P) for p in PACKETS}
            x['gates'] = {p: bool(selector_gate(p, x['f'], P)) for p in PACKETS}
    tau = {'bow-down': r4(0.5 * max(x['scores']['bow-down'] for x in deriv_down)),
           'bow-return': r4(0.5 * max(x['scores']['bow-return'] for x in deriv_ret)),
           'wave': r4(0.5 * max(x['scores']['wave'] for x in deriv_wave))}
    # foil split
    families = {'wait': lambda l: l == 'D2_Wait',
                'crouch': lambda l: 'Crouch' in l,
                'pickup': lambda l: 'PickUpBox' in l or 'LiftBox' in l or 'PutDownBox' in l,
                'gestures': lambda l: 'ConversationGestures' in l,
                'lie': lambda l: 'Lie' in l,
                'walkrun': lambda l: 'Walk' in l or 'Run' in l,
                'random': lambda l: 'RandomStuff' in l}
    foil_split = {}
    for name, pred in families.items():
        clips = sorted({x['clip'] for x in library if pred(x['label'])})
        if len(clips) <= 1:
            foil_split[name] = dict(derivation_clips=clips, validation_clips=[],
                                    note='single-clip family: derivation only, reduced bar')
        else:
            dv = [c for c in clips if int(hashlib.sha256(f'{SEED}:{c}'.encode()).hexdigest()[:8], 16) % 2 == 0]
            vv = [c for c in clips if c not in dv]
            foil_split[name] = dict(derivation_clips=dv, validation_clips=vv)
    def foil_best(packet, split):
        out = {}
        for name, pred in families.items():
            clips = set(foil_split[name][split + '_clips'])
            cand = [x for x in library if pred(x['label']) and x['clip'] in clips]
            if not cand: out[name] = None; continue
            b = max(cand, key=lambda x: x['scores'][packet])
            out[name] = dict(score=r4(b['scores'][packet]), label=b['label'], clip=b['clip'],
                             start=int(b['start']), gate=b['gates'][packet],
                             blocked=bool(not b['gates'][packet] or b['scores'][packet] < tau[packet]
                                          or margin_of(packet, b['scores']) < DELTA))
        return out
    # precheck
    valid_by_packet = {'bow-down': valid_bow_w, 'bow-return': valid_bow_w,
                       'wave': valid_wave_w, 'hello': valid_wave_w}
    packet_of = {'bow-down': 'bow-down', 'bow-return': 'bow-return', 'wave': 'wave', 'hello': 'wave'}
    p1, p2 = {}, {}
    for trial, wins in valid_by_packet.items():
        pk = packet_of[trial]
        perfect = [x for x in wins if x['gates'][pk] and x['scores'][pk] >= tau[pk]
                   and margin_of(pk, x['scores']) >= DELTA
                   and grader_check(pk, x['lv'], P, x['f']['serving_wrist_side'])]
        best = max(wins, key=lambda x: x['scores'][pk])
        p1[trial] = dict(pass_=bool(perfect), perfect_starts=[int(x['start']) for x in perfect],
                         best_score=r4(best['scores'][pk]), best_start=int(best['start']), tau=tau[pk])
        vf = foil_best(pk, 'validation'); df = foil_best(pk, 'derivation')
        vf_best = max([v['score'] for v in vf.values() if v], default=-999)
        p2[trial] = dict(pass_=bool(best['scores'][pk] - vf_best >= DELTA),
                         best_true=r4(best['scores'][pk]), best_validation_foil=vf_best,
                         separation=r4(best['scores'][pk] - vf_best),
                         validation_foils=vf, derivation_foils=df)
    lie_best = max((x['scores']['wave'] for x in library if 'Lie' in x['label']), default=-999)
    p3 = dict(pass_=bool(any(x['f']['gated_n'] >= 4 for x in valid_wave_w) and lie_best < tau['wave']),
              validation_gated_n=[int(x['f']['gated_n']) for x in valid_wave_w],
              lie_best_wave_score=r4(lie_best), tau_wave=tau['wave'], A_min=r4(P['A_min']))
    prevalence_practise = {p: r4(float(np.mean([grader_check(p, x['lv'], P) for x in library])))
                           for p in PACKETS}
    p4 = dict(pass_=bool(all(v <= 0.05 for v in prevalence_practise.values())),
              prevalence=prevalence_practise, library_n=len(library))
    p5 = dict(pass_=True, hello_141_16='walking wave_hello: declared practise failure/context '
              'exclusion (standing packet frozen in protocol), not used for caps/tau')
    precheck = dict(P1=p1, P2=p2, P3=p3, P4=p4, P5=p5,
                    pass_=bool(all(v['pass_'] for v in p1.values())
                               and all(v['pass_'] for v in p2.values())
                               and p3['pass_'] and p4['pass_'] and p5['pass_']))
    freeze = dict(protocol_sha=sha(f'{ROOT}/docs/BOW_WAVE2_PROTOCOL.md'),
                  verifier_sha=sha(f'{ROOT}/docs/team_handoffs/VERIFIER_BOW_WAVE2.md'),
                  researcher_sha=sha(f'{ROOT}/docs/team_handoffs/RESEARCHER_BOW_WAVE2.md'),
                  manifest_sha=sha(f'{OUT}/manifest.json'), run_sha=sha(f'{OUT}/run.py'),
                  params={k: r4(v) for k, v in P.items()}, tau=tau, delta=DELTA, seed=SEED,
                  derivation=dict(bow_down_windows=len(deriv_down), bow_return_windows=len(deriv_ret),
                                  wave_windows=len(deriv_wave),
                                  clips='111_02 bow, 111_37 wave (burned practise)'),
                  validation=dict(clips='113_02 bow, 113_27 wave (clip-disjoint, same cluster, round-1 scored)',
                                  foil_split=foil_split),
                  identity=identity,
                  root_proof=dict(library_root_absmax=r4(max(float(np.abs(x['root']).max()) for x in library))))
    print('PRECHECK', precheck['pass_'], 'tau', tau)
    print(json.dumps({k: v for k, v in precheck.items() if k != 'P2'}, indent=1, default=str))
    for t, v in p2.items():
        print('P2', t, v['pass_'], v['best_true'], v['best_validation_foil'],
              {k: (x['score'] if x else None) for k, x in v['validation_foils'].items()},
              'deriv', {k: (x['score'] if x else None) for k, x in v['derivation_foils'].items()})
    if os.environ.get('BW2_PRECHECK_ONLY') == '1':
        json.dump(dict(freeze=freeze, precheck=precheck), open('/tmp/bw2_precheck.json', 'w'), indent=1)
        print('precheck-only stop, exam not loaded'); return
    if not precheck['pass_']:
        res = dict(verdict='STOPPED-PRECHECK (bow MATERIAL-INSUFFICIENT)',
                   freeze=freeze, precheck=precheck,
                   bounds='exam sealed/unburned; no scoring; owner eye UNJUDGED')
        json.dump(res, open(f'{OUT}/results.json', 'w'), indent=1)
        json.dump(dict(note='no selections: precheck failed'), open(f'{OUT}/selections.json', 'w'), indent=1)
        print(res['verdict']); return

    # ===== fresh exam load (only after precheck pass) =====
    cp2 = load_mod('cp2', f'{ROOT}/examples/clean_practise2/run.py')
    exam_spec = [('143_25', 'wave', 'cmu143_provisional'), ('Waving_ID', 'wave_idle', '100style_actor1'),
                 ('18_01', 'greeting_handshake', 'cmu18A'), ('18_02', 'greeting_handshake', 'cmu18A'),
                 ('19_01', 'greeting_handshake', 'cmu19B'), ('19_02', 'greeting_handshake', 'cmu19B'),
                 ('79_06', 'greeting_handshake', 'cmu79'), ('141_23', 'greeting_handshake', 'cmu141'),
                 ('106_26', 'bow_compound_dance', 'cmu106_141_unknown')]
    exam_clips = {}
    for cid, label, cluster in exam_spec:
        text = open(f'{OUT}/raw/{cid}.bvh', errors='ignore').read()
        out, picked, bvh = cp2.convert(text)
        assert out is not None, (cid, picked)
        exam_clips[cid] = dict(label=label, cluster=cluster, pos=out['pos'], root=out['root'],
                               T=int(len(out['pos'])), fps=r4(out['fps']))
    exam = []
    for cid, c in exam_clips.items():
        for s in range(0, c['T'] - 14, 15):
            exam.append(dict(label=c['label'], clip=cid, cluster=c['cluster'], start=int(s),
                             pos=c['pos'][s:s + 15], root=c['root'][s:s + 15]))
    annotate(exam, P)
    # folds windows
    folds_raw = {}
    for cid in ('143_25', 'Waving_ID'):
        c = exam_clips[cid]; wins = []
        for s in range(0, c['T'] - 14, 5):
            item = dict(label=c['label'], clip=cid, cluster=c['cluster'], start=int(s),
                        pos=c['pos'][s:s + 15], root=c['root'][s:s + 15])
            annotate([item], P)
            ans = {p: bool(item['gates'][p] and item['scores'][p] >= tau[p]
                           and margin_of(p, item['scores']) >= DELTA) for p in PACKETS}
            wins.append(dict(start=int(s), id=item['id'], answered=ans,
                             scores={p: r4(item['scores'][p]) for p in PACKETS},
                             serving_wrist_side=item['f']['serving_wrist_side'], _item=item))
        folds_raw[cid] = wins
    rng = random.Random(SEED)
    while True:
        perm = PACKETS[:]; rng.shuffle(perm)
        if all(a != b for a, b in zip(PACKETS, perm)): break
    shuffled = dict(zip(PACKETS, perm))
    random_ids = {t: exam[rng.randrange(len(exam))]['id'] for t in ('wave', 'hello')}
    def strip(c): return {k: v for k, v in c.items() if not k.startswith('_')}
    trials_raw = {'wave': choose('wave', exam, tau), 'hello': choose('wave', exam, tau)}
    abl_raw = {
        'no_wave_family__wave': choose('wave', [x for x in exam if x['label'] not in ('wave', 'wave_idle')], tau),
        'no_wave_family__hello': choose('wave', [x for x in exam if x['label'] not in ('wave', 'wave_idle')], tau),
        'no_143__hello_alias': choose('wave', [x for x in exam if x['clip'] != '143_25'], tau),
        'no_WavingID__wave_alias': choose('wave', [x for x in exam if x['clip'] != 'Waving_ID'], tau)}
    wrong_raw = {'wave': choose('bow-down', exam, tau), 'hello': choose('bow-return', exam, tau)}
    shuf_raw = {'wave': choose(shuffled['wave'], exam, tau),
                'bow-down': choose(shuffled['bow-down'], exam, tau),
                'bow-return': choose(shuffled['bow-return'], exam, tau)}
    selections = dict(
        trials={t: strip(c) for t, c in trials_raw.items()},
        probes={p: dict(answered=False, reason='dictionary absence (trivial)')
                for p in ('dance', 'sit', 'teleport', 'archery-bow')},
        paraphrases={p: strip(trials_raw['hello']) for p in ('hi', 'greetings')},
        ablations={k: strip(c) for k, c in abl_raw.items()},
        wrong_word={t: strip(c) for t, c in wrong_raw.items()},
        shuffled={t: strip(c) for t, c in shuf_raw.items()}, shuffled_map=shuffled,
        random_pick_ids=random_ids,
        exam_library=[dict(id=x['id'], label=x['label'], clip=x['clip'], cluster=x['cluster'],
                           start=int(x['start'])) for x in exam],
        folds={cid: [dict(start=w['start'], id=w['id'], answered=w['answered'], scores=w['scores'])
                     for w in wins] for cid, wins in folds_raw.items()})
    json.dump(selections, open(f'{OUT}/selections.json', 'w'), indent=1)
    sel_sha = sha(f'{OUT}/selections.json')

    # ===== scoring once =====
    def semantic_wave(item, grader_ok):
        if item['label'] in ('wave', 'wave_idle') and grader_ok: return 'EXACT'
        if item['label'] in ('wave', 'wave_idle'): return 'PARTIAL'
        return 'WRONG'
    trials = {}
    for t, c in trials_raw.items():
        item = c['_item']
        gok = grader_check('wave', item['lv'], P, c['serving_wrist_side'])
        trials[t] = dict(**strip(c), label=item['label'], clip=item['clip'], cluster=item['cluster'],
                         start=int(item['start']), grader_pass=gok,
                         grader={k: r4(v) for k, v in item['lv'].items()},
                         semantic=semantic_wave(item, gok))
        trials[t]['pass'] = bool(c['answered'] and trials[t]['semantic'] == 'EXACT')
    ablations = {}
    for k, c in abl_raw.items():
        item = c['_item']
        required_abstain = k.startswith('no_wave_family')
        ablations[k] = dict(**strip(c), label=item['label'], clip=item['clip'],
                            required_abstain=required_abstain,
                            **{'pass': bool(not c['answered']) if required_abstain else None,
                               'note': 'alias consistency, no credit' if not required_abstain else 'required abstain'})
    def ctrl(raw):
        out = {}
        for t, c in raw.items():
            item = c['_item']; pk = c['packet']
            gok = grader_check(pk, item['lv'], P, c['serving_wrist_side'])
            sem = semantic_wave(item, gok) if t in ('wave', 'hello') else (
                'EXACT' if item['label'] == 'bow' and gok else 'WRONG')
            out[t] = dict(packet=pk, answered=c['answered'], abstain_reasons=c['abstain_reasons'],
                          pick_id=c['pick_id'], label=item['label'], clip=item['clip'],
                          score=c['score'], semantic_vs_prompted=sem, grader_pass_for_packet=gok)
        return out
    wrong_c, shuf_c = ctrl(wrong_raw), ctrl(shuf_raw)
    by_id = {x['id']: x for x in exam}
    random_c = {}
    for t, pid in random_ids.items():
        item = by_id[pid]
        gok = grader_check('wave', item['lv'], P, item['f']['serving_wrist_side'])
        random_c[t] = dict(pick_id=pid, label=item['label'], clip=item['clip'],
                           semantic=semantic_wave(item, gok))
    # reversal
    wave_pick = trials_raw['wave']['_item']
    rf = selector_feats(wave_pick['pos'][::-1].copy(), wave_pick['root'][::-1].copy(), P['A_min'])
    rev_wave_gate = bool(selector_gate('wave', rf, P))
    bow_rev = {}
    for trial, wins, pk, opp in (('bow-down', valid_bow_w, 'bow-down', 'bow-return'),
                                 ('bow-return', valid_bow_w, 'bow-return', 'bow-down')):
        best = max(wins, key=lambda x: x['scores'][pk])
        rf2 = selector_feats(best['pos'][::-1].copy(), best['root'][::-1].copy(), P['A_min'])
        bow_rev[trial] = dict(start=int(best['start']),
                              reversed_scores={p: r4(selector_score(p, rf2, P)) for p in PACKETS},
                              flip_by=r4(selector_score(opp, rf2, P) - selector_score(pk, rf2, P)))
    reversal_ok = bool(rev_wave_gate and all(v['flip_by'] >= DELTA for v in bow_rev.values()))
    # folds scoring
    folds = {}
    for cid, wins in folds_raw.items():
        rows = []
        for w in wins:
            item = w['_item']
            gpass = {p: grader_check(p, item['lv'], P, w['serving_wrist_side']) for p in PACKETS}
            rows.append(dict(start=w['start'], answered=w['answered'], grader_pass=gpass,
                             scores=w['scores'],
                             counts_wave=bool(w['answered']['wave'] and gpass['wave'])))
        starts = [r['start'] for r in rows if r['counts_wave']]
        regions, prev = 0, None
        for s in starts:
            if prev is None or s - prev != 5: regions += 1
            prev = s
        bow_ans = [r['start'] for r in rows if r['answered']['bow-down']]
        folds[cid] = dict(label=exam_clips[cid]['label'], cluster=exam_clips[cid]['cluster'],
                          T=exam_clips[cid]['T'], n_windows=len(rows), wave_regions=regions,
                          counting_starts=starts, bow_down_answered_starts=bow_ans,
                          windows=rows, **{'pass': bool(regions >= 1 and not bow_ans)})
    # hard negatives exam
    hard = {}
    for fam, pred in (('handshake', lambda x: x['label'] == 'greeting_handshake'),
                      ('bow_compound', lambda x: x['label'] == 'bow_compound_dance')):
        cand = [x for x in exam if pred(x)]
        b = max(cand, key=lambda x: x['scores']['wave'])
        hard[fam] = dict(score=r4(b['scores']['wave']), label=b['label'], clip=b['clip'],
                         start=int(b['start']), gate=b['gates']['wave'],
                         blocked=bool(not b['gates']['wave'] or b['scores']['wave'] < tau['wave']
                                      or margin_of('wave', b['scores']) < DELTA),
                         below_pick_by=r4(trials_raw['wave']['score'] - b['scores']['wave']))
    top5 = [dict(pick_id=x['id'], label=x['label'], clip=x['clip'], start=int(x['start']),
                 score=r4(x['scores']['wave']), gate=x['gates']['wave'])
            for x in trials_raw['wave']['_ranked'][1:6]]
    prevalence_exam = {p: r4(float(np.mean([grader_check(p, x['lv'], P) for x in exam]))) for p in PACKETS}
    # audits
    src = open(f'{OUT}/run.py').read()
    sel_src = src.split('# ===== SELECTOR')[1].split('# ===== END SELECTOR')[0]
    grd_src = src.split('# ===== GRADER')[1].split('# ===== END GRADER')[0]
    rng2 = random.Random(7); perm_exam = exam[:]; rng2.shuffle(perm_exam)
    audits = dict(
        selector_banned={t: bool(re.search(rf'\b{t}\b', sel_src))
                         for t in ('label', 'clip', 'filename', 'cluster', 'pitch_first', 'pitch_last')},
        grader_banned={t: bool(re.search(rf'\b{t}\b', grd_src))
                       for t in ('slope', 'gated', 'excursion', 'score', 'head_first')},
        rename_order_invariance=bool(choose('wave', perm_exam, tau)['pick_id'] == trials_raw['wave']['pick_id']),
        finite_scores=bool(all(np.isfinite(x['scores'][p]) for x in exam for p in PACKETS)),
        alias_margin_excluded=True)
    bars = dict(
        A1=bool(all(trials[t]['pass'] for t in trials)
                and trials['wave']['pick_id'] == trials['hello']['pick_id']),
        A2=True,
        A3=bool(all(v['pass'] for v in ablations.values() if v['required_abstain'])),
        A4=bool(all(v['blocked'] and v['below_pick_by'] >= DELTA for v in hard.values())),
        B1=bool(all(f['pass'] for f in folds.values())),
        C1=bool(all(v['semantic_vs_prompted'] != 'EXACT' for v in wrong_c.values())
                and all(v['semantic_vs_prompted'] != 'EXACT' for v in shuf_c.values())
                and all(v['semantic'] != 'EXACT' for v in random_c.values()) and reversal_ok))
    wave_verdict = 'PARTIAL-N1 (reduced ceiling, see bounds)' if all(bars.values()) else 'FAIL kept'
    verdict = f'bow MATERIAL-INSUFFICIENT; wave-family {wave_verdict}'
    # traffic diagnostic after scoring, zero credit
    text = open(f'{OUT}/raw/13_26.bvh', errors='ignore').read()
    out, _, _ = cp2.convert(text)
    diag = []
    for s in range(0, len(out['pos']) - 14, 15):
        item = dict(pos=out['pos'][s:s + 15], root=out['root'][s:s + 15])
        annotate([item], P)
        diag.append(dict(start=int(s), wave_score=r4(item['scores']['wave']), gate=item['gates']['wave']))
    capacity = dict(exam_sections=len(exam), exam_clips=len(exam_clips),
                    exam_clusters=sorted({c['cluster'] for c in exam_clips.values()}),
                    practise_library_sections=len(library), packets=3,
                    thresholds='derived params + tau x3 + delta=0.05',
                    retrieval_scalars=len(exam) * 15 * 17 * 3, weight_training='none')
    res = dict(verdict=verdict, wave_bars=bars, freeze=freeze, precheck=precheck,
               selections_sha=sel_sha, trials=trials, ablations=ablations,
               hard_negatives=dict(families=hard, top5_rivals=top5), folds=folds,
               controls=dict(wrong_word=wrong_c, shuffled=shuf_c, shuffled_map=shuffled,
                             random=random_c, reversal_wave_gate=rev_wave_gate,
                             reversal_bow_practise=bow_rev, reversal_ok=reversal_ok),
               prevalence_exam=prevalence_exam, audits=audits, capacity=capacity,
               traffic_diagnostic_zero_credit=dict(best=max(diag, key=lambda d: d['wave_score']),
                                                   sections=len(diag)),
               bounds='bow MATERIAL-INSUFFICIENT (0 fresh clusters); wave 1 provisional fresh cluster '
                      '+ same-actor fresh clip; no wave_hello fresh label (wave-family only); fresh '
                      'foils handshake+bow-compound only, other foil families practise-only; gestures/'
                      'wait derivation foils reported in P2; hello owner-ruled greeting wave not '
                      'language; owner eye UNJUDGED; likeness UNKNOWN; step3 FAIL stands; whole-clip '
                      'height normalisation non-causal',
               attribution='CMU mocap.cs.cmu.edu NSF EIA-0196217 conditional no-resale; '
                           '100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0; derived local/gitignored')
    json.dump(res, open(f'{OUT}/results.json', 'w'), indent=1)
    print(verdict, bars)
    for t in trials: print(t, trials[t]['answered'], trials[t]['label'], trials[t]['clip'],
                           trials[t]['start'], trials[t]['score'], trials[t]['semantic'],
                           trials[t]['grader_pass'], trials[t]['grader'])
    print('ablations', {k: (v['answered'], v['abstain_reasons'], v['label'], v['clip']) for k, v in ablations.items()})
    print('hard', hard, 'top5', top5)
    print('folds', {c: (f['pass'], f['wave_regions'], f['counting_starts'], f['bow_down_answered_starts']) for c, f in folds.items()})
    print('controls wrong', wrong_c, 'shuf', shuffled, shuf_c, 'random', random_c, 'rev', rev_wave_gate, bow_rev)
    print('prevalence exam', prevalence_exam, 'audits', audits, 'capacity', capacity)
    print('traffic diag', res['traffic_diagnostic_zero_credit'])
    make_video(trials_raw, wrong_raw, abl_raw, valid_bow_w, library, tau, verdict, bars)

def make_video(trials_raw, wrong_raw, abl_raw, valid_bow_w, library, tau, verdict, bars):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, FFMpegWriter
    bones = [(0,1),(1,2),(2,3),(3,4),(2,5),(5,6),(6,7),(2,8),(8,9),(9,10),
             (0,11),(11,12),(12,13),(0,14),(14,15),(15,16)]
    bow_down_best = max(valid_bow_w, key=lambda x: x['scores']['bow-down'])
    bow_ret_best = max(valid_bow_w, key=lambda x: x['scores']['bow-return'])
    practise_abl = choose('bow-down', [x for x in library if x['label'] != 'bow'], tau)
    rows = [('wave (fresh)', trials_raw['wave'], wrong_raw['wave'], abl_raw['no_wave_family__wave']),
            ('hello=greeting wave (fresh)', trials_raw['hello'], wrong_raw['hello'],
             abl_raw['no_wave_family__hello']),
            ('bow-down PRACTISE only', dict(_item=bow_down_best, answered=True, abstain_reasons=[]),
             dict(_item=bow_ret_best, answered=True, abstain_reasons=[]), practise_abl),
            ('bow-return PRACTISE only', dict(_item=bow_ret_best, answered=True, abstain_reasons=[]),
             dict(_item=bow_down_best, answered=True, abstain_reasons=[]), practise_abl)]
    card = ("Bow: no new clean person found, so bow fresh exam is\n"
            "MATERIAL-INSUFFICIENT (practise only below). Wave/hello:\n"
            "hello is greeting wave by your ruling, they do not compete.\n"
            "Fresh wave clips vs handshake foils; say don't-know for\n"
            "dance/sit and when wave clips are removed; wrong/shuffled\n"
            f"words must fail. Verdict: {verdict}\n"
            f"wave bars={bars}\n"
            "Not acting, not her likeness, owner eye UNJUDGED.\n"
            "Then true | wrong-word | ablation, then blind A/B/C cut.")
    fig, axes = plt.subplots(4, 3, figsize=(9, 10))
    def draw(ax, item, t, title):
        ax.clear(); a = item['pos'][t]
        for i, j in bones:
            ax.plot([a[i, 0], a[j, 0]], [a[i, 1], a[j, 1]], '-o', ms=2)
        ax.set_title(title, fontsize=8); ax.set_xlim(-0.8, 0.8); ax.set_ylim(-0.8, 0.8)
        ax.set_aspect('equal'); ax.axis('off')
    def upd(frame):
        if frame < 16:
            for row in axes:
                for ax in row: ax.clear(); ax.axis('off')
            axes[1][1].text(0.5, 0.5, card, ha='center', va='center', fontsize=10,
                            transform=axes[1][1].transAxes); return
        t = (frame - 16) % 15; blind = frame >= 16 + 30
        for r, (name, true_c, wrong_c, abl_c) in enumerate(rows):
            for c, (sel, kind) in enumerate([(true_c, 'true'), (wrong_c, 'wrong-word'),
                                             (abl_c, 'ablation')]):
                item = sel['_item']
                title = (f"{chr(65 + r)} {'ABC'[c]}" if blind else
                         f"{name} {kind}\n{item['label']} {item['clip']} ans={sel['answered']}")
                draw(axes[r][c], item, t, title)
    FuncAnimation(fig, upd, frames=16 + 45).save(
        f'{OUT}/skeleton_bow_wave2.mp4', writer=FFMpegWriter(fps=8))
    plt.close(fig)

if __name__ == '__main__':
    main()
