"""Stage 3.7 Evaluator correction loop: structured findings -> controlled revision.

Corrections are local and logged; uncorrectable findings are refused, never
hidden. Re-evaluation after each revision; max iterations bounded.
"""
from __future__ import annotations
import copy
from typing import Any
from ..curves import sample_keyframes
from ..evaluate import evaluate
from ..planner import JOINT_LIMITS

def _sample(scene): return sample_keyframes(scene["keyframes"],scene["fps"],scene["duration_s"])

def correct_scene(scene: dict[str,Any], max_iter: int = 5) -> dict[str,Any]:
    work=copy.deepcopy(scene); log=[]
    for it in range(max_iter):
        findings=evaluate(work,_sample(work))
        fails=[f for f in findings if f["status"]=="fail"]
        log.append({"iteration":it,"failures":[f["requirement"] for f in fails]})
        if not fails: break
        changed=False
        for f in fails:
            req=f["requirement"]
            if req=="joint_limits_respected":
                for kf in work["keyframes"]:
                    for j,deg in list(kf["angles"].items()):
                        lo,hi=JOINT_LIMITS[j]; clamped=min(max(deg,lo),hi)
                        if clamped!=deg: kf["angles"][j]=clamped; changed=True
                log[-1].setdefault("actions",[]).append("clamp joint angles to limits")
            elif req=="motion_continuity":
                # insert midpoint keyframes in every segment (local, preserves endpoints)
                kfs=work["keyframes"]; new=[]
                for a,b in zip(kfs,kfs[1:]):
                    new.append(a)
                    joints=set(a["angles"])|set(b["angles"])
                    new.append({"t":round((a["t"]+b["t"])/2,6),
                        "angles":{j:(a["angles"].get(j,0)+b["angles"].get(j,0))/2 for j in joints}})
                new.append(kfs[-1]); work["keyframes"]=new; changed=True
                log[-1].setdefault("actions",[]).append("insert midpoint keyframes")
            elif req=="identity_anchors_present":
                log[-1].setdefault("refused",[]).append(
                    "identity anchors cannot be invented by corrector; owner/reference required")
            else:
                log[-1].setdefault("refused",[]).append(f"no safe automatic correction for {req}")
        if not changed: break
    final=evaluate(work,_sample(work))
    return {"scene":work,"log":log,"final_findings":final,
            "passed":sum(1 for f in final if f["status"]=="pass"),
            "total":len(final),"evidence_class":"IMPLEMENTATION",
            "bound":"corrector fixes structure, not identity/feeling/art"}
