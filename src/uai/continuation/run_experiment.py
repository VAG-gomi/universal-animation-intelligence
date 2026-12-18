from __future__ import annotations
import hashlib, json, statistics
from pathlib import Path
import numpy as np
from .core import *
from ..perception.run_experiment import DEFAULT_IMAGES, _controls
from ..perception.runner import detect_pose, MODEL_REL

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def mp_image(path):
    import mediapipe as mp
    from PIL import Image
    a=np.asarray(Image.open(path).convert("RGB"))
    return mp, mp.Image(image_format=mp.ImageFormat.SRGB, data=a)

def hand_face(path, root):
    import mediapipe as mp
    from mediapipe.tasks import python as P
    from mediapipe.tasks.python import vision
    _,img=mp_image(path); res={}
    ho=vision.HandLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=str(root/"data/external/mediapipe/hand_landmarker.task")),num_hands=2)
    with vision.HandLandmarker.create_from_options(ho) as h:
        r=h.detect(img)
        hands=[[{"x":l.x,"y":l.y,"z":l.z} for l in hand] for hand in (r.hand_landmarks or [])]
        res["hands_detected"]=len(hands); res["hand_eval"]=hand_evaluate(hands)
        res["handedness"]=[c[0].category_name for c in (r.handedness or [])]
    fo=vision.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=str(root/"data/external/mediapipe/face_landmarker.task")),num_faces=1)
    with vision.FaceLandmarker.create_from_options(fo) as f:
        r=f.detect(img)
        res["faces_detected"]=len(r.face_landmarks or [])
        res["face_landmarks"]=len(r.face_landmarks[0]) if r.face_landmarks else 0
    return res

def video_mode(root):
    import mediapipe as mp, cv2
    from mediapipe.tasks import python as P
    from mediapipe.tasks.python import vision
    vid=HOME/"workspace/avatars/avatar-1797025422350540551-1-attempt-98faed5014ba.mp4"
    cap=cv2.VideoCapture(str(vid)); fps=cap.get(cv2.CAP_PROP_FPS) or 24
    opts=vision.PoseLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=str(root/MODEL_REL)),
        running_mode=vision.RunningMode.VIDEO,num_poses=1)
    frames=[]; wrists=[]; i=0
    with vision.PoseLandmarker.create_from_options(opts) as lmkr:
        while True:
            ok,frame=cap.read()
            if not ok: break
            if i%2==0:
                rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                img=mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb)
                r=lmkr.detect_for_video(img,int(i/fps*1000))
                det=bool(r.pose_landmarks)
                frames.append(det)
                if det:
                    p=r.pose_landmarks[0]
                    wrists.append([p[15].x,p[15].y,p[16].x,p[16].y])
            i+=1
    cap.release(); w=np.array(wrists) if wrists else np.zeros((0,4))
    jumps=np.linalg.norm(np.diff(w,axis=0),axis=1) if len(w)>1 else np.array([0.])
    return {"video":str(vid),"fps":fps,"sampled_frames":len(frames),
            "detected":int(sum(frames)),"detection_rate":float(np.mean(frames)) if frames else 0,
            "wrist_max_jump_norm":float(np.max(jumps)),"wrist_mean_jump_norm":float(np.mean(jumps)),
            "mode":"VIDEO running mode, every 2nd frame","ground_truth":"none"}

def main():
    root=ROOT; out=root/"examples/continuation"; out.mkdir(parents=True,exist_ok=True)
    result={"evidence_class":"EXPERIMENTAL EVIDENCE (exact assets/clips only)",
      "protocol":{"file":"docs/UPPER_BODY_PROTOCOL.md","sha256":sha(root/"docs/UPPER_BODY_PROTOCOL.md"),
                  "pre_registered_before_scoring":True,"tuning_after_scoring":False},
      "models":{n:{"bytes":(root/f"data/external/mediapipe/{n}").stat().st_size,"sha256":sha(root/f"data/external/mediapipe/{n}"),
                   "licence":"Apache-2.0 (MediaPipe framework + Google model card)","trainable_by_uai":0,
                   "imported_parameters":"not_claimed"} for n in
                ("pose_landmarker_lite.task","hand_landmarker.task","face_landmarker.task")}}
    # upper + hand/face
    entries=[]
    for name,path in DEFAULT_IMAGES+_controls(out):
        det=detect_pose(path,root/MODEL_REL)
        e={"name":name,"upper_body":evaluate_upper_body(det["landmarks"])}
        e.update(hand_face(path,root)); entries.append(e); print(name,e["upper_body"],e["hands_detected"],e["faces_detected"])
    chars=[e for e in entries if not e["name"].startswith("control")]
    ctrls=[e for e in entries if e["name"].startswith("control")]
    result["upper_body"]={"images":entries,
      "pass_bounded":sum(e["upper_body"]["anatomy_gate"]=="pass_bounded" for e in chars),"of":len(chars),
      "controls_detected":sum(e["upper_body"]["pose_detected"] for e in ctrls),
      "hands_detected_total":sum(e["hands_detected"] for e in chars),
      "faces_detected_total":sum(e["faces_detected"] for e in chars),
      "prior_full_body":"0/8 stands, not rescued"}
    result["video"]=video_mode(root); print(result["video"])
    # cross-subject CMU (02,08,16 new + 35 existing; actions per CMU index may differ, recorded bound)
    clips={}
    for clip in ("02_01","08_01","16_01","35_01"):
        p=root/f"data/external/cmu/{clip}.bvh"; bvh,pos=cmu_series(p)
        scores,npar,split,ntest=predict_scores(pos)
        clips[clip]={"bytes":p.stat().st_size,"sha256":sha(p),"frames_file":len(bvh.frames),
                     "sampled30fps":len(pos),"mse":scores,"ridge_params":npar,
                     "ridge_beats_both":scores["ridge"]<min(scores["persistence"],scores["linear"])}
        print(clip,scores)
    result["cross_subject_cmu"]={"clips":clips,"terms":"CMU free research/commercial product, no direct resale; ack mocap.cs.cmu.edu NSF EIA-0196217",
      "bound":"trial 01 each subject; action labels not verified identical across subjects from mirror alone"}
    # transfer + local edit + long consistency on 35_01
    bvh,pos=cmu_series(root/"data/external/cmu/35_01.bvh")
    # parents in JOINTS order approx hierarchy
    parents=[-1,0,1,2,3,1,5,6,0,8,9,0,11,12]
    rest=[0]+[float(np.linalg.norm(pos[0,j]-pos[0,parents[j]]))*0.8 for j in range(1,len(JOINTS))]  # target 80% scale skeleton
    transferred,dev,cos=transfer_motion(pos,parents,rest)
    result["motion_transfer"]={"target":"UAI skeleton at 0.8x CMU bone lengths","max_bone_deviation":dev,
                               "min_direction_cosine":cos,"frames":len(pos),"joints":JOINTS}
    edited,info=local_edit(transferred,4,20,35,[2.0,1.0,0.0])  # LeftHand segment
    result["local_edit"]={"joint":"LeftHand","frames":[20,35],**info}
    loop=np.concatenate([pos]*10,axis=0)
    seam=float(np.linalg.norm(pos[0]-pos[-1]))
    bone_dev=0.0
    for j in range(1,len(JOINTS)):
        L=np.linalg.norm(loop[:,j]-loop[:,parents[j]],axis=1); bone_dev=max(bone_dev,float(np.max(L)-np.min(L)))
    result["long_consistency"]={"loops":10,"frames":len(loop),"seam_jump_norm_all_joints":seam,
        "bone_length_range_max":bone_dev,"bound":"loop seam is a real discontinuity, reported not smoothed"}
    result["bounds"]=["No ground-truth landmarks: accuracy UNKNOWN","Identity/likeness not established; owner eye final",
                      "Imported Google models, not UAI-trained","No general/pro claim"]
    (out/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("upper_body","video","cross_subject_cmu","motion_transfer","local_edit","long_consistency") if k!="upper_body"},indent=2)[:3000])
    print("upper pass",result["upper_body"]["pass_bounded"],"/",result["upper_body"]["of"],
          "hands",result["upper_body"]["hands_detected_total"],"faces",result["upper_body"]["faces_detected_total"])
if __name__=="__main__": main()
