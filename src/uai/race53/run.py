"""Race53 organs integration. Protocol RACE53_PROTOCOL.md."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
try:
    import PIL
except ImportError:
    import types; _p=types.ModuleType("PIL"); _p.Image=object; sys.modules["PIL"]=_p
sys.path.insert(0, os.path.join(os.path.dirname(__file__),"..",".."))
from uai.race21.learn import LOOPS
from uai.race47.run import G,K,ANCHORS,CENTRES,features,kmeans,assign,rig_for_anchor,fast_warp
from uai.race48.run import state_to_flow,flow_spacing
from uai.race51.run import fear_vec,warp_torch
from uai.aigrim_learn import DeltaMLP,merge,task_vector,safe_apply
ROOT=os.path.join(os.path.dirname(__file__),"..","..","..")
OUT=os.path.join(ROOT,"examples","race53")
ARMS=("integrated","no_cfhm","maf_mech","shuffled_psi","shuffled_edges","taskvec","persistence","freeze")
def ridge(X,Y,lam=10.0):
    Xb=np.concatenate([X,np.ones((len(X),1))],1)
    A=Xb.T@Xb+lam*np.eye(Xb.shape[1]); A[-1,-1]-=lam
    return np.linalg.solve(A,Xb.T@Y)
def pred(W,X): return np.concatenate([X,np.ones((len(X),1))],1)@W
def auroc(s,y):
    o=np.argsort(s); r=np.empty(len(s)); r[o]=np.arange(len(s))
    p=y>0.5; return float((r[p].sum()-p.sum()*(p.sum()-1)/2)/(p.sum()*max(1,(~p).sum()))) if p.any() and (~p).any() else 0.5
def events(deltas,q): # deltas (T,48) normalized-ish raw
    sp=np.linalg.norm(deltas.reshape(-1,K,4)[:,:,:2],axis=2)
    return (sp>q).astype(float),sp
def hazard_feats(ev,edges,frag):
    # ev (T,K); predict t from history <t; returns X (T,K,5), taps
    T=len(ev); X=np.zeros((T,K,5))
    for tap_i,decay in enumerate((0.5,0.8,0.95)):
        hist=np.zeros(K)
        for t in range(T):
            X[t,:,tap_i]=edges@hist; hist=hist*decay+ev[t]
    hist=np.zeros(K)
    for t in range(T):
        X[t,:,3]=frag; X[t,:,4]=hist; hist=hist*0.7+ev[t]
    return X
def main():
    t0=time.time(); os.makedirs(OUT,exist_ok=True)
    panels={n:np.load(os.path.join(ROOT,"examples","race26",f"cache_panels_{n}.npy")) for n in LOOPS}
    z=np.load(os.path.join(ROOT,"examples","race40","flow_cache.npz"))
    cache={(k.rsplit("_",1)[0],int(k.rsplit("_",1)[1])):z[k].reshape(63,-1,2).astype(float) for k in z.files}
    proto=open(os.path.join(ROOT,"docs","RACE53_PROTOCOL.md")).read()
    res={"protocol_sha256":hashlib.sha256(proto.encode()).hexdigest(),"folds":{}}
    agg={a:[] for a in ARMS}; cosagg={a:[] for a in ARMS}
    cf_auc=[]; cf_shuf=[]; cover=[]; eig_gain=[]; rand_gain=[]; spacing=[]
    idle=None
    for held in LOOPS:
        train=[n for n in LOOPS if n!=held]
        Xtr=[]
        for n in train:
            for a in ANCHORS:
                f,fg=features(panels[n][a+2]); Xtr.append(f[fg])
        C=kmeans(np.concatenate(Xtr)); rig={}
        for n in LOOPS:
            for a in ANCHORS:
                f,fg=features(panels[n][a+2]); lab=assign(f,fg,C)
                rig[(n,a)]=(lab,fg)+rig_for_anchor(cache[(n,a)],lab,fg)
        segs={n:[rig[(n,a)][2][2:63] for a in ANCHORS] for n in LOOPS}
        fears={n:[fear_vec(rig[(n,a)][2],rig[(n,a)][0],rig[(n,a)][1]) for a in ANCHORS] for n in LOOPS}
        all_d=np.concatenate([np.diff(s,axis=0) for n in train for s in segs[n]])
        dmu,dsd=all_d.mean(0),all_d.std(0)+1e-9
        # part centres from held anchor0 labels (geometry only)
        lab,fg=rig[(held,0)][0],rig[(held,0)][1]
        centres=np.array([CENTRES[fg&(lab==j)].mean(0) if (fg&(lab==j)).any() else [240,240] for j in range(K)])
        dist=np.linalg.norm(centres[:,None]-centres[None],axis=2)
        edges=np.exp(-dist/150.0); np.fill_diagonal(edges,0); edges/=edges.sum(1,keepdims=True)+1e-9
        rng=np.random.default_rng(53); perm=rng.permutation(K)
        edges_shuf=edges[perm][:,perm]
        # events threshold train q75 speed raw
        speeds=np.concatenate([np.linalg.norm(np.diff(s,axis=0).reshape(-1,K,4)[:,:,:2],axis=2).ravel() for n in train for s in segs[n]])
        q=float(np.quantile(speeds,0.75))
        # fragility train event rate per part
        evs=[]
        for n in train:
            for s in segs[n]:
                e,_=events(np.diff(s,axis=0),q); evs.append(e)
        frag=np.concatenate(evs).mean(0)
        # CFHM hazard ridge: X per part -> event next
        def cfhm_XY(n_list,ed):
            Xs,Ys=[],[]
            for n in n_list:
                for s in segs[n]:
                    e,_=events(np.diff(s,axis=0),q)
                    H=hazard_feats(e,ed,frag)
                    Xs.append(H[:-1].reshape(-1,5)); Ys.append(e[1:].ravel())
            return np.concatenate(Xs),np.concatenate(Ys)
        Xc,Yc=cfhm_XY(train,edges); Wc=ridge(Xc,Yc[:,None],1.0)
        Xcs,_=cfhm_XY(train,edges_shuf); Wcs=ridge(Xcs,Yc[:,None],1.0)
        def hazard_series(seg,ed,W):
            e,_=events(np.diff(seg,axis=0),q); H=hazard_feats(e,ed,frag)
            return pred(W,H.reshape(-1,5)).reshape(len(e),K)  # hazard for next delta index
        # Build phi datasets per loop: samples t=0..58 predict delta t+1
        def dataset(n,ed,W):
            Xs,Ys,Hz=[],[],[]
            for ai,s in enumerate(segs[n]):
                d=(np.diff(s,axis=0)-dmu)/dsd  #60x48
                hz=hazard_series(s,ed,W)      #60xK hazard aligned delta idx
                for t in range(59):
                    clock=[np.sin(2*np.pi*t/59),np.cos(2*np.pi*t/59),float(np.mean(hz[t]))]
                    Xs.append(np.concatenate([d[t],fears[n][ai]/10.0,clock,hz[t]]))
                    Ys.append(d[t+1]); Hz.append(hz[t])
            return np.array(Xs),np.array(Ys),np.array(Hz)
        data={n:dataset(n,edges,Wc) for n in LOOPS}
        data_shuf={held:dataset(held,edges_shuf,Wcs)}
        Xall=np.concatenate([data[n][0] for n in train]); Yall=np.concatenate([data[n][1] for n in train])
        Wmaf=ridge(Xall,Yall,10.0)
        # psi per train loop shrunk residual bias
        psi={}
        for n in train:
            r=data[n][1]-pred(Wmaf,data[n][0]); psi[n]=r.mean(0)*0.5
        psi_shuf=np.mean([psi[n] for n in train],axis=0)  # wrong-loop artifact proxy
        # Aigrim taskvec specialists on prev delta only
        base=DeltaMLP(seed=52); specs=[]
        for n in train:
            Xn=data[n][0][:,:48]; Yn=data[n][1]
            sp=base.clone_with(base.W); sp.train(Xn,Yn); specs.append(sp.W)
        tv=safe_apply(base.W,merge([task_vector(base.W,w) for w in specs]),alpha=1.0,params=base.params)
        tasknet=base.clone_with(tv["weights"])
        Xh,Yh,Hzh=data[held]
        scale=np.clip(0.5+Hzh,0.5,1.5)  # per part
        def scaled(P,sc=scale): return (P.reshape(-1,K,4)*sc[:,:,None]).reshape(-1,48)
        maf=pred(Wmaf,Xh); tvec=tasknet.predict(Xh[:,:48])
        maf_shuf_edges=pred(Wmaf,data_shuf[held][0])
        scale_shuf=np.clip(0.5+data_shuf[held][2],0.5,1.5)
        P={"maf_mech":maf,"no_cfhm":0.5*maf+0.5*tvec,
           "integrated":scaled(0.5*maf+0.5*tvec),
           "shuffled_psi":scaled(0.5*(maf+psi_shuf)+0.5*tvec),
           "shuffled_edges":scaled(0.5*maf_shuf_edges+0.5*tvec,scale_shuf),
           "taskvec":tvec,"persistence":Xh[:,:48],"freeze":np.zeros_like(Yh)}
        # LHE ledger commit BEFORE held scoring: train residual sigma for integrated proxy (maf)
        tr_res=Yall-pred(Wmaf,Xall); sigma=float(np.abs(tr_res).mean())
        ledger={"committed_mae_interval":[round(sigma*0.7,4),round(sigma*1.4,4)],"sigma_train":round(sigma,4)}
        fold={"ledger":ledger}
        for a in ARMS:
            mae=float(np.abs(P[a]-Yh).mean()); agg[a].append(mae)
            pp=P[a].reshape(-1,K,4)[:,:,:2].reshape(-1,2); tt=Yh.reshape(-1,K,4)[:,:,:2].reshape(-1,2)
            cos=float(((pp*tt).sum(1)/(np.linalg.norm(pp,axis=1)*np.linalg.norm(tt,axis=1)+1e-9)).mean())
            cosagg[a].append(cos); fold[a]={"mae":round(mae,4),"cos":round(cos,4)}
        cover.append(ledger["committed_mae_interval"][0]<=fold["integrated"]["mae"]<=ledger["committed_mae_interval"][1])
        # CFHM AUROC held
        Xhc,Yhc=cfhm_XY([held],edges); cf_auc.append(auroc(pred(Wc,Xhc)[:,0],Yhc))
        Xhs,_=cfhm_XY([held],edges_shuf); cf_shuf.append(auroc(pred(Wcs,Xhs)[:,0],Yhc))
        fold["cfhm_auroc"]=round(cf_auc[-1],4); fold["cfhm_shuffled_auroc"]=round(cf_shuf[-1],4)
        # LHE EIG: families disagreement per anchor (59 samples each)
        fams=["freeze","persistence","maf_mech","integrated"]
        disag=[]
        for ai in range(len(ANCHORS)):
            idx=slice(ai*59,(ai+1)*59)
            stack=np.stack([P[f][idx] for f in fams])
            disag.append(float(stack.std(0).mean()))
        chosen=int(np.argmax(disag)); rand=int(rng.integers(len(ANCHORS)))
        def entropy_drop(ai):
            idx=slice(ai*59,(ai+1)*59)
            sse=np.array([float(((P[f][idx]-Yh[idx])**2).sum()) for f in fams])
            w=np.exp(-0.5*(sse-sse.min())/max(1.0,sse.min())); w/=w.sum()
            return float(-(w*np.log(w+1e-12)).sum())  # lower = more info; gain = log4 - H
        eig_gain.append(float(np.log(4)-entropy_drop(chosen)))
        rand_gain.append(float(np.log(4)-entropy_drop(rand)))
        fold["lhe"]={"disagreement":[round(x,4) for x in disag],"chosen_anchor":chosen,
                     "eig_gain":round(eig_gain[-1],4),"random_gain":round(rand_gain[-1],4),
                     "ledger_covered":bool(cover[-1])}
        # rollout integrated idle anchor0 for video + spacing all folds anchor0
        seg=segs[held][0]; states=[seg[0].copy()]; prev=(seg[1]-seg[0]-dmu)/dsd
        hz=hazard_series(seg,edges,Wc)
        for t in range(60):
            clock=[np.sin(2*np.pi*t/59),np.cos(2*np.pi*t/59),float(np.mean(hz[min(t,59)]))]
            x=np.concatenate([prev,fears[held][0]/10.0,clock,hz[min(t,59)]])[None]
            p=0.5*pred(Wmaf,x)[0]+0.5*tasknet.predict(prev[None])[0]
            sc=np.clip(0.5+hz[min(t,59)],0.5,1.5)
            p=(p.reshape(K,4)*sc[:,None]).ravel()
            states.append(states[-1]+p*dsd+dmu); prev=p
        states=np.array(states)
        lab0,fg0=rig[(held,0)][0],rig[(held,0)][1]
        fl=state_to_flow(states,lab0,fg0); true_fl=state_to_flow(seg,lab0,fg0)
        spacing.append(float(flow_spacing(fl,fg0).mean()/(flow_spacing(true_fl,fg0).mean()+1e-9)))
        fold["rollout_spacing_ratio"]=round(spacing[-1],4)
        if held=="idle":
            seed=panels[held][2]; actual=panels[held][3:63].astype(np.float32)
            gen=np.stack([warp_torch(seed,fl[t+1]) for t in range(60)])
            idle=(actual,gen,seed)
        res["folds"][held]=fold; print(held,json.dumps(fold),flush=True)
    mean={a:{"mae":round(float(np.mean(agg[a])),4),"cos":round(float(np.mean(cosagg[a])),4)} for a in ARMS}
    res["mean"]=mean
    res["cfhm_auroc"]=round(float(np.mean(cf_auc)),4); res["cfhm_shuffled_auroc"]=round(float(np.mean(cf_shuf)),4)
    res["ledger_coverage"]=round(float(np.mean(cover)),4)
    res["eig_gain"]=round(float(np.mean(eig_gain)),4); res["random_gain"]=round(float(np.mean(rand_gain)),4)
    res["spacing_ratio"]=round(float(np.mean(spacing)),4)
    bars={"B1_integrated_lt_shuffled_psi":mean["integrated"]["mae"]<mean["shuffled_psi"]["mae"],
          "B2_integrated_lt_shuffled_edges":mean["integrated"]["mae"]<mean["shuffled_edges"]["mae"],
          "B3_integrated_lt_persistence":mean["integrated"]["mae"]<mean["persistence"]["mae"],
          "B4_cfhm_auroc":res["cfhm_auroc"]>0.5 and res["cfhm_auroc"]>res["cfhm_shuffled_auroc"],
          "B5_ledger_coverage":0.5<=res["ledger_coverage"]<=1.0,
          "B6_eig_gt_random":res["eig_gain"]>res["random_gain"],
          "B7_spacing_0.5_1.5":0.5<=res["spacing_ratio"]<=1.5}
    res["bars"]={k:bool(v) for k,v in bars.items()}; res["pass"]=bool(all(bars.values()))
    res["runtime_s"]=round(time.time()-t0,1)
    json.dump(res,open(os.path.join(OUT,"results.json"),"w"),indent=1)
    if idle:
        actual,gen,seed=idle
        frames=np.concatenate([actual,gen,np.repeat(seed[None].astype(np.float32),60,0)],axis=2)
        raw=os.path.join(OUT,"frames.raw"); frames.astype(np.uint8).tofile(raw)
        subprocess.run(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1440x480","-r","24",
                        "-i",raw,"-c:v","libx264","-pix_fmt","yuv420p",
                        os.path.join(OUT,"actual_vs_integrated_vs_copy_idle_loco.mp4")],
                       capture_output=True)
        os.remove(raw)
    print(json.dumps({k:res[k] for k in ("mean","bars","pass","cfhm_auroc","ledger_coverage","eig_gain","random_gain","spacing_ratio")},indent=1))
if __name__=="__main__": main()
