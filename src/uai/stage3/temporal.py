"""Stage 3.3 Temporal intelligence: timing charts, spacing, holds, overlap."""
from __future__ import annotations
from typing import Any
from ..curves import sample_keyframes

def timing_chart(action: str, duration_s: float = 2.0, fps: int = 24,
                 anticipation: float = 0.18, hold: float = 0.30) -> dict[str, Any]:
    """Frame-numbered chart locked BEFORE drawing (pro-card law)."""
    if duration_s <= 0 or fps <= 0: raise ValueError("duration/fps positive")
    total = round(duration_s*fps)
    a = round(total*anticipation); h = round(total*hold)
    action_end = total - max(round(total*0.15),1)
    beats = [("anticipation",0,a),("action",a,action_end-h),
             ("hold",action_end-h,action_end),("settle",action_end,total)]
    return {"action":action,"fps":fps,"duration_s":duration_s,"total_frames":total,
            "beats":[{"name":n,"frame_start":s,"frame_end":e,
                      "t_start":round(s/fps,6),"t_end":round(e/fps,6)} for n,s,e in beats],
            "locked_before_drawing":True,"evidence_class":"CONSTRUCTION"}

def spacing_analysis(frames: list[dict[str,Any]]) -> dict[str,Any]:
    """Per-joint max delta, hold fraction, snap detection from sampled frames."""
    if len(frames)<2: raise ValueError("need >=2 frames")
    deltas=[]
    for a,b in zip(frames,frames[1:]):
        joints=set(a["angles"])|set(b["angles"])
        deltas.append(max((abs(b["angles"].get(j,0)-a["angles"].get(j,0)) for j in joints),default=0.0))
    holds=sum(1 for d in deltas if d<0.05)
    return {"max_delta_deg":max(deltas),"mean_delta_deg":sum(deltas)/len(deltas),
            "hold_fraction":holds/len(deltas),"snap_frames":[i for i,d in enumerate(deltas) if d>30.0],
            "evidence_class":"IMPLEMENTATION"}

def resample_variable_fps(keyframes,fps_list,duration_s):
    """Sample at variable fps segments [(until_t,fps),...]; key times preserved."""
    times=[0.0]
    for until,fps in fps_list:
        t=times[-1]
        while t < until-1e-9:
            t=min(t+1.0/fps,until); times.append(round(t,6))
    if times[-1]!=duration_s: times.append(duration_s)
    frames=[]
    for t in times:  # reuse sampler at exact t via 1-frame trick
        frames.append(sample_keyframes(keyframes,1,max(t,1e-9))[-1] if t>0
                      else sample_keyframes(keyframes,1,duration_s)[0])
    for f,t in zip(frames,times): f["t"]=t
    return frames

def schedule_overlap(actions: list[dict[str,Any]]) -> list[dict[str,Any]]:
    """actions: {name,start_s,duration_s}; returns overlap pairs (overlapping action law)."""
    out=[]
    for i,a in enumerate(actions):
        for b in actions[i+1:]:
            lo=max(a["start_s"],b["start_s"]); hi=min(a["start_s"]+a["duration_s"],b["start_s"]+b["duration_s"])
            if hi>lo: out.append({"a":a["name"],"b":b["name"],"overlap_s":round(hi-lo,6)})
    return out

def rhythm_quantize(times: list[float], beat_s: float) -> list[float]:
    if beat_s<=0: raise ValueError("beat positive")
    return [round(round(t/beat_s)*beat_s,6) for t in times]
