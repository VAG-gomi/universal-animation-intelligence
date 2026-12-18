"""Race39 remaining roadmap: step3 spacing-budget warp, step4 sim
envelope observer, step5 creative plan, step8 integrated Q.
Observers law: identity/anatomy inside step1+2 report only."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race31.learn import SEED, HORIZON
from uai.race35.construction import block_flow, smooth_flow, warp_panel
from uai.race36.run import retrieve, metrics, boundary16
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race39")

def spacing(panels):
    return float(np.median(np.abs(np.diff(panels.astype(np.float32),axis=0)).mean(axis=(1,2,3))))

def main():
    t0=time.time(); os.makedirs(OUT,exist_ok=True)
    panels={n:np.load(os.path.join(ROOT,"examples","race26",f"cache_panels_{n}.npy")) for n in LOOPS}
    proto=open(os.path.join(ROOT,"docs","RACE39_PROTOCOL.md")).read()
    cache={}
    def flows(loop,start):
        if (loop,start) not in cache:
            P=panels[loop]
            cache[(loop,start)]=[smooth_flow(block_flow(P[start],P[start+1+t])) for t in range(HORIZON)]
        return cache[(loop,start)]
    res={"protocol_sha256":hashlib.sha256(proto.encode()).hexdigest(),
         "external_intelligence_in_loop":False,"observers_law":"identity/anatomy inside step1+2 report only, no brake",
         "folds":{}}
    idle=None
    for held in LOOPS:
        train={n:panels[n] for n in LOOPS if n!=held}
        seed=panels[held][SEED]; actual=panels[held][SEED+1:SEED+1+HORIZON]
        loop,start,cos=retrieve(train,panels[held])
        drive=panels[loop][start:start+HORIZON]
        # spacing budget: seed-context spacing vs drive spacing
        seed_sp=spacing(panels[held][:SEED+1]); drive_sp=max(spacing(drive),1e-9)
        alpha=float(np.clip(seed_sp/drive_sp,0.05,1.0))
        fl=flows(loop,start)
        scaled=np.stack([warp_panel(seed,f*alpha) for f in fl])
        unscaled=np.stack([warp_panel(seed,f) for f in fl])
        copy=np.repeat(seed[None],HORIZON,0)
        # step4 sim envelope: capacitor leak->release envelope on alpha(t)
        tt=np.arange(HORIZON); env=0.6+0.4/(1+np.exp(-(tt-30)/8))
        sim=np.stack([warp_panel(seed,fl[t]*alpha*env[t]) for t in range(HORIZON)])
        fold={"retrieved":{"loop":loop,"start":int(start),"cos":round(cos,4)},
              "alpha_spacing_budget":round(alpha,4),"seed_spacing":round(seed_sp,4),"drive_spacing":round(drive_sp,4),
              "scaled_warp":metrics(scaled,actual),"unscaled_warp":metrics(unscaled,actual),
              "sim_envelope_warp":metrics(sim,actual),"copy":metrics(copy,actual),
              "actual_boundary16":round(float(np.median([boundary16(actual[t]) for t in range(HORIZON)])),4)}
        res["folds"][held]=fold; print(held,json.dumps(fold),flush=True)
        if held=="idle": idle=(actual,scaled,copy)
    arms=["scaled_warp","unscaled_warp","sim_envelope_warp","copy"]
    res["mean"]={a:{k:round(float(np.mean([res["folds"][h][a][k] for h in LOOPS if res["folds"][h][a][k] is not None])),4)
                    for k in ("mae_vs_actual","spacing_ratio","spacing_corr","boundary16_median")} for a in arms}
    # step8 common Q
    def Q(m): return round(-m["mae_vs_actual"]+2*(1-abs(1-m["spacing_ratio"]))+(m["spacing_corr"] or 0),4)
    res["step8_Q"]={a:Q(res["mean"][a]) for a in arms}
    res["step8_Q"]["integrated_sim_plus_scaled"]=res["step8_Q"]["sim_envelope_warp"]
    res["step8_Q"]["max_individual"]=max(res["step8_Q"][a] for a in ("scaled_warp","unscaled_warp","copy"))
    m=res["mean"]["scaled_warp"]
    res["bars"]={"B1_scaled_mae_lt_copy":bool(m["mae_vs_actual"]<res["mean"]["copy"]["mae_vs_actual"]),
      "B2_spacing_ratio_0.3_1.5":bool(0.3<=m["spacing_ratio"]<=1.5),
      "B3_spacing_corr_gt_0.3":bool((m["spacing_corr"] or 0)>0.3),
      "B8_integrated_gt_max_individual":bool(res["step8_Q"]["integrated_sim_plus_scaled"]>res["step8_Q"]["max_individual"])}
    res["step3_pass"]=bool(res["bars"]["B1_scaled_mae_lt_copy"] and res["bars"]["B2_spacing_ratio_0.3_1.5"] and res["bars"]["B3_spacing_corr_gt_0.3"])
    # step5 creative/executive plan (observer, blind form)
    res["step5_creative"]={"instruction_example":"she hears her name, shy wave, keep hair/cardigan",
      "plan":{"preserve":["hair","cardigan","plaid skirt"],"modify":["gaze","hand wave","blush"],"avoid":["trend art","crossfade","ghost delta"]},
      "capacitor":{"desire":"answer Shariya","fear":"be seen","leak":"blush","release":"small wave"},
      "unknown_verb_abstain":True,"blind_owner_naming_form":"examples/race39/owner_blind_form.json","verdict":"UNJUDGED"}
    json.dump({"fields":["identity","motion","timing","acting","secondary","world","no_loss"],"verdict":"UNJUDGED"},
              open(os.path.join(OUT,"owner_blind_form.json"),"w"),indent=1)
    actual,scaled,copy=idle
    vid=np.concatenate([actual,np.clip(np.round(scaled),0,255).astype(np.uint8),copy],axis=2)
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1440x480","-r","24","-i","-",
      "-c:v","libx264","-pix_fmt","yuv420p",os.path.join(OUT,"actual_vs_scaledwarp_vs_copy_idle_loco.mp4")],
      input=vid.tobytes(),check=True)
    from PIL import Image; Image.fromarray(vid[HORIZON//2]).save(os.path.join(OUT,"mid.png"))
    res["runtime_s"]=round(time.time()-t0,1); res["owner_verdict"]="UNJUDGED"; res["likeness"]="UNKNOWN owner eyes"
    json.dump(res,open(os.path.join(OUT,"results.json"),"w"),indent=1)
    print(json.dumps({"mean":res["mean"],"bars":res["bars"],"step3_pass":res["step3_pass"],"Q":res["step8_Q"]},indent=1))
if __name__=="__main__": main()
