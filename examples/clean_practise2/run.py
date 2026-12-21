"""Clean practise 2 builder. Frozen protocol docs/CLEAN_PRACTISE2_PROTOCOL.md
+ verifier docs/team_handoffs/VERIFIER_CLEAN_PRACTISE2.md (amendment governs).
Stages: acquire -> train (val gate -> hashed predictions -> score once).
Acquisition failure = STOP (Blocked), no recycled substitution.
No exam metric is computed before exam predictions are written + hashed.
Canonical preparation copied verbatim from examples/clean_data/prepare.py
(its module-level code re-runs preparation, so it is not imported);
only change: convert() gains a cap argument (amendment A3/A4 caps).
"""
import csv, hashlib, html, json, math, os, re, subprocess, sys, time, zipfile
import numpy as np

ROOT = os.path.expanduser('~/workspace/uai')
EXT = f'{ROOT}/data/external'
OUT = f'{ROOT}/examples/clean_practise2'
sys.path.insert(0, f'{ROOT}/src')
from uai.real_motion.bvh import parse_bvh, forward_kinematics

GROUPS = np.array([0,0,0,1,1,2,2,2,3,3,3,4,4,4,5,5,5])
GROUP_NAMES = ['torso','head','Larm','Rarm','Lleg','Rleg']
SEEDS = [11,22,33]; LADDER = [1,5,10,20,50]
PROTOCOL_SHA = 'ca0486a6ad439d697e9d9077926ee955d5c68fcb693a78035310f0a9df3eb07c'
VERIFIER_SHA = '57d29d06aebd4524b521dfd93e9be94bcfb81c394c8f6ea8bdf0093698a687c7'
CARD = ("She practised again, now rewarded for right amount + right direction, "
        "not only closeness. Fresh exam clips she never practised on: new walking "
        "styles, a new ACCAD person, new CMU people (conditional). A same-size "
        "closeness-only twin practised beside her, so we can tell if the new reward "
        "itself helped. Still not acting, not her likeness.")

class Blocked(Exception): pass

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(open(p,'rb').read())
def dump(obj, path):
    with open(path,'w') as f: json.dump(obj, f, indent=1, default=str)
    return sha_file(path)

# ---- canonical pipeline (verbatim from examples/clean_data/prepare.py) ----
CANON = ['hips','spine','chest','neck','head','l_shoulder','l_elbow','l_wrist',
         'r_shoulder','r_elbow','r_wrist','l_hip','l_knee','l_ankle','r_hip','r_knee','r_ankle']
SYN = {
 'hips':['hips','hip','pelvis','root'],
 'spine':['lowerback','tospine','spine','chest','abdomen'],
 'chest':['chest3','spine1','chest2','chest','spine2','upperback','thorax'],
 'neck':['neck','neck1'],
 'head':['head'],
 'l_shoulder':['leftarm','leftshoulder','lshoulder','leftupperarm','lupperarm'],
 'l_elbow':['leftelbow','leftforearm','lelbow','leftlowerarm'],
 'l_wrist':['leftwrist','lefthand','lwrist','lhand'],
 'r_shoulder':['rightarm','rightshoulder','rshoulder','rightupperarm','rupperarm'],
 'r_elbow':['rightelbow','rightforearm','relbow','rightlowerarm'],
 'r_wrist':['rightwrist','righthand','rwrist','rhand'],
 'l_hip':['leftupleg','lefthip','lhip','leftthigh','lthigh','leftupperleg'],
 'l_knee':['leftknee','leftleg','lknee','leftshin','leftlowerleg'],
 'l_ankle':['leftankle','leftfoot','lankle','lfoot'],
 'r_hip':['rightupleg','righthip','rhip','rightthigh','rthigh','rightupperleg'],
 'r_knee':['rightknee','rightleg','rknee','rightshin','rightlowerleg'],
 'r_ankle':['rightankle','rightfoot','rankle','rfoot'],
}
def _norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def canonical(bvh):
    names={_norm(n):n for n in bvh.joint_names}
    picked={}
    for c in CANON:
        for s in SYN[c]:
            if s in names and names[s] not in picked.values():
                picked[c]=names[s]; break
    return picked

def frames_out_available(bvh, start=0, stop=None, target_fps=15.0):
    stop=min(stop or len(bvh.frames), len(bvh.frames))
    step=max(1, round(bvh.fps/target_fps))
    return len(range(start, stop, step)), step

def convert(text, start=0, stop=None, target_fps=15.0, cap=900):
    bvh=parse_bvh(text); picked=canonical(bvh)
    if len(picked)<len(CANON): return None, picked, bvh
    stop=min(stop or len(bvh.frames), len(bvh.frames))
    step=max(1, round(bvh.fps/target_fps))
    idx=list(range(start, stop, step))[:cap]
    pos=np.empty((len(idx),len(CANON),3))
    for i,fi in enumerate(idx):
        fk=forward_kinematics(bvh,fi)
        for j,c in enumerate(CANON): pos[i,j]=fk[picked[c]]
    root=pos[:,0:1,:].copy(); rel=pos-root
    height=np.median(np.linalg.norm(pos[:,4]-pos[:,0],axis=1)+
                     np.linalg.norm(pos[:,0]-pos[:,13],axis=1))
    if not np.isfinite(height) or height<=0: height=1.0
    return {'pos':(rel/height).astype(np.float32),
            'root':(root[:,0]/height).astype(np.float32),
            'fps':bvh.fps/step,'frames_raw':int(stop-start),
            'height_units':float(height)}, picked, bvh

def download(url, dest, timeout=300):
    """curl download; returns (ok, http_code, bytes)."""
    if os.path.exists(dest) and os.path.getsize(dest)>0:
        return True, 'cached-existing', os.path.getsize(dest)
    tmp = dest + '.part'
    r = subprocess.run(['curl','-sL','--max-time',str(timeout),'-o',tmp,
                        '-w','%{http_code}', url], capture_output=True, text=True)
    code = r.stdout.strip()
    if r.returncode!=0 or code not in ('200',) or not os.path.exists(tmp) or os.path.getsize(tmp)==0:
        if os.path.exists(tmp): os.remove(tmp)
        return False, code or f'curl_rc{r.returncode}', 0
    os.rename(tmp, dest)
    return True, code, os.path.getsize(dest)

# ============================ ACQUIRE ============================
SEEN_STYLES = {'Neutral','ArmsFolded','March','Elated','Waving','Proud','Depressed','Old'}
CMU_USED = {2,5,8,9,13,14,15,16,20,25,35,49,54,60}

def licence_archive(log):
    os.makedirs(f'{EXT}/licences', exist_ok=True)
    pages = [
        ('100style','https://www.ianxmason.com/100style/',
         f'{EXT}/licences/clean_practise2_100style.html',
         ['Creative Commons Attribution 4.0']),
        ('accad','https://accad.osu.edu/research/motion-lab/mocap-system-and-data',
         f'{EXT}/licences/clean_practise2_accad.html',
         ['Creative Commons Attribution 3.0','Male2_bvh.zip']),
    ]
    for name,url,dest,needles in pages:
        ok,code,nb = download(url, dest, timeout=120)
        text = open(dest,errors='ignore').read() if os.path.exists(dest) else ''
        found = {s:(s in text) for s in needles}
        log['licences'][name] = dict(url=url, archive=dest.replace(ROOT+'/',''),
            fetched=ok, http=code, bytes=nb, sha256=sha_file(dest) if os.path.exists(dest) else None,
            needles_found=found)
        if not ok or not all(found.values()):
            raise Blocked(f'licence verify failed for {name}: fetched={ok} http={code} needles={found}')
    # CMU official page: conditional provenance; attempt + log, prior record stands
    dest = f'{EXT}/licences/clean_practise2_cmu.html'
    ok,code,nb = download('https://mocap.cs.cmu.edu/', dest, timeout=60)
    log['licences']['cmu'] = dict(url='https://mocap.cs.cmu.edu/', fetched=ok, http=code,
        bytes=nb, note='conditional provenance; acknowledgement mocap.cs.cmu.edu / NSF EIA-0196217; '
                       'derived CMU data never redistributed')

def acquire_100style(log, clips, arrays):
    # FW download links from archived licence page (individual BVH files)
    page = open(f'{EXT}/licences/clean_practise2_100style.html',errors='ignore').read()
    links = {}
    for m in re.finditer(r'href="(https://drive\.google\.com[^"]+)"[^>]*>([^<]+)</a>', page):
        name = html.unescape(m.group(2)).strip()
        if name.endswith('_FW.bvh'):
            links[name] = html.unescape(m.group(1))
    cuts = {}
    with open(f'{EXT}/100style/Frame_Cuts.csv') as f:
        for r in csv.DictReader(f): cuts[r['STYLE_NAME']] = r
    styles = []
    with open(f'{EXT}/100style/Dataset_List.csv') as f:
        for r in csv.DictReader(f): styles.append(r['Style Name'])
    styles = sorted(styles)
    qualified = []  # (style, dest, text, start, stop, frames_avail)
    for style in styles:
        if len(qualified) >= 10: break
        if style in SEEN_STYLES:
            log['candidates'].append(dict(dataset='100style', id=style, decision='skip-seen-style'))
            continue
        fn = f'{style}_FW.bvh'; dest = f'{EXT}/100style/{fn}'
        entry = dict(dataset='100style', id=style, file=fn)
        if fn not in links:
            entry.update(decision='reject', reason='no FW link on licence page')
            log['candidates'].append(entry); continue
        ok,code,nb = download(links[fn], dest)
        entry.update(source=links[fn], http=code, bytes=nb)
        if not ok:
            entry.update(decision='reject', reason='download failed')
            log['candidates'].append(entry); continue
        entry['sha256'] = sha_file(dest)
        text = open(dest, errors='ignore').read()
        if 'HIERARCHY' not in text[:2000]:
            entry.update(decision='reject', reason='not BVH text')
            log['candidates'].append(entry); continue
        r = cuts.get(style, {})
        start = int(r.get('FW_START') or 0)
        stop = r.get('FW_STOP'); stop = int(stop) if stop and stop != 'N/A' else None
        try:
            bvh = parse_bvh(text); picked = canonical(bvh)
            favail, step = frames_out_available(bvh, start, stop)
        except Exception as e:
            entry.update(decision='reject', reason=f'parse error {type(e).__name__}: {e}')
            log['candidates'].append(entry); continue
        entry.update(frames_out_available=int(favail), canonical_joints=len(picked))
        if len(picked) < len(CANON):
            entry.update(decision='reject', reason='canonical mapping failed')
        elif favail < 450:
            entry.update(decision='reject', reason='frames_out_available < 450')
        else:
            slot = 'F1' if len(qualified) < 8 else 'val_style'
            entry.update(decision='qualify', slot=slot)
            qualified.append((style, dest, text, start, stop, favail))
        log['candidates'].append(entry)
        print('100style', style, entry['decision'], entry.get('slot',''), flush=True)
    if len(qualified) < 10:
        raise Blocked(f'100STYLE: only {len(qualified)} qualifying new FW styles (<10 = 8 F1 + 2 val)')
    for i,(style,dest,text,start,stop,favail) in enumerate(qualified):
        slot = 'F1' if i < 8 else 'val_style'
        cap = 225 if slot=='F1' else 450
        conv,picked,bvh = convert(text, start, stop, cap=cap)
        assert conv is not None and len(conv['pos']) == cap, (style, len(conv['pos']))
        key = f'100style__{style}_FW'
        arrays[key+'__pos'] = conv['pos']
        clips.append(dict(dataset='100style', id=f'{style}_FW', label=f'{style}_FW',
            subject='actor1', split=slot, group=style, frames_out=int(len(conv['pos'])),
            frames_out_available=int(favail), cap_frames=cap, fps_out=conv['fps'],
            joints=picked, sha256_text=sha_bytes(text.encode()),
            source='https://www.ianxmason.com/100style/ (individual BVH)',
            licence='CC BY 4.0 (Ian Mason)'))

def accad_label(name):
    base = os.path.basename(name)
    if base.lower().endswith('.bvh'): base = base[:-4]
    return re.sub(r'^(Female1|Male1|Male2)_','',base)

def acquire_accad_male2(log, clips, arrays):
    dest = f'{EXT}/accad/Male2_bvh.zip'
    url = 'https://accad.osu.edu/sites/accad.osu.edu/files/Male2_bvh.zip'
    ok,code,nb = download(url, dest)
    log['accad_male2_bundle'] = dict(url=url, fetched=ok, http=code, bytes=nb,
        sha256=sha_file(dest) if os.path.exists(dest) else None)
    if not ok: raise Blocked(f'ACCAD Male2 bundle unobtainable: http={code}')
    with zipfile.ZipFile(dest) as z:
        names = sorted(z.namelist())
        inventory = [n for n in names]
        log['accad_male2_inventory'] = dict(n_entries=len(inventory),
            n_bvh=sum(1 for n in inventory if n.lower().endswith('.bvh')),
            filenames=inventory,
            inventory_sha256=sha_bytes('\n'.join(inventory).encode()))
        # qualification: filename code + mapping + frames only
        cand = []
        for name in inventory:
            if not name.lower().endswith('.bvh'): continue
            label = accad_label(name)
            m = re.match(r'^([A-D])0*(\d+)', label)
            family = m.group(1) if m else None
            cand.append(dict(name=name, label=label, family=family))
        def qualify(c):
            text = z.read(c['name']).decode('utf-8','ignore')
            try:
                bvh = parse_bvh(text); picked = canonical(bvh)
                favail, step = frames_out_available(bvh)
            except Exception as e:
                return dict(qualifies=False, reason=f'parse error {type(e).__name__}: {e}'), None
            capped_sections = min(10, min(favail,150)//15)
            q = len(picked)==len(CANON) and favail>=30
            return dict(qualifies=bool(q), frames_out_available=int(favail),
                        canonical_joints=len(picked), capped_sections=int(capped_sections),
                        reason='' if q else ('mapping failed' if len(picked)<len(CANON)
                                              else 'frames_out < 30')), text
        # Tier F2-A first: A/B/C only. D/other not prepared unless fallback needed.
        abc = [c for c in cand if c['family'] in ('A','B','C')]
        results = {}
        for c in abc:
            q,text = qualify(c); results[c['name']] = (q,text)
            log['candidates'].append(dict(dataset='accad_male2', id=c['label'],
                family=c['family'], **{k:v for k,v in q.items()}))
        qa = [c for c in abc if results[c['name']][0]['qualifies']]
        secs_a = sum(results[c['name']][0]['capped_sections'] for c in qa)
        print(f'Male2 tierA: {len(qa)} clips {secs_a} sections', flush=True)
        if len(qa) >= 6 and secs_a >= 100:
            tier, primary = 'F2-A', qa
        else:
            rest = [c for c in cand if c['family'] not in ('A','B','C')]
            for c in rest:
                q,text = qualify(c); results[c['name']] = (q,text)
                log['candidates'].append(dict(dataset='accad_male2', id=c['label'],
                    family=c['family'], **{k:v for k,v in q.items()}))
            qall = [c for c in cand if results[c['name']][0]['qualifies']]
            secs_all = sum(results[c['name']][0]['capped_sections'] for c in qall)
            print(f'Male2 tierB fallback: {len(qall)} clips {secs_all} sections', flush=True)
            if len(qall) < 6 or secs_all < 100:
                raise Blocked(f'ACCAD Male2 floors unmet both tiers: A={len(qa)}clips/{secs_a}sec '
                              f'all={len(qall)}clips/{secs_all}sec')
            tier, primary = 'F2-B', qall
        log['f2_tier'] = tier
        log['f2_primary_clips'] = len(primary)
        log['f2_nonprimary_names'] = [c['label'] for c in cand if c not in primary]
        for c in primary:
            q,text = results[c['name']]
            conv,picked,bvh = convert(text, cap=150)
            assert conv is not None
            fam = c['family'] if c['family'] else (re.match(r'^([A-Za-z]+)', c['label']).group(1)
                                                   if re.match(r'^([A-Za-z]+)', c['label']) else 'other')
            key = f"accad__Male2_{c['label']}"
            arrays[key+'__pos'] = conv['pos']
            clips.append(dict(dataset='accad', id=f"Male2_{c['label']}", label=c['label'],
                subject='Male2', split='F2', group=fam, frames_out=int(len(conv['pos'])),
                frames_out_available=q['frames_out_available'], cap_frames=150,
                fps_out=conv['fps'], joints=picked, sha256_text=sha_bytes(text.encode()),
                source=url, licence='CC BY 3.0 (ACCAD / Ohio State)'))

def acquire_cmu(log, clips, arrays):
    qualified = []
    for subj in range(1, 41):
        if len(qualified) >= 3: break
        if subj in CMU_USED:
            log['candidates'].append(dict(dataset='cmu', id=f'{subj:02d}_01', decision='skip-used-subject'))
            continue
        fn = f'{subj:02d}_01.bvh'; dest = f'{EXT}/cmu/{fn}'
        url = f'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/{subj:03d}/{fn}'
        entry = dict(dataset='cmu', id=fn[:-4], source=url)
        ok,code,nb = download(url, dest, timeout=120)
        entry.update(http=code, bytes=nb)
        if not ok:
            entry.update(decision='reject', reason='not obtainable from documented mirror')
            log['candidates'].append(entry); print('cmu',fn,'reject http',code,flush=True); continue
        entry['sha256'] = sha_file(dest)
        text = open(dest, errors='ignore').read()
        if 'HIERARCHY' not in text[:2000]:
            entry.update(decision='reject', reason='not BVH text')
            log['candidates'].append(entry); continue
        try:
            bvh = parse_bvh(text); picked = canonical(bvh)
            favail, step = frames_out_available(bvh, start=1)
        except Exception as e:
            entry.update(decision='reject', reason=f'parse error {type(e).__name__}: {e}')
            log['candidates'].append(entry); continue
        entry.update(frames_out_available=int(favail), canonical_joints=len(picked))
        if len(picked) < len(CANON):
            entry.update(decision='reject', reason='canonical mapping failed')
        elif favail < 225:
            entry.update(decision='reject', reason='frames_out_available < 225')
        else:
            slot = 'F3' if len(qualified) < 2 else 'val_cmu'
            entry.update(decision='qualify', slot=slot)
            qualified.append((subj, fn, text, favail))
        log['candidates'].append(entry)
        print('cmu', fn, entry['decision'], entry.get('slot',''), flush=True)
    if len(qualified) < 3:
        raise Blocked(f'CMU: only {len(qualified)} qualifying fresh subjects (<3) by subject 40')
    for i,(subj,fn,text,favail) in enumerate(qualified):
        slot = 'F3' if i < 2 else 'val_cmu'
        conv,picked,bvh = convert(text, start=1, cap=900)
        assert conv is not None
        key = f'cmu__{fn[:-4]}'
        arrays[key+'__pos'] = conv['pos']
        clips.append(dict(dataset='cmu', id=fn[:-4], label='unknown', subject=f'{subj:02d}',
            split=slot, group=f'{subj:02d}', frames_out=int(len(conv['pos'])),
            frames_out_available=int(favail), cap_frames=900, fps_out=conv['fps'],
            joints=picked, sha256_text=sha_bytes(text.encode()),
            source='CMU mocap.cs.cmu.edu via Bruce Hahne BVH conversion mirror una-dinosauria/cmu-mocap',
            licence='CMU free-use conditional, no resale/redistribution of data; ack mocap.cs.cmu.edu NSF EIA-0196217'))

def old_material(log):
    """Previously-seen material from examples/clean_data (train + ACCAD val carve)."""
    z = np.load(f'{ROOT}/examples/clean_data/practise_material.npz')
    secs = json.load(open(f'{ROOT}/examples/clean_data/sections.json'))
    man = json.load(open(f'{ROOT}/examples/clean_data/manifest.json'))
    clipmeta = {f"{c['dataset']}__{c['id']}": c for c in man['clips'] if 'error' not in c}
    male1_clips = sorted(c for c in clipmeta if c.startswith('accad__Male1_'))
    val_carve = {male1_clips[i] for i in range(len(male1_clips)) if i % 5 == 4}
    assert len(val_carve) == 13
    log['accad_val_carve_clips'] = sorted(c.split('__',1)[1] for c in val_carve)
    sections, arrays, clips_seen = [], {}, {}
    for s in secs:
        clip = s['clip']; meta = clipmeta[clip]
        split = 'val_accad' if clip in val_carve else 'train'
        group = meta['subject'] if meta['dataset']!='100style' else s['label'].rsplit('_',1)[0]
        sections.append(dict(clip=clip, dataset=meta['dataset'], label=s['label'],
            subject=s['subject'], split=split, group=str(group), start=int(s['start'])))
        if clip not in clips_seen:
            clips_seen[clip] = dict(dataset=meta['dataset'], id=meta['id'], label=meta['label'],
                subject=meta['subject'], split=split, group=str(group),
                frames_out=meta['frames_out'], fps_out=meta['fps_out'], joints=meta['joints'],
                sha256_text=meta.get('sha256_text'), source=meta['source'], licence=meta['licence'],
                old_split=meta['split'])
            arrays[clip+'__pos'] = z[clip+'__pos']
    return sections, list(clips_seen.values()), arrays

def acquire():
    assert sha_file(f'{ROOT}/docs/CLEAN_PRACTISE2_PROTOCOL.md') == PROTOCOL_SHA
    assert sha_file(f'{ROOT}/docs/team_handoffs/VERIFIER_CLEAN_PRACTISE2.md') == VERIFIER_SHA
    os.makedirs(OUT, exist_ok=True)
    log = dict(protocol_sha256=PROTOCOL_SHA, verifier_sha256=VERIFIER_SHA,
               licences={}, candidates=[])
    clips, arrays = [], {}
    try:
        licence_archive(log)
        acquire_100style(log, clips, arrays)
        acquire_accad_male2(log, clips, arrays)
        acquire_cmu(log, clips, arrays)
    except Blocked as e:
        log['blocked'] = str(e)
        dump(log, f'{OUT}/acquisition_log.json')
        print('BLOCKED:', e); raise
    old_sections, old_clips, old_arrays = old_material(log)
    arrays.update(old_arrays)
    sections = list(old_sections)
    for c in clips:
        key = f"{c['dataset']}__{c['id']}"
        n = c['frames_out'] // 15
        if c['split'] == 'F1': n = min(n, 15)
        if c['split'] == 'val_style': n = min(n, 30)
        if c['split'] == 'F2': n = min(n, 10)
        c['sections'] = int(n)
        for i in range(n):
            sections.append(dict(clip=key, dataset=c['dataset'], label=c['label'],
                subject=c['subject'], split=c['split'], group=str(c['group']), start=int(i*15)))
    for c in old_clips:
        c['sections'] = sum(1 for s in sections if s['clip']==f"{c['dataset']}__{c['id']}")
    all_clips = old_clips + clips
    # integrity asserts (amendment A7)
    from collections import Counter
    cnt = Counter(s['split'] for s in sections)
    train = [s for s in sections if s['split']=='train']
    breakdown = dict(
        style100=sum(1 for s in train if s['dataset']=='100style'),
        accad_female1=sum(1 for s in train if s['subject']=='Female1'),
        accad_male1=sum(1 for s in train if s['subject']=='Male1'),
        cmu=sum(1 for s in train if s['dataset']=='cmu'))
    assert breakdown == dict(style100=555, accad_female1=618, accad_male1=305, cmu=188), breakdown
    assert cnt['train'] == 1666 and cnt['val_accad'] == 74 and cnt['val_style'] == 60 and cnt['F1'] == 120, cnt
    assert cnt['F2'] >= 100 and sum(1 for c in clips if c['split']=='F2') >= 6
    assert cnt['F3'] >= 30 and cnt['val_cmu'] >= 15
    clip_splits = {}
    for s in sections:
        assert clip_splits.setdefault(s['clip'], s['split']) == s['split'], s['clip']
    assert not any('aist' in s['clip'] for s in sections)
    assert not any(s['subject']=='Male2' and s['split']!='F2' for s in sections)
    assert not any(s['subject']=='Female1' and s['split']!='train' for s in sections)
    train_clips = {s['clip'] for s in train}
    assert len(train_clips) == 161, len(train_clips)
    train_subjects = {(s['dataset'],s['subject']) for s in train}
    # 100style actor1 + Female1 + Male1 + 14 CMU subjects = 17
    assert len(train_subjects) == 17, train_subjects
    X = np.stack([arrays[s['clip']+'__pos'][s['start']:s['start']+15] for s in sections]).astype(np.float64)
    assert X.shape[1:] == (15,17,3) and np.isfinite(X).all()
    np.savez_compressed(f'{OUT}/prepared_sections.npz', X=X)
    manifest = dict(protocol_sha256=PROTOCOL_SHA, verifier_sha256=VERIFIER_SHA,
        canon_joints=CANON, target_fps=15, W=15,
        normalisation='root-relative, divided by median head-hips + hips-ankle length (whole prepared clip)',
        counts=dict(cnt), train_breakdown=breakdown, train_clips=161, train_subjects=17,
        f2_tier=log.get('f2_tier'), clips=all_clips, sections=sections)
    msha = dump(manifest, f'{OUT}/split_manifest.json')
    log['split_manifest_sha256'] = msha
    log['counts'] = dict(cnt); log['train_breakdown'] = breakdown
    dump(log, f'{OUT}/acquisition_log.json')
    # sha256 manifest of new raw files (hashes only; raw stays gitignored)
    lines = []
    for e in log['candidates']:
        if e.get('sha256'):
            lines.append(f"{e['sha256']}  {e['dataset']}/{e.get('file') or e['id']}")
    if log.get('accad_male2_bundle',{}).get('sha256'):
        lines.append(f"{log['accad_male2_bundle']['sha256']}  accad/Male2_bvh.zip")
    open(f'{OUT}/SHA256SUMS.txt','w').write('\n'.join(sorted(set(lines)))+'\n')
    print('ACQUIRE OK counts', dict(cnt), 'tier', log.get('f2_tier'), 'manifest', msha)
    return manifest, log

# ============================ MODEL / LOSS ============================
def feats(X):
    v_last = X[:,7]-X[:,6]; v_prev = X[:,6]-X[:,5]
    v_mean = (X[:,7]-X[:,0])/7.0; accel = v_last-v_prev
    return np.stack([v_last,v_mean,accel],axis=1)  # n,3,17,3

def init_params():
    theta = np.zeros((7,3)); h = np.arange(1,8.)
    theta[:,0] = 0.5*h; theta[:,1] = 0.5*h
    return theta, np.ones(6)

def predict(theta, gain, F, last):
    base = np.einsum('hk,nkjc->nhjc', theta, F)
    return last[:,None] + base * gain[GROUPS][None,None,:,None]

def loss_and_grad(theta, gain, F1, last1, Y1, tau, full=True):
    """One section. F1 (3,17,3), last1 (17,3), Y1 (7,17,3).
    L = 400*Lpos + Ldir + Lspace (full) or 400*Lpos (ablation)."""
    base = np.einsum('hk,kjc->hjc', theta, F1)          # 7,17,3
    P = last1[None] + base * gain[GROUPS][None,:,None]
    err = P - Y1
    Lpos = float(np.mean(err**2))
    dP = 400.0 * 2.0 * err / err.size
    Ldir = Lspace = 0.0; n_included = 0
    if full:
        Pfull = np.concatenate([last1[None], P], axis=0)   # 8,17,3
        Yfull = np.concatenate([last1[None], Y1], axis=0)
        dp = np.diff(Pfull, axis=0); dt = np.diff(Yfull, axis=0)  # 7,17,3
        dP_extra = np.zeros_like(P)
        # direction: flattened step cosine, tau mask on true norm
        dpf = dp.reshape(7,-1); dtf = dt.reshape(7,-1)
        ndp = np.linalg.norm(dpf,axis=1); ndt = np.linalg.norm(dtf,axis=1)
        mask = ndt > tau; n_included = int(mask.sum())
        if n_included:
            cos = np.sum(dpf*dtf,axis=1)/(ndp*ndt+1e-12)
            Ldir = float(np.mean(1.0-cos[mask]))
            g = np.zeros_like(dpf)
            denom = (ndp*ndt+1e-12)
            safe = np.maximum(ndp,1e-12)
            dcos = dtf/denom[:,None] - (np.sum(dpf*dtf,axis=1)*ndt/denom**2)[:,None]*(dpf/safe[:,None])
            g[mask] = -dcos[mask]/n_included
            g = g.reshape(7,17,3)
            dP_extra += g; dP_extra[:-1] -= g[1:]
        # spacing: per-group log ratio
        eps = 1e-4
        step_p = np.linalg.norm(dp,axis=2); step_t = np.linalg.norm(dt,axis=2)  # 7,17
        gspace = np.zeros_like(dp)
        for gi in range(6):
            sel = GROUPS==gi
            a = step_p[:,sel].mean(); b = step_t[:,sel].mean()
            r = (a+eps)/(b+eps); rc = min(max(r,0.05),4.0)
            Lspace += float(np.log(rc)**2)/6.0
            if 0.05 < r < 4.0:
                dterm_da = (2.0*np.log(rc)/rc) * (1.0/(b+eps)) / 6.0
                norms = np.maximum(step_p[:,sel],1e-12)
                gspace[:,sel] = dterm_da * (dp[:,sel]/norms[:,:,None]) / (7*sel.sum())
        dP_extra += gspace; dP_extra[:-1] -= gspace[1:]
        dP = dP + dP_extra
    L = 400.0*Lpos + (Ldir+Lspace if full else 0.0)
    dtheta = np.einsum('hjc,kjc->hk', dP*gain[GROUPS][None,:,None], F1)
    dgain = np.array([np.sum(dP[:,GROUPS==g]*base[:,GROUPS==g]) for g in range(6)])
    return L, dtheta, dgain, dict(Lpos=Lpos,Ldir=Ldir,Lspace=Lspace,n_included=n_included)

def gradient_check(Ftr, last_tr, Ytr, tau):
    theta,gain = init_params()
    rng = np.random.default_rng(0)
    theta = theta + rng.normal(0,0.05,theta.shape); gain = gain + rng.normal(0,0.05,6)
    worst = 0.0; details=[]
    for idx in [0, len(Ftr)//2, len(Ftr)-1]:
        L,dt_,dg,info = loss_and_grad(theta,gain,Ftr[idx],last_tr[idx],Ytr[idx],tau,full=True)
        ana = np.concatenate([dt_.ravel(), dg])
        num = np.zeros_like(ana); h=1e-6
        flat = np.concatenate([theta.ravel(), gain])
        for i in range(len(flat)):
            orig = flat[i]
            flat[i]=orig+h; th=flat[:21].reshape(7,3); ga=flat[21:]
            Lp,_,_,_ = loss_and_grad(th,ga,Ftr[idx],last_tr[idx],Ytr[idx],tau,full=True)
            flat[i]=orig-h; th=flat[:21].reshape(7,3); ga=flat[21:]
            Lm,_,_,_ = loss_and_grad(th,ga,Ftr[idx],last_tr[idx],Ytr[idx],tau,full=True)
            flat[i]=orig; num[i]=(Lp-Lm)/(2*h)
        rel = float(np.linalg.norm(ana-num)/max(np.linalg.norm(num),1e-12))
        worst = max(worst, rel); details.append(dict(section=int(idx), rel_error=rel, **info))
    return dict(worst_rel_error=worst, pass_=bool(worst<1e-4), details=details)

def train_arm(Ftr, Ytr, last_tr, seed, full, max_epoch=50):
    theta,gain = init_params()
    mt,vt = np.zeros_like(theta),np.zeros_like(theta)
    mg,vg = np.zeros_like(gain),np.zeros_like(gain)
    rng = np.random.default_rng(seed); step=0; snaps={}
    counts = np.zeros(len(Ftr),dtype=int)
    t0=time.time()
    for epoch in range(1,max_epoch+1):
        for i in rng.permutation(len(Ftr)):
            counts[i]+=1; step+=1
            L,dtheta,dgain,info = loss_and_grad(theta,gain,Ftr[i],last_tr[i],Ytr[i],TAU,full=full)
            if not (np.isfinite(L) and np.isfinite(dtheta).all() and np.isfinite(dgain).all()):
                raise RuntimeError(f'NaN/Inf in training seed={seed} full={full} step={step}')
            for p,g,m,v in [(theta,dtheta,mt,vt),(gain,dgain,mg,vg)]:
                m[:]=0.9*m+0.1*g; v[:]=0.999*v+0.001*g*g
                mh=m/(1-0.9**step); vh=v/(1-0.999**step)
                p[:]-=0.01*mh/(np.sqrt(vh)+1e-8)
            gain[:]=np.clip(gain,0.0,2.0)
        if epoch in LADDER:
            snaps[epoch]=dict(theta=theta.copy(),gain=gain.copy(),counts=counts.copy(),
                              wall_s=round(time.time()-t0,2))
    return snaps

TAU = None  # set in train stage from new train, recorded in config

# ============================ METRICS ============================
def section_metrics(pred, Xsec, tau):
    Y = Xsec[:,8:15]
    per_sec = np.mean(np.abs(pred-Y),axis=(1,2,3))
    full_pred = np.concatenate([Xsec[:,7:8],pred],axis=1)
    full_true = Xsec[:,7:15]
    sp = np.linalg.norm(np.diff(full_pred,axis=1),axis=3).mean()
    st = np.linalg.norm(np.diff(full_true,axis=1),axis=3).mean()
    dp = np.diff(full_pred,axis=1).reshape(len(Xsec),7,-1)
    dt = np.diff(full_true,axis=1).reshape(len(Xsec),7,-1)
    ndt=np.linalg.norm(dt,axis=2); ndp=np.linalg.norm(dp,axis=2)
    mask = ndt>tau
    cos = np.sum(dp*dt,axis=2)/np.maximum(ndp*ndt,1e-12)
    # net displacement diagnostic (A6)
    net_p = pred[:,6]-Xsec[:,7]; net_t = Y[:,6]-Xsec[:,7]
    denom = np.linalg.norm(net_t,axis=2).mean()
    net_ratio = float(np.linalg.norm(net_p,axis=2).mean()/denom) if denom>0 else None
    fp = net_p.reshape(len(Xsec),-1); ft = net_t.reshape(len(Xsec),-1)
    ncos = np.sum(fp*ft,axis=1)/(np.linalg.norm(fp,axis=1)*np.linalg.norm(ft,axis=1)+1e-12)
    return dict(mae=float(per_sec.mean()), mae_median=float(np.median(per_sec)),
        spacing=float(sp/st) if st>0 else None,
        direction_cos=float(cos[mask].mean()) if mask.any() else None,
        direction_coverage=float(mask.mean()),
        net_ratio=net_ratio, net_true_mean=float(denom),
        net_cos=float(ncos.mean()), net_cos_coverage=1.0,
        per_sec_mae=per_sec)

def med_metrics(metric_list):
    out={}
    for k in metric_list[0]:
        if k=='per_sec_mae': continue
        vals=[m[k] for m in metric_list if m[k] is not None]
        out[k]=float(np.median(vals)) if vals else None
    out['per_seed']=[{k:v for k,v in m.items() if k!='per_sec_mae'} for m in metric_list]
    return out

def action_key(label):
    m=re.match(r'^([A-D])0*(\d+)', label or '')
    return f'{m.group(1)}{int(m.group(2)):02d}' if m else None

# ============================ TRAIN / SCORE ============================
def train_stage():
    global TAU
    t_start=time.time()
    assert sha_file(f'{ROOT}/docs/CLEAN_PRACTISE2_PROTOCOL.md')==PROTOCOL_SHA
    assert sha_file(f'{ROOT}/docs/team_handoffs/VERIFIER_CLEAN_PRACTISE2.md')==VERIFIER_SHA
    manifest=json.load(open(f'{OUT}/split_manifest.json'))
    msha=sha_file(f'{OUT}/split_manifest.json')
    secs=manifest['sections']
    X=np.load(f'{OUT}/prepared_sections.npz')['X']
    assert X.shape==(len(secs),15,17,3) and np.isfinite(X).all()
    splits=np.array([s['split'] for s in secs]); clips=np.array([s['clip'] for s in secs])
    F=feats(X); last=X[:,7]; Y=X[:,8:15]
    idx={name:np.where(splits==name)[0] for name in
         ['train','val_style','val_accad','val_cmu','F1','F2','F3']}
    tr=idx['train']; assert len(tr)==1666
    # tau from new train only
    train_step=np.linalg.norm(np.diff(X[tr,7:15],axis=1).reshape(len(tr),7,-1),axis=2)
    TAU=float(np.median(train_step)*0.1)
    ldir_empty=int(sum(1 for r in train_step if not (r>TAU).any()))
    # config frozen before training
    train_extent={ax:[float(X[tr][:,:,:,i].min()),float(X[tr][:,:,:,i].max())]
                  for i,ax in enumerate('xyz')}
    config=dict(protocol_sha256=PROTOCOL_SHA, verifier_sha256=VERIFIER_SHA,
        split_manifest_sha256=msha, code_sha256=sha_file(__file__),
        model='pred_h=X7+gain[group]*sum_k theta[h,k]*feat[k], feats v_last/v_mean/accel',
        params=27, param_derivation='theta 7x3=21 + gain 6 = 27 (cap 32)',
        params_vs='27 vs 1666 train sections / 161 clips / 17 subjects',
        init='theta[:,0]=theta[:,1]=0.5h, theta[:,2]=0, gain=1',
        optimiser='online Adam lr0.01 batch1 gain clip [0,2] order shuffled per epoch',
        loss_main='400*L_pos + 1.0*L_dir + 1.0*L_space', loss_ablation='400*L_pos',
        tau=TAU, tau_rule='0.1*median train true step norm (flattened 17x3)',
        ldir_empty_train_sections=ldir_empty,
        seeds=SEEDS, ladder_epochs=LADDER, shuffled_permutation_seed=999,
        dose_selection='lowest equal-weight mean of 3 val subgroup median-seed MAE/freeze ratios, ties smaller',
        video_seed_rule='median seed by val score at selected dose (main arm)',
        video_axis_limits_from_train=train_extent, f2_tier=manifest.get('f2_tier'),
        counts=manifest['counts'])
    config_sha=dump(config,f'{OUT}/config.json')
    # gradient check before training
    gc=gradient_check(F[tr],last[tr],Y[tr],TAU)
    print('gradient check worst rel',gc['worst_rel_error'],flush=True)
    assert gc['pass_'], gc
    # controls
    def freeze(i): return np.repeat(last[i][:,None],7,axis=1)
    def cv(i): return last[i][:,None]+np.arange(1,8)[None,:,None,None]*(X[i,7]-X[i,6])[:,None]
    delta_tr=Y[tr]-last[tr][:,None]; global_mean=delta_tr.mean(axis=0)
    by_key={}
    for j,i in enumerate(tr):
        if secs[i]['dataset']=='accad':
            k=action_key(secs[i]['label'])
            if k: by_key.setdefault(k,[]).append(delta_tr[j])
    mean_by={k:np.mean(v,axis=0) for k,v in by_key.items() if len(v)>=3}
    mean_label_scalars=(len(mean_by)+1)*7*17*3
    def mean_label(i):
        out=[]; matched=0
        for j in i:
            d=None
            if secs[j]['dataset']=='accad':
                k=action_key(secs[j]['label'])
                if k in mean_by: d=mean_by[k]; matched+=1
            out.append(last[j][None]+(d if d is not None else global_mean))
        return np.stack(out), (matched/len(i) if len(i) else 0.0)
    # train arms paired
    perm=np.random.default_rng(999).permutation(len(tr))
    arm_defs=[('main',Y[tr],True),('ablation',Y[tr],False),('shuffled',Y[tr][perm],True)]
    arms={}
    for name,Ytr,full in arm_defs:
        arms[name]={}
        for seed in SEEDS:
            arms[name][seed]=train_arm(F[tr],Ytr,last[tr],seed,full)
            print(name,seed,'done',round(time.time()-t_start,1),flush=True)
    def arm_pred(name,ep,seed,i):
        s=arms[name][seed][ep]; return predict(s['theta'],s['gain'],F[i],last[i])
    def arm_metrics(name,ep,i):
        return med_metrics([section_metrics(arm_pred(name,ep,seed,i),X[i],TAU) for seed in SEEDS])
    def ctrl_metrics(kind,i):
        if kind=='freeze': p=freeze(i)
        elif kind=='cv': p=cv(i)
        elif kind=='mean_label': p,_=mean_label(i)
        m=section_metrics(p,X[i],TAU); m.pop('per_sec_mae'); return m
    # ---- val ladder + selection + gate ----
    val_groups=['val_style','val_accad','val_cmu']
    val_ladder={}
    for ep in LADDER:
        row={}
        for g in val_groups:
            i=idx[g]; mm=arm_metrics('main',ep,i); fz=ctrl_metrics('freeze',i)
            row[g]=dict(main_mae=mm['mae'],freeze_mae=fz['mae'],ratio=mm['mae']/fz['mae'],
                        main_spacing=mm['spacing'],main_cos=mm['direction_cos'])
        row['score_equal_weight']=float(np.mean([row[g]['ratio'] for g in val_groups]))
        val_ladder[str(ep)]=row
    sel=min(LADDER,key=lambda e:(val_ladder[str(e)]['score_equal_weight'],e))
    # median seed by val score at selected dose
    seed_scores={}
    for seed in SEEDS:
        ratios=[]
        for g in val_groups:
            i=idx[g]
            mae_s=float(np.mean(np.abs(arm_pred('main',sel,seed,i)-Y[i])))
            ratios.append(mae_s/ctrl_metrics('freeze',i)['mae'])
        seed_scores[seed]=float(np.mean(ratios))
    med_seed=sorted(SEEDS,key=lambda s:seed_scores[s])[1]
    val_table={}
    for g in val_groups:
        i=idx[g]
        val_table[g]=dict(n=int(len(i)),
            main=arm_metrics('main',sel,i), ablation=arm_metrics('ablation',sel,i),
            shuffled=arm_metrics('shuffled',sel,i), main_1epoch=arm_metrics('main',1,i),
            freeze=ctrl_metrics('freeze',i), mean_label=ctrl_metrics('mean_label',i),
            mean_label_match_rate=mean_label(i)[1], cv=ctrl_metrics('cv',i))
    def eq_ratio(arm,base):
        return float(np.mean([val_table[g][arm]['mae']/val_table[g][base]['mae'] for g in val_groups]))
    gate_checks=dict(
        a_each_subgroup_mae_le_095_freeze=all(val_table[g]['main']['mae']<=0.95*val_table[g]['freeze']['mae'] for g in val_groups),
        a_equal_weight_le_090_freeze=eq_ratio('main','freeze')<=0.90,
        b_equal_weight_le_095_shuffled=eq_ratio('main','shuffled')<=0.95,
        c_spacing_055_145_each=all(0.55<=val_table[g]['main']['spacing']<=1.45 for g in val_groups),
        d_cos_ge_020_each=all(val_table[g]['main']['direction_cos']>=0.20 for g in val_groups),
        e_spacing_closer_than_ablation_by_005=(
            float(np.mean([abs(val_table[g]['ablation']['spacing']-1) for g in val_groups]))-
            float(np.mean([abs(val_table[g]['main']['spacing']-1) for g in val_groups])))>=0.05)
    gate=bool(all(gate_checks.values()))
    rep=bool(sel>1 and val_ladder[str(sel)]['score_equal_weight']<=0.95*val_ladder['1']['score_equal_weight'])
    print('VAL sel',sel,'gate',gate,gate_checks,'rep',rep,flush=True)
    # ---- ledger ----
    ledger=dict(config_sha256=config_sha, split_manifest_sha256=msha,
        protocol_sha256=PROTOCOL_SHA, verifier_sha256=VERIFIER_SHA,
        code_sha256=config['code_sha256'], tau=TAU,
        ldir_empty_train_sections=ldir_empty, epoch_presentations=1666,
        batch_size=1, lr=0.01, order_seeds=SEEDS, permutation_seed=999,
        gradient_check=gc, entries=[])
    from collections import Counter
    train_meta=[secs[i] for i in tr]
    for name,_,_ in arm_defs:
        for seed in SEEDS:
            for ep in LADDER:
                counts=arms[name][seed][ep]['counts']
                assert counts.sum()==ep*1666 and counts.min()==counts.max()==ep
                per_ds=Counter(); per_clip=Counter(); per_subj=Counter(); per_label=Counter()
                for j,m in enumerate(train_meta):
                    c=int(counts[j]); per_ds[m['dataset']]+=c; per_clip[m['clip']]+=c
                    per_subj[f"{m['dataset']}:{m['subject']}"]+=c; per_label[m['label']]+=c
                assert sum(per_ds.values())==sum(per_clip.values())==ep*1666
                ledger['entries'].append(dict(arm=name,seed=seed,epochs=ep,
                    presentations=int(ep*1666), optimiser_steps=int(ep*1666),
                    per_section_uniform=int(ep), per_dataset=dict(per_ds),
                    per_subject=dict(per_subj), per_clip=dict(per_clip),
                    per_label=dict(per_label), wall_s=arms[name][seed][ep]['wall_s']))
    ledger['reconciliation']='sum sections = sum clips = epochs*1666 asserted per entry'
    dump(ledger,f'{OUT}/ledger.json')
    results=dict(card=CARD, config=config, config_sha256=config_sha,
        split_manifest_sha256=msha, gradient_check=gc,
        selected_dose_epochs=sel, median_seed_by_val=med_seed, seed_val_scores=seed_scores,
        val_ladder=val_ladder, val_table=val_table, val_gate_pass=gate,
        val_gate_checks=gate_checks,
        val_equal_weight_ratios=dict(main_freeze=eq_ratio('main','freeze'),
                                     main_shuffled=eq_ratio('main','shuffled')),
        repetition_helped_val=rep, mean_label_keys=len(mean_by),
        mean_label_control_scalars=mean_label_scalars,
        mean_label_scalar_formula=f'({len(mean_by)} keys + 1 global) x 7x17x3 = {mean_label_scalars}',
        exams=None, verdict=None, kills=[])
    if not gate:
        results['verdict']='FAIL val gate; exams unopened'
        i=idx['val_style'][:1]
        make_video(X,secs,int(i[0]),arm_pred('main',sel,med_seed,i)[0],
                   arm_pred('ablation',sel,med_seed,i)[0],freeze(i)[0],
                   f'{OUT}/skeleton_val_actual_main_ablation_freeze.mp4',
                   'val first 100STYLE section (gate failed, exams unopened)',train_extent)
        results['video']=f'{OUT}/skeleton_val_actual_main_ablation_freeze.mp4'
        results['wall_s']=round(time.time()-t_start,1)
        dump(results,f'{OUT}/results.json')
        write_report(results,manifest)
        print('VERDICT',results['verdict']); return results
    # ---- predictions written + hashed BEFORE exam scoring ----
    preds={}
    for ename in ['F1','F2','F3']:
        i=idx[ename]
        for name in ['main','ablation','shuffled']:
            for seed in SEEDS:
                preds[f'{ename}__{name}_seed{seed}']=arm_pred(name,sel,seed,i)
            preds[f'{ename}__{name}_1epoch_seed{med_seed}']=arm_pred(name,1,med_seed,i) if name=='main' else arm_pred(name,sel,med_seed,i)
        preds[f'{ename}__freeze']=freeze(i); preds[f'{ename}__cv']=cv(i)
        preds[f'{ename}__mean_label']=mean_label(i)[0]
    np.savez_compressed(f'{OUT}/exam_predictions.npz',**preds)
    pred_sha=sha_file(f'{OUT}/exam_predictions.npz')
    results['exam_predictions_sha256']=pred_sha
    print('predictions hashed',pred_sha,flush=True)
    # ---- score once, per exam, never pooled ----
    exams={}
    for ename in ['F1','F2','F3']:
        i=idx[ename]
        tab=dict(n=int(len(i)), n_clips=int(len(set(clips[i]))),
                 groups=sorted(set(secs[j]['group'] for j in i)))
        for name in ['main','ablation','shuffled']:
            tab[name]=med_metrics([section_metrics(preds[f'{ename}__{name}_seed{seed}'],X[i],TAU)
                                   for seed in SEEDS])
        tab['main_1epoch']=section_metrics(preds[f'{ename}__main_1epoch_seed{med_seed}'],X[i],TAU)
        tab['main_1epoch'].pop('per_sec_mae')
        for kind in ['freeze','cv','mean_label']:
            m=section_metrics(preds[f'{ename}__{kind}'],X[i],TAU); m.pop('per_sec_mae'); tab[kind]=m
        tab['mean_label_match_rate']=mean_label(i)[1]
        # per clip (median-of-seeds MAE) + per group
        def subgroup(keyfn):
            out={}
            for key in sorted(set(keyfn(j) for j in i)):
                pos=np.array([p for p,j in enumerate(i) if keyfn(j)==key]); gi=i[pos]
                entry=dict(n=int(len(gi)))
                for name in ['main','ablation','shuffled']:
                    entry[name]=med_metrics([section_metrics(
                        preds[f'{ename}__{name}_seed{seed}'][pos],X[gi],TAU) for seed in SEEDS])
                for kind in ['freeze','cv','mean_label']:
                    m=section_metrics(preds[f'{ename}__{kind}'][pos],X[gi],TAU)
                    m.pop('per_sec_mae'); entry[kind]=m
                entry['mean_label_match_rate']=mean_label(gi)[1]
                out[str(key)]=entry
            return out
        tab['per_clip']=subgroup(lambda j:clips[j])
        tab['per_group']=subgroup(lambda j:secs[j]['group'])
        # near-duplicate: mean-centred all-joint context cosine exam vs train
        def ctx(ii):
            c=X[ii,:8].reshape(len(ii),-1); c=c-c.mean(axis=1,keepdims=True)
            return c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-12)
        ctr=ctx(tr); sims=[]
        for s0 in range(0,len(i),64):
            sims.append((ctx(i[s0:s0+64])@ctr.T).max(axis=1))
        sims=np.concatenate(sims)
        train_ctx_hashes={hashlib.sha256(X[j,:8].tobytes()).hexdigest() for j in tr}
        exact=sum(1 for j in i if hashlib.sha256(X[j,:8].tobytes()).hexdigest() in train_ctx_hashes)
        tab['near_duplicate']=dict(max_cos=float(sims.max()),
            median_max_cos=float(np.median(sims)), exact_duplicate_contexts=int(exact))
        # bars
        m,a,s_,fz,ml,cvm=tab['main'],tab['ablation'],tab['shuffled'],tab['freeze'],tab['mean_label'],tab['cv']
        clip_ok=all(v['main']['mae']<=1.25*v['freeze']['mae'] for v in tab['per_clip'].values())
        if ename=='F1':
            wins=sum(1 for v in tab['per_group'].values() if v['main']['mae']<v['freeze']['mae'])
            win_ok=wins>=6; win_desc=f'{wins}/8 styles win vs freeze (need >=6)'
            subfloor=all(0.50<=v['main']['spacing']<=1.50 for v in tab['per_group'].values())
        elif ename=='F2':
            wins=sum(1 for v in tab['per_clip'].values() if v['main']['mae']<v['freeze']['mae'])
            win_ok=wins>=0.70*len(tab['per_clip']); win_desc=f'{wins}/{len(tab["per_clip"])} clips win vs freeze (need >=70%)'
            subfloor=all(0.50<=v['main']['spacing']<=1.50 for v in tab['per_group'].values() if v['n']>=10)
        else:
            wins=sum(1 for v in tab['per_group'].values() if v['main']['mae']<=1.05*v['freeze']['mae'])
            win_ok=all(v['main']['mae']<=1.05*v['freeze']['mae'] for v in tab['per_group'].values())
            win_desc=f'{wins}/{len(tab["per_group"])} subjects <=1.05x freeze (need all)'
            subfloor=all(0.50<=v['main']['spacing']<=1.50 for v in tab['per_group'].values())
        bars=dict(
            B1=bool(m['mae']<=0.90*fz['mae']),
            B2=bool(m['mae']<=0.95*ml['mae']),
            B3=bool(m['mae']<=0.95*s_['mae'] and s_['mae']>0.90*fz['mae']),
            B4=bool(0.60<=m['spacing']<=1.40 and abs(m['spacing']-1)<abs(s_['spacing']-1) and subfloor),
            B5=bool(m['direction_cos']>=0.20 and m['direction_cos']>=s_['direction_cos']+0.10),
            B6=bool(clip_ok and win_ok),
            B7=bool(abs(a['spacing']-1)-abs(m['spacing']-1)>=0.10
                    and m['direction_cos']>=a['direction_cos']-0.02
                    and m['mae']<=1.05*a['mae']),
            cv_guard=bool(m['mae']<=1.05*cvm['mae']))
        margins=dict(
            B1_mae_ratio_vs_freeze=m['mae']/fz['mae'], B2_mae_ratio_vs_mean_label=m['mae']/ml['mae'],
            B2_wording=('vs mostly-global mean' if ename=='F2' and tab['mean_label_match_rate']<0.80 else 'vs mean-label'),
            B3_mae_ratio_vs_shuffled=m['mae']/s_['mae'], shuffled_mae_ratio_vs_freeze=s_['mae']/fz['mae'],
            B4_spacing=m['spacing'], B4_shuffled_spacing=s_['spacing'], B4_subfloor_pass=bool(subfloor),
            B5_cos=m['direction_cos'], B5_shuffled_cos=s_['direction_cos'],
            B6_every_clip_le_125_freeze=bool(clip_ok), B6_win=win_desc,
            B7_spacing_gain_vs_ablation=float(abs(a['spacing']-1)-abs(m['spacing']-1)),
            B7_cos_diff_vs_ablation=float(m['direction_cos']-a['direction_cos']),
            B7_mae_ratio_vs_ablation=m['mae']/a['mae'],
            cv_mae_ratio=m['mae']/cvm['mae'],
            net_ratio_main=m['net_ratio'],
            net_wording_guard=bool(bars['B4'] and not (0.40<=m['net_ratio']<=1.60)))
        tab['bars']=bars; tab['margins']=margins
        tab['exam_pass']=bool(all(bars[k] for k in ['B1','B2','B3','B4','B5','B6']))
        exams[ename]=tab
        print(ename,'pass',tab['exam_pass'],bars,flush=True)
    results['exams']=exams
    # kills
    kills=[]
    if sum(1 for e in exams.values() if e['shuffled']['mae']<=1.02*e['main']['mae'])>=2:
        kills.append('shuffled within 2% of main MAE in >=2 exams')
    if any(e['shuffled']['mae']<=0.90*e['freeze']['mae'] for e in exams.values()):
        kills.append('shuffled passes B1 somewhere')
    if sum(1 for e in exams.values() if not e['bars']['B1'])>=2:
        kills.append('freeze beats main margin (B1 fail) in >=2 exams')
    if any(not (0.40<=e['main']['spacing']<=1.60) for e in exams.values()):
        kills.append('spacing outside [0.40,1.60] in an exam')
    if sum(1 for e in exams.values() if e['main']['direction_cos']<=e['shuffled']['direction_cos'])>=2:
        kills.append('cos <= shuffled in >=2 exams')
    results['kills']=kills
    npass=sum(e['exam_pass'] for e in exams.values())
    b7=sum(e['bars']['B7'] for e in exams.values())
    spacing_regress=any(abs(e['main']['spacing']-1)-abs(e['ablation']['spacing']-1)>0.05
                        for e in exams.values())
    if kills:
        verdict=f"FAIL (kill: {'; '.join(kills)}); {npass}/3 exams B1-B6"
    elif npass==3 and b7>=2 and not spacing_regress:
        verdict='FULL PASS (3/3 exams + B7 objective effect)'
    elif npass==3:
        verdict='practise PASS, objective effect NOT shown (3/3 exams, B7 rule unmet)'
    elif npass==2:
        failed=[k for k,e in exams.items() if not e['exam_pass']]
        verdict=f"partial 2/3; failed {','.join(failed)}"
    else:
        verdict=f'FAIL {npass}/3 exams'
    results['verdict']=verdict; results['exams_passed']=npass; results['b7_passed']=b7
    # video: first F1 section (first style alphabetically, start 0), median-by-val seed
    i1=idx['F1']; first=int(i1[0])
    make_video(X,secs,first,preds[f'F1__main_seed{med_seed}'][0],
               preds[f'F1__ablation_seed{med_seed}'][0],preds['F1__freeze'][0],
               f'{OUT}/skeleton_F1_actual_main_ablation_freeze.mp4',
               'F1 first section',train_extent)
    results['video']=f'{OUT}/skeleton_F1_actual_main_ablation_freeze.mp4'
    results['wall_s']=round(time.time()-t_start,1)
    dump(results,f'{OUT}/results.json')
    write_report(results,manifest)
    print('VERDICT',verdict)
    return results

BONES=[(0,1),(1,2),(2,3),(3,4),(2,5),(5,6),(6,7),(2,8),(8,9),(9,10),
       (0,11),(11,12),(12,13),(0,14),(14,15),(15,16)]
def make_video(X,secs,i,pred,abl,frz,path,label,extent):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, FFMpegWriter
    actual=X[i]
    panels=[('actual',actual),
            ('main (spacing+direction)',np.concatenate([actual[:8],pred])),
            ('MSE ablation twin',np.concatenate([actual[:8],abl])),
            ('freeze',np.concatenate([actual[:8],frz]))]
    fig,axes=plt.subplots(2,4,figsize=(12,6.4))
    xlim=(extent['x'][0]-0.1,extent['x'][1]+0.1); ylim=(extent['y'][0]-0.1,extent['y'][1]+0.1)
    zlim=(extent['z'][0]-0.1,extent['z'][1]+0.1)
    def draw(ax,P,t,ai,lim,title):
        ax.clear(); ax.set_title(title,fontsize=9)
        ax.set_xlim(*lim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.axis('off')
        col='tab:blue' if t<8 else 'tab:red'
        for a,b in BONES:
            ax.plot([P[t,a,ai],P[t,b,ai]],[P[t,a,1],P[t,b,1]],'-o',ms=2,lw=1.5,color=col)
    def upd(t):
        for c,(name,P) in enumerate(panels):
            draw(axes[0,c],P,t,0,xlim,f'{name} x-y f{t}'+(' (shared)' if t<8 else ''))
            draw(axes[1,c],P,t,2,zlim,f'{name} z-y f{t}')
        import textwrap
        fig.suptitle(f"{secs[i]['clip']} {label}\n" + '\n'.join(textwrap.wrap(CARD,110)),fontsize=9)
        fig.tight_layout(rect=[0,0,1,0.88])
    anim=FuncAnimation(fig,upd,frames=15,interval=200)
    anim.save(path,writer=FFMpegWriter(fps=5)); plt.close(fig)
    print('video',path,flush=True)

def f4(x): return 'n/a' if x is None else f'{x:.4f}'

def write_report(R, manifest):
    L=[]
    L.append('# Clean practise 2 — spacing+direction objective, fresh exams (2026-12-19)')
    L.append('')
    L.append('## Short plain card')
    L.append(f'> {CARD}')
    L.append('')
    L.append(f"**Verdict: {R['verdict']}**")
    L.append('')
    L.append('Protocol `docs/CLEAN_PRACTISE2_PROTOCOL.md` sha256 '
             f"`{PROTOCOL_SHA}`; verifier `docs/team_handoffs/VERIFIER_CLEAN_PRACTISE2.md` "
             f"sha256 `{VERIFIER_SHA}` (amendment governs). "
             f"Split manifest sha256 `{R['split_manifest_sha256']}` (frozen before training); "
             f"config sha256 `{R['config_sha256']}`; code sha256 `{R['config']['code_sha256']}`.")
    if R.get('exam_predictions_sha256'):
        L.append(f"Exam predictions sha256 `{R['exam_predictions_sha256']}` "
                 '(written and hashed before any exam scoring).')
    L.append('')
    L.append('## Material and split')
    L.append(f"Counts: {manifest['counts']}. Train 1,666 sections "
             '(100STYLE old 555 + ACCAD Female1 618 + ACCAD Male1-minus-val-carve 305 + CMU old 188), '
             '161 clips, 17 subjects; 27 parameters vs 1,666 sections / 161 clips / 17 subjects '
             '(cap 32; retrieval banned). F1 = 8 unseen 100STYLE FW styles x 15 sections = 120 '
             f"(effective N = 8 styles, same actor, locomotion only). F2 = ACCAD Male2 pristine "
             f"unseen subject, tier {manifest.get('f2_tier')} (effective N = 1 subject). "
             'F3 = 2 fresh CMU subjects, pristine + conditional (every F3 number carries the '
             'conditional licence/provenance bound; derived CMU data never redistributed). '
             'Val: 2 new 100STYLE styles x30 = 60, ACCAD Male1 carve 74, 1 fresh CMU subject. '
             'Style names/descriptions were visible in Dataset_List.csv; motion was never '
             'inspected for selection. Acquisition log with every candidate and '
             'qualify/reject reason: `examples/clean_practise2/acquisition_log.json`; '
             'raw files gitignored under `data/external/`, hashes in '
             '`examples/clean_practise2/SHA256SUMS.txt`.')
    L.append('')
    L.append('## Objective and dose')
    L.append(f"Main loss `400*L_pos + 1.0*L_dir + 1.0*L_space`; MSE ablation `400*L_pos`; "
             f"identical 27-param model/init/data/order-per-seed/dose. Tau = {R['config']['tau']:.6f} "
             f"(0.1 x median train true step norm); L_dir-empty train sections = "
             f"{R['config']['ldir_empty_train_sections']}. Gradient finite-difference check worst "
             f"relative error {R['gradient_check']['worst_rel_error']:.3e} (<1e-4 required). "
             f"Selected dose = {R['selected_dose_epochs']} epochs "
             f"({R['selected_dose_epochs']*1666} presentations/arm-seed) by frozen val rule; "
             f"median seed by val = {R['median_seed_by_val']} (video only; verdict metrics are "
             'median-of-3-seeds per metric). Repetition '
             + ('helped on val by the frozen >=5% rule.' if R['repetition_helped_val']
                else 'not shown to help here (frozen >=5% val rule unmet or dose 1).'))
    L.append('')
    L.append('### Val ladder (median-seed MAE/freeze ratio per subgroup; score = equal-weight mean)')
    L.append('| epochs | val_style | val_accad | val_cmu | score |')
    L.append('|---|---|---|---|---|')
    for ep,row in R['val_ladder'].items():
        L.append(f"| {ep} | {row['val_style']['ratio']:.4f} | {row['val_accad']['ratio']:.4f} | "
                 f"{row['val_cmu']['ratio']:.4f} | {row['score_equal_weight']:.4f} |")
    L.append('')
    L.append(f"Val gate at selected dose: **{'PASS' if R['val_gate_pass'] else 'FAIL'}** "
             f"{R['val_gate_checks']}; equal-weight main/freeze "
             f"{R['val_equal_weight_ratios']['main_freeze']:.4f}, main/shuffled "
             f"{R['val_equal_weight_ratios']['main_shuffled']:.4f}.")
    L.append('')
    L.append('| val subgroup | n | main MAE/spacing/cos | ablation spacing | shuffled MAE | freeze MAE |')
    L.append('|---|---|---|---|---|---|')
    for g,t in R['val_table'].items():
        L.append(f"| {g} | {t['n']} | {f4(t['main']['mae'])}/{f4(t['main']['spacing'])}/"
                 f"{f4(t['main']['direction_cos'])} | {f4(t['ablation']['spacing'])} | "
                 f"{f4(t['shuffled']['mae'])} | {f4(t['freeze']['mae'])} |")
    L.append('')
    if R.get('exams'):
        names={'F1':'F1 100STYLE unseen styles (pristine, effective N=8 styles)',
               'F2':f"F2 ACCAD Male2 pristine unseen subject, tier {manifest.get('f2_tier')} (effective N=1 subject)",
               'F3':'F3 CMU unseen subjects (pristine + conditional)'}
        for ename in ['F1','F2','F3']:
            e=R['exams'][ename]; m=e['margins']
            L.append(f"## {names[ename]} — {'PASS' if e['exam_pass'] else 'FAIL'} (B1-B6)")
            if m['net_wording_guard']:
                L.append('**Net-displacement check outside [0.40, 1.60]: jitter/overshoot not '
                         'excluded; "right amount" is not claimed unqualified for this exam.**')
            L.append(f"n={e['n']} sections, {e['n_clips']} clips, groups {e['groups']}. "
                     f"Mean-label match rate {e['mean_label_match_rate']:.3f} ({m['B2_wording']}; "
                     f"control scalars {R['mean_label_scalar_formula']}). Near-duplicate context "
                     f"cosine vs train: max {e['near_duplicate']['max_cos']:.4f}, median-max "
                     f"{e['near_duplicate']['median_max_cos']:.4f}, exact duplicates "
                     f"{e['near_duplicate']['exact_duplicate_contexts']}.")
            L.append('')
            L.append('| arm | MAE | MAE median | spacing | direction cos | coverage | net_ratio | net cos |')
            L.append('|---|---|---|---|---|---|---|---|')
            for arm in ['main','ablation','shuffled','main_1epoch','freeze','mean_label','cv']:
                t=e[arm]
                L.append(f"| {arm} | {f4(t['mae'])} | {f4(t['mae_median'])} | {f4(t['spacing'])} | "
                         f"{f4(t['direction_cos'])} | {f4(t['direction_coverage'])} | "
                         f"{f4(t['net_ratio'])} | {f4(t['net_cos'])} |")
            L.append('')
            L.append('Per-seed main MAE/spacing/cos: ' + '; '.join(
                f"s{s['mae']:.4f}/{s['spacing']:.4f}/{s['direction_cos']:.4f}"
                for s in e['main']['per_seed']) + '. Per-seed ablation: ' + '; '.join(
                f"{s['mae']:.4f}/{s['spacing']:.4f}/{s['direction_cos']:.4f}"
                for s in e['ablation']['per_seed']) + '.')
            L.append('')
            L.append(f"Bars: {e['bars']}. Margins: B1 MAE/freeze {m['B1_mae_ratio_vs_freeze']:.4f} "
                     f"(<=0.90); B2 MAE/mean-label {m['B2_mae_ratio_vs_mean_label']:.4f} (<=0.95); "
                     f"B3 MAE/shuffled {m['B3_mae_ratio_vs_shuffled']:.4f} (<=0.95), shuffled/freeze "
                     f"{m['shuffled_mae_ratio_vs_freeze']:.4f} (>0.90); B4 spacing {m['B4_spacing']:.4f} "
                     f"in [0.60,1.40], shuffled {m['B4_shuffled_spacing']:.4f}, sub-floors "
                     f"{'pass' if m['B4_subfloor_pass'] else 'FAIL'}; B5 cos {m['B5_cos']:.4f} vs shuffled "
                     f"{m['B5_shuffled_cos']:.4f} (>=0.20 and +0.10); B6 every clip <=1.25x freeze "
                     f"{m['B6_every_clip_le_125_freeze']}, {m['B6_win']}; B7 spacing gain vs ablation "
                     f"{m['B7_spacing_gain_vs_ablation']:.4f} (>=0.10), cos diff "
                     f"{m['B7_cos_diff_vs_ablation']:.4f} (>=-0.02), MAE/ablation "
                     f"{m['B7_mae_ratio_vs_ablation']:.4f} (<=1.05); CV guard MAE/CV "
                     f"{m['cv_mae_ratio']:.4f} (<=1.05 else claim downgrades to beats "
                     'freeze/controls, not trivial extrapolation).')
            L.append('')
            L.append('| group | n | main MAE | freeze MAE | main spacing | ablation spacing | main cos | net_ratio |')
            L.append('|---|---|---|---|---|---|---|---|')
            for g,t in e['per_group'].items():
                L.append(f"| {g} | {t['n']} | {f4(t['main']['mae'])} | {f4(t['freeze']['mae'])} | "
                         f"{f4(t['main']['spacing'])} | {f4(t['ablation']['spacing'])} | "
                         f"{f4(t['main']['direction_cos'])} | {f4(t['main']['net_ratio'])} |")
            L.append('')
            worst=sorted(e['per_clip'].items(),
                         key=lambda kv:-kv[1]['main']['mae']/kv[1]['freeze']['mae'])[:5]
            L.append('Worst clips by main/freeze MAE ratio: ' + '; '.join(
                f"{k} n={v['n']} ratio {v['main']['mae']/v['freeze']['mae']:.3f} "
                f"spacing {v['main']['spacing']:.3f}" for k,v in worst) +
                '. Full per-clip table in `examples/clean_practise2/results.json`.')
            L.append('')
        L.append(f"Kill criteria triggered: {R['kills'] if R['kills'] else 'none'}.")
        L.append('')
    L.append('## Artefacts')
    L.append('- `examples/clean_practise2/run.py` (builder; acquire/train stages), '
             '`config.json`, `split_manifest.json`, `acquisition_log.json`, `SHA256SUMS.txt`, '
             '`ledger.json` (separate, reconciled: sum sections = sum clips = epochs x 1,666 '
             'asserted per arm/seed/checkpoint), `results.json` (all arms/seeds/per-clip), '
             '`exam_predictions.npz` + `prepared_sections.npz` (derived, gitignored; CMU '
             'conditional — never redistributed), video '
             f"`{os.path.basename(R.get('video',''))}` (predeclared first section, actual/main/"
             'ablation/freeze, x-y and z-y, 5 fps, shared context marked; artefact only, '
             'owner eye UNJUDGED).')
    L.append('')
    L.append('## Attribution')
    L.append('"The 100STYLE Dataset - Ian Mason (Mason, Starke, Komura 2022), CC BY 4.0 '
             'https://creativecommons.org/licenses/by/4.0/ changes: FK, canonical joints, '
             'resampled, normalised"; "Open Motion Project by ACCAD / The Ohio State '
             'University, CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ changes as '
             'above"; "The data used in this project was obtained from mocap.cs.cmu.edu. '
             'The database was created with funding from NSF EIA-0196217" (CMU conditional, '
             'mirror provenance, no resale/redistribution of data). AIST absent/quarantined.')
    L.append('')
    L.append('## Bounds and deviations')
    L.append('Pseudo-replication: sections within a style/clip/subject are not independent; '
             'effective N is 8 styles (F1), 1 subject (F2), 2 subjects (F3, conditional). '
             'Whole-prepared-clip height normalisation is non-causal; no causal/online claim. '
             'Root excluded from prediction; no label/clip/subject/dataset input. '
             'Likeness/anatomy UNKNOWN; step3 unseen-acting FAIL stands; owner eye UNJUDGED; '
             'not acting, not purpose, not avatar transfer. Cross-run comparison with the '
             'prior FAIL is descriptive only (split changed); the paired MSE ablation (B7) is '
             'the objective evidence. No retune/reseed/rescore after scoring; any change now '
             'burns F1-F3. Deviations from protocol: none in model/loss/dose/bars; '
             'implementation notes — canonical preparation code copied verbatim from '
             '`examples/clean_data/prepare.py` with an added frame-cap argument for the '
             'amendment F1/val/F2 caps (height normalisation over the capped prepared clip); '
             'val-gate equal-weight ratios computed as equal-weight mean of subgroup ratios; '
             'video seed = median seed by val score (predeclared in config before training); '
             '1-epoch is a checkpoint of the main trajectory, not an independent arm.')
    L.append('')
    open(f'{ROOT}/docs/CLEAN_PRACTISE2.md','w').write('\n'.join(L)+'\n')
    print('report docs/CLEAN_PRACTISE2.md')

if __name__=='__main__':
    stage=sys.argv[1] if len(sys.argv)>1 else 'all'
    if stage in ('acquire','all'): acquire()
    if stage in ('train','all'): train_stage()
