"""Stage 3.9 Executive + adaptive computation, quality-adjusted.

Routing by task; selective frame evaluation measured against full evaluation
on planted violations (quality = detection, cost = frames evaluated).
Efficiency never reported without its quality number.
"""
from __future__ import annotations
from typing import Any
from ..curves import sample_keyframes
from ..evaluate import evaluate

ROUTES={"draw_character":["anatomy","identity","creative"],
        "animate_action":["creative","temporal","motion","physics","correction"],
        "check_output":["identity","anatomy","correction"],
        "remember":["memory"],"predict":["motion","temporal"]}

def route(task: str, budget: int = 10) -> dict[str,Any]:
    if task not in ROUTES: raise ValueError(f"unknown task {task!r}; known {sorted(ROUTES)}")
    modules=ROUTES[task][:budget]
    return {"task":task,"modules":modules,"skipped_by_budget":ROUTES[task][budget:],
            "evidence_class":"CONSTRUCTION"}

class ResultCache:
    """Reuse only validated results (key includes scene version+action)."""
    def __init__(self): self._c={}; self.hits=0; self.misses=0
    def get_or_compute(self,key,fn,validated=True):
        if key in self._c: self.hits+=1; return self._c[key]
        self.misses+=1; val=fn()
        if validated: self._c[key]=val
        return val

def selective_evaluation_experiment(scene: dict[str,Any]) -> dict[str,Any]:
    frames=sample_keyframes(scene["keyframes"],scene["fps"],scene["duration_s"])
    # plant a joint-limit violation in exactly one middle frame copy
    import copy; planted=copy.deepcopy(frames); mid=len(planted)//2+1  # odd frame: strides>1 can miss it
    planted[mid]["angles"]["elbow_r"]=999.0
    rows=[]
    for stride in (1,2,4,8):
        subset=planted[::stride]
        findings=evaluate(scene,subset)
        detected=any(f["requirement"]=="joint_limits_respected" and f["status"]=="fail"
                     for f in findings)
        rows.append({"stride":stride,"frames_evaluated":len(subset),
                     "cost_fraction":round(len(subset)/len(planted),4),
                     "planted_violation_detected":detected})
    return {"total_frames":len(planted),"planted_frame":mid,"rows":rows,
            "law":"selective evaluation can miss single-frame violations; "
                  "confidence-based full check required before pass claim",
            "evidence_class":"EXPERIMENTAL EVIDENCE (synthetic planted violation)"}

def coarse_to_fine(scene: dict[str,Any]) -> dict[str,Any]:
    """Evaluate coarse (every 4th frame) first; escalate to full on any fail."""
    frames=sample_keyframes(scene["keyframes"],scene["fps"],scene["duration_s"])
    coarse=evaluate(scene,frames[::4]); coarse_fails=[f for f in coarse if f["status"]=="fail"]
    if coarse_fails:
        full=evaluate(scene,frames)
        return {"path":"coarse_fail_escalated_full","frames_evaluated":len(frames[::4])+len(frames),
                "findings":full}
    return {"path":"coarse_pass_full_still_required_for_claim",
            "frames_evaluated":len(frames[::4]),"findings":coarse,
            "bound":"coarse pass is screening only, never a pass claim"}
