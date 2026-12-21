"""Clean-sections practise: 27-param damped-velocity calibrator.
Frames0-7 -> 8-14. Exact dose ledger, controls, per-group exams.
Protocol docs/CLEAN_PRACTISE_PROTOCOL.md, bars VERIFIER_CLEAN_PRACTISE.md
"""
import hashlib, json, os, re, time
import numpy as np

ROOT = os.path.expanduser('~/workspace/uai')
OUT = f'{ROOT}/examples/clean_practise'
GROUPS = np.array([0,0,0,1,1,2,2,2,3,3,3,4,4,4,5,5,5])  # torso head Larm Rarm Lleg Rleg
SEEDS = [11,22,33]; LADDER = [1,5,10,20,50]

def sha_file(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()

def load():
    z = np.load(f'{ROOT}/examples/clean_data/practise_material.npz')
    secs = json.load(open(f'{ROOT}/examples/clean_data/sections.json'))
    X = np.stack([z[s['clip']+'__pos'][s['start']:s['start']+15] for s in secs]).astype(np.float64)
    assert X.shape == (1740,15,17,3) and np.isfinite(X).all()
    return X, secs

def feats(X):
    v_last = X[:,7]-X[:,6]; v_prev = X[:,6]-X[:,5]
    v_mean = (X[:,7]-X[:,0])/7.0; accel = v_last-v_prev
    return np.stack([v_last,v_mean,accel],axis=1)  # n,3,17,3

def predict(theta, gain, F, last):
    # disp[n,h,j,c]=gain[g_j]*sum_k theta[h,k] F[n,k,j,c]
    base = np.einsum('hk,nkjc->nhjc', theta, F)
    return last[:,None] + base * gain[GROUPS][None,None,:,None]

def init():
    theta = np.zeros((7,3)); h = np.arange(1,8.)
    theta[:,0] = 0.5*h; theta[:,1] = 0.5*h
    return theta, np.ones(6)

def train_arm(Ftr, Ytr, last_tr, seed, max_epoch=50):
    """Online Adam batch1. Returns {epoch:(theta,gain)}, presentations ledger counts."""
    theta, gain = init()
    mt, vt = np.zeros_like(theta), np.zeros_like(theta)
    mg, vg = np.zeros_like(gain), np.zeros_like(gain)
    rng = np.random.default_rng(seed); step = 0; snaps = {}
    counts = np.zeros(len(Ftr), dtype=int)
    for epoch in range(1, max_epoch+1):
        for i in rng.permutation(len(Ftr)):
            counts[i] += 1; step += 1
            pred = predict(theta, gain, Ftr[i:i+1], last_tr[i:i+1])[0]
            err = pred - Ytr[i]                       # 7,17,3
            d = 2*err/err.size
            base = np.einsum('hk,kjc->hjc', theta, Ftr[i])
            dgain = np.array([np.sum(d[:,GROUPS==g]*base[:,GROUPS==g]) for g in range(6)])
            dtheta = np.einsum('hjc,kjc->hk', d*gain[GROUPS][None,:,None], Ftr[i])
            for p,g,m,v in [(theta,dtheta,mt,vt),(gain,dgain,mg,vg)]:
                m[:] = 0.9*m+0.1*g; v[:] = 0.999*v+0.001*g*g
                mh = m/(1-0.9**step); vh = v/(1-0.999**step)
                p[:] -= 0.01*mh/(np.sqrt(vh)+1e-8)
            gain[:] = np.clip(gain, 0.0, 2.0)
        if epoch in LADDER:
            snaps[epoch] = (theta.copy(), gain.copy(), counts.copy())
    return snaps

def mae(pred, Y):
    return float(np.mean(np.abs(pred-Y)))

def metrics(pred, Xsec):
    """pred n,7,17,3 ; Xsec n,15,17,3"""
    Y = Xsec[:,8:15]
    per_sec = np.mean(np.abs(pred-Y), axis=(1,2,3))
    full_pred = np.concatenate([Xsec[:,7:8], pred], axis=1)
    full_true = Xsec[:,7:15]
    sp = np.linalg.norm(np.diff(full_pred,axis=1),axis=3).mean()
    st = np.linalg.norm(np.diff(full_true,axis=1),axis=3).mean()
    dp = np.diff(full_pred,axis=1).reshape(len(Xsec),7,-1)
    dt = np.diff(full_true,axis=1).reshape(len(Xsec),7,-1)
    return dict(mae=float(per_sec.mean()), mae_median=float(np.median(per_sec)),
                spacing=float(sp/st) if st>0 else None,
                _dp=dp, _dt=dt, per_sec=per_sec)

def direction(dp, dt, thresh):
    ndt = np.linalg.norm(dt,axis=2); ndp = np.linalg.norm(dp,axis=2)
    mask = ndt > thresh
    cos = np.sum(dp*dt,axis=2)/np.maximum(ndp*ndt,1e-12)
    return float(cos[mask].mean()) if mask.any() else None, float(mask.mean())

def canon(label):
    k = re.sub(r'[^a-z]','',label.lower())
    return k[:-1] if k.endswith('s') else k

def main():
    t0=time.time(); os.makedirs(OUT,exist_ok=True)
    npz=f'{ROOT}/examples/clean_data/practise_material.npz'
    assert sha_file(npz).startswith('7e7c43f4')
    X, secs = load()
    splits=np.array([s['split'] for s in secs]); clips=np.array([s['clip'] for s in secs])
    assert (splits=='train').sum()==935 and (splits=='val').sum()==212 and (splits=='test').sum()==593
    assert not any('aist' in c for c in clips)
    for c in set(clips): assert len(set(splits[clips==c]))==1, c
    F=feats(X); last=X[:,7]; Y=X[:,8:15]
    tr=np.where(splits=='train')[0]; va=np.where(splits=='val')[0]; te=np.where(splits=='test')[0]
    exams={'E1_100style_unseen_style':[i for i in te if clips[i].startswith('100style')],
           'E2_accad_unseen_subject':[i for i in te if clips[i].startswith('accad')],
           'E3_cmu_unseen_subjects_conditional':[i for i in te if clips[i].startswith('cmu')]}
    assert [len(v) for v in exams.values()]==[180,379,34]
    # near-duplicate context NN (subsample joints, chunked)
    ctx=X[:,:8,::2].reshape(len(X),-1); ctx=ctx/np.maximum(np.linalg.norm(ctx,axis=1,keepdims=True),1e-9)
    sims=[]
    for i in range(0,len(te),64):
        sims.append((ctx[te[i:i+64]]@ctx[tr].T).max(axis=1))
    sims=np.concatenate(sims)
    # controls
    def freeze(idx): return np.repeat(last[idx][:,None],7,axis=1)
    def cv(idx): return last[idx][:,None]+np.arange(1,8)[None,:,None,None]*(X[idx,7]-X[idx,6])[:,None]
    delta_tr=Y[tr]-last[tr][:,None]; global_mean=delta_tr.mean(axis=0)
    by_label={}
    for j,i in enumerate(tr): by_label.setdefault(canon(secs[i]['label']),[]).append(delta_tr[j])
    mean_by={k:np.mean(v,axis=0) for k,v in by_label.items() if len(v)>=3}
    def mean_label(idx):
        out=[]
        for i in idx:
            d=mean_by.get(canon(secs[i]['label']),global_mean) if not clips[i].startswith('cmu') else global_mean
            # unseen 100style styles: canon not in train -> global (automatic)
            out.append(last[i][None]+d)
        return np.stack(out)
    train_step=np.linalg.norm(np.diff(X[tr,7:15],axis=1).reshape(len(tr),7,-1),axis=2)
    thresh=float(np.median(train_step)*0.1)
    def score(pred,idx):
        m=metrics(pred,X[idx]); cos,cov=direction(m.pop('_dp'),m.pop('_dt'),thresh)
        m['direction_cos']=cos; m['direction_coverage']=cov
        m.pop('per_sec'); return m
    # train arms
    perm=np.random.default_rng(999).permutation(len(tr))
    arms={}
    for name,Ytr in [('main',Y[tr]),('shuffled',Y[tr][perm])]:
        arms[name]={}
        for seed in SEEDS:
            arms[name][seed]=train_arm(F[tr],Ytr,last[tr],seed)
            print(name,seed,'done',round(time.time()-t0,1),flush=True)
    # val ladder median-seed
    val={}
    for ep in LADDER:
        ms=[mae(predict(*arms['main'][s][ep][:2],F[va],last[va]),Y[va]) for s in SEEDS]
        val[ep]=dict(per_seed=ms,median=float(np.median(ms)))
    sel=min(LADDER,key=lambda e:(val[e]['median'],e))
    med_seed=SEEDS[int(np.argsort([mae(predict(*arms['main'][s][sel][:2],F[va],last[va]),Y[va]) for s in SEEDS])[1])]
    # val gate
    subgroups={'val_100style':[i for i in va if clips[i].startswith('100style')],
               'val_cmu':[i for i in va if clips[i].startswith('cmu')]}
    def arm_pred(name,ep,seed,idx): return predict(*arms[name][seed][ep][:2],F[idx],last[idx])
    val_table={}
    for gname,idx in [('val_all',va)]+list(subgroups.items()):
        idx=np.array(idx)
        val_table[gname]=dict(
            main=score(arm_pred('main',sel,med_seed,idx),idx),
            main_1epoch=score(arm_pred('main',1,med_seed,idx),idx),
            shuffled=score(arm_pred('shuffled',sel,med_seed,idx),idx),
            freeze=score(freeze(idx),idx), mean_label=score(mean_label(idx),idx), cv=score(cv(idx),idx))
    v=val_table['val_all']
    gate = (v['main']['mae']<=0.90*v['freeze']['mae'] and v['main']['mae']<=0.95*v['shuffled']['mae']
            and all(val_table[g]['main']['mae']<=val_table[g]['freeze']['mae'] for g in subgroups))
    rep_allowed = sel>1 and val[sel]['median']<=0.95*val[1]['median']
    result=dict(params=27,params_vs_sections='27/935',params_vs_clips='27/96',params_vs_subjects='27/12',
        selected_dose_epochs=sel,median_seed=med_seed,val_ladder={str(k):v_ for k,v_ in val.items()},
        val_table=val_table,val_gate_pass=bool(gate),repetition_helped_val=bool(rep_allowed),
        near_dup=dict(max_cos=float(sims.max()),median_max_cos=float(np.median(sims))),
        ledger={},exams=None,verdict=None,wall_s=None)
    # ledger reconciliation
    for name in arms:
        for seed in SEEDS:
            for ep in LADDER:
                counts=arms[name][seed][ep][2]
                assert counts.sum()==ep*935 and counts.min()==counts.max()==ep
    result['ledger']=dict(epoch_presentations=935,ladder=LADDER,
        selected_presentations=int(sel*935),uniform_per_section=True,
        breakdown_train=dict(accad=618,style100=255,cmu_burned=62))
    json.dump(result,open(f'{OUT}/results_val.json','w'),indent=1)
    print('VAL sel',sel,'gate',gate,'rep',rep_allowed)
    print(json.dumps(val_table,indent=1))
    if not gate:
        result['verdict']='FAIL val gate; test not opened'
        # skeleton video from val example (first val section predeclared)
        make_video(X,secs,va[0],arm_pred('main',sel,med_seed,va[:1])[0],freeze(va[:1])[0],
                   f'{OUT}/skeleton_val_actual_vs_model_vs_freeze.mp4','val (test unopened)')
    else:
        # predictions hashed before scoring
        preds={}
        for ename,idx in exams.items():
            idx=np.array(idx)
            preds[ename]=dict(main=arm_pred('main',sel,med_seed,idx),
                main_all_seeds=np.stack([arm_pred('main',sel,s,idx) for s in SEEDS]),
                main_1epoch=arm_pred('main',1,med_seed,idx),
                shuffled=arm_pred('shuffled',sel,med_seed,idx),
                freeze=freeze(idx),mean_label=mean_label(idx),cv=cv(idx))
        np.savez_compressed(f'{OUT}/test_predictions.npz',
            **{f'{e}__{k}':v for e,d in preds.items() for k,v in d.items()})
        result['test_predictions_sha256']=sha_file(f'{OUT}/test_predictions.npz')
        result['exams']={}
        for ename,idx in exams.items():
            idx=np.array(idx); d=preds[ename]
            tab={k:score(d[k],idx) for k in ['main','main_1epoch','shuffled','freeze','mean_label','cv']}
            tab['main_per_seed_mae']=[mae(d['main_all_seeds'][j],Y[idx]) for j in range(3)]
            # per clip
            pc={}
            for c in sorted(set(clips[idx])):
                ci=np.array([i for i in idx if clips[i]==c]); pos=[list(idx).index(i) for i in ci]
                pc[c]=dict(n=len(ci),main_mae=mae(d['main'][pos],Y[ci]),freeze_mae=mae(d['freeze'][pos],Y[ci]))
            tab['per_clip']=pc
            m,s_,f_,ml=tab['main'],tab['shuffled'],tab['freeze'],tab['mean_label']
            bars=dict(B1=m['mae']<=0.90*f_['mae'],B2=m['mae']<=0.95*ml['mae'],
                B3=m['mae']<=0.95*s_['mae'] and s_['mae']>0.90*f_['mae'],
                B4=0.60<=m['spacing']<=1.40 and abs(m['spacing']-1)<abs(s_['spacing']-1),
                B5=m['direction_cos']>=0.20 and m['direction_cos']>=s_['direction_cos']+0.10,
                B6=all(v['main_mae']<=1.25*v['freeze_mae'] for v in pc.values()),
                cv_guard=m['mae']<=1.05*tab['cv']['mae'])
            tab['bars']={k:bool(v) for k,v in bars.items()}
            tab['exam_pass']=bool(all(bars[k] for k in ['B1','B2','B3','B4','B5','B6']))
            result['exams'][ename]=tab
        npass=sum(result['exams'][e]['exam_pass'] for e in exams)
        result['verdict']=('PASS' if npass==3 else
            f"partial {npass}/3: "+', '.join(e for e in exams if result['exams'][e]['exam_pass'])+
            ' passed; failed '+', '.join(e for e in exams if not result['exams'][e]['exam_pass'])
            if npass==2 else f'FAIL {npass}/3 exams')
        idx=np.array(exams['E2_accad_unseen_subject'])
        make_video(X,secs,idx[0],preds['E2_accad_unseen_subject']['main'][0],
                   preds['E2_accad_unseen_subject']['freeze'][0],
                   f'{OUT}/skeleton_E2_actual_vs_model_vs_freeze.mp4','E2 first section')
    result['wall_s']=round(time.time()-t0,1)
    json.dump(result,open(f'{OUT}/results.json','w'),indent=1)
    print('VERDICT',result['verdict'])

BONES=[(0,1),(1,2),(2,3),(3,4),(2,5),(5,6),(6,7),(2,8),(8,9),(9,10),
       (0,11),(11,12),(12,13),(0,14),(14,15),(15,16)]
def make_video(X,secs,i,pred,frz,path,label):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, FFMpegWriter
    actual=X[i]; model=np.concatenate([actual[:8],pred]); freeze=np.concatenate([actual[:8],frz])
    fig,axes=plt.subplots(1,3,figsize=(9,3.4))
    def draw(ax,P,t,title):
        ax.clear(); ax.set_title(title,fontsize=9); ax.set_xlim(-0.7,0.7); ax.set_ylim(-0.1,1.15)
        ax.set_aspect('equal'); ax.axis('off')
        for a,b in BONES: ax.plot([P[t,a,0],P[t,b,0]],[P[t,a,1],P[t,b,1]],'-o',ms=2,lw=1.5)
    def upd(t):
        for ax,P,ti in zip(axes,[actual,model,freeze],['actual','model','freeze']):
            draw(ax,P,t,f'{ti} f{t}')
        fig.suptitle(f"{secs[i]['clip']} {secs[i]['label']} {label}",fontsize=9)
    anim=FuncAnimation(fig,upd,frames=15,interval=200)
    anim.save(path,writer=FFMpegWriter(fps=5)); plt.close(fig)
    print('video',path)

if __name__=='__main__': main()
