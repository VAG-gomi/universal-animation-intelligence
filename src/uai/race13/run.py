"""Race13: widen ACTUAL animation/motion eye data; delta JEPA cross-clip;
animate-reality simulator. Training ONLY actual motion/animation.
Own demo output forbidden. See docs/RACE13_PROTOCOL.md (pre-registered)."""
import json,hashlib,math,os,subprocess,sys
import numpy as np
ROOT=os.path.expanduser('~/workspace/uai'); sys.path.insert(0,f'{ROOT}/src')
from uai.real_motion.bvh import parse_bvh,extract_positions
from uai.race13.simulator import simulate,render_svg
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def ridge_fit(X,Y,lam=10.0):
    Xb=np.hstack([X,np.ones((len(X),1))]); A=Xb.T@Xb+lam*np.eye(Xb.shape[1]); A[-1,-1]-=lam
    return np.linalg.solve(A,Xb.T@Y)
def ridge_pred(W,X): return np.hstack([X,np.ones((len(X),1))])@W
# ---------- data ----------
def cmu_series():
    d=f'{ROOT}/data/external/cmu'; files=sorted(os.listdir(d)); series={}; manifest=[]
    bvhs={f:parse_bvh(open(f'{d}/{f}').read()) for f in files}
    common=set(bvhs[files[0]].joint_names)
    for b in bvhs.values(): common&=set(b.joint_names)
    pref=['Hips','Spine','Spine1','Neck','Head','LeftArm','LeftForeArm','LeftHand',
          'RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot',
          'RightUpLeg','RightLeg','RightFoot','LeftShoulder','RightShoulder']
    joints=[j for j in pref if j in common] or sorted(common)[:16]
    for f in files:
        b=bvhs[f]; stride=max(1,len(b.frames)//500); idx=list(range(0,len(b.frames),stride))[:500]
        P=extract_positions(b,joints,idx)  # T,J,3
        cent=P.mean(1,keepdims=True); rel=P-cent
        scale=np.linalg.norm(rel,axis=2).mean(1,keepdims=True)[:,:,None]+1e-9
        X=(rel/scale).reshape(len(idx),-1)  # framing-invariant relative pose
        series[f'cmu_{f[:-4]}']=X
        manifest.append({'clip':f'cmu_{f[:-4]}','path':f'data/external/cmu/{f}',
          'sha256':sha(f'{d}/{f}'),'frames_used':len(idx),'stride':stride,
          'provenance':'actual_motion','source':'CMU Mocap Database mocap.cs.cmu.edu NSF EIA-0196217',
          'terms':'free research + commercial products; may not resell data directly even converted; local copy not redistributed'})
    return series,manifest,joints
def img_descriptor(mask):
    ys,xs=np.nonzero(mask)
    if len(xs)<20: return np.zeros(16)
    cx,cy=xs.mean(),ys.mean(); w=xs.max()-xs.min()+1; h=ys.max()-ys.min()+1
    diag=math.hypot(w,h)+1e-9; feats=[w/diag,h/diag,math.log(len(xs)/(mask.size)),
      (cx-(xs.min()+xs.max())/2)/diag,(cy-(ys.min()+ys.max())/2)/diag,
      xs.std()/diag,ys.std()/diag]
    for qy in (0,1):
        for qx in (0,1):
            m=mask.copy(); m[:mask.shape[0]//2 if qy else mask.shape[0]//2,:]=False if qy else m[:mask.shape[0]//2]
            # quadrant fg fraction + centroid offset (relative, scale-norm)
            sub=mask[mask.shape[0]//2*qy:mask.shape[0]//2*(qy+1) or None,
                     mask.shape[1]//2*qx:mask.shape[1]//2*(qx+1) or None]
            feats.append(float(sub.mean()))
    # quadrant centroid offsets x (4) -> total 16 with pad
    for qy in (0,1):
        for qx in (0,1):
            sub=mask[mask.shape[0]//2*qy:mask.shape[0]//2*(qy+1),
                     mask.shape[1]//2*qx:mask.shape[1]//2*(qx+1)]
            yy,xx=np.nonzero(sub)
            feats.append(float((xx.mean()-sub.shape[1]/2)/diag) if len(xx) else 0.0)
    return np.array(feats[:16],float)
def image_series():
    from PIL import Image
    series={}; manifest=[]
    base=f'{ROOT}/examples/race11/frames'
    for clip in sorted(os.listdir(base)):
        files=sorted(os.listdir(f'{base}/{clip}'))[:120]; X=[]
        for fn in files:
            im=Image.open(f'{base}/{clip}/{fn}'); im.thumbnail((120,120))
            a=np.asarray(im)
            mask=(a[...,3]>10) if a.shape[-1]==4 else (a.mean(2)<245)
            X.append(img_descriptor(mask))
        series[f'avatar_{clip}']=np.array(X)
        manifest.append({'clip':f'avatar_{clip}','path':f'examples/race11/frames/{clip}/',
          'sha256':hashlib.sha256(''.join(sha(f'{base}/{clip}/{fn}') for fn in files).encode()).hexdigest(),
          'frames_used':len(files),'provenance':'actual_animation',
          'source':'activated avatar loop (race11 eye)','terms':'owner avatar asset, local research'})
    # Public-domain actual animation: Feline Follies (1919), Wikimedia Commons
    vid=f'{ROOT}/data/external/race13_pd/feline_240p.webm'
    if os.path.exists(vid):
        os.makedirs('/tmp/race13_feline',exist_ok=True)
        subprocess.run(['ffmpeg','-v','error','-y','-ss','75','-i',vid,'-t','100',
          '-vf','fps=6,scale=160:120','/tmp/race13_feline/%04d.png'],check=False)
        files=sorted(os.listdir('/tmp/race13_feline'))[:600]; X=[]
        for fn in files:
            a=np.asarray(Image.open(f'/tmp/race13_feline/{fn}').convert('L'))
            X.append(img_descriptor(a<100))
        if len(X)>60:
            series['pd_feline_follies_1919']=np.array(X)
            manifest.append({'clip':'pd_feline_follies_1919','path':'data/external/race13_pd/feline_240p.webm',
              'sha256':sha(vid),'bytes':os.path.getsize(vid),'frames_used':len(X),
              'segment':'75s..175s @6fps','provenance':'actual_animation',
              'source':'Wikimedia Commons Feline Follies (1919) 240p transcode',
              'terms':'public domain (1919 US film, Commons PD); local copy gitignored/not redistributed'})
    return series,manifest
# ---------- JEPA delta ----------
class MLP:
    def __init__(s,dims,rng):
        s.W=[rng.normal(0,math.sqrt(2/dims[i]),(dims[i],dims[i+1])) for i in range(len(dims)-1)]
        s.b=[np.zeros(dims[i+1]) for i in range(len(dims)-1)]
    def fwd(s,x):
        s.a=[x]; h=x
        for i in range(len(s.W)-1): h=np.tanh(h@s.W[i]+s.b[i]); s.a.append(h)
        return h@s.W[-1]+s.b[-1]
    def params(s): return int(sum(w.size+b.size for w,b in zip(s.W,s.b)))
def state_feats(X):
    V=np.vstack([np.zeros((1,X.shape[1])),np.diff(X,axis=0)])
    return np.hstack([X,V]),V
def train_jepa(train_series,h,epochs=90,seed=0):
    C=[];T=[];D=[]
    for X in train_series:
        F,V=state_feats(X)
        for t in range(3,len(X)-h,2):
            C.append(np.r_[F[t-3:t+1].mean(0),V[t]]); T.append(np.r_[F[t+h-3:t+h+1].mean(0),V[t+h]])
            D.append(X[t+h]-X[t])
    C,T,D=np.array(C),np.array(T),np.array(D); din=C.shape[1]; rng=np.random.default_rng(seed)
    enc=MLP([din,32,12],rng); pred=MLP([12,24,12],rng); tgt=MLP([din,32,12],rng)
    tgt.W=[w.copy() for w in enc.W]; tgt.b=[b.copy() for b in enc.b]
    # full-batch Adam (vectorised); EMA target stop-grad, VICReg var/cov
    params=[enc.W[0],enc.b[0],enc.W[1],enc.b[1],pred.W[0],pred.b[0],pred.W[1],pred.b[1]]
    m=[np.zeros_like(x) for x in params]; v=[np.zeros_like(x) for x in params]; n=len(C)
    for ep in range(1,epochs+1):
        z=enc.fwd(C); ae=list(enc.a); p=pred.fwd(z); ap=list(pred.a); zt=tgt.fwd(T)
        err=(p-zt)/n
        gW=[None]*2; gb=[None]*2; dh=err
        gW[1]=ap[1].T@dh; gb[1]=dh.sum(0); dh=(dh@pred.W[1].T)*(1-ap[1]**2)
        gW[0]=ap[0].T@dh; gb[0]=dh.sum(0); dz=dh@pred.W[0].T
        std=z.std(0)+1e-4; dz+=0.05*np.where(std<1,-(z-z.mean(0))/(n*std**3*12),0)
        zc=z-z.mean(0); dz+=0.02*(zc@(zc.T@zc)/n**2)
        eW=[None]*2; eb=[None]*2; dh=dz
        eW[1]=ae[1].T@dh; eb[1]=dh.sum(0); dh=(dh@enc.W[1].T)*(1-ae[1]**2)
        eW[0]=ae[0].T@dh; eb[0]=dh.sum(0)
        grads=[eW[0],eb[0],eW[1],eb[1],gW[0],gb[0],gW[1],gb[1]]
        for i in range(8):
            g=np.clip(grads[i],-1,1); m[i]=0.9*m[i]+0.1*g; v[i]=0.999*v[i]+0.001*g*g
            params[i]-=0.01*(m[i]/(1-0.9**ep))/(np.sqrt(v[i]/(1-0.999**ep))+1e-8)
        enc.W=[params[0],params[2]]; enc.b=[params[1],params[3]]
        pred.W=[params[4],params[6]]; pred.b=[params[5],params[7]]
        if ep%10==0:
            for j in range(2):
                tgt.W[j]=0.96*tgt.W[j]+0.04*enc.W[j]; tgt.b[j]=0.96*tgt.b[j]+0.04*enc.b[j]
    z=enc.fwd(C); p=pred.fwd(z); dec=ridge_fit(p,D,1.0)
    rank=int(np.linalg.matrix_rank(np.cov(p.T),tol=1e-3))
    return enc,pred,dec,{'trainable':enc.params()+pred.params(),'ema_nontrainable':tgt.params(),
                         'decoder_ridge':int(dec.size),'imported':0,'latent_rank':rank,'din':din}
def jepa_delta(enc,pred,dec,X,h):
    F,V=state_feats(X); idx=list(range(3,len(X)-h))
    C=np.array([np.r_[F[t-3:t+1].mean(0),V[t]] for t in idx])
    return ridge_pred(dec,pred.fwd(enc.fwd(C))),idx
def evaluate(series,horizons=(1,4,8,15)):
    clips=list(series); out={}; info=None
    for h in horizons:
        agg={m:[] for m in ['persistence','linear','ridge','jepa']}; shuf=[]
        for test in clips:
            tr=[c for c in clips if c!=test]
            mu=np.vstack([series[c] for c in tr]).mean(0); sd=np.vstack([series[c] for c in tr]).std(0)+1e-9
            Z={c:(series[c]-mu)/sd for c in clips}
            def windows(X):
                F,V=state_feats(X); idx=list(range(3,len(X)-h))
                return (np.array([F[t-3:t+1].ravel() for t in idx]),
                        np.array([X[t+h]-X[t] for t in idx]),idx)
            Xtr=np.vstack([windows(Z[c])[0] for c in tr]); Dtr=np.vstack([windows(Z[c])[1] for c in tr])
            Xte,Dte,idx=windows(Z[test]); W=ridge_fit(Xtr,Dtr,10.0)
            enc,pred,dec,info=train_jepa([Z[c] for c in tr],h)
            jd,_=jepa_delta(enc,pred,dec,Z[test],h)
            V=np.vstack([np.zeros((1,Z[test].shape[1])),np.diff(Z[test],axis=0)])
            preds={'persistence':np.zeros_like(Dte),'linear':np.array([h*V[t] for t in idx]),
                   'ridge':ridge_pred(W,Xte),'jepa':jd}
            for m,p in preds.items(): agg[m].append(float(np.mean((p-Dte)**2)))
            if h==4:  # shuffled-time control (ridge)
                rng=np.random.default_rng(0); Zs={c:Z[c][rng.permutation(len(Z[c]))] for c in clips}
                Xtr2=np.vstack([windows(Zs[c])[0] for c in tr]); Dtr2=np.vstack([windows(Zs[c])[1] for c in tr])
                Xte2,Dte2,_=windows(Zs[test]); W2=ridge_fit(Xtr2,Dtr2,10.0)
                shuf.append(float(np.mean((ridge_pred(W2,Xte2)-Dte2)**2)))
        out[str(h)]={m:round(float(np.mean(v)),5) for m,v in agg.items()}
        out[str(h)]['per_clip_jepa']=[round(v,5) for v in agg['jepa']]
        out[str(h)]['per_clip_persistence']=[round(v,5) for v in agg['persistence']]
        if shuf: out[str(h)]['ridge_shuffled']=round(float(np.mean(shuf)),5)
    return out,info
def main():
    cmu,man1,joints=cmu_series(); img,man2=image_series()
    manifest=man1+man2
    rejected=[{'clip':'gertie_the_dinosaur_1914','reason':'240p full file exceeds 12MB cap; '
      '6MB partial contained prologue/titles, animation segment not verified; rejected, file deleted',
      'terms':'public domain US (1914) per Commons'}]
    print('CMU', {k:v.shape for k,v in cmu.items()}, joints)
    print('IMG', {k:v.shape for k,v in img.items()})
    cmu_res,info=evaluate(cmu); print('CMU',json.dumps(cmu_res,indent=1),info)
    img_res,info2=evaluate(img); print('IMG',json.dumps(img_res,indent=1),info2)
    # learned priors from actual data: velocity scale + hold frac (CMU+avatar)
    vels=[]; holds=[]
    for X in list(cmu.values())+list(img.values()):
        v=np.linalg.norm(np.diff(X,axis=0),axis=1); vels.append(v)
        holds.append(float(np.mean(v<np.median(v)*0.2)))
    prior={'vel_scale':round(float(np.clip(np.median(np.concatenate(vels))*8,0.5,1.5)),3),
           'hold_frac':round(float(np.mean(holds)),3),
           'note':'spacing/hold+velocity scale from actual motion/animation; capacitor/spring construction labelled'}
    states,inv=simulate(prior=prior)
    os.makedirs(f'{ROOT}/examples/race13',exist_ok=True)
    json.dump(states,open(f'{ROOT}/examples/race13/simulator_state.json','w'),indent=1)
    render_svg(states,f'{ROOT}/examples/race13/state_diagnostic.svg')
    b2=all(cmu_res[str(h)]['jepa']<cmu_res[str(h)]['persistence'] for h in (8,15))
    b5=all(img_res[str(h)]['jepa']<img_res[str(h)]['persistence'] for h in (8,15))
    results={'protocol_sha256':sha(f'{ROOT}/docs/RACE13_PROTOCOL.md'),
      'manifest':manifest,'rejected':rejected,
      'total_frames':int(sum(m['frames_used'] for m in manifest)),
      'new_download_bytes':int(sum(m.get('bytes',0) for m in manifest)),
      'cmu_joints':joints,'cmu_loco_delta_mse':cmu_res,'jepa_params_cmu':info,
      'avatar_pd_loco_delta_mse':img_res,'jepa_params_img':info2,
      'prior':prior,'simulator_invariants':inv,
      'bars':{'B1_provenance':'PASS' if all(m['provenance'] in
                ('actual_motion','actual_animation') for m in manifest) else 'FAIL',
              'B2_jepa_beats_persistence_h8_h15_cmu':'PASS' if b2 else 'FAIL',
              'B3_shuffled_worse_h4':'PASS' if cmu_res['4']['ridge_shuffled']>cmu_res['4']['ridge'] else 'FAIL',
              'B4_rank_ge3':'PASS' if info['latent_rank']>=3 else 'FAIL',
              'B5_transfer_beats_persistence_h8_h15':'PASS' if b5 else 'FAIL',
              'B6_simulator':'PASS' if inv['all_pass'] else 'FAIL'}}
    json.dump(results,open(f'{ROOT}/examples/race13/results.json','w'),indent=1)
    print(json.dumps(results['bars'],indent=1)); print(inv); return results
if __name__=='__main__': main()
