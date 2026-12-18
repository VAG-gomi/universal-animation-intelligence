"""Race29 step1: TRACE->S_t contract, codec separate, JEPA connect check."""
import json, subprocess, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path.home()/"workspace/uai"
CLIPS = ["idle","making_something","milestone_level_up","waking","working"]
REGIONS = ["hair","blush","cardigan","skirt","skin"]
FORBIDDEN = ("pixel","dct","coeff","residual","replica","rgb","image_data")

def build(clip):
    st = json.load(open(ROOT/f"examples/race11/S_t_{clip}.json"))
    tr = json.load(open(ROOT/f"examples/race24/trace_{clip}_fine48.json"))
    edges = {}
    for e in tr["edges"]:
        edges.setdefault(e["t"], []).append(e)
    panels = []
    for f in st["frames"]:
        t = f["t"]; ls = tr["link_stats"][min(t, len(tr["link_stats"])-1)]
        es = edges.get(t, [])
        traced = [e for e in es if e["status"]=="TRACED"]
        dx = float(np.mean([e["dx"] for e in traced])) if traced else 0.0
        dy = float(np.mean([e["dy"] for e in traced])) if traced else 0.0
        disp = float(np.mean([np.hypot(e["dx"],e["dy"]) for e in traced])) if traced else 0.0
        conf = float(np.mean([e["confidence"] for e in es])) if es else 0.0
        n = max(ls["links"],1)
        regions = {r: {"centroid_norm":[f["regions"][r]["centroid"][0]/240, f["regions"][r]["centroid"][1]/240],
                       "area_frac": f["regions"][r]["pixels"]/(240*240),
                       "proxy":"colour_mask_not_semantic"} for r in REGIONS}
        panels.append({
          "t": t, "fps": 24,
          "G": {"fg_area_frac": f["fg_area"]/(240*240),
                "bbox_norm":[f["bbox"][0]/240,f["bbox"][1]/240,f["bbox"][2]/240,f["bbox"][3]/240],
                "fg_centroid_norm":[f["fg_centroid"][0]/240, f["fg_centroid"][1]/240],
                "trace_grid": tr["grid"], "source_scales_px":[240,480]},
          "A": {"regions": regions, "identity": "UNKNOWN_not_established"},
          "P": {"pose": "UNKNOWN_no_landmark_gt", "region_centroids_proxy": True},
          "M": {"camera":"UNKNOWN", "root_dx_px":dx, "root_dy_px":dy,
                "mean_displacement_px":disp, "articulation":"UNKNOWN",
                "deformation_proxy_unknown_frac": ls["unknown"]/n,
                "secondary":"UNKNOWN_unless_lag_gated",
                "spacing": st["spacing"][min(t,len(st["spacing"])-1)] if st.get("spacing") else None},
          "C": {"camera":"UNKNOWN_locked_assumed_not_measured"},
          "E": {"birth":ls["birth"],"death":ls["death"],"occluded":ls["occluded"],
                "ambiguous":ls["ambiguous"],"hold": bool(st["holds"][t]) if t < len(st.get("holds",[])) else None},
          "provenance": {"source":"actual_animation","panel_hash":tr["panel_hashes"][t],
                         "organ":"eye_traceability","not_codec":True},
          "confidence": conf,
          "unknown": {"unknown_frac":ls["unknown"]/n,"occluded_frac":ls["occluded"]/n,
                      "ambiguous_frac":ls["ambiguous"]/n,"traced_frac":ls["traced"]/n},
        })
    return {"clip":clip,"contract":"S_t_v1","organ":"eye_traceability","not_codec":True,
            "codec_organ_separate":"race17-20 measurement, not in this contract",
            "panels":panels}

def features(contract):
    rows=[]
    for p in contract["panels"]:
        r=[p["G"]["fg_area_frac"],*p["G"]["fg_centroid_norm"],*p["G"]["bbox_norm"]]
        for reg in REGIONS:
            r += [*p["A"]["regions"][reg]["centroid_norm"], p["A"]["regions"][reg]["area_frac"]]
        r += [p["M"]["root_dx_px"],p["M"]["root_dy_px"],p["M"]["mean_displacement_px"],
              p["confidence"],p["unknown"]["unknown_frac"],p["unknown"]["occluded_frac"]]
        rows.append(r)
    return np.array(rows,float)

def audit_keys(obj,path=""):
    bad=[]
    if isinstance(obj,dict):
        for k,v in obj.items():
            if any(f in k.lower() for f in FORBIDDEN) and k not in ("blush_pixels",):
                bad.append(path+"/"+k)
            bad += audit_keys(v,path+"/"+k)
    elif isinstance(obj,list):
        for i,v in enumerate(obj[:3]): bad += audit_keys(v,path)
    return bad

# --- small JEPA (masked, EMA, VICReg), numpy manual backprop ---
def jepa(Xtr_list, Xte_list, seed=7, epochs=300):
    rng=np.random.default_rng(seed)
    mu=np.vstack(Xtr_list).mean(0); sd=np.vstack(Xtr_list).std(0)+1e-9
    norm=lambda L:[(x-mu)/sd for x in L]
    tr,te=norm(Xtr_list),norm(Xte_list)
    D=tr[0].shape[1]; H,Z=32,8; horizons=(1,4,8,15)
    def init(a,b):
        lim=np.sqrt(6/(a+b)); return rng.uniform(-lim,lim,(a,b)),np.zeros(b)
    W1,b1=init(D,H); W2,b2=init(H,Z); V1,c1=init(Z+4,H); V2,c2=init(H,Z)
    eW1,eb1,eW2,eb2=[x.copy() for x in (W1,b1,W2,b2)]
    params=[W1,b1,W2,b2,V1,c1,V2,c2]
    m=[np.zeros_like(p) for p in params]; v=[np.zeros_like(p) for p in params]
    origins=[(ci,t) for ci,x in enumerate(tr) for t in range(len(x)-1)]
    step=0
    for ep in range(epochs):
        rng.shuffle(origins)
        for s in range(0,len(origins),64):
            batch=origins[s:s+64]; step+=1
            X=np.array([tr[ci][t] for ci,t in batch])
            hs=np.array([rng.choice([h for h in horizons if t+h<len(tr[ci])]) for ci,t in batch])
            Y=np.array([tr[ci][t+h] for (ci,t),h in zip(batch,hs)])
            mask=(rng.random(X.shape)>0.30).astype(float)
            Xm=X*mask
            h1=np.tanh(Xm@W1+b1); z=h1@W2+b2
            oh=np.zeros((len(batch),4)); oh[np.arange(len(batch)),[horizons.index(h) for h in hs]]=1
            inp=np.hstack([z,oh]); h2=np.tanh(inp@V1+c1); zp=h2@V2+c2
            th1=np.tanh(Y@eW1+eb1); zt=th1@eW2+eb2
            dzp=2*(zp-zt)/zp.size
            gV2=h2.T@dzp; gc2=dzp.sum(0); dh2=(dzp@V2.T)*(1-h2**2)
            gV1=inp.T@dh2; gc1=dh2.sum(0); dz=dh2@V1.T; dz=dz[:,:Z]
            # VICReg variance hinge + covariance on z
            zc=z-z.mean(0); std=np.sqrt(zc.var(0)+1e-4)
            dz_var=np.where(std<1, -zc/(len(z)*std), 0)/Z
            cov=(zc.T@zc)/(len(z)-1); off=cov-np.diag(np.diag(cov))
            dz_cov=0.04*(2*zc@off/(len(z)-1))/Z
            dz=dz+dz_var+dz_cov
            gW2=h1.T@dz; gb2=dz.sum(0); dh1=(dz@W2.T)*(1-h1**2)
            gW1=Xm.T@dh1; gb1=dh1.sum(0)
            grads=[gW1,gb1,gW2,gb2,gV1,gc1,gV2,gc2]
            for i in range(len(params)):
                m[i]=0.9*m[i]+0.1*grads[i]; v[i]=0.999*v[i]+0.001*grads[i]**2
                params[i]-=0.003*(m[i]/(1-0.9**step))/(np.sqrt(v[i]/(1-0.999**step))+1e-8)
            W1,b1,W2,b2,V1,c1,V2,c2=params
            for e,p in zip([eW1,eb1,eW2,eb2],[W1,b1,W2,b2]): e[:]=0.996*e+0.004*p
    enc=lambda X: np.tanh(X@W1+b1)@W2+b2
    enc_t=lambda X: np.tanh(X@eW1+eb1)@eW2+eb2
    def predict(z,h):
        oh=np.zeros((len(z),4)); oh[:,horizons.index(h)]=1
        return np.tanh(np.hstack([z,oh])@V1+c1)@V2+c2
    # ridge decoder train latents -> raw norm features
    Ztr=np.vstack([enc_t(x) for x in tr]); Xall=np.vstack(tr)
    A=np.hstack([Ztr,np.ones((len(Ztr),1))])
    coef=np.linalg.solve(A.T@A+np.eye(Z+1)*1.0, A.T@Xall)
    dec=lambda z: np.hstack([z,np.ones((len(z),1))])@coef
    # linear direct baseline per horizon (ridge on train origins)
    out={}
    for h in horizons:
        Xo=np.vstack([x[:len(x)-h] for x in tr]); Yo=np.vstack([x[h:] for x in tr])
        Aa=np.hstack([Xo,np.ones((len(Xo),1))])
        lc=np.linalg.solve(Aa.T@Aa+np.eye(D+1)*1.0, Aa.T@Yo)
        jm=pm=lm=lat=shuf=0.0; cnt=0
        rng2=np.random.default_rng(7)
        for x in te:
            if len(x)<=h: continue
            z=predict(enc(x[:len(x)-h]),h); y=x[h:]
            jm+=np.sum((dec(z)-y)**2); pm+=np.sum((x[:len(x)-h]-y)**2)
            lm+=np.sum((np.hstack([x[:len(x)-h],np.ones((len(x)-h,1))])@lc-y)**2)
            zt=enc_t(y); lat+=np.sum((z-zt)**2)
            shuf+=np.sum((z-zt[rng2.permutation(len(zt))])**2); cnt+=y.size
        out[h]={"jepa_decoded_mse":jm/cnt,"persistence_mse":pm/cnt,"linear_mse":lm/cnt,
                "latent_mse":lat/(cnt//D*Z) if cnt else None,"shuffled_latent_mse":shuf/(cnt//D*Z) if cnt else None}
    Zte=np.vstack([enc(x) for x in te]); zc=Zte-Zte.mean(0)
    sv=np.linalg.svd(zc,compute_uv=False); p=sv**2; p=p/p.sum()
    rank=float(np.exp(-np.sum(p*np.log(p+1e-12))))
    return {"horizons":{str(k):v for k,v in out.items()},"effective_rank":rank,
            "mean_std":float(Zte.std(0).mean()),"params_trainable":int(sum(p.size for p in params)),
            "feature_dim":int(D),"latent_dim":Z}

def main():
    contracts={c:build(c) for c in CLIPS}
    for c,ct in contracts.items():
        json.dump(ct,open(ROOT/f"examples/race29/S_t_{c}.json","w"))
    feats={c:features(ct) for c,ct in contracts.items()}
    b1=all(len(ct["panels"])==120 and all(
        all(k in p for k in ("G","A","P","M","C","E","provenance","confidence","unknown"))
        and p["provenance"]["panel_hash"] for p in ct["panels"]) for ct in contracts.values())
    bad={c:audit_keys(ct) for c,ct in contracts.items()}
    b2=all(not v for v in bad.values())
    b3=all(np.mean([p["unknown"]["unknown_frac"] for p in ct["panels"]])>0
           and ct["panels"][0]["M"]["camera"]=="UNKNOWN" for ct in contracts.values())
    ratios={}
    rng=np.random.default_rng(7)
    for c,x in feats.items():
        ordered=np.mean(np.abs(np.diff(x,axis=0)))
        sh=np.mean(np.abs(np.diff(x[rng.permutation(len(x))],axis=0)))
        ratios[c]=float(sh/ordered)
    b4=sum(r>2 for r in ratios.values())>=4
    jp=jepa([feats[c][:80] for c in CLIPS],[feats[c][80:] for c in CLIPS])
    h15=jp["horizons"]["15"]
    b5=(jp["effective_rank"]>2 and jp["mean_std"]>0.1
        and h15["shuffled_latent_mse"]>h15["latent_mse"]
        and h15["jepa_decoded_mse"]<h15["persistence_mse"])
    # video actual | S_t state (idle, 60 panels)
    frames=sorted((ROOT/"examples/race11/frames/idle").glob("*.png"))[:60]
    tmp=Path("/tmp/race29"); tmp.mkdir(exist_ok=True)
    ct=contracts["idle"]
    for i,fp in enumerate(frames):
        img=Image.open(fp).convert("RGB").resize((360,360))
        canvas=Image.new("RGB",(720,360),(18,18,24)); canvas.paste(img,(0,0))
        d=ImageDraw.Draw(canvas); p=ct["panels"][i]
        lines=[f"S_t contract  t={i}","organ: eye traceability","codec: SEPARATE (not here)","",
               f"confidence {p['confidence']:.3f}",f"unknown {p['unknown']['unknown_frac']:.3f}",
               f"occluded {p['unknown']['occluded_frac']:.3f}",
               f"displacement {p['M']['mean_displacement_px']:.2f}px",
               f"fg area {p['G']['fg_area_frac']:.3f}","camera UNKNOWN","pose UNKNOWN",
               f"hash {p['provenance']['panel_hash']}"]
        for j,l in enumerate(lines): d.text((380,30+j*26),l,fill=(230,230,230))
        # bars
        for j,(lab,val) in enumerate([("conf",p['confidence']),("unk",p['unknown']['unknown_frac']*3)]):
            d.rectangle([380,320+j*18,380+300*min(val,1),332+j*18],fill=(80,200,120) if j==0 else (220,120,80))
        canvas.save(tmp/f"{i:03d}.png")
    out_mp4=ROOT/"examples/race29/actual_vs_St_contract_idle.mp4"
    subprocess.run(["ffmpeg","-y","-framerate","24","-i",str(tmp/"%03d.png"),
                    "-c:v","libx264","-pix_fmt","yuv420p",str(out_mp4)],
                   check=True,capture_output=True)
    probe=subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v:0",
                          "-show_entries","stream=nb_read_frames,r_frame_rate","-of","json",str(out_mp4)],
                         capture_output=True,text=True)
    res={"bars":{"B1_completeness":bool(b1),"B2_codec_separation":bool(b2),
                 "B3_unknown_honest":bool(b3),"B4_shuffled_falsifier":bool(b4),
                 "B5_jepa_connect":bool(b5)},
         "step1_contract_pass":bool(b1 and b2 and b3 and b4),
         "forbidden_keys":bad,"shuffled_ratios":ratios,"jepa":jp,
         "video_probe":json.loads(probe.stdout) if probe.stdout else None,
         "bound":"region/pose proxies, camera/articulation UNKNOWN, identity UNKNOWN; JEPA verdict separate"}
    json.dump(res,open(ROOT/"examples/race29/results.json","w"),indent=1)
    print(json.dumps(res,indent=1))

if __name__=="__main__": main()
