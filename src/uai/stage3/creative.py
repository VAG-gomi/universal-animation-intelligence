"""Stage 3.6 Creative/direction: compound sequencing + local editing + capacitor.

Capacitor/self parameters live BEHIND the machine (owner law: numbers not
owner-facing). Self/dere changes delay/leak/release, not merely volume.
"""
from __future__ import annotations
import copy, re
from typing import Any
from ..planner import ACTIONS, parse_instruction

SELF_PARAMS={  # capacity, delay_ms, primary_leak, expression_cap (0-5)
 "miss_shy_lady":{"capacity":4,"delay_ms":900,"primary_leak":"hand","expression_cap":2},
 "steady_caretaker":{"capacity":3,"delay_ms":300,"primary_leak":"object","expression_cap":2},
 "proud_precise":{"capacity":3,"delay_ms":600,"primary_leak":"voice","expression_cap":2},
 "genki":{"capacity":1,"delay_ms":100,"primary_leak":"posture","expression_cap":4},
}
CHANNELS=("gaze","hand","breath","voice","posture","blush","sweat","timing","silence","object")

def capacitor_plan(self_id: str, charge: int) -> dict[str,Any]:
    if self_id not in SELF_PARAMS: raise ValueError(self_id)
    if not 0<=charge<=5: raise ValueError("charge 0-5")
    p=SELF_PARAMS[self_id]; stored=min(charge,p["capacity"]); carried=charge-stored
    levels={c:1 for c in CHANNELS}; levels[p["primary_leak"]]=p["expression_cap"]
    return {"self":self_id,"charge":charge,"stored":stored,"carried_remainder":carried,
            "delay_ms":p["delay_ms"],"primary_leak":p["primary_leak"],
            "expression_cap":p["expression_cap"],"channel_levels":levels,
            "secondary_cap_respected":all(v<=1 for c,v in levels.items() if c!=p["primary_leak"]),
            "release_required":carried>0,"evidence_class":"CONSTRUCTION (R0 owner-passed variables)"}

def parse_compound(text: str) -> dict[str,Any]:
    """'wave then bow while reaching' -> sequence + parallel segments."""
    parts=re.split(r"\bthen\b|\bafter that\b|\band then\b",text.lower())
    segments=[]
    for part in parts:
        parallel=re.split(r"\bwhile\b",part)
        seg=[parse_instruction(p.strip())["action"] for p in parallel if p.strip()]
        if seg: segments.append({"sequential":seg[0],"parallel":seg[1:]})
    if not segments: raise ValueError("no action found")
    return {"instruction":text,"segments":segments,
            "actions":[s["sequential"] for s in segments]}

def build_compound_scene(text: str, segment_s: float = 2.0) -> dict[str,Any]:
    plan=parse_compound(text); keyframes=[]; t0=0.0
    for seg in plan["segments"]:
        scene=parse_instruction(seg["sequential"],duration_s=segment_s)
        for kf in scene["keyframes"]:
            keyframes.append({"t":round(t0+kf["t"],6),"angles":dict(kf["angles"]),
                              "segment_action":seg["sequential"]})
        t0+=segment_s
    # merge boundary duplicates (end of seg == start of next, both rest-ish)
    merged=[]
    for kf in keyframes:
        if merged and merged[-1]["t"]==kf["t"]: merged[-1]=kf
        else: merged.append(kf)
    base=parse_instruction(plan["actions"][0])
    return {**base,"instruction":text,"action":plan["actions"][0],
            "compound_actions":plan["actions"],"duration_s":t0,"keyframes":merged}

def local_edit(scene: dict[str,Any], segment_index: int, new_action: str,
               segment_s: float = 2.0) -> dict[str,Any]:
    """Replace one segment; keyframes outside it preserved exactly."""
    if new_action not in ACTIONS: raise ValueError(new_action)
    out=copy.deepcopy(scene); lo=segment_index*segment_s; hi=lo+segment_s
    kept=[kf for kf in out["keyframes"] if not (lo < kf["t"] < hi)]
    repl=parse_instruction(new_action,duration_s=segment_s)
    new=[{"t":round(lo+kf["t"],6),"angles":dict(kf["angles"]),"segment_action":new_action}
         for kf in repl["keyframes"] if lo < lo+kf["t"] < hi]
    out["keyframes"]=sorted(kept+new,key=lambda k:k["t"])
    if "compound_actions" in out: out["compound_actions"][segment_index]=new_action
    out["local_edit"]={"segment":segment_index,"new_action":new_action,
                       "preserve":"keyframes outside segment unchanged","avoid":"whole-scene regeneration"}
    return out
