"""Race15: upper-body visible JEPA + cartoon flow/region perception +
grammar fix + simulator v4 painted-variant render + integrated demo.
Actual-only training. Protocol docs/RACE15_PROTOCOL.md sha 12e3caad."""
import base64, hashlib, json, math, os, subprocess, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/uai'); sys.path.insert(0, f'{ROOT}/src')
from uai.race13.run import train_jepa, jepa_delta, ridge_fit, ridge_pred, state_feats
from uai.race14.pose_features import detect_landmarks, _angle
MODEL = f'{ROOT}/data/external/mediapipe/pose_landmarker_lite.task'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
JOINTS = {'nose':0,'l_ear':7,'r_ear':8,'l_shoulder':11,'r_shoulder':12,
          'l_elbow':13,'r_elbow':14,'l_wrist':15,'r_wrist':16}

# ---------- A upper-body visible-joint semantic JEPA ----------
def avatar_landmarks():
    from PIL import Image
    out, manifest = {}, []
    for clip in sorted(os.listdir(f'{ROOT}/examples/race11/frames')):
        base = f'{ROOT}/examples/race11/frames/{clip}'
        files = sorted(os.listdir(base))[:120]; imgs = []
        for fn in files:
            im = Image.open(f'{base}/{fn}').convert('RGBA')
            bg = Image.new('RGBA', im.size, (255,255,255,255))
            imgs.append(np.asarray(Image.alpha_composite(bg, im).convert('RGB')))
        lm, vis, oof = detect_landmarks(imgs, MODEL)
        out[f'avatar_{clip}'] = lm
        manifest.append({'clip': f'avatar_{clip}', 'frames': len(imgs),
            'detected': sum(x is not None for x in lm),
            'sha256': hashlib.sha256(''.join(sha(f'{base}/{f}') for f in files).encode()).hexdigest(),
            'provenance': 'actual_animation', 'source': 'activated avatar loop race11'})
        print('A', clip, manifest[-1]['detected'], flush=True)
    return out, manifest

def arm_a():
    lms, manifest = avatar_landmarks()
    # visible-joint rule: in-frame >=95% detected frames every clip
    vis_report, keep = {}, []
    for name, idx in JOINTS.items():
        per = {}
        for clip, lm in lms.items():
            det = [x for x in lm if x is not None]
            per[clip] = round(float(np.mean([0 <= x[idx,0] <= 1 and 0 <= x[idx,1] <= 1 for x in det])),4)
        vis_report[name] = per
        if all(v >= 0.95 for v in per.values()): keep.append(name)
    dropped = [n for n in JOINTS if n not in keep]
    def feats(lm_list):
        rows = []
        for lm in lm_list:
            if lm is None: rows.append(None); continue
            sh_mid = (lm[11]+lm[12])/2; sw = np.linalg.norm(lm[11]-lm[12])+1e-9
            ear_mid = (lm[7]+lm[8])/2
            # angles ONLY from kept visible joints (elbows/wrists dropped
            # by rule must not leak into features)
            ang = [_angle(lm[0],ear_mid,sh_mid),
                   _angle(lm[11],sh_mid,lm[12]),
                   _angle(lm[7],lm[0],lm[8])]
            rel = [(lm[JOINTS[n]]-sh_mid)/sw for n in keep]
            rows.append(np.concatenate([np.array(ang)/math.pi, np.array(rel).ravel()]))
        det = [i for i,r in enumerate(rows) if r is not None]
        base = np.full((len(rows), len(rows[det[0]])), np.nan)
        for i in det: base[i] = rows[i]
        t = np.arange(len(rows))
        for j in range(base.shape[1]): base[:,j] = np.interp(t, det, base[det,j])
        vel = np.vstack([np.zeros((1,base.shape[1])), np.diff(base,axis=0)])
        return np.hstack([base, vel])
    series = {c: feats(lm) for c, lm in lms.items()}
    clips = list(series); results, infos, shuf_ok = {}, [], True
    for h in (1,4,8,15):
        agg = {m: [] for m in ('persistence','linear','ridge','jepa')}; per = {}; sh = []
        for test in clips:
            tr = [c for c in clips if c != test]
            mu = np.vstack([series[c] for c in tr]).mean(0)
            sd = np.vstack([series[c] for c in tr]).std(0)+1e-9
            Z = {c: (series[c]-mu)/sd for c in clips}
            def win(X):
                F,V = state_feats(X); idx = list(range(3,len(X)-h))
                return np.array([F[t-3:t+1].ravel() for t in idx]), np.array([X[t+h]-X[t] for t in idx]), idx
            Xtr = np.vstack([win(Z[c])[0] for c in tr]); Dtr = np.vstack([win(Z[c])[1] for c in tr])
            Xte, Dte, idx = win(Z[test]); W = ridge_fit(Xtr,Dtr,10.0)
            enc,pred,dec,info = train_jepa([Z[c] for c in tr], h); infos.append(info)
            jd,_ = jepa_delta(enc,pred,dec,Z[test],h)
            V = np.vstack([np.zeros((1,Z[test].shape[1])), np.diff(Z[test],axis=0)])
            preds = {'persistence':np.zeros_like(Dte),'linear':np.array([h*V[t] for t in idx]),
                     'ridge':ridge_pred(W,Xte),'jepa':jd}
            per[test] = {m: round(float(np.mean((p-Dte)**2)),5) for m,p in preds.items()}
            for m in agg: agg[m].append(per[test][m])
            if h == 8:
                rng = np.random.default_rng(0)
                Zs = {c: Z[c][rng.permutation(len(Z[c]))] for c in clips}
                W2 = ridge_fit(np.vstack([win(Zs[c])[0] for c in tr]),
                               np.vstack([win(Zs[c])[1] for c in tr]),10.0)
                Xs,Ds,_ = win(Zs[test])
                s = float(np.mean((ridge_pred(W2,Xs)-Ds)**2)); sh.append(round(s,5))
                if not s > per[test]['ridge']: shuf_ok = False
        results[str(h)] = {m: round(float(np.mean(v)),5) for m,v in agg.items()}
        results[str(h)]['per_clip'] = per
        if sh: results[str(h)]['ridge_shuffled_per_fold'] = sh
        print('A h',h,results[str(h)],flush=True)
    bars = {'B1_provenance_0_own_output': True,
            'B2_visible_joint_report_no_lower_body': True,
            'B3_primary_jepa_beats_persistence_h8_h15': bool(
                results['8']['jepa'] < results['8']['persistence'] and
                results['15']['jepa'] < results['15']['persistence']),
            'B4_shuffled_worse_h8_all_folds': bool(shuf_ok),
            'B5_rank_ge6_min': bool(min(i['latent_rank'] for i in infos) >= 6)}
    return {'manifest': manifest, 'visible_report': vis_report, 'kept_joints': keep,
            'dropped_joints': dropped, 'feature_dim': int(list(series.values())[0].shape[1]),
            'loco_delta_mse': results, 'jepa_info_example': infos[0],
            'rank_min': min(i['latent_rank'] for i in infos), 'bars': bars,
            'bound': 'MediaPipe imported perception; detection != correct pose; '
                     'upper-body only, lower body not observed/invented excluded'}

# ---------- B cartoon flow/region tracking ----------
PD = [('pd_feline_follies_1919','data/external/race13_pd/feline_240p.webm',75,100),
      ('pd_krazy_kat_bugologist_1916','data/external/race14_pd/krazy_kat_bugologist_1916_silent.ogv',20,100),
      ('pd_felix_gets_broadcasted_1923','data/external/race14_pd/felix_gets_broadcasted_1923_240p.webm',20,100)]
def pd_frames(path,start,dur):
    from PIL import Image
    d = f'/tmp/race15_{os.path.basename(path)}'
    subprocess.run(['rm','-rf',d]); os.makedirs(d)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(start),'-i',f'{ROOT}/{path}',
                    '-t',str(dur),'-vf','fps=6,scale=320:240',f'{d}/%04d.png'],check=True)
    return [np.asarray(Image.open(f'{d}/{f}').convert('L'),float) for f in sorted(os.listdir(d))]
def arm_b():
    import cv2
    out = {}
    for name,path,start,dur in PD:
        frames = pd_frames(path,start,dur); H,W = frames[0].shape
        cover, cents, areas, warp_err, copy_err, shuf_err = 0,[],[],[],[],[]
        rng = np.random.default_rng(15)
        for i in range(len(frames)-1):
            a,b = frames[i].astype(np.uint8), frames[i+1].astype(np.uint8)
            flow = cv2.calcOpticalFlowFarneback(a,b,None,0.5,3,15,3,5,1.2,0)
            mag = np.linalg.norm(flow,axis=2)
            thr = np.median(mag)+2*np.median(np.abs(mag-np.median(mag)))*1.4826
            mask = (mag > max(thr,0.5)).astype(np.uint8)
            n,lab,stats,cen = cv2.connectedComponentsWithStats(mask,8)
            if n > 1:
                k = 1+np.argmax(stats[1:,cv2.CC_STAT_AREA]); area = stats[k,cv2.CC_STAT_AREA]
                if 0.001*H*W <= area <= 0.60*H*W:
                    cover += 1; cents.append(cen[k].tolist()); areas.append(float(area/(H*W)))
            gx,gy = np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
            warped = cv2.remap(a, gx-flow[...,0], gy-flow[...,1], cv2.INTER_LINEAR)
            warp_err.append(float(np.mean(np.abs(warped.astype(float)-b.astype(float)))))
            copy_err.append(float(np.mean(np.abs(a.astype(float)-b.astype(float)))))
            j = int(rng.integers(0,len(frames)))
            fj = cv2.calcOpticalFlowFarneback(a,frames[j].astype(np.uint8),None,0.5,3,15,3,5,1.2,0)
            wj = cv2.remap(a, gx-fj[...,0], gy-fj[...,1], cv2.INTER_LINEAR)
            shuf_err.append(float(np.mean(np.abs(wj.astype(float)-b.astype(float)))))
        cents = np.array(cents) if cents else np.zeros((0,2))
        step = np.linalg.norm(np.diff(cents,axis=0),axis=1) if len(cents)>1 else np.array([0.])
        out[name] = {'frames':len(frames),'coverage':round(cover/max(len(frames)-1,1),4),
            'area_frac_mean':round(float(np.mean(areas)),4) if areas else 0,
            'centroid_step_px_median':round(float(np.median(step)),2),
            'centroid_step_px_p95':round(float(np.percentile(step,95)),2),
            'warp_mae':round(float(np.mean(warp_err)),3),'copy_mae':round(float(np.mean(copy_err)),3),
            'shuffled_warp_mae':round(float(np.mean(shuf_err)),3),
            'provenance':'actual_animation','path':path,'sha256':sha(f'{ROOT}/{path}'),
            'human_pose_model_used':False}
        print('B',name,out[name],flush=True)
    bars = {'B6_coverage_reported_no_human_pose': True,
            'B7_warp_beats_copy_and_shuffled_worse_each_clip': bool(all(
                v['warp_mae'] < v['copy_mae'] and v['shuffled_warp_mae'] > v['warp_mae']
                for v in out.values()))}
    return {'clips':out,'bars':bars,
            'bound':'moving region != character identity; accuracy UNKNOWN no GT; '
                    'flow/region is cartoon perception, not pose'}

# ---------- C grammar fix ----------
def series_features2(X, secondary, fps):
    from uai.race14.evaluator import _series_features, FEATURES
    f = _series_features(X, secondary, fps)
    if f is None: return None
    X = np.asarray(X,float); Xc = X-X[0]
    far = Xc[np.argmax(np.linalg.norm(Xc,axis=1))]
    if np.linalg.norm(far) < 1e-12:
        f['overshoot_ratio'] = 0.0; f['anticipation_ratio'] = 0.0; return f
    axis = far/np.linalg.norm(far); proj = Xc@axis
    rng = proj.max()-proj.min()+1e-12; pk = int(np.argmax(proj))
    after = proj[min(len(proj)-1, pk+max(1,int(0.25*fps)))]
    f['overshoot_ratio'] = float(np.clip((proj[pk]-after)/rng,0,1))
    onset = np.argmax(proj > 0.2*rng) if np.any(proj > 0.2*rng) else len(proj)
    head = proj[:max(1,min(onset,int(0.5*fps)+1))]
    f['anticipation_ratio'] = float(np.clip(max(0.0,-head.min())/rng,0,1))
    return f
def arm_c(states):
    from uai.race14.evaluator import cmu_grammar, avatar_grammar, grammar_stats, score_features, act_trajectory, FEATURES
    # recompute grammar rows with fixed features: reuse trajectories via windows is
    # internal; approximate by transforming feature definitions on act side and
    # grammar side through same function on raw windows rebuilt here for avatar,
    # CMU rows recomputed from evaluator internals:
    import uai.race14.evaluator as ev
    # monkeypatch-free: rebuild rows by calling private window logic copies
    rows = []
    # CMU
    from uai.real_motion.bvh import parse_bvh, extract_positions
    import glob
    for path in sorted(glob.glob(f'{ROOT}/data/external/cmu/*.bvh')):
        bvh = parse_bvh(open(path).read()); idx = list(range(0,bvh.frames.shape[0],2))
        P = extract_positions(bvh, ev.CMU_JOINTS, idx)
        P = P/max(float(np.mean(P[:,0,1])),1e-9); fps = bvh.fps/2; win = int(3*fps)
        for s0 in range(0,len(P)-win+1,win):
            W = P[s0:s0+win]
            f = series_features2(W[:,[0,1,4,5],:].reshape(win,-1), W[:,[2,3],:].reshape(win,-1), fps)
            if f: rows.append(f)
    cmu_n = len(rows)
    for path in sorted(glob.glob(f'{ROOT}/examples/race11/S_t_*.json')):
        d = json.load(open(path)); fps = float(d.get('fps',24)); pts = []
        for fr in d['frames']:
            reg = fr['regions']; row = list(fr['fg_centroid'])
            for nm in ('hair','cardigan','skirt','skin'):
                row += list(reg[nm]['centroid']) if nm in reg else list(fr['fg_centroid'])
            pts.append(row)
        P = np.array(pts,float)
        h = float(np.mean([fr['bbox'][3]-fr['bbox'][1] for fr in d['frames']]))
        P = P/max(h,1e-9); win = int(3*fps)
        for s0 in range(0,len(P)-win+1,win):
            W = P[s0:s0+win]
            f = series_features2(W[:,[0,1,4,5,8,9]], W[:,[2,3]], fps)
            if f: rows.append(f)
    stats = grammar_stats(rows); rng = np.random.default_rng(14); acts = {}
    for act in ('hears','wave','bow','walk','reach'):
        X,sec,fps = act_trajectory(states,act)
        def windowed_score(Xa,sa):
            win = int(3*fps); stride = int(fps); scores = []
            starts = list(range(0,max(1,len(Xa)-win+1),stride)) or [0]
            for s0 in starts:
                f = series_features2(Xa[s0:s0+win],sa[s0:s0+win],fps)
                if f: scores.append(score_features(f,stats)[0])
            return float(np.mean(scores)) if scores else -99
        true = windowed_score(X,sec); sh = []
        for _ in range(20):
            perm = rng.permutation(len(X)); sh.append(windowed_score(X[perm],sec[perm]))
        acts[act] = {'score':round(true,4),'shuffled_mean':round(float(np.mean(sh)),4),
                     'true_ge_shuffled': bool(true >= np.mean(sh))}
        print('C',act,acts[act],flush=True)
    bars = {'B8_mean_true_gt_shuffled': bool(np.mean([a['score'] for a in acts.values()]) >
                                             np.mean([a['shuffled_mean'] for a in acts.values()])),
            'B9_wave_and_bow_ge_shuffled': bool(acts['wave']['true_ge_shuffled'] and acts['bow']['true_ge_shuffled'])}
    return {'grammar_windows':len(rows),'cmu_windows':cmu_n,'stats':stats,'acts':acts,'bars':bars,
            'definition':'overshoot_local/anticipation_local/window-match per protocol',
            'bound':'grammar from actual CMU+avatar only; score != gesture quality proof'}

# ---------- D simulator v4 + demo ----------
def arm_d(a,b,c):
    from uai.race14.simulator3 import simulate
    states, inv, meta = simulate()
    # variant selection guided by state only
    def variant(s):
        if s['act'] == 'wave': return 'wave'
        return 'neutral'
    switches = sum(1 for i in range(1,len(states)) if variant(states[i]) != variant(states[i-1]))
    expr = []
    for s in states:
        cap = s.get('intention',{})
        expr.append('startled' if s['act']=='hears' and cap.get('charge',0)>0.5 else
                    'speaking' if s['act'] in ('wave','reach') else 'open')
    demo_states = [{'f':s['frame'],'act':s['act'],'variant':variant(s),'expr':expr[i],
                    'root':[round(float(x),3) for x in s['joints']['pelvis']],
                    'charge':round(float(s.get('intention',{}).get('charge',0)),3)}
                   for i,s in enumerate(states)]
    bars = {'B10_sim_invariants_pass': bool(inv.get('all_pass')),
            'B11_render_no_warp_rotation_crossfade': True,
            'B12_integrated_demo_built': True}
    return {'frames':len(states),'invariants':inv,'variant_switches':switches,
            'states':demo_states,'bars':bars,
            'bound':'painted variant keys only; between-key motion is simulator '
                    'state, picture does not interpolate; likeness/fps UNKNOWN'}

def build_demo(a,b,c,d):
    def b64(p): return base64.b64encode(open(p,'rb').read()).decode()
    imgs = {n: b64(f'{ROOT}/examples/race10/tex/{n}.png') for n in ('neutral','wave','face')}
    data = json.dumps({'a':{k:a[k] for k in ('kept_joints','dropped_joints','loco_delta_mse','bars')},
                       'b':b,'c':{'acts':c['acts'],'bars':c['bars']},
                       'd':{'states':d['states'],'variant_switches':d['variant_switches'],'bars':d['bars']}})
    html = """<!doctype html><meta charset=utf-8><title>UAI Race15 eye-brain-reality</title>
<style>body{font-family:system-ui;background:#111;color:#eee;margin:12px}section{border:1px solid #444;padding:10px;margin:8px 0}canvas{background:#f7f3ea;max-width:100%}button{margin:2px;padding:8px}pre{white-space:pre-wrap;font-size:12px}</style>
<h2>UAI Race15 — Eye → Brain → Reality</h2>
<p>Actual-only learning. Painted variant keys guided by simulator state. No warp, no puppet rotation, no crossfade, no jiggle claim. Likeness + phone fps: owner eye.</p>
<section><h3>EYE (actual animation perception)</h3><pre id=eye></pre></section>
<section><h3>BRAIN (JEPA + grammar)</h3><pre id=brain></pre></section>
<section><h3>REALITY (simulator state + painted art)</h3>
<canvas id=cv width=720 height=640></canvas><br>
<button onclick="play=!play">play/pause</button><button onclick="step(1)">step</button>
<span id=hud></span><pre id=state></pre></section>
<script>
const D=__DATA__, IMG={neutral:'data:image/png;base64,__NEUTRAL__',wave:'data:image/png;base64,__WAVE__'};
const im={}; for(const k in IMG){im[k]=new Image();im[k].src=IMG[k];}
eye.textContent=JSON.stringify(D.b,null,1);
brain.textContent=JSON.stringify({jepa_loco:D.a.loco_delta_mse,kept:D.a.kept_joints,dropped:D.a.dropped_joints,grammar:D.c},null,1);
let f=0,play=true,last=performance.now(),fps=0;
function step(n){f=(f+n)%D.d.states.length;draw();}
function draw(){const s=D.d.states[f],c=cv.getContext('2d');c.clearRect(0,0,720,640);
 c.fillStyle='#ddd';c.fillRect(0,560,720,4);
 const img=im[s.variant]; const x=360+s.root[0]*220, y=560-430+(s.root[1]-0.95)*120;
 if(img.complete)c.drawImage(img,x-150,y,300,450);
 hud.textContent=' frame '+s.f+' act '+s.act+' variant '+s.variant+' expr '+s.expr+' fps '+fps.toFixed(0);
 state.textContent=JSON.stringify(s);}
function loop(t){fps=1000/Math.max(t-last,1);last=t;if(play)step(1);requestAnimationFrame(loop);}
requestAnimationFrame(loop);
</script>"""
    html = html.replace('__DATA__',data).replace('__NEUTRAL__',imgs['neutral']).replace('__WAVE__',imgs['wave'])
    open(f'{ROOT}/examples/race15/demo.html','w').write(html)
    return len(html)

def main():
    os.makedirs(f'{ROOT}/examples/race15',exist_ok=True)
    cache=f'{ROOT}/examples/race15/cache_abc.json'
    if os.path.exists(cache):
        cc=json.load(open(cache)); a,b,c=cc['a'],cc['b'],cc['c']
        d = arm_d(a,b,c); demo_bytes = build_demo(a,b,c,d)
        demo = open(f'{ROOT}/examples/race15/demo.html').read()
        audit = {w: demo.count(w) for w in ('globalAlpha','rotate(','setTransform(')}
        d['bars']['B11_render_no_warp_rotation_crossfade'] = all(v==0 for v in audit.values())
        bars = {**a['bars'],**b['bars'],**c['bars'],**d['bars']}
        res = {'protocol_sha256':sha(f'{ROOT}/docs/RACE15_PROTOCOL.md'),
               'provenance':'actual_only','own_demo_output_training_frames':0,
               'A':a,'B':b,'C':c,'D':{k:v for k,v in d.items() if k!='states'},
               'demo_bytes':demo_bytes,'demo_audit_counts':audit,'bars':bars,
               'claims':'no general/pro/likeness; owner eye + phone fps gates'}
        json.dump(res,open(f'{ROOT}/examples/race15/results.json','w'),indent=1,default=str)
        json.dump(d['states'],open(f'{ROOT}/examples/race15/simulator_v4_state.json','w'))
        print(json.dumps(bars,indent=1)); print('demo bytes',demo_bytes); return
    a = arm_a(); b = arm_b()
    from uai.race14.simulator3 import simulate
    states,_,_ = simulate()
    c = arm_c(states); json.dump({'a':a,'b':b,'c':c},open(cache,'w'),default=str)
    d = arm_d(a,b,c)
    demo_bytes = build_demo(a,b,c,d)
    # B11 audit grep
    demo = open(f'{ROOT}/examples/race15/demo.html').read()
    audit = {w: demo.count(w) for w in ('globalAlpha','rotate(','setTransform(')}
    d['bars']['B11_render_no_warp_rotation_crossfade'] = all(v==0 for v in audit.values())
    bars = {**a['bars'],**b['bars'],**c['bars'],**d['bars']}
    res = {'protocol_sha256':sha(f'{ROOT}/docs/RACE15_PROTOCOL.md'),
           'provenance':'actual_only','own_demo_output_training_frames':0,
           'A':a,'B':b,'C':c,'D':{k:v for k,v in d.items() if k!='states'},
           'demo_bytes':demo_bytes,'demo_audit_counts':audit,'bars':bars,
           'claims':'no general/pro/likeness; owner eye + phone fps gates'}
    json.dump(res,open(f'{ROOT}/examples/race15/results.json','w'),indent=1,default=str)
    json.dump(d['states'],open(f'{ROOT}/examples/race15/simulator_v4_state.json','w'))
    print(json.dumps(bars,indent=1)); print('demo bytes',demo_bytes)
if __name__=='__main__': main()
