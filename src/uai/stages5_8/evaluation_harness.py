"""Stage 6 evaluation + correction harness (planted-error suite).

Independent of the builder path: clean artifacts are mutated in exactly one
labelled way, then the evaluator/gates must detect that requirement. Clean
controls measure false positives. Correction is bounded and local; identity
and hidden-hand failures are refused, never invented away.
Evidence: EXPERIMENTAL EVIDENCE (synthetic planted errors).
"""
from __future__ import annotations
import copy
from typing import Any, Callable

from ..curves import sample_keyframes
from ..evaluate import evaluate
from ..planner import JOINT_LIMITS, forward_kinematics, parse_instruction
from ..stage3 import anatomy, correction, creative, identity, memory, physics
from .contracts import validate_payload
from .integration import CHARACTERS

def _clean(action: str = "wave"):
    scene = parse_instruction(action, character_id="miss_shy_lady",
                              identity_anchors=sorted(
                                  CHARACTERS["miss_shy_lady"]["anchors"]))
    frames = sample_keyframes(scene["keyframes"], scene["fps"],
                              scene["duration_s"])
    return scene, frames

def _gate_findings(aux: dict[str, Any]) -> list[str]:
    """Run non-scene gates; return failed requirement names."""
    failed = []
    if "identity" in aux:
        r = identity.identity_score(aux["identity"]["profile"],
                                    aux["identity"]["observed"])
        if r["identity_gate"] != "pass":
            failed.append("identity_gate")
    if "anatomy" in aux:
        r = anatomy.validate_anatomy(**aux["anatomy"])
        if r["anatomy_gate"] != "pass":
            failed.append("anatomy_gate")
    if "capacitor" in aux and not aux["capacitor"]["secondary_cap_respected"]:
        failed.append("capacitor_secondary_cap")
    if "balance" in aux and not aux["balance"]["balanced"]:
        failed.append("physics_balance")
    if "contract" in aux:
        module, direction, payload = aux["contract"]
        if validate_payload(module, direction, payload):
            failed.append("contract_validation")
    if "memory" in aux:
        store = aux["memory"]
        if any(e["label"] == "INFERRED" for e in store.canon()):
            failed.append("memory_inferred_canon")
        else:
            failed.append("memory_inferred_blocked")  # gate held (expected)
    return failed

def _cases() -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    def add(name, category, expected, mutate):
        cases.append({"name": name, "category": category,
                      "expected": expected, "mutate": mutate})
    def scene_mut(fn):
        def m(scene, frames):
            fn(scene, frames); return {}
        return m
    add("missing_identity_anchors", "identity", "identity_anchors_present",
        scene_mut(lambda s, f: s["character"].update(identity_anchors=[])))
    add("unknown_joint", "schema", "scene_schema_valid",
        scene_mut(lambda s, f: s["keyframes"][1]["angles"].update(tail=10.0)))
    add("joint_limit_frame", "anatomy", "joint_limits_respected",
        scene_mut(lambda s, f: f[len(f)//2]["angles"].update(elbow_r=999.0)))
    def bone(s, f):
        x, y = f[10]["positions"]["wrist_r"]
        f[10]["positions"]["wrist_r"] = [x + 0.5, y]
    add("bone_length_stretch", "anatomy", "bone_lengths_constant", scene_mut(bone))
    add("continuity_snap_frame", "temporal", "motion_continuity",
        scene_mut(lambda s, f: f[len(f)//2]["angles"].update(shoulder_r=-150.0)))
    def wrist(s, f):
        for fr in f:
            fr["positions"].pop("wrist_l", None)
    add("wrist_missing", "anatomy", "exactly_two_wrist_endpoints", scene_mut(wrist))
    def timing(s, f):
        f[5]["t"], f[6]["t"] = f[6]["t"], f[5]["t"]
    add("timing_nonmonotonic", "temporal", "timing_monotonic", scene_mut(timing))
    add("keyframe_coverage_gap", "temporal", "keyframe_coverage",
        scene_mut(lambda s, f: s.update(keyframes=s["keyframes"][:-1])))
    profile = CHARACTERS["miss_shy_lady"]
    def id_drift(s, f):
        obs = {"anchors": {**profile["anchors"], "hair": "short_blonde"},
               "proportions": dict(profile["proportions"]),
               "costume": dict(profile["costume"])}
        return {"identity": {"profile": profile, "observed": obs}}
    add("identity_anchor_drift", "identity", "identity_gate", id_drift)
    def hidden(s, f):
        return {"anatomy": {"hands": [anatomy.hand_pose("clutch", "l", visible=False),
                                      anatomy.hand_pose("clutch", "r")]}}
    add("hidden_hand", "anatomy", "anatomy_gate", hidden)
    def merged(s, f):
        hands = [anatomy.hand_pose("open_palm", "l"),
                 anatomy.hand_pose("open_palm", "r")]
        hands[1]["fingers"]["index"]["joints"][-1] = \
            list(hands[1]["fingers"]["middle"]["joints"][-1])
        return {"anatomy": {"hands": hands}}
    add("merged_fingers", "anatomy", "anatomy_gate", merged)
    def elongated(s, f):
        hands = [anatomy.hand_pose("open_palm", "l"),
                 anatomy.hand_pose("open_palm", "r")]
        j = hands[0]["fingers"]["index"]["joints"]
        j[-1] = [j[-1][0] * 2.0, j[-1][1] * 2.0]
        return {"anatomy": {"hands": hands}}
    add("elongated_finger", "anatomy", "anatomy_gate", elongated)
    add("costume_drift", "identity", "anatomy_gate",
        lambda s, f: {"anatomy": {"costume": {**anatomy.COSTUME,
                                              "cardigan_buttons": 4}}})
    def cap_over(s, f):
        cap = creative.capacitor_plan("miss_shy_lady", 4)
        cap["channel_levels"] = {c: 5 for c in cap["channel_levels"]}
        cap["secondary_cap_respected"] = False
        return {"capacitor": cap}
    add("capacitor_overexpression", "creative", "capacitor_secondary_cap", cap_over)
    add("physics_unbalanced", "physics", "physics_balance",
        lambda s, f: {"balance": physics.balance_check(0.30)})
    add("contract_missing_field", "contract", "contract_validation",
        lambda s, f: {"contract": ("identity", "outputs", {"score": 1.0})})
    add("contract_wrong_type", "contract", "contract_validation",
        lambda s, f: {"contract": ("temporal", "inputs",
                                   {"action": "wave", "duration_s": "two",
                                    "fps": 24})})
    def inferred(s, f):
        store = memory.ControlledMemory()
        store.add("creative_decision", "guess: likes loud parties",
                  "INFERRED", verified=False)
        return {"memory": store}
    add("memory_inferred_not_canon", "memory", "memory_inferred_blocked", inferred)
    return cases

def run_planted_error_suite() -> dict[str, Any]:
    rows = []
    for case in _cases():
        scene, frames = _clean()
        aux = case["mutate"](scene, frames) or {}
        failed = [f["requirement"] for f in evaluate(scene, frames)
                  if f["status"] == "fail"] + _gate_findings(aux)
        rows.append({"name": case["name"], "category": case["category"],
                     "expected": case["expected"], "detected": case["expected"] in failed,
                     "failed_requirements": sorted(set(failed))})
    controls = []
    for action in ("wave", "bow", "reach", "idle", "shy_hide"):
        scene, frames = _clean(action)
        failed = [f["requirement"] for f in evaluate(scene, frames)
                  if f["status"] == "fail"]
        controls.append({"action": action, "false_positives": failed})
    tp = sum(1 for r in rows if r["detected"]); fn = len(rows) - tp
    fp = sum(len(c["false_positives"]) for c in controls)
    by_category: dict[str, dict[str, int]] = {}
    for r in rows:
        b = by_category.setdefault(r["category"], {"planted": 0, "detected": 0})
        b["planted"] += 1; b["detected"] += int(r["detected"])
    return {"planted": len(rows), "detected": tp, "missed": fn,
            "recall": tp / len(rows) if rows else 0.0,
            "clean_controls": controls, "false_positives": fp,
            "by_category": by_category, "rows": rows,
            "evidence_class": "EXPERIMENTAL EVIDENCE (synthetic planted errors)",
            "bound": "structured payloads only; image-level error detection "
                     "not tested or claimed"}

# --- Correction v2: repairs what Stage-3 corrector cannot, refuses the rest
def repair_scene(scene: dict[str, Any], max_iter: int = 8) -> dict[str, Any]:
    """Bounded local repair: clamp limits; remove/replace snap keyframe;
    regenerate nothing else. Identity absence is refused."""
    work = copy.deepcopy(scene); log: list[dict[str, Any]] = []
    for it in range(max_iter):
        frames = sample_keyframes(work["keyframes"], work["fps"],
                                  work["duration_s"])
        findings = evaluate(work, frames)
        fails = [f for f in findings if f["status"] == "fail"]
        log.append({"iteration": it,
                    "failures": [f["requirement"] for f in fails]})
        if not fails:
            break
        changed = False
        for f in fails:
            req = f["requirement"]
            if req == "joint_limits_respected":
                for kf in work["keyframes"]:
                    for j, deg in list(kf["angles"].items()):
                        if j in JOINT_LIMITS:
                            lo, hi = JOINT_LIMITS[j]
                            kf["angles"][j] = min(max(deg, lo), hi)
                changed = True
                log[-1].setdefault("actions", []).append("clamp joint angles")
            elif req == "motion_continuity":
                # Find worst sampled jump; repair the keyframe nearest the
                # later frame by replacing its angles with time-weighted neighbour interpolation.
                worst_i, worst_d, worst_j = None, 0.0, None
                for i in range(1, len(frames)):
                    joints = set(frames[i]["angles"]) | set(frames[i-1]["angles"])
                    for j in joints:
                        d = abs(frames[i]["angles"].get(j, 0.0)
                                - frames[i-1]["angles"].get(j, 0.0))
                        if d > worst_d:
                            worst_i, worst_d, worst_j = i, d, j
                if worst_i is None:
                    continue
                t_bad = frames[worst_i]["t"]
                kfs = work["keyframes"]
                idx = min(range(len(kfs)), key=lambda k: abs(kfs[k]["t"] - t_bad))
                if 0 < idx < len(kfs) - 1:
                    prev_a, next_a = kfs[idx-1]["angles"], kfs[idx+1]["angles"]
                    span = kfs[idx+1]["t"] - kfs[idx-1]["t"]
                    u = (kfs[idx]["t"] - kfs[idx-1]["t"]) / span if span else 0.0
                    w = u * u * (3.0 - 2.0 * u)  # smoothstep, matches sampler
                    joints = set(prev_a) | set(next_a)
                    kfs[idx]["angles"] = {
                        j: (1.0 - w) * prev_a.get(j, 0.0) + w * next_a.get(j, 0.0)
                        for j in joints}
                    action = f"replace snap keyframe t={kfs[idx]['t']} with time-weighted neighbour interpolation ({worst_j})"
                else:
                    kfs[idx]["angles"].pop(worst_j, None)
                    action = f"remove snap angle {worst_j} at boundary keyframe"
                changed = True
                log[-1].setdefault("actions", []).append(action)
            elif req == "identity_anchors_present":
                log[-1].setdefault("refused", []).append(
                    "identity anchors cannot be invented; reference required")
            else:
                log[-1].setdefault("refused", []).append(
                    f"no safe automatic correction for {req}")
        if not changed:
            break
    frames = sample_keyframes(work["keyframes"], work["fps"], work["duration_s"])
    final = evaluate(work, frames)
    return {"scene": work, "log": log, "final_findings": final,
            "passed": sum(1 for f in final if f["status"] == "pass"),
            "total": len(final),
            "evidence_class": "IMPLEMENTATION",
            "bound": "repairs structure only; identity/feeling/art refused"}

def correction_experiment() -> dict[str, Any]:
    out: dict[str, Any] = {}
    # 1. Joint limit in keyframe (Stage-3 corrector also handles)
    scene, _ = _clean(); scene["keyframes"][1]["angles"]["elbow_r"] = 999.0
    r = repair_scene(scene)
    out["joint_limit_keyframe"] = {"passed": r["passed"], "total": r["total"],
                                   "repaired": r["passed"] == r["total"]}
    # 2. Continuity snap keyframe (Stage-3 midpoint insertion cannot fix a
    #    one-frame-wide snap at the sampling grid; v2 replaces the keyframe)
    scene, _ = _clean()
    scene["keyframes"].append({"t": 1.0 / scene["fps"],
                                "angles": {"shoulder_r": 150.0}})
    scene["keyframes"].sort(key=lambda k: k["t"])
    before = evaluate(scene, sample_keyframes(scene["keyframes"], scene["fps"],
                                              scene["duration_s"]))
    stage3 = correction.correct_scene(copy.deepcopy(scene))
    r = repair_scene(scene)
    out["continuity_snap_keyframe"] = {
        "detected_before": any(f["requirement"] == "motion_continuity"
                               and f["status"] == "fail" for f in before),
        "stage3_corrector_passed": f"{stage3['passed']}/{stage3['total']}",
        "v2_passed": f"{r['passed']}/{r['total']}",
        "repaired": r["passed"] == r["total"], "log": r["log"]}
    # 3. Identity anchors missing -> refusal, still failing (honest)
    scene, _ = _clean(); scene["character"]["identity_anchors"] = []
    r = repair_scene(scene)
    out["identity_missing_refused"] = {
        "passed": r["passed"], "total": r["total"],
        "refused": any("refused" in entry for entry in r["log"]),
        "still_failing": r["passed"] < r["total"]}
    # 4. Bone stretch in frames -> regenerate positions from FK (derived data)
    scene, frames = _clean()
    frames[10]["positions"]["wrist_r"] = [9.0, 9.0]
    bad = evaluate(scene, frames)
    for fr in frames:
        fr["positions"] = forward_kinematics(fr["angles"])
    good = evaluate(scene, frames)
    out["bone_stretch_regenerated"] = {
        "detected_before": any(f["requirement"] == "bone_lengths_constant"
                               and f["status"] == "fail" for f in bad),
        "pass_after": all(f["status"] == "pass" for f in good)}
    out["evidence_class"] = "EXPERIMENTAL EVIDENCE (synthetic planted errors)"
    out["bound"] = "structural repair only; no identity/art invention"
    return out
