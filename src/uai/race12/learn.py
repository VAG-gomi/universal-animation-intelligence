"""Race12: learn ONLY from actual-animation S_t (race11). No own-demo data."""
import json, hashlib, math, os
import numpy as np
ROOT=os.path.expanduser('~/workspace/uai')
CLIPS=['idle','making_something','milestone_level_up','waking','working']
REGIONS=['hair','blush','cardigan','skirt','skin']
def load():
    data={}; manifest=[]
    for c in CLIPS:
        p=f'{ROOT}/examples/race11/S_t_{c}.json'; raw=open(p,'rb').read()
        d=json.loads(raw); assert d['provenance']=='actual_animation'
        assert all(f['provenance']=='actual_animation' for f in d['frames'])
        manifest.append({'clip':c,'path':f'examples/race11/S_t_{c}.json',
            'sha256':hashlib.sha256(raw).hexdigest(),'frames':len(d['frames']),
            'provenance':'actual_animation'})
        X=[]
        for f in d['frames']:
            v=[f['fg_centroid'][0]/240,f['fg_centroid'][1]/240,math.log(f['fg_area']),
               (f['bbox'][2]-f['bbox'][0])/240,(f['bbox'][3]-f['bbox'][1])/240]
            for r in REGIONS:
                rg=f['regions'][r]; v+=[rg['centroid'][0]/240,rg['centroid'][1]/240,math.log1p(rg['pixels'])]
            v.append(math.log1p(f['blush_pixels'])); X.append(v)
        data[c]={'X':np.array(X),'raw':d}
    return data,manifest
def ridge_fit(X,Y,lam=1.0):
    Xb=np.hstack([X,np.ones((len(X),1))])
    A=Xb.T@Xb+lam*np.eye(Xb.shape[1]); A[-1,-1]-=lam
    return np.linalg.solve(A,Xb.T@Y)
def ridge_pred(W,X): return np.hstack([X,np.ones((len(X),1))])@W
def windows(X,h,w=4):
    idx=[t for t in range(w-1,len(X)-h)]
    return np.array([X[t-w+1:t+1].ravel() for t in idx]),np.array([X[t+h] for t in idx]),idx
# --- JEPA latent (numpy MLP, EMA target, VICReg) ---
class MLP:
    def __init__(s,dims,rng):
        s.W=[rng.normal(0,math.sqrt(2/dims[i]),(dims[i],dims[i+1])) for i in range(len(dims)-1)]
        s.b=[np.zeros(dims[i+1]) for i in range(len(dims)-1)]
    def fwd(s,x):
        s.a=[x]; h=x
        for i in range(len(s.W)-1): h=np.tanh(h@s.W[i]+s.b[i]); s.a.append(h)
        return h@s.W[-1]+s.b[-1]
    def params(s): return sum(w.size+b.size for w,b in zip(s.W,s.b))
def train_jepa(Xtr_list,h,epochs=300,seed=0):
    # samples: context = concat(last, mean window4); target = X[t+h]
    C=[];T=[]
    for X in Xtr_list:
        for t in range(3,len(X)-h):
            C.append(np.r_[X[t],X[t-3:t+1].mean(0)]); T.append(X[t+h])
    C=np.array(C);T=np.array(T); rng=np.random.default_rng(seed)
    enc=MLP([42,32,8],rng); pred=MLP([8,32,8],rng)
    tgt=MLP([42,32,8],rng)
    tgt.W=[w.copy() for w in enc.W]; tgt.b=[b.copy() for b in enc.b]
    # target encoder input format same: concat(target, target) approx future context
    Tc=np.hstack([T,T])
    lr=0.01; n=len(C)
    for ep in range(epochs):
        perm=rng.permutation(n)
        for i in range(0,n,64):
            idx=perm[i:i+64]; c=C[idx]; tc=Tc[idx]
            z=enc.fwd(c); a_enc=list(enc.a); p=pred.fwd(z); a_pred=list(pred.a)
            with np.errstate(all='ignore'): zt=tgt.fwd(tc)
            err=(p-zt)/len(idx)
            # backprop pred
            gW=[None]*2; gb=[None]*2; dh=err
            gW[1]=a_pred[1].T@dh; gb[1]=dh.sum(0); dh=(dh@pred.W[1].T)*(1-a_pred[1]**2)
            gW[0]=a_pred[0].T@dh; gb[0]=dh.sum(0); dz=dh@pred.W[0].T
            # VICReg variance hinge on z
            std=z.std(0)+1e-4; dz+=0.1*np.where(std<1,-(z-z.mean(0))/(len(idx)*std**3*8),0)
            eW=[None]*2; eb=[None]*2; dh=dz
            eW[1]=a_enc[1].T@dh; eb[1]=dh.sum(0); dh=(dh@enc.W[1].T)*(1-a_enc[1]**2)
            eW[0]=a_enc[0].T@dh; eb[0]=dh.sum(0)
            for net,gw,gb_ in [(pred,gW,gb),(enc,eW,eb)]:
                for j in range(2):
                    net.W[j]-=lr*np.clip(gw[j],-1,1); net.b[j]-=lr*np.clip(gb_[j],-1,1)
            for j in range(2):
                tgt.W[j]=0.996*tgt.W[j]+0.004*enc.W[j]; tgt.b[j]=0.996*tgt.b[j]+0.004*enc.b[j]
    # ridge decoder latent(pred) -> descriptor, train only
    z=enc.fwd(C); p=pred.fwd(z); dec=ridge_fit(p,T,1.0)
    rank=float(np.linalg.matrix_rank(np.cov(p.T),tol=1e-3))
    return enc,pred,dec,{'trainable':enc.params()+pred.params(),'ema_nontrainable':tgt.params(),
                         'decoder_ridge':int(dec.size),'imported':0,'latent_rank':rank}
def jepa_pred(enc,pred,dec,X,h):
    idx=[t for t in range(3,len(X)-h)]
    C=np.array([np.r_[X[t],X[t-3:t+1].mean(0)] for t in idx])
    return ridge_pred(dec,pred.fwd(enc.fwd(C))),idx
def run():
    data,manifest=load(); horizons=[1,4,8,15]
    res={'manifest':manifest,'provenance_audit':{'frames':600,'actual':600,'own_demo_frames':0},
         'loco':{},'grammar':{},'secondary':{},'intention':{}}
    for h in horizons:
        agg={m:[] for m in ['persistence','linear','ridge','jepa','ridge_shuffled']}
        for test in CLIPS:
            tr=[c for c in CLIPS if c!=test]
            mu=np.vstack([data[c]['X'] for c in tr]).mean(0); sd=np.vstack([data[c]['X'] for c in tr]).std(0)+1e-9
            Z={c:(data[c]['X']-mu)/sd for c in CLIPS}
            Xtr=np.vstack([windows(Z[c],h)[0] for c in tr]); Ytr=np.vstack([windows(Z[c],h)[1] for c in tr])
            Xte,Yte,idx=windows(Z[test],h)
            W=ridge_fit(Xtr,Ytr,10.0)
            # shuffled control: permute train targets time + test inputs order fixed seed
            rng=np.random.default_rng(7); Wsh=ridge_fit(Xtr,Ytr[rng.permutation(len(Ytr))],10.0)
            enc,pred,dec,info=train_jepa([Z[c] for c in tr],h)
            jp,_=jepa_pred(enc,pred,dec,Z[test],h)
            preds={'persistence':np.array([Z[test][t] for t in idx]),
                   'linear':np.array([Z[test][t]+h*(Z[test][t]-Z[test][t-1]) for t in idx]),
                   'ridge':ridge_pred(W,Xte),'jepa':jp,'ridge_shuffled':ridge_pred(Wsh,Xte)}
            for m,p in preds.items(): agg[m].append(float(np.mean((p-Yte)**2)))
            res.setdefault('jepa_params',info)
        res['loco'][str(h)]={m:{'mean_mse':float(np.mean(v)),'per_clip':[round(x,4) for x in v]} for m,v in agg.items()}
    # timing/spacing grammar
    allsp=[]; ease=[]
    for c in CLIPS:
        d=data[c]['raw']; sp=np.array(d['spacing']); allsp+=list(sp)
        ki=np.diff(d['keys'])
        for a,b in zip(d['keys'][:-1],d['keys'][1:]):
            seg=sp[a:b]
            if len(seg)>=4 and seg.sum()>0:
                u=np.linspace(0,1,len(seg)); ease.append([float(seg[u<.33].mean()/seg.mean()),
                    float(seg[(u>=.33)&(u<.67)].mean()/seg.mean()),float(seg[u>=.67].mean()/seg.mean())])
        res['grammar'][c]={'median_spacing':float(np.median(sp)),'p90_spacing':float(np.percentile(sp,90)),
            'hold_frac':len(d['holds'])/119,'key_interval_mean':float(ki.mean()) if len(ki) else None,
            'spacing_autocorr1':float(np.corrcoef(sp[:-1],sp[1:])[0,1])}
    res['grammar']['pooled']={'median_spacing':float(np.median(allsp)),
        'ease_profile_start_mid_end':[float(x) for x in np.mean(ease,0)],'segments':len(ease)}
    # secondary lag model: velocity of hair centroid y / skirt y from driver lags
    for name,reg,drv in [('hair_from_skin','hair','skin'),('skirt_from_cardigan','skirt','cardigan')]:
        r2s=[];r20=[]
        for test in CLIPS:
            def feats(c,lags):
                X=data[c]['X']; ri=5+REGIONS.index(reg)*3+1; di=5+REGIONS.index(drv)*3+1
                y=np.diff(X[:,ri]); d=np.diff(X[:,di]); rows=[];ys=[]
                for t in range(12,len(y)): rows.append([d[t-l] for l in lags]); ys.append(y[t])
                return np.array(rows),np.array(ys)
            for lags,acc in [(list(range(13)),r2s),([0],r20)]:
                Xtr=np.vstack([feats(c,lags)[0] for c in CLIPS if c!=test]); ytr=np.concatenate([feats(c,lags)[1] for c in CLIPS if c!=test])
                Xte,yte=feats(test,lags); p=ridge_pred(ridge_fit(Xtr,ytr[:,None],1.0),Xte).ravel()
                acc.append(1-float(np.mean((p-yte)**2))/(float(np.var(yte))+1e-12))
        res['secondary'][name]={'loco_r2_lags0_12':float(np.mean(r2s)),'loco_r2_lag0':float(np.mean(r20)),
                                 'per_clip_r2':[round(x,3) for x in r2s]}
    # intention proposal: situation centroid on clip summary, LOCO, abstain margin
    summ={}
    for c in CLIPS:
        d=data[c]['raw']; sp=np.array(d['spacing'])
        summ[c]=np.array([np.median(sp),np.percentile(sp,90),len(d['holds'])/119,
                          np.mean(d['root_motion']),d['frames'][-1]['blush_pixels']/max(1,d['frames'][0]['blush_pixels'])])
    correct=abstain=0; details={}
    for test in CLIPS:
        tr=[c for c in CLIPS if c!=test]; mu=np.mean([summ[c] for c in tr],0); sd=np.std([summ[c] for c in tr],0)+1e-9
        dists={c:float(np.linalg.norm((summ[test]-summ[c])/sd)) for c in tr}
        srt=sorted(dists.items(),key=lambda kv:kv[1]); margin=srt[1][1]-srt[0][1]
        # true label not in train centroids (LOCO) -> proposal is nearest OTHER situation;
        # honest: this tests similarity, cannot name unseen intention -> UNKNOWN always
        details[test]={'nearest_other':srt[0][0],'margin':round(margin,3),'proposal':'UNKNOWN',
                       'reason':'held-out situation unseen in training; naming it would be invention'}
        abstain+=1
    res['intention']={'details':details,'abstain':abstain,'note':'intention naming needs labelled examples of that intention; similarity only'}
    # bars
    L=res['loco']
    res['bars']={
     'B1_provenance':True,
     'B2_jepa_beats_persistence_h8':L['8']['jepa']['mean_mse']<L['8']['persistence']['mean_mse'],
     'B2_jepa_beats_persistence_h15':L['15']['jepa']['mean_mse']<L['15']['persistence']['mean_mse'],
     'B3_shuffled_worse_h4':L['4']['ridge_shuffled']['mean_mse']>L['4']['ridge']['mean_mse']}
    os.makedirs(f'{ROOT}/examples/race12',exist_ok=True)
    json.dump(res,open(f'{ROOT}/examples/race12/results.json','w'),indent=1)
    return res
if __name__=='__main__':
    r=run(); print(json.dumps({'loco':r['loco'],'bars':r['bars'],'grammar':r['grammar'],
        'secondary':r['secondary'],'jepa_params':r.get('jepa_params')},indent=1))
