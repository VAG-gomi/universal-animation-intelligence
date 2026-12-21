"""Purpose selector fix: selector early-half features only, disjoint from measurer."""
import hashlib,json,os,sys,zipfile
import numpy as np
ROOT=os.path.expanduser('~/workspace/uai'); OUT=f'{ROOT}/examples/purpose_selector_fix'
sys.path.insert(0,OUT); sys.path.insert(0,f'{ROOT}/examples/clean_practise2'); sys.path.insert(0,f'{ROOT}/src')
from measurer import check
WORDS=["bow-arrive","bow-return","wave-while-walking","walk-gait","crouch","raise-right-arm","jump"]
EXACT={"wave-while-walking":lambda l:"Waving" in l,"walk-gait":lambda l:("Walk" in l or l in("Neutral_FW","March_FW")) and "Run" not in l,
 "crouch":lambda l:"Crouch" in l}
EXPECTED_ANSWER={"wave-while-walking","walk-gait","crouch"}
def sfeat(a):
    e=a[:8]; v=lambda j:np.diff(e[:,j],axis=0); sp=lambda j:float(np.linalg.norm(v(j),axis=1).mean())
    def corr(x,y): return float(np.corrcoef(x,y)[0,1]) if x.std()>1e-9 and y.std()>1e-9 else 0.0
    def zc(j):
        best=0
        for ax in (0,2):
            u=e[:,j,ax]-e[:,j,ax].mean(); s=np.sign(u); s=s[s!=0]
            best=max(best,int((np.diff(s)!=0).sum()) if len(s)>1 else 0)
        return best
    return dict(head_vy_early=float(v(4)[:,1].mean()),chest_vy_early=float(v(2)[:,1].mean()),
      ank_sp_early=(sp(13)+sp(16))/2,wrist_sp_early=max(sp(7),sp(10)),
      ankle_phase_early=-corr(v(13)[:,2],v(16)[:,2]),wrist_zc_early=max(zc(7),zc(10)),
      wrist_h_early=float(max((e[:,7,1]-e[:,5,1]).mean(),(e[:,10,1]-e[:,8,1]).mean())),
      head_y_early=float(e[:,4,1].mean()),
      knee_rel_early=float(((e[:,12,1]-e[:,11,1])+(e[:,15,1]-e[:,14,1])).mean()/2),
      rw_vy_early=float(v(10)[:,1].mean()),rwh_early=float((e[:,10,1]-e[:,8,1]).mean()),
      ank_vy_early=float(min(v(13)[:,1].mean(),v(16)[:,1].mean())))
def sscore(w,f):
    if w=="bow-arrive": return -f['head_vy_early']*10-f['chest_vy_early']*10-f['ank_sp_early']*2-f['wrist_sp_early']
    if w=="bow-return": return f['head_vy_early']*10+f['chest_vy_early']*10-f['ank_sp_early']*2-f['wrist_sp_early']
    if w=="crouch": return f['knee_rel_early']*2-abs(f['head_vy_early'])*5+(0.35-f['head_y_early'])
    if w=="walk-gait": return f['ankle_phase_early']-abs(f['ank_sp_early']-0.035)*20-f['wrist_zc_early']*0.15-max(0,f['wrist_h_early']+0.15)*2 if f['head_y_early']>0.35 else -9
    if w=="wave-while-walking": return f['wrist_zc_early']*0.3+f['wrist_h_early']*2+f['ankle_phase_early']*0.3-abs(f['ank_sp_early']-0.04)*10 if f['head_y_early']>0.35 and f['wrist_h_early']>-0.18 else -9
    if w=="raise-right-arm": return f['rw_vy_early']*10+f['rwh_early']*2
    if w=="jump": return f['ank_vy_early']*10+f['head_vy_early']*5
    raise KeyError(w)
def gate(w,f):
    return {"bow-arrive":f['head_vy_early']<-0.008 and f['ank_sp_early']<0.01 and f['wrist_sp_early']<0.015,
     "bow-return":f['head_vy_early']>0.008 and f['ank_sp_early']<0.01 and f['wrist_sp_early']<0.015,
     "crouch":f['head_y_early']<0.38,"walk-gait":f['head_y_early']>0.35 and f['ankle_phase_early']>0.3,
     "wave-while-walking":f['wrist_zc_early']>=3 and f['wrist_h_early']>-0.18,
     "raise-right-arm":f['rwh_early']>0.05,"jump":f['ank_vy_early']>0.008 and f['head_vy_early']>0.003}[w]
def main():
    packets=json.load(open(f'{ROOT}/examples/purpose_step4/packets.json'))
    X=np.load(f'{ROOT}/examples/clean_practise2/prepared_sections.npz')['X']
    man=json.load(open(f'{ROOT}/examples/clean_practise2/split_manifest.json')); secs=man['sections']
    dev=[i for i,s in enumerate(secs) if s['split'] in('val_accad','val_style')]
    lib=[i for i,s in enumerate(secs) if s['split']=='train' and s['dataset']!='cmu']
    F={i:sfeat(X[i]) for i in dev+lib}
    tau={w:round(float(np.percentile([sscore(w,F[i]) for i in dev],99)),4) for w in WORDS}
    def choose(w):
        ranked=sorted(lib,key=lambda i:(-sscore(w,F[i]),hashlib.sha256(X[i].tobytes()).hexdigest()))
        best=ranked[0]; rival=next(i for i in ranked if secs[i]['clip']!=secs[best]['clip'])
        bs,rs=sscore(w,F[best]),sscore(w,F[rival])
        reasons=[]
        if bs<tau[w]: reasons.append(f"score {bs:.3f}<tau {tau[w]}")
        if bs-rs<0.02: reasons.append(f"gap {bs-rs:.3f}<0.02")
        if not gate(w,F[best]): reasons.append("qualitative gate fail")
        return dict(word=w,answered=not reasons,abstain_reasons=reasons,best_idx=int(best),
          best_label=secs[best]['label'],score=round(bs,4),rival_score=round(rs,4),tau=tau[w],
          selector_feats={k:round(float(v),4) for k,v in F[best].items()})
    shuffled={w:WORDS[(i+3)%len(WORDS)] for i,w in enumerate(WORDS)}
    wrong={"bow-arrive":"bow-return","bow-return":"bow-arrive","wave-while-walking":"crouch","walk-gait":"crouch",
           "crouch":"walk-gait","raise-right-arm":"crouch","jump":"crouch"}
    trials={}
    for w in WORDS:
        c=choose(w); ok,rows=check(X[c['best_idx']],packets['words'][w]['predicates'])
        prev=float(np.mean([check(X[i],packets['words'][w]['predicates'])[0] for i in lib]))
        sem="EXACT" if w in EXACT and EXACT[w](c['best_label']) else "WRONG"
        expect="answer" if w in EXPECTED_ANSWER else "abstain"
        sem_pass=(c['answered'] and sem=="EXACT") if expect=="answer" else (not c['answered'])
        trials[w]=dict(**c,expected=expect,semantic=sem,semantic_pass=bool(sem_pass),
          endcheck_pass=bool(ok),endcheck_rows=rows,prevalence=round(prev,4),
          shuffled_word=shuffled[w],shuffled=choose(shuffled[w]),wrong_word=wrong[w],wrong=choose(wrong[w]))
    # fresh reserve segment search
    from run import convert
    fresh={}
    with zipfile.ZipFile(f'{ROOT}/data/external/accad/Male2_bvh.zip') as z:
        for name,word in [('Male2_D14_ReadyToCrouch.bvh','crouch'),('Male2_D13_CrouchToReady.bvh','crouch')]:
            conv,_,_=convert(z.read(name).decode('utf-8','ignore'))
            pos=conv['pos'].astype(float); starts=list(range(0,len(pos)-14,5))
            def seg(w): return [s for s in starts if check(pos[s:s+15],packets['words'][w]['predicates'])[0]]
            fresh[name]=dict(word=word,frames=int(len(pos)),windows=len(starts),
              true_pass_starts=seg('crouch'),wrong_walk_pass=len(seg('walk-gait')),wrong_jump_pass=len(seg('jump')))
    probes={p:"abstain (no packet)" for p in ["hello","dance","sit"]}
    sem_all=all(t['semantic_pass'] for t in trials.values())
    fresh_ok=len(fresh['Male2_D14_ReadyToCrouch.bvh']['true_pass_starts'])>=1
    verdict="PARTIAL" if sem_all and fresh_ok else "FAIL"
    res=dict(verdict=verdict,tau=tau,library=len(lib),dev=len(dev),trials=trials,fresh=fresh,probes=probes,
      bounds="owner blind UNJUDGED; fresh bow/jump/wave NOT ESTABLISHED; not acting/likeness; CMU excluded")
    json.dump(res,open(f'{OUT}/results.json','w'),indent=1)
    print(verdict); 
    for w,t in trials.items(): print(w,t['answered'],t['best_label'],t['semantic'],t['semantic_pass'],'end',t['endcheck_pass'],'prev',t['prevalence'],t['abstain_reasons'])
    print(fresh)
    make_video(X,trials)
def make_video(X,trials):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation,FFMpegWriter
    bones=[(0,1),(1,2),(2,3),(3,4),(2,5),(5,6),(6,7),(2,8),(8,9),(9,10),(0,11),(11,12),(12,13),(0,14),(14,15),(15,16)]
    words=["wave-while-walking","walk-gait","crouch"]
    fig,axes=plt.subplots(1,3,figsize=(9,3))
    def upd(t):
        for ax,w in zip(axes,words):
            ax.clear(); a=X[trials[w]['best_idx']][t]
            for i,j in bones: ax.plot([a[i,0],a[j,0]],[a[i,1],a[j,1]],'-o',ms=2)
            ax.set_title(f"{w}\n{trials[w]['best_label']} ans={trials[w]['answered']}",fontsize=8)
            ax.set_xlim(-0.7,0.7); ax.set_ylim(-0.7,0.7); ax.set_aspect('equal'); ax.axis('off')
    FuncAnimation(fig,upd,frames=15).save(f'{OUT}/skeleton_selector_fix.mp4',writer=FFMpegWriter(fps=8))
if __name__=='__main__': main()
