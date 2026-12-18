"""Race-2 experiment runner. Protocol pre-registered, hash verified here."""
from __future__ import annotations
import copy, hashlib, json, math, statistics
from pathlib import Path
import numpy as np
from .core import (POSES, render_pose, score_landmarks, predict_all,
                   ema, one_euro, kalman_filter, jitter, lag_x)
from .construct3d import (bvh_to_project, project_to_bvh_text, capsule_obj,
                          bone_constancy)
from ..perception.runner import detect_pose, MODEL_REL, model_provenance
from ..real_motion.bvh import parse_bvh, forward_kinematics, extract_positions
from ..real_motion.run_experiment import JOINTS
from ..curves import sample_keyframes
from ..evaluate import evaluate as evaluate_scene
from ..render import export_project

ROOT=Path.home()/"workspace/uai"
PROTOCOL_SHA="1ffc0f4c609d1db6372f12174865a332464ab5b478e29c59c4c676f433a6d533"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def gt_section(out):
    entries=[]
    for style in ("capsule","anime","stick"):
        for name,pose in POSES.items():
            img=render_pose(pose,style)
            p=out/f"gt_{style}_{name}.png"; img.save(p)
            det=detect_pose(p,ROOT/MODEL_REL)
            s=score_landmarks(pose,det["landmarks"])
            entries.append({"style":style,"pose":name,"image":p.name,**s})
            print(style,name,s.get("detected"),s.get("mpjpe_over_torso"))
    agg={}
    for style in ("capsule","anime","stick"):
        es=[e for e in entries if e["style"]==style]; ds=[e for e in es if e["detected"]]
        agg[style]={"detected":len(ds),"of":len(es),
          "mpjpe_over_torso_mean":float(np.mean([e["mpjpe_over_torso"] for e in ds])) if ds else None,
          "pck_0.2_torso_mean":float(np.mean([e["pck_0.2_torso"] for e in ds])) if ds else None,
          "pck_0.5_torso_mean":float(np.mean([e["pck_0.5_torso"] for e in ds])) if ds else None}
    # controls
    ctrls=[]
    for c in ("control_blank.png","control_noise.png"):
        src=ROOT/"examples/perception"/c
        det=detect_pose(src,ROOT/MODEL_REL)
        ctrls.append({"name":c,"detected":bool(det["landmarks"])})
    return {"images":entries,"by_style":agg,"controls":ctrls}

def adaptation_section(out):
    from PIL import Image, ImageOps, ImageFilter
    variants={}
    for variant in ("raw","upscale2x","contrast","sharpen"):
        es=[]
        for name,pose in POSES.items():
            img=render_pose(pose,"anime")
            if variant=="upscale2x": img=img.resize((1024,1024),Image.LANCZOS)
            elif variant=="contrast": img=ImageOps.autocontrast(img)
            elif variant=="sharpen": img=img.filter(ImageFilter.UnsharpMask(2,150,3))
            p=out/f"adapt_{variant}_{name}.png"; img.save(p)
            det=detect_pose(p,ROOT/MODEL_REL)
            es.append({"pose":name,**score_landmarks(pose,det["landmarks"])})
        ds=[e for e in es if e["detected"]]
        variants[variant]={"detected":len(ds),"of":len(es),
          "mpjpe_over_torso_mean":float(np.mean([e["mpjpe_over_torso"] for e in ds])) if ds else None,
          "per_pose":es}
        print("adapt",variant,variants[variant]["detected"],variants[variant]["mpjpe_over_torso_mean"])
    return variants

def predictor_section():
    clips={}
    for clip in ("02_01","08_01","16_01","35_01"):
        p=ROOT/f"data/external/cmu/{clip}.bvh"
        bvh=parse_bvh(p.read_text())
        idx=list(range(1,len(bvh.frames),4))
        pos=extract_positions(bvh,JOINTS,idx)
        rel=(pos-pos[:,[0],:]).reshape(len(pos),-1)
        split=int(len(rel)*0.6)
        mse,info=predict_all(rel,split)
        clips[clip]={"mse":mse,**info,
          "beats_linear":{k:bool(v<mse["linear"]) for k,v in mse.items() if k!="linear"}}
        print(clip,mse)
    methods=list(next(iter(clips.values()))["mse"])
    mean={m:float(np.mean([c["mse"][m] for c in clips.values()])) for m in methods}
    wins={m:int(sum(c["mse"][m]<c["mse"]["linear"] for c in clips.values()))
          for m in methods if m!="linear"}
    return {"clips":clips,"mean_mse":mean,"wins_vs_linear_of_4":wins,
      "bound":"chronological split, trial01 each subject, action identity unverified"}

def construct_section(out):
    p=ROOT/"data/external/cmu/35_01.bvh"; bvh=parse_bvh(p.read_text())
    project=bvh_to_project(bvh,source="CMU 35_01 (terms: no direct resale)")
    proj_path=out/"project3d.json"; proj_path.write_text(json.dumps(project)+"\n")
    reloaded=json.loads(proj_path.read_text())
    maxdev,parents=bone_constancy(bvh)
    pos30=forward_kinematics(bvh,30)
    obj,stats=capsule_obj(pos30,parents)
    (out/"capsule_frame30.obj").write_text(obj)
    # BVH roundtrip
    text=project_to_bvh_text(reloaded); (out/"roundtrip.bvh").write_text(text)
    bvh2=parse_bvh(text)
    frame_diff=float(np.max(np.abs(bvh2.frames-bvh.frames)))
    return {"project_json_bytes":proj_path.stat().st_size,
      "reload_equal":reloaded==project,"joints":len(bvh.joints),
      "frames":len(bvh.frames),"fps":float(bvh.fps),
      "bone_length_max_deviation":float(maxdev),
      "capsule_obj":stats,"obj_bytes":(out/"capsule_frame30.obj").stat().st_size,
      "bvh_roundtrip_max_frame_diff":frame_diff,
      "bvh_roundtrip_bound":"6-decimal float formatting"}

def roundtrip2d_section(out):
    src=json.loads((ROOT/"examples/out/project.json").read_text())
    scene=copy.deepcopy(src["scene"])
    # edit middle keyframe shoulder_r +20deg (within limits)
    kf=scene["keyframes"][len(scene["keyframes"])//2]
    before=kf["angles"].get("shoulder_r",0.0); kf["angles"]["shoulder_r"]=before+20.0
    frames=sample_keyframes(scene["keyframes"],scene["fps"],scene["duration_s"])
    path=export_project(scene,frames,out/"project2d_edited.json")
    reloaded=json.loads(Path(path).read_text())
    findings=evaluate_scene(scene,frames)
    ev={"passed":sum(1 for f in findings if f.get("status")=="pass"),
        "total":len(findings),"findings":findings}
    orig_frames=src["frames"]
    changed=sum(1 for a,b in zip(orig_frames,frames)
                if a["positions"]!=b["positions"])
    return {"edited_joint":"shoulder_r","delta_deg":20.0,
      "reload_scene_equal":reloaded["scene"]==scene,
      "frames_total":len(frames),"frames_changed_vs_original":changed,
      "evaluation_passed":ev.get("passed"),"evaluation_total":ev.get("total"),
      "evaluation":ev}

def filter_section(out):
    rng=np.random.default_rng(7); T=240; t=np.arange(T)/24
    gt=np.stack([0.5+0.15*np.sin(2*np.pi*0.5*t)+0.05*np.sin(2*np.pi*1.3*t),
                 0.5+0.10*np.cos(2*np.pi*0.4*t)],axis=1)
    noisy=gt+rng.normal(0,0.01,gt.shape)
    filts={"raw":noisy,"ema_a0.5":ema(noisy,0.5),"one_euro":one_euro(noisy),
           "kalman_cv":kalman_filter(noisy)}
    synth={}
    for k,v in filts.items():
        synth[k]={"rmse_vs_gt":float(np.sqrt(np.mean((v-gt)**2))),
                  "jitter":jitter(v),"lag_frames_x":int(lag_x(gt,v))}
    # real video every frame
    import mediapipe as mp, cv2
    from mediapipe.tasks import python as P
    from mediapipe.tasks.python import vision
    vid=Path.home()/"workspace/avatars/avatar-1797025422350540551-1-attempt-98faed5014ba.mp4"
    cap=cv2.VideoCapture(str(vid)); fps=cap.get(cv2.CAP_PROP_FPS) or 24
    opts=vision.PoseLandmarkerOptions(
        base_options=P.BaseOptions(model_asset_path=str(ROOT/MODEL_REL)),
        running_mode=vision.RunningMode.VIDEO,num_poses=1)
    wrists=[]; total=0; detected=0
    with vision.PoseLandmarker.create_from_options(opts) as lmkr:
        while True:
            ok,frame=cap.read()
            if not ok: break
            rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
            img=mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb)
            r=lmkr.detect_for_video(img,int(total/fps*1000))
            total+=1
            if r.pose_landmarks:
                detected+=1; p=r.pose_landmarks[0]
                wrists.append([p[15].x,p[15].y,p[16].x,p[16].y])
    cap.release(); w=np.array(wrists)
    real={}
    if len(w)>2:
        rf={"raw":w,"ema_a0.5":ema(w,0.5),"one_euro":one_euro(w,fps=int(round(fps))),
            "kalman_cv":kalman_filter(w)}
        for k,v in rf.items():
            real[k]={"jitter":jitter(v),
              "mean_jump":float(np.mean(np.linalg.norm(np.diff(v,axis=0),axis=1))),
              "std_mean":float(np.mean(np.std(v,axis=0)))}
    return {"synthetic_gt":{"seed":7,"noise_sigma":0.01,"frames":T,"filters":synth},
      "real_video":{"video":vid.name,"fps":float(fps),"frames":total,
        "detected":detected,"detection_rate":detected/total if total else 0,
        "filters":real,"ground_truth":"none; jitter reduction is not accuracy"}}

def main():
    out=ROOT/"examples/race2"; out.mkdir(parents=True,exist_ok=True)
    proto_sha=sha(ROOT/"docs/RACE2_PROTOCOL.md")
    assert proto_sha==PROTOCOL_SHA, f"protocol changed {proto_sha}"
    result={"evidence_class":"EXPERIMENTAL EVIDENCE (exact assets only)",
      "protocol":{"file":"docs/RACE2_PROTOCOL.md","sha256":proto_sha,
        "pre_registered_before_scoring":True,"tuning_after_scoring":False},
      "model":model_provenance(ROOT/MODEL_REL)}
    result["ground_truth"]=gt_section(out)
    result["anime_adaptation"]=adaptation_section(out)
    result["predictor"]=predictor_section()
    result["construct3d"]=construct_section(out)
    result["roundtrip2d"]=roundtrip2d_section(out)
    result["filtering"]=filter_section(out)
    result["bounds"]=["Synthetic GT = this renderer only, not real humans/anime generally",
      "Imported MediaPipe model; identity/likeness not established",
      "No general/pro claim; prior failures stand"]
    (out/"results.json").write_text(json.dumps(result,indent=2,default=str)+"\n")
    print(json.dumps({"gt_by_style":result["ground_truth"]["by_style"],
      "adapt":{k:(v["detected"],v["mpjpe_over_torso_mean"]) for k,v in result["anime_adaptation"].items()},
      "predictor_mean":result["predictor"]["mean_mse"],
      "wins":result["predictor"]["wins_vs_linear_of_4"],
      "construct3d":result["construct3d"],
      "filter_synth":result["filtering"]["synthetic_gt"]["filters"],
      "filter_real":result["filtering"]["real_video"]},indent=2,default=str))

if __name__=="__main__": main()
