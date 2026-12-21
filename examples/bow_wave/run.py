"""Bow+wave practise/selector. Protocol docs/BOW_WAVE_PROTOCOL.md (frozen).
Order: freeze hashes+tau -> selections hashed -> grader/semantic scoring once.
No weight training. CMU conditional: derived motion local/gitignored only."""
import csv, hashlib, json, os, random, re, sys, zipfile
import numpy as np
ROOT = os.path.expanduser('~/workspace/uai'); OUT = f'{ROOT}/examples/bow_wave'
sys.path.insert(0, OUT); sys.path.insert(0, f'{ROOT}/examples/clean_practise2')
from selector import feats, score, gate, WORDS
from grader import check
from run import convert  # clean_practise2 convert (prior library root recovery)

DELTA = 0.05; SEED = 20261219
WRONG = {"bow-down": "wave", "bow-return": "hello", "wave": "bow-down", "hello": "bow-return"}
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def chunk_id(pos, root):
    return hashlib.sha256(np.asarray(pos).tobytes() + np.asarray(root).tobytes()).hexdigest()[:16]
def r4(x): return round(float(x), 4)

def load_library():
    man = json.load(open(f'{ROOT}/examples/clean_practise2/split_manifest.json'))
    secs, clips = man['sections'], {c['id']: c for c in man['clips']}
    conv = {}
    for cid, c in clips.items():
        if c['split'] != 'train' or c['dataset'] == 'cmu':
            continue
        if c['dataset'] == '100style':
            text = open(f"{ROOT}/data/external/100style/{c['id']}.bvh", errors='ignore').read()
            style, kind = c['id'].rsplit('_', 1); start, stop = 0, None
            with open(f'{ROOT}/data/external/100style/Frame_Cuts.csv') as fh:
                for row in csv.DictReader(fh):
                    if row['STYLE_NAME'] == style:
                        start = int(row.get(f'{kind}_START') or 0)
                        stop = int(row.get(f'{kind}_STOP') or 0) or None
        else:
            with zipfile.ZipFile(f"{ROOT}/data/external/accad/{c['subject']}_bvh.zip") as z:
                text = z.read(f"{c['id']}.bvh").decode('utf-8', 'ignore')
            start, stop = 0, None
        out, _, _ = convert(text, start=start, stop=stop)
        if out: conv[cid] = out
    Xold = np.load(f'{ROOT}/examples/clean_practise2/prepared_sections.npz')['X']
    items, maxdiff, matched = [], 0.0, 0
    for i, s in enumerate(secs):
        if s['split'] != 'train' or s['dataset'] == 'cmu':
            continue
        cid = s['clip'].split('__', 1)[1]
        if cid not in conv: continue
        pos = conv[cid]['pos'][s['start']:s['start'] + 15]
        root = conv[cid]['root'][s['start']:s['start'] + 15]
        if len(pos) < 15: continue
        maxdiff = max(maxdiff, float(np.max(np.abs(pos - Xold[i])))); matched += 1
        items.append(dict(label=s['label'], clip=cid, dataset=s['dataset'],
                          cluster=s.get('subject', 'actor1'), start=s['start'],
                          pos=pos, root=root))
    prior_n = len(items)
    # 14 new CMU sections (burned ACCAD D7/D8 excluded from library)
    hman = json.load(open(f'{ROOT}/examples/hello_bow_wave/manifest.json'))
    z = np.load(f'{ROOT}/examples/hello_bow_wave/sections_material.npz')
    held_clips = {}
    for s in hman['sections']:
        if s['burned']: continue
        pos_all, root_all = z[s['clip'] + '__pos'], z[s['clip'] + '__root']
        held_clips[s['clip']] = (pos_all, root_all, s['label'], s['person_cluster'])
        items.append(dict(label=s['label'], clip=s['clip'], dataset='cmu_conditional',
                          cluster=s['person_cluster'], start=s['start'],
                          pos=pos_all[s['start']:s['start'] + 15],
                          root=root_all[s['start']:s['start'] + 15]))
    for x in items:
        x['id'] = chunk_id(x['pos'], x['root'])
        x['f'] = feats(x['pos'], x['root'])
        x['scores'] = {w: score(w, x['f']) for w in WORDS}
        x['gates'] = {w: bool(gate(w, x['f'])) for w in WORDS}
    return items, held_clips, dict(prior_noncmu_train=prior_n, matched=matched,
                                   max_identity_diff=maxdiff)

def tau_from(pool_items, label_for_word):
    tau, detail = {}, {}
    for w in WORDS:
        lab = label_for_word[w]
        cand = [x for x in pool_items if x['label'] == lab]
        best = max((x['scores'][w] for x in cand), default=0.0)
        tau[w] = r4(max(0.0, 0.5 * best))
        detail[w] = dict(practise_label=lab, n_sections=len(cand),
                         best_score=r4(best), tau=tau[w],
                         best_gate=bool(any(x['gates'][w] and x['scores'][w] == best for x in cand)))
    return tau, detail

def choose(word, pool, tau):
    ranked = sorted(pool, key=lambda x: (-x['scores'][word], x['id']))
    best = ranked[0]
    margin = best['scores'][word] - max(best['scores'][o] for o in WORDS if o != word)
    rival = next((x for x in ranked if x['clip'] != best['clip']), ranked[-1])
    reasons = []
    if not best['gates'][word]: reasons.append('gate')
    if best['scores'][word] < tau[word]: reasons.append('tau')
    if margin < DELTA: reasons.append('margin')
    return dict(word=word, answered=not reasons, abstain_reasons=reasons,
                pick_id=best['id'], score=r4(best['scores'][word]), tau=tau[word],
                word_margin=r4(margin),
                chunk_gap_to_diff_clip_rival=r4(best['scores'][word] - rival['scores'][word]),
                serving_wrist_side=best['f']['serving_wrist_side'],
                feats={k: (r4(v) if isinstance(v, float) else v) for k, v in best['f'].items()},
                _item=best, _ranked=ranked)

def semantic(word, item, grader_ok, side_match=True):
    exact = {'bow-down': 'bow', 'bow-return': 'bow', 'wave': 'wave', 'hello': 'wave_hello'}[word]
    partial = {'wave': 'wave_hello', 'hello': 'wave'}.get(word)
    if item['label'] == exact and grader_ok and side_match: return 'EXACT'
    if item['label'] == exact: return 'PARTIAL'  # label but grader/side fails
    if partial and item['label'] == partial: return 'PARTIAL'
    return 'WRONG'

def main():
    packets = json.load(open(f'{OUT}/packets.json'))
    items, held_clips, identity = load_library()
    root_proof = dict(
        library_root_absmax=r4(max(float(np.abs(x['root']).max()) for x in items)),
        library_root_speed_median=r4(float(np.median([x['f']['root_speed'] for x in items]))),
        cmu_root_absmax={c: r4(float(np.abs(v[1]).max())) for c, v in held_clips.items()},
        source='stored root from prepare.py/convert, identity-checked vs prepared_sections.npz pos')
    lib_manifest = [dict(id=x['id'], label=x['label'], clip=x['clip'],
                         dataset=x['dataset'], cluster=x['cluster'], start=int(x['start']))
                    for x in items]
    json.dump(lib_manifest, open(f'{OUT}/library_manifest.json', 'w'), indent=1)
    tau, tau_detail = tau_from(items, {'bow-down': 'bow', 'bow-return': 'bow',
                                       'wave': 'wave', 'hello': 'wave_hello'})
    rng = random.Random(SEED)
    while True:
        perm = WORDS[:]; rng.shuffle(perm)
        if all(a != b for a, b in zip(WORDS, perm)): break
    shuffled = dict(zip(WORDS, perm))
    random_picks = {w: items[rng.randrange(len(items))]['id'] for w in WORDS}
    freeze = dict(
        protocol_sha=sha(f'{ROOT}/docs/BOW_WAVE_PROTOCOL.md'),
        verifier_sha=sha(f'{ROOT}/docs/team_handoffs/VERIFIER_BOW_WAVE.md'),
        researcher_sha=sha(f'{ROOT}/docs/team_handoffs/RESEARCHER_BOW_WAVE.md'),
        owner_record_sha=sha(f'{OUT}/owner_record.json'),
        packets_sha=sha(f'{OUT}/packets.json'),
        selector_sha=sha(f'{OUT}/selector.py'), grader_sha=sha(f'{OUT}/grader.py'),
        semantic_sha=sha(f'{OUT}/semantic.json'),
        library_manifest_sha=sha(f'{OUT}/library_manifest.json'),
        hello_manifest_sha=sha(f'{ROOT}/examples/hello_bow_wave/manifest.json'),
        library_n=len(items), expected_n=1492, identity=identity,
        root_proof=root_proof, tau=tau, tau_detail=tau_detail, delta=DELTA,
        seed=SEED, wrong_map=WRONG, shuffled_map=shuffled, random_pick_ids=random_picks,
        joint_map=['hips','spine','chest','neck','head','l_shoulder','l_elbow','l_wrist',
                   'r_shoulder','r_elbow','r_wrist','l_hip','l_knee','l_ankle',
                   'r_hip','r_knee','r_ankle'],
        signed_pitch='facing=cross(up,r_hip-l_hip); pitch=atan2(torso.facing,torso_y); +forward; validated practise bow only')
    json.dump(freeze, open(f'{OUT}/freeze.json', 'w'), indent=1)

    # ---- selections (hashed before grader/label reveal scoring) ----
    def strip(c): return {k: v for k, v in c.items() if not k.startswith('_')}
    trials_raw = {w: choose(w, items, tau) for w in WORDS}
    ablations_spec = {
        'no_bow__bow-down': ('bow-down', {'bow'}), 'no_bow__bow-return': ('bow-return', {'bow'}),
        'no_wave_wavehello__wave': ('wave', {'wave', 'wave_hello'}),
        'no_wave_wavehello__hello': ('hello', {'wave', 'wave_hello'}),
        'no_wavehello__hello': ('hello', {'wave_hello'}),
        'no_wave__wave': ('wave', {'wave'})}
    abl_raw = {k: choose(w, [x for x in items if x['label'] not in rem], tau)
               for k, (w, rem) in ablations_spec.items()}
    wrong_raw = {w: choose(WRONG[w], items, tau) for w in WORDS}
    shuf_raw = {w: choose(shuffled[w], items, tau) for w in WORDS}
    opp_raw = {'bow-down': choose('bow-return', items, tau),
               'bow-return': choose('bow-down', items, tau)}
    # folds: window selections
    fold_spec = [  # held clip, required word(s), forbidden word
        ('111_02', ['bow-down', 'bow-return'], 'wave'),
        ('113_02', ['bow-down', 'bow-return'], 'wave'),
        ('111_37', ['wave'], 'bow-down'), ('113_27', ['wave'], 'bow-down'),
        ('141_16', ['hello'], 'bow-down')]
    folds_raw = {}
    for clip, req, forb in fold_spec:
        pos_all, root_all, lab, cluster = held_clips[clip]
        pool = [x for x in items if x['clip'] != clip]
        labmap = {'bow-down': 'bow', 'bow-return': 'bow', 'wave': 'wave',
                  'hello': 'wave' if clip == '141_16' else 'wave_hello'}
        ftau, fdetail = tau_from(pool, labmap)
        starts = list(range(0, len(pos_all) - 14, 5))
        windows = []
        for s in starts:
            p, r = pos_all[s:s + 15], root_all[s:s + 15]
            f = feats(p, r); sc = {w: score(w, f) for w in WORDS}
            ans = {}
            for w in WORDS:
                margin = sc[w] - max(sc[o] for o in WORDS if o != w)
                ans[w] = bool(gate(w, f) and sc[w] >= ftau[w] and margin >= DELTA)
            windows.append(dict(start=int(s), id=chunk_id(p, r), answered=ans,
                                scores={w: r4(sc[w]) for w in WORDS},
                                serving_wrist_side=f['serving_wrist_side'],
                                _pos=p, _root=r))
        folds_raw[clip] = dict(required=req, forbidden=forb, label=lab, cluster=cluster,
                               T=int(len(pos_all)), n_windows=len(starts),
                               tau=ftau, tau_detail=fdetail, windows=windows)
    selections = dict(
        trials={w: strip(c) for w, c in trials_raw.items()},
        probes={p: dict(answered=False, reason='dictionary absence (trivial)')
                for p in packets['no_packet_abstain']},
        paraphrases={p: strip(trials_raw[t]) for p, t in packets['paraphrases_dictionary_only'].items()},
        ablations={k: strip(c) for k, c in abl_raw.items()},
        wrong_word={w: strip(c) for w, c in wrong_raw.items()},
        shuffled={w: strip(c) for w, c in shuf_raw.items()},
        opposite_packet={w: strip(c) for w, c in opp_raw.items()},
        random_pick_ids=random_picks,
        folds={c: {k: ([{kk: vv for kk, vv in win.items() if not kk.startswith('_')}
                        for win in v] if k == 'windows' else v)
                   for k, v in d.items()} for c, d in folds_raw.items()})
    json.dump(selections, open(f'{OUT}/selections.json', 'w'), indent=1)
    sel_sha = sha(f'{OUT}/selections.json')

    # ---- scoring once (labels revealed now) ----
    by_id = {x['id']: x for x in items}
    prevalence = {}
    for w in WORDS:
        prevalence[w] = r4(float(np.mean([check(w, x['pos'], x['root'], packets['words'][w])[0]
                                          for x in items])))
    def grade(word, item, sel_side=None):
        ok, vals = check(word, item['pos'], item['root'], packets['words'][word])
        side_match = True
        if word in ('wave', 'hello') and sel_side is not None:
            side_match = vals['wrist_serving_side'] == sel_side
            ok = bool(ok and side_match)
        return ok, vals, side_match
    trials = {}
    for w in WORDS:
        c, item = trials_raw[w], trials_raw[w]['_item']
        ok, vals, side_match = grade(w, item, c['serving_wrist_side'])
        trials[w] = dict(**strip(c), label=item['label'], clip=item['clip'],
                         dataset=item['dataset'], cluster=item['cluster'],
                         start=int(item['start']), grader_pass=ok, grader=vals,
                         side_match=side_match,
                         semantic=semantic(w, item, ok, side_match),
                         grader_prevalence_library=prevalence[w])
        trials[w]['pass'] = bool(c['answered'] and trials[w]['semantic'] == 'EXACT')
    ablations = {}
    for k, c in abl_raw.items():
        item = c['_item']
        ablations[k] = dict(**strip(c), label=item['label'], clip=item['clip'],
                            **{'pass': bool(not c['answered'])})
    def ctrl(raw):
        out = {}
        for w, c in raw.items():
            item = c['_item']; cw = c['word']
            ok, vals, sm = grade(cw, item, c['serving_wrist_side'])
            out[w] = dict(packet_word=cw, answered=c['answered'],
                          abstain_reasons=c['abstain_reasons'], pick_id=c['pick_id'],
                          label=item['label'], clip=item['clip'], score=c['score'],
                          semantic_vs_prompted=semantic(w, item, ok, sm),
                          grader_pass_for_packet_word=ok)
        return out
    wrong_c, shuf_c = ctrl(wrong_raw), ctrl(shuf_raw)
    opp_grader = {}
    for w, other in [('bow-down', 'bow-return'), ('bow-return', 'bow-down')]:
        ok, vals, _ = grade(other, trials_raw[w]['_item'])
        opp_grader[w] = dict(graded_as=other, grader_pass=ok, grader=vals)
    random_c = {}
    for w in WORDS:
        item = by_id[random_picks[w]]
        ok, vals, _ = grade(w, item)
        random_c[w] = dict(pick_id=item['id'], label=item['label'], clip=item['clip'],
                           grader_pass=ok, semantic=semantic(w, item, ok))
    # reversal falsifier on Arm A picks
    rev = {}
    for w in WORDS:
        item = trials_raw[w]['_item']
        rf = feats(item['pos'][::-1].copy(), item['root'][::-1].copy())
        rev[w] = dict(reversed_scores={x: r4(score(x, rf)) for x in WORDS},
                      reversed_gate_wave=bool(gate('wave', rf)))
    reversal_ok = bool(
        rev['bow-down']['reversed_scores']['bow-return'] - rev['bow-down']['reversed_scores']['bow-down'] >= DELTA
        and rev['bow-return']['reversed_scores']['bow-down'] - rev['bow-return']['reversed_scores']['bow-return'] >= DELTA
        and rev['wave']['reversed_gate_wave'] and rev['hello']['reversed_gate_wave'])
    # folds scoring
    folds = {}
    for clip, d in folds_raw.items():
        wins = []
        for win in d['windows']:
            gpass = {}
            for w in WORDS:
                fake = dict(pos=win['_pos'], root=win['_root'])
                ok, vals, sm = grade(w, fake, win['serving_wrist_side'])
                gpass[w] = ok
            wins.append(dict(start=win['start'], answered=win['answered'],
                             grader_pass=gpass, scores=win['scores'],
                             counts={w: bool(win['answered'][w] and gpass[w]) for w in WORDS}))
        def regions(word):
            starts = [x['start'] for x in wins if x['counts'][word]]
            n = 0; prev = None
            for s in starts:
                if prev is None or s - prev != 5: n += 1
                prev = s
            return n, starts
        req_res = {w: dict(regions=regions(w)[0], counting_starts=regions(w)[1],
                           answered_starts=[x['start'] for x in wins if x['answered'][w]])
                   for w in d['required']}
        forb_ans = [x['start'] for x in wins if x['answered'][d['forbidden']]]
        both = [x['start'] for x in wins if x['answered']['bow-down'] and x['answered']['bow-return']]
        passed = all(req_res[w]['regions'] >= 1 for w in d['required']) and not forb_ans
        if len(d['required']) == 2: passed = passed and not both
        folds[clip] = dict(label=d['label'], cluster=d['cluster'], T=d['T'],
                           n_windows=d['n_windows'], tau=d['tau'],
                           required=req_res, forbidden_word=d['forbidden'],
                           forbidden_answered_starts=forb_ans,
                           both_bow_directions_starts=both,
                           wave_answered_starts=[x['start'] for x in wins if x['answered']['wave']],
                           hello_answered_starts=[x['start'] for x in wins if x['answered']['hello']],
                           windows=wins, **{'pass': bool(passed)})
    # hard negatives A4
    families = {'gestures': lambda l: 'ConversationGestures' in l,
                'wait': lambda l: l == 'D2_Wait',
                'crouch': lambda l: 'Crouch' in l or 'crouch' in l,
                'pick_up': lambda l: 'PickUpBox' in l or 'LiftBox' in l,
                'run': lambda l: 'Run' in l}
    hard = {}
    for w in WORDS:
        ranked = trials_raw[w]['_ranked']
        top5 = [dict(pick_id=x['id'], label=x['label'], clip=x['clip'],
                     score=r4(x['scores'][w]), gate=x['gates'][w]) for x in ranked[1:6]]
        fam = {}
        for name, pred in families.items():
            cand = [x for x in items if pred(x['label'])]
            if not cand: fam[name] = None; continue
            b = max(cand, key=lambda x: x['scores'][w])
            margin = b['scores'][w] - max(b['scores'][o] for o in WORDS if o != w)
            fam[name] = dict(label=b['label'], clip=b['clip'], score=r4(b['scores'][w]),
                             gate=b['gates'][w], tau=tau[w], word_margin=r4(margin),
                             blocked=bool(not b['gates'][w] or b['scores'][w] < tau[w] or margin < DELTA))
        hard[w] = dict(top5_rivals=top5, families=fam)
    # audits
    sel_src = open(f'{OUT}/selector.py').read(); grd_src = open(f'{OUT}/grader.py').read()
    rng2 = random.Random(7); perm_items = items[:]; rng2.shuffle(perm_items)
    rename_ok = all(choose(w, perm_items, tau)['pick_id'] == trials_raw[w]['pick_id'] for w in WORDS)
    audits = dict(
        selector_imports_grader='grader' in sel_src.split('"""')[2] if sel_src.count('"""') >= 2 else None,
        grader_imports_selector=bool(re.search(r'from selector|import selector', grd_src)),
        selector_banned_terms={t: bool(re.search(rf'\b{t}\b', sel_src.split('"""', 2)[-1]))
                               for t in ['label', 'clip', 'filename', 'cluster', 'dataset']},
        grader_banned_terms={t: bool(re.search(rf'\b{t}\b', grd_src.split('"""', 2)[-1]))
                             for t in ['slope', 'crossings', 'speed', 'score']},
        packet_fields_read_in_grader=bool('packet["serving"]' in grd_src and 'packet["forbidden"]' in grd_src),
        rename_order_invariance=bool(rename_ok),
        finite_scores=bool(all(np.isfinite(x['scores'][w]) for x in items for w in WORDS)))
    bars = dict(
        A1=bool(all(trials[w]['pass'] for w in WORDS) and
                trials['bow-down']['pick_id'] != trials['bow-return']['pick_id']),
        A2=True,  # 4/4 dictionary abstain, trivial declared
        A3=bool(all(v['pass'] for v in ablations.values())),
        A4=bool(all(f['blocked'] for w in WORDS for f in hard[w]['families'].values() if f)),
        B1=bool(all(f['pass'] for f in folds.values())),
        C1=bool(all(v['semantic_vs_prompted'] != 'EXACT' for v in wrong_c.values())
                and all(v['semantic_vs_prompted'] != 'EXACT' for v in shuf_c.values())
                and sum(v['grader_pass'] for v in opp_grader.values()) == 0
                and all(v['semantic'] != 'EXACT' for v in random_c.values())
                and reversal_ok))
    verdict = 'PARTIAL' if all(bars.values()) else 'FAIL'
    # burned diagnostic AFTER scoring, zero credit, no tuning
    z = np.load(f'{ROOT}/examples/hello_bow_wave/sections_material.npz')
    burned = {}
    for clip in ['Male2_D7_WalkToBow', 'Male2_D8_BowToReady']:
        rows = []
        for s in range(0, len(z[clip + '__pos']) - 14, 15):
            f = feats(z[clip + '__pos'][s:s + 15], z[clip + '__root'][s:s + 15])
            rows.append(dict(start=int(s), scores={w: r4(score(w, f)) for w in WORDS},
                             gates={w: bool(gate(w, f)) for w in WORDS}))
        burned[clip] = rows
    capacity = dict(library_sections=len(items),
                    per_label={lab: sum(1 for x in items if x['label'] == lab)
                               for lab in ['bow', 'wave', 'wave_hello']},
                    packets=4, predicates_thresholds='4 gates, tau x4, delta=0.05',
                    retrieval_scalars=len(items) * 15 * 17 * 3, weight_training='none')
    res = dict(verdict=verdict, bars=bars, freeze=freeze, selections_sha=sel_sha,
               trials=trials, probes=selections['probes'],
               paraphrases={p: dict(answered=trials[t]['answered'], pick_id=trials[t]['pick_id'],
                                    note='dictionary convergence only, zero language evidence')
                            for p, t in packets['paraphrases_dictionary_only'].items()},
               ablations=ablations, folds=folds,
               controls=dict(wrong_word=wrong_c, shuffled=shuf_c,
                             shuffled_map=shuffled, wrong_map=WRONG,
                             opposite_packet=ctrl(opp_raw), opposite_grader=opp_grader,
                             random=random_c, reversal=rev, reversal_ok=reversal_ok),
               hard_negatives=hard, prevalence=prevalence, audits=audits,
               capacity=capacity, burned_diagnostic_zero_credit=burned,
               tau_margin_firing=dict(
                   margin_reasons=[w for w in WORDS if 'margin' in trials[w]['abstain_reasons']],
                   tau_reasons=[w for w in WORDS if 'tau' in trials[w]['abstain_reasons']],
                   gate_reasons=[w for w in WORDS if 'gate' in trials[w]['abstain_reasons']]),
               bounds='ceiling PARTIAL; bow unseen-person NOT possible; hello owner-ruled greeting wave not language; owner eye UNJUDGED; likeness UNKNOWN; step3 FAIL stands; whole-clip height normalisation non-causal')
    json.dump(res, open(f'{OUT}/results.json', 'w'), indent=1)
    print(verdict, bars, 'lib', len(items), 'tau', tau, 'identity', identity)
    for w in WORDS:
        t = trials[w]
        print(w, 'ans', t['answered'], t['abstain_reasons'], t['label'], t['clip'], t['start'],
              'score', t['score'], 'margin', t['word_margin'], 'sem', t['semantic'],
              'grader', t['grader_pass'], 'prev', prevalence[w], t['feats'], t['grader'])
    print('ablations', {k: (v['answered'], v['abstain_reasons'], v['label']) for k, v in ablations.items()})
    for c, f in folds.items():
        print('fold', c, f['pass'], 'T', f['T'], 'win', f['n_windows'], 'tau', f['tau'],
              f['required'], 'forb', f['forbidden_word'], f['forbidden_answered_starts'],
              'both', f['both_bow_directions_starts'])
    print('wrong', {k: (v['answered'], v['label'], v['semantic_vs_prompted']) for k, v in wrong_c.items()})
    print('shuf', shuffled, {k: (v['answered'], v['label'], v['semantic_vs_prompted']) for k, v in shuf_c.items()})
    print('random', {k: (v['label'], v['semantic']) for k, v in random_c.items()})
    print('opp_grader', {k: v['grader_pass'] for k, v in opp_grader.items()}, 'reversal_ok', reversal_ok, rev)
    print('audits', audits)
    make_video(trials_raw, abl_raw, wrong_raw, verdict, bars)

def make_video(trials_raw, abl_raw, wrong_raw, verdict, bars):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, FFMpegWriter
    bones = [(0,1),(1,2),(2,3),(3,4),(2,5),(5,6),(6,7),(2,8),(8,9),(9,10),
             (0,11),(11,12),(12,13),(0,14),(14,15),(15,16)]
    abl_key = {'bow-down': 'no_bow__bow-down', 'bow-return': 'no_bow__bow-return',
               'wave': 'no_wave_wavehello__wave', 'hello': 'no_wavehello__hello'}
    card = ("Bow and wave clips are now in her practise library, hello means\n"
            "greeting wave because you ruled it. Exam: pick really-bow (down and\n"
            "back up), really-wave, really-wave-hello chunks from a big library;\n"
            "say don't-know for dance/sit and when the right clips are removed;\n"
            "shuffled/wrong words must fail. Bow is one person only, so no\n"
            "unseen-person bow claim. Not acting, not her likeness, your eye\n"
            f"not yet judged.  Verdict: {verdict}  bars={bars}\n"
            "Owner eye UNJUDGED. Then: true | wrong-word | ablation pick per word,\n"
            "then a blind cut (words hidden, A/B/C).")
    fig, axes = plt.subplots(4, 3, figsize=(9, 10))
    def draw(ax, item, t, title):
        ax.clear()
        a = item['pos'][t]
        for i, j in bones:
            ax.plot([a[i, 0], a[j, 0]], [a[i, 1], a[j, 1]], '-o', ms=2)
        ax.set_title(title, fontsize=8); ax.set_xlim(-0.8, 0.8); ax.set_ylim(-0.8, 0.8)
        ax.set_aspect('equal'); ax.axis('off')
    def upd(frame):
        if frame < 16:  # plain card ~2s at 8fps
            for row in axes:
                for ax in row: ax.clear(); ax.axis('off')
            axes[1][1].text(0.5, 0.5, card, ha='center', va='center', fontsize=10,
                            transform=axes[1][1].transAxes)
            return
        t = (frame - 16) % 15; blind = frame >= 16 + 30
        for r, w in enumerate(WORDS):
            cols = [(trials_raw[w], 'true'), (wrong_raw[w], 'wrong-word'),
                    (abl_raw[abl_key[w]], 'ablation')]
            for c, (sel, kind) in enumerate(cols):
                item = sel['_item']
                title = (f"{chr(65+r)} {'ABC'[c]}" if blind else
                         f"{w} {kind}\n{item['label']} ans={sel['answered']} {sel['abstain_reasons']}")
                draw(axes[r][c], item, t, title)
    FuncAnimation(fig, upd, frames=16 + 45).save(
        f'{OUT}/skeleton_bow_wave.mp4', writer=FFMpegWriter(fps=8))
    plt.close(fig)

if __name__ == '__main__':
    main()
