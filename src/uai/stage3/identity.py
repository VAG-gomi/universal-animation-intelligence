"""Stage 3.5 Character/identity separate from pose.

Identity = anchor descriptor vector + proportion ratios + costume constancy.
Pose changes must not change identity score; identity changes must, even in
the same pose. Descriptor-level only: likeness to painted character is
owner-eye, NOT verified here.
"""
from __future__ import annotations
from typing import Any
from .anatomy import COSTUME, PROPORTIONS

# Anchors from passed M0/avatar observation (descriptor strings, provenance-labelled)
MISS_SHY_LADY = {
 "id":"miss_shy_lady",
 "anchors":{"hair":"long_black_blue_grey_shadow_white_rim","bangs":"strand_gaps",
   "eyes":"brown_half_lidded_down_side","blush":"heavy_pink_diagonal_hatch",
   "sweat_drop":"cheek","mouth":"tiny_closed","cardigan":"beige_dark_buttons_ribbed_pockets",
   "skirt":"grey_navy_red_plaid","shy_floor":"never_zero","signature":"fist_chin_hair_tuck"},
 "proportions":dict(PROPORTIONS),"costume":dict(COSTUME),
 "provenance":"OBSERVED avatar + owner-passed M0 bible (bounded)"}

def identity_score(profile: dict[str,Any], observed: dict[str,Any]) -> dict[str,Any]:
    anchors=profile["anchors"]; obs=observed.get("anchors") or {}
    matched=[k for k,v in anchors.items() if obs.get(k)==v]
    drift=[]
    for k,v in profile["proportions"].items():
        o=(observed.get("proportions") or {}).get(k)
        if o is not None and abs(o-v)>0.02: drift.append(k)
    costume_drift=[k for k,v in profile["costume"].items()
                   if (observed.get("costume") or {}).get(k,v)!=v]
    score=len(matched)/len(anchors) if anchors else 0.0
    return {"anchor_match":f"{len(matched)}/{len(anchors)}","score":score,
            "missing_or_changed":[k for k in anchors if k not in matched],
            "proportion_drift":drift,"costume_drift":costume_drift,
            "identity_gate":"pass" if score==1.0 and not drift and not costume_drift else "fail",
            "bound":"descriptor consistency; painted likeness owner-eye only"}

def separation_experiment() -> dict[str,Any]:
    same_id_diff_pose={"anchors":dict(MISS_SHY_LADY["anchors"]),
        "proportions":dict(PROPORTIONS),"costume":dict(COSTUME),"pose":"bow"}
    diff_id_same_pose={"anchors":{**MISS_SHY_LADY["anchors"],"hair":"short_blonde",
        "cardigan":"red_hoodie","skirt":"jeans"},
        "proportions":dict(PROPORTIONS),"costume":dict(COSTUME),"pose":"bow"}
    a=identity_score(MISS_SHY_LADY,same_id_diff_pose); b=identity_score(MISS_SHY_LADY,diff_id_same_pose)
    return {"same_identity_different_pose":a,"different_identity_same_pose":b,
            "separation_holds":a["identity_gate"]=="pass" and b["identity_gate"]=="fail",
            "evidence_class":"EXPERIMENTAL EVIDENCE (descriptor synthetic)"}
