"""One-core blind test: owner prompts dance/jump/hello/bow.
Protocol docs/ONE_CORE_TEST_PROTOCOL.md frozen+hashed before
generation. Blind arms A-D; sealed key separate, never in
presentation. Exam B, anatomy/likeness UNKNOWN, owner UNJUDGED."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import G, K, ANCHORS, features, kmeans, assign, rig_for_anchor, fast_warp
from uai.race48.run import state_to_flow, flow_spacing
from uai.race49.run import biomech
from uai.race50.run import laban_descriptor, make_chunks, graph_search, seam_ratio, EPS

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "one_core_test")
PROMPTS = ["simple dance", "jump", "saying hello", "bow"]
Z = {
 "simple dance": [0.3,0.3,-0.3,0.0,0.8,0.5,0.8,0.0,0.8,-0.8],
 "jump": [1.2,1.2,0.8,0.5,1.2,1.0,1.2,0.8,0.0,-1.2],
 "saying hello": [-0.3,0.0,0.0,-0.3,0.2,0.4,0.2,0.0,1.2,0.2],
 "bow": [0.0,-1.0,0.8,-0.8,0.3,0.3,-0.3,1.0,-0.3,1.0],
}
ARMS = ["graph_owner", "graph_shuffled", "whole_nn", "mean_path"]
ANON_SEED = 20261219

def write_video(path, frames, size):
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo",
      "-pix_fmt","rgb24","-s",size,"-r","24","-i","-","-c:v",
      "libx264","-pix_fmt","yuv420p",path],
      input=np.clip(np.round(frames),0,255).astype(np.uint8).tobytes(),
      check=True)

def label(frames, text):
    import cv2
    out = np.clip(np.round(frames),0,255).astype(np.uint8).copy()
    for i in range(len(out)):
        cv2.rectangle(out[i], (8,8), (58,58), (0,0,0), -1)
        cv2.putText(out[i], text, (18,46), cv2.FONT_HERSHEY_SIMPLEX,
                    1.4, (255,255,255), 3, cv2.LINE_AA)
    return out

def main():
    t0=time.time(); os.makedirs(OUT, exist_ok=True)
    proto=open(os.path.join(ROOT,"docs","ONE_CORE_TEST_PROTOCOL.md")).read()
    proto_sha=hashlib.sha256(proto.encode()).hexdigest()
    panels={n:np.load(os.path.join(ROOT,"examples","race26",
            f"cache_panels_{n}.npy")) for n in LOOPS}
    z=np.load(os.path.join(ROOT,"examples","race40","flow_cache.npz"))
    cache={(k.rsplit("_",1)[0],int(k.rsplit("_",1)[1])):
           z[k].reshape(63,-1,2).astype(np.float64) for k in z.files}
    Xtr=[]
    for n in LOOPS:
        for a in ANCHORS:
            feat,fg=features(panels[n][a+2]); Xtr.append(feat[fg])
    C=kmeans(np.concatenate(Xtr))
    rig={}
    for n in LOOPS:
        for a in ANCHORS:
            feat,fg=features(panels[n][a+2]); lab=assign(feat,fg,C)
            rig[(n,a)]=(lab,fg)+rig_for_anchor(cache[(n,a)],lab,fg)
    segs=[(n,a) for n in LOOPS for a in ANCHORS]
    lib=[rig[s][2][2:63]-rig[s][2][2] for s in segs]
    lib_desc=np.stack([laban_descriptor(D) for D in lib])
    mu,sd=lib_desc.mean(0),lib_desc.std(0)+EPS
    step_sd=np.concatenate([np.diff(D,axis=0) for D in lib]).std(0)+EPS
    delta_sd=np.concatenate(lib).std(0)+EPS
    chunks=make_chunks(lib,step_sd)
    eff=np.stack([c["effort"] for c in chunks])
    eff_mu,eff_sd=eff.mean(0),eff.std(0)+EPS
    mean_delta=np.mean(lib,axis=0)
    # library amount references for B4
    lab,fg,states=rig[("idle",0)][:3]; y0=states[2]
    seed=panels["idle"][2]; seed_vel=states[2]-states[1]
    lib_sp=[]; lib_com=[]
    for D in lib:
        fl=state_to_flow(y0[None]+D,lab,fg)
        lib_sp.append(flow_spacing(fl,fg).mean())
        lib_com.append(biomech(y0[None]+D)["com_path"])
    lib_sp_m,lib_com_m=float(np.mean(lib_sp)),float(np.mean(lib_com))
    rng=np.random.default_rng(ANON_SEED)
    sealed={"anonymisation_seed":ANON_SEED,"protocol_sha256":proto_sha,
            "prompts":{}}
    metrics={"protocol_sha256":proto_sha,"exam":"B blind owner test",
             "owner_verdict":"UNJUDGED","likeness":"UNKNOWN",
             "step3_free_unseen_pass":False,"prompts":{}}
    presentation={"prompts":[],"instruction":
      "For each prompt rank A-D best-to-worst for matches-my-prompt; "
      "flag melt yes/no and likeness-break yes/no per letter."}
    for pi,prompt in enumerate(PROMPTS,1):
        target=mu+np.array(Z[prompt])*sd
        tz=(target-mu)/sd
        dist=np.linalg.norm((lib_desc-mu)/sd-tz[None],axis=1)
        nn,far=int(np.argmin(dist)),int(np.argmax(dist))
        g,ginfo=graph_search(chunks,target,mu,sd,eff_mu,eff_sd,
                             step_sd,delta_sd,seed_vel)
        s,sinfo=graph_search(chunks,lib_desc[far],mu,sd,eff_mu,eff_sd,
                             step_sd,delta_sd,seed_vel)
        deltas={"graph_owner":g,"graph_shuffled":s,
                "whole_nn":lib[nn],"mean_path":mean_delta}
        order=list(rng.permutation(ARMS))  # position -> arm
        letters="ABCD"; frames_by_letter={}; pm={}
        for li,arm in enumerate(order):
            delta=deltas[arm]
            gen_states=y0[None]+delta
            flow=state_to_flow(gen_states[1:],lab,fg)
            gen=np.stack([fast_warp(seed,flow[t].reshape(G,G,2))
                          for t in range(60)])
            letter=letters[li]
            frames_by_letter[letter]=label(gen,letter)
            write_video(os.path.join(OUT,f"prompt{pi}_{letter}.mp4"),
                        frames_by_letter[letter],"480x480")
            desc_z=(laban_descriptor(delta)-mu)/sd
            pm[arm]={
              "spacing_amount_ratio":round(float(
                flow_spacing(np.concatenate(
                  [np.zeros((1,G*G,2)),flow]),fg).mean()/lib_sp_m),4),
              "com_path_ratio":round(float(
                biomech(gen_states)["com_path"]/lib_com_m),4),
              "seam_ratio":round(float(seam_ratio(delta,step_sd)),4),
              "intention_dist":round(float(np.sqrt(np.mean(
                (desc_z-tz)**2))),4),
              "joint_violation_frac":biomech(gen_states)[
                "joint_violation_frac"]}
        grid=np.concatenate([
          np.concatenate([frames_by_letter["A"],frames_by_letter["B"]],axis=2),
          np.concatenate([frames_by_letter["C"],frames_by_letter["D"]],axis=2)],
          axis=1)
        grid_path=os.path.join(OUT,f"prompt{pi}_ABCD.mp4")
        write_video(grid_path,grid,"960x960")
        sealed["prompts"][prompt]={
          "letters":{letters[i]:order[i] for i in range(4)},
          "graph_owner_info":ginfo,"graph_shuffled_info":sinfo,
          "whole_nn_source":f"{segs[nn][0]}@{segs[nn][1]}",
          "shuffled_query_source":f"{segs[far][0]}@{segs[far][1]}",
          "target_z":Z[prompt]}
        metrics["prompts"][prompt]=pm
        presentation["prompts"].append({
          "prompt":prompt,"video":f"prompt{pi}_ABCD.mp4",
          "letters":["A top-left","B top-right","C bottom-left",
                     "D bottom-right"]})
        print(prompt,"done",flush=True)
    # B4 (quantitative sanity only; B1-B3 owner pending)
    ok=0; details={}
    for prompt in PROMPTS:
        o=metrics["prompts"][prompt]["graph_owner"]
        sh=metrics["prompts"][prompt]["graph_shuffled"]
        distinct=sealed["prompts"][prompt]["graph_owner_info"]["distinct_segs"]
        good=bool(0.4<=o["spacing_amount_ratio"]<=1.6 and
                  0.4<=o["com_path_ratio"]<=1.6 and
                  o["seam_ratio"]<=1.2 and distinct>=3 and
                  o["intention_dist"]<sh["intention_dist"])
        details[prompt]={"pass":good,"distinct_segs":distinct}
        ok+=good
    metrics["B4"]={"pass":bool(ok>=3),"prompts_passing":ok,
                   "details":details}
    metrics["B1_B2_B3"]="OWNER PENDING - blind ranking+melt flags"
    metrics["runtime_s"]=round(time.time()-t0,1)
    json.dump(sealed,open(os.path.join(OUT,"SEALED_KEY.json"),"w"),indent=1)
    json.dump(metrics,open(os.path.join(OUT,"metrics.json"),"w"),indent=1)
    json.dump(presentation,open(os.path.join(
        OUT,"presentation.json"),"w"),indent=1)
    print(json.dumps({"protocol_sha256":proto_sha,"B4":metrics["B4"],
          "runtime_s":metrics["runtime_s"]},indent=1))

if __name__=="__main__":
    main()
