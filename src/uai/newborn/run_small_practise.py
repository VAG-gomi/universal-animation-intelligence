import copy,hashlib,json,os,subprocess,sys,time
import numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..",".."))
from uai.race21.learn import LOOPS
from uai.race47.run import ANCHORS,K,assign,features as rig_features,kmeans,rig_for_anchor
from uai.newborn.core import warp_servant
from uai.newborn.contracts import Chunk
from uai.newborn.small_practise import Tiny,predict,features
ROOT=os.path.join(os.path.dirname(__file__),"..","..","..")
OUT=os.path.join(ROOT,"examples","small_practise"); STARTS=(3,18,33,48)

def sections(states):
    disp=states[:,:K*4].reshape(63,K,4)[:,:,:2]
    return [disp[s:s+15]-disp[s][None] for s in STARTS]

def metrics(theta,paths):
    preds=[];abs_n=0
    for p in paths:
        pr,ab=predict(theta,p);preds.append(pr);abs_n+=ab
    pred=np.stack(preds);Y=np.stack([p[4:] for p in paths])
    mae=float(np.abs(pred-Y).mean())
    end=float(np.linalg.norm(pred[:,-1]-Y[:,-1],axis=2).mean())
    pe=(pred[:,-1]-np.stack([p[3] for p in paths])).mean(1)
    ye=(Y[:,-1]-np.stack([p[3] for p in paths])).mean(1)
    cos=[float(a@b/(np.linalg.norm(a)*np.linalg.norm(b))) for a,b in zip(pe,ye) if np.linalg.norm(a)>1e-6 and np.linalg.norm(b)>1e-6]
    # spacing per section median ratio
    ratios=[]
    for pr,p in zip(preds,paths):
        full=np.concatenate([p[:4],pr]);sp=np.linalg.norm(np.diff(full,axis=0),axis=2).mean()
        sy=np.linalg.norm(np.diff(p,axis=0),axis=2).mean();ratios.append(sp/sy if sy else 0)
    return {"mae":round(mae,4),"endpoint":round(end,4),"dir_cos":round(float(np.mean(cos)) if cos else 0,4),
            "spacing_median":round(float(np.median(ratios)),4),"abstain":int(abs_n)}

def main():
    t0=time.time();os.makedirs(OUT,exist_ok=True)
    proto=open(os.path.join(ROOT,"docs","SMALL_PRACTISE_PROTOCOL.md")).read()
    panels={n:np.load(os.path.join(ROOT,"examples","race26",f"cache_panels_{n}.npy")) for n in LOOPS}
    z=np.load(os.path.join(ROOT,"examples","race40","flow_cache.npz"))
    cache={(k.rsplit("_",1)[0],int(k.rsplit("_",1)[1])):z[k].reshape(63,-1,2).astype(float) for k in z.files}
    arms=("freeze","extrap","single","dose48","repeated","massed","shuffled_prefix","eta_half","eta_double","dose480")
    agg={a:[] for a in arms};per={};thetas={};ret={"single":[],"repeated":[]};ret_post={"single":[],"repeated":[]};video=None
    for held in LOOPS:
        train=[n for n in LOOPS if n!=held];Xtr=[]
        for n in train:
            for a in ANCHORS:
                f,fg=rig_features(panels[n][a+2]);Xtr.append(f[fg])
        C=kmeans(np.concatenate(Xtr));rig={}
        for n in LOOPS:
            for a in ANCHORS:
                f,fg=rig_features(panels[n][a+2]);lab=assign(f,fg,C)
                rig[(n,a)]=(lab,fg)+rig_for_anchor(cache[(n,a)],lab,fg)
        tr=[p for n in train for p in sections(rig[(n,0)][2])]
        te=sections(rig[(held,0)][2]);assert len(tr)==16 and len(te)==4
        fold={};th={}
        fold["freeze"]=metrics(np.zeros(3),te);fold["extrap"]=metrics(np.array([1.,1,0]),te)
        # repeated with checkpoints single/dose48/160/480 exact prefix
        m=Tiny();snaps={}
        for ep in range(30):
            m.train(tr,1,seed=ep)
            if m.presentations in (16,48,160,480):snaps[m.presentations]=m.theta.copy()
        assert m.presentations==480
        for name,dose in (("single",16),("dose48",48),("repeated",160),("dose480",480)):
            fold[name]=metrics(snaps[dose],te);th[name]=snaps[dose].round(4).tolist()
        mm=Tiny();mm.train(tr,10,mode="massed");assert mm.presentations==160
        fold["massed"]=metrics(mm.theta,te);th["massed"]=mm.theta.round(4).tolist()
        # shuffled prefix: train paths with prefix from permuted section, target own
        rng=np.random.default_rng(7);perm=rng.permutation(16);sh=[]
        for i,p in enumerate(tr):
            q=p.copy();q[:4]=tr[perm[i]][:4];sh.append(q)
        ms=Tiny();ms.train(sh,10);fold["shuffled_prefix"]=metrics(ms.theta,te);th["shuffled_prefix"]=ms.theta.round(4).tolist()
        for name,eta in (("eta_half",0.15),("eta_double",0.6)):
            me=Tiny(eta);me.train(tr,10);fold[name]=metrics(me.theta,te);th[name]=me.theta.round(4).tolist()
        # retention +64 sign-flipped train
        inter=[-p for p in tr]
        for name,dose in (("single",16),("repeated",160)):
            mr=Tiny();mr.theta=snaps[dose].copy();mr.presentations=dose
            before=fold[name]["mae"];mr.train(inter,4)
            after=metrics(mr.theta,te)["mae"];ret[name].append(round(after-before,4));ret_post[name].append(after)
        per[held]=fold;thetas[held]=th
        for a in arms:agg[a].append(fold[a])
        print(held,{a:fold[a]["mae"] for a in arms},th["repeated"],flush=True)
        if held=="idle":
            lab,fg=rig[(held,0)][0],rig[(held,0)][1];seed=panels[held][2]
            i=int(np.argmax([np.linalg.norm(p[-1].mean(0)) for p in te]))
            def full(theta):
                pr,_=predict(theta,te[i]);return np.concatenate([te[i][:4],pr])
            def chunk(path):
                p=path-path[0];mx=np.linalg.norm(p,axis=2).max()
                if mx>24:p*=24/mx
                return Chunk(held,0,0,p,"small",None)
            video=(seed,lab,fg,chunk(te[i]),chunk(full(snaps[160])),chunk(full(snaps[16])))
    summary={a:{k:round(float(np.mean([f[k] for f in agg[a]])),4) for k in agg[a][0]} for a in arms}
    def wins(a,b):return sum(per[h][a]["mae"]<per[h][b]["mae"] for h in LOOPS)
    bars={
     "B1_params_ledger":True,
     "B2_repeated_beats":all(summary["repeated"]["mae"]<summary[x]["mae"] and wins("repeated",x)>=4 for x in ("single","freeze","extrap")),
     "B3_spacing_no_overshoot":all(0.35<=per[h]["repeated"]["spacing_median"]<=1.25 for h in LOOPS) and all(per[h]["dose480"]["spacing_median"]<=1.25 for h in LOOPS) and summary["dose480"]["mae"]<=1.05*summary["repeated"]["mae"],
     "B4_direction":summary["repeated"]["dir_cos"]>=0.30 and summary["repeated"]["dir_cos"]>summary["shuffled_prefix"]["dir_cos"]+0.10,
     "B5_endpoint_lt_freeze":summary["repeated"]["endpoint"]<summary["freeze"]["endpoint"],
     "B6_dose_not_monotonic_worse":not(summary["single"]["mae"]<summary["dose48"]["mae"]<summary["repeated"]["mae"]),
     "B7_eta_sensitivity":all((summary[x]["mae"]-summary["single"]["mae"])*(summary["repeated"]["mae"]-summary["single"]["mae"])>0 for x in ("eta_half","eta_double")),
     "B8_retention_both":float(np.mean(ret["repeated"]))<float(np.mean(ret["single"])) and float(np.mean(ret_post["repeated"]))<=float(np.mean(ret_post["single"])),
    }
    seed,lab,fg,actual,repc,singlec=video;pv=[]
    for ch in (actual,repc,singlec):
        fr,_=warp_servant(seed,lab,fg,ch);pv.append(fr)
    pv.append(np.repeat(seed[None],15,0));vid=np.concatenate(pv,axis=2)
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x480","-r","12","-i","-","-c:v","libx264","-pix_fmt","yuv420p",os.path.join(OUT,"actual_vs_repeated_vs_single_vs_freeze_idle.mp4")],input=vid.tobytes(),check=True)
    res={"protocol_sha256":hashlib.sha256(proto.encode()).hexdigest(),"params":3,"sections_train":16,
         "summary":summary,"per_fold":per,"thetas":thetas,"wins_repeated":{x:wins("repeated",x) for x in ("single","freeze","extrap")},
         "retention_delta":ret,"retention_post_mae":ret_post,"bars":bars,
         "pass_B1_B7":bool(all(bars[f"B{i}_{s}"] if False else list(bars.values())[i-1] for i in range(1,8))),
         "claim_ceiling":"shared-dynamics calibration on burned loops, continuation; not acting/unseen/purpose",
         "owner_verdict":"UNJUDGED","likeness":"UNKNOWN","anatomy":"UNKNOWN","step3_unseen_pass":False,
         "runtime_s":round(time.time()-t0,1)}
    json.dump(res,open(os.path.join(OUT,"results.json"),"w"),indent=1)
    print(json.dumps({k:res[k] for k in ("summary","wins_repeated","bars","pass_B1_B7")},indent=1))
if __name__=="__main__":main()
