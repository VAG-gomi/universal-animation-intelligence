"""Continuation: upper-body, hand/face, video, cross-subject, transfer,
local edit, long consistency. Protocol pre-registered docs/UPPER_BODY_PROTOCOL.md
sha256 e99c6cf19170417256eebaa3b72a555b22e7d136783a3b08f5c0c6210885f0b9
No tuning after scoring; no general claim."""
from __future__ import annotations
import hashlib, json, math, statistics
from pathlib import Path
import numpy as np
from ..perception.landmarks import IDX, _dist, _angle
from ..real_motion.bvh import parse_bvh, extract_positions
from ..real_motion.run_experiment import JOINTS, design, ridge_fit

HOME=Path.home(); ROOT=HOME/"workspace/uai"

def evaluate_upper_body(lm):
    if not lm: return {"pose_detected":False,"anatomy_gate":"not_established","passed":0,"total":1,"failed":["pose_detected"]}
    f=[]
    def add(n,ok): f.append((n,bool(ok)))
    upper=lm[:23]
    add("landmarks_33",len(lm)==33)
    core=[lm[IDX[n]] for n in ("left_shoulder","right_shoulder","left_elbow","right_elbow","left_wrist","right_wrist")]
    add("upper_core_visibility>=0.5",statistics.mean(c.get("visibility",0) for c in core)>=0.5)
    add("upper_in_frame>=21/23",sum(0<=p["x"]<=1 and 0<=p["y"]<=1 for p in upper)>=21)
    add("exactly_two_wrists",sum(lm[IDX[n]].get("visibility",0)>=0.3 for n in ("left_wrist","right_wrist"))==2)
    for side in ("l","r"):
        s="left" if side=="l" else "right"
        ua=_dist(lm[IDX[f"{s}_shoulder"]],lm[IDX[f"{s}_elbow"]]); fa=_dist(lm[IDX[f"{s}_elbow"]],lm[IDX[f"{s}_wrist"]])
        add(f"forearm_ratio_{side}",ua>0 and 0.45<=fa/ua<=1.8)
        ang=_angle(lm[IDX[f"{s}_shoulder"]],lm[IDX[f"{s}_elbow"]],lm[IDX[f"{s}_wrist"]])
        add(f"elbow_angle_{side}",ang==ang and 5<=ang<=180)
    ua_l=_dist(lm[IDX["left_shoulder"]],lm[IDX["left_elbow"]]); ua_r=_dist(lm[IDX["right_shoulder"]],lm[IDX["right_elbow"]])
    add("upper_arm_symmetry",max(ua_l,ua_r)>0 and abs(ua_l-ua_r)/max(ua_l,ua_r)<=0.65)
    passed=sum(ok for _,ok in f)
    return {"pose_detected":True,"passed":passed,"total":len(f),
            "failed":[n for n,ok in f if not ok],
            "anatomy_gate":"pass_bounded" if passed==len(f) else "fail",
            "identity_gate":"not_established_by_pose","legs_excluded":"23-32"}

def hand_evaluate(hands):
    out=[]
    for h in hands or []:
        # finger segment ratio plausibility: each finger chain lengths >0
        chains=[[0,1,2,3,4],[0,5,6,7,8],[0,9,10,11,12],[0,13,14,15,16],[0,17,18,19,20]]
        ok=len(h)==21 and all(_dist(h[a],h[b])>0 for c in chains for a,b in zip(c,c[1:]))
        out.append({"landmarks":len(h),"chains_positive":bool(ok)})
    return out

def transfer_motion(pos, parents, target_lengths):
    """pos (T,J,3), parents list parent idx or -1. Preserve bone directions,
    impose target lengths. Returns transferred, max bone dev, min cosine."""
    T,J,_=pos.shape; out=np.zeros_like(pos); out[:,0]=pos[:,0]
    order=list(range(J))
    for j in order[1:]:
        p=parents[j]; d=pos[:,j]-pos[:,p]; n=np.linalg.norm(d,axis=1,keepdims=True)
        n=np.where(n==0,1,n); out[:,j]=out[:,p]+d/n*target_lengths[j]
    maxdev=0.0; mincos=1.0
    for j in order[1:]:
        p=parents[j]
        L=np.linalg.norm(out[:,j]-out[:,p],axis=1); maxdev=max(maxdev,float(np.max(np.abs(L-target_lengths[j]))))
        a=(pos[:,j]-pos[:,p]); b=(out[:,j]-out[:,p])
        cos=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)+1e-12)
        mincos=min(mincos,float(np.min(cos)))
    return out,maxdev,mincos

def local_edit(series, joint_idx, start, end, delta):
    """Edit frames [start,end) of one joint (T,J,3); outside identical."""
    out=series.copy(); out[start:end,joint_idx]+=np.array(delta)
    outside_identical=bool(np.array_equal(out[:start],series[:start]) and np.array_equal(out[end:],series[end:]))
    other_joints_identical=bool(np.array_equal(np.delete(out,joint_idx,axis=1),np.delete(series,joint_idx,axis=1)))
    return out,{"outside_frames_bit_identical":outside_identical,"other_joints_bit_identical":other_joints_identical,
                "edited_frames":end-start,"max_delta":float(np.max(np.abs(out-series)))}

def cmu_series(path):
    bvh=parse_bvh(Path(path).read_text())
    idx=list(range(1,len(bvh.frames),4))
    pos=extract_positions(bvh,JOINTS,idx)
    return bvh,pos

def predict_scores(pos):
    rel=pos-pos[:,[0],:]; series=rel.reshape(len(pos),-1); split=int(len(series)*0.6)
    X,Y=design(series[:split]); W=ridge_fit(X,Y)
    errs={"ridge":[],"persistence":[],"linear":[]}
    for t in range(max(split,4),len(series)):
        x=np.concatenate([[1.0],series[t-4:t].ravel()])
        errs["ridge"].append(np.mean((x@W-series[t])**2))
        errs["persistence"].append(np.mean((series[t-1]-series[t])**2))
        errs["linear"].append(np.mean((2*series[t-1]-series[t-2]-series[t])**2))
    return {k:float(np.mean(v)) for k,v in errs.items()}, int(W.size), split, len(series)-split
