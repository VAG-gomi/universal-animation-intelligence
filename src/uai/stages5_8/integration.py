"""Stage 5 integration: Stage-3 modules composed through contracts.

Pipeline: executive route -> creative compound+capacitor -> identity gate ->
anatomy gate (expression locked until 0 errors) -> temporal chart -> physics
-> construction (sample frames) -> evaluation -> correction (only if a
correctable structural failure) -> memory record (verified only on pass).

Cross-module failure law: a gate failure blocks downstream *claims*, is
returned as structured findings, and is never averaged away by other passes.
Fault injection (`faults=`) exists so tests can prove each boundary catches
its own failure; injected faults are labelled, never hidden.
Evidence: IMPLEMENTATION + EXPERIMENTAL EVIDENCE (synthetic). No likeness,
painted-anatomy, pro-animation or general-intelligence claim.
"""
from __future__ import annotations
import copy
from typing import Any

from ..curves import sample_keyframes
from ..evaluate import evaluate
from ..model import validate_scene
from ..planner import parse_instruction as _parse_single
from ..stage3 import anatomy, correction, creative, executive, identity, memory, physics, temporal
from .contracts import validate_payload

# Synthetic character profiles (descriptor level). Miss Shy Lady profile is the
# owner-passed M0 descriptor; others are invented test characters, labelled so.
CHARACTERS: dict[str, dict[str, Any]] = {
    "miss_shy_lady": identity.MISS_SHY_LADY,
    "steady_caretaker": {
        "id": "steady_caretaker",
        "anchors": {"hair": "brown_bun", "eyes": "warm_direct", "blush": "none",
                    "cardigan": "green_apron", "skirt": "long_plain",
                    "signature": "offers_drink_both_hands"},
        "proportions": dict(anatomy.PROPORTIONS), "costume": dict(anatomy.COSTUME),
        "provenance": "CONSTRUCTION synthetic test character"},
    "proud_precise": {
        "id": "proud_precise",
        "anchors": {"hair": "silver_straight", "eyes": "level_unblinking",
                    "blush": "none", "cardigan": "black_fitted",
                    "skirt": "pencil", "signature": "measured_sentence"},
        "proportions": dict(anatomy.PROPORTIONS), "costume": dict(anatomy.COSTUME),
        "provenance": "CONSTRUCTION synthetic test character"},
    "genki": {
        "id": "genki",
        "anchors": {"hair": "orange_twin_tails", "eyes": "wide_bright",
                    "blush": "light_round", "cardigan": "yellow_hoodie",
                    "skirt": "short_pleated", "signature": "jumps_waving"},
        "proportions": dict(anatomy.PROPORTIONS), "costume": dict(anatomy.COSTUME),
        "provenance": "CONSTRUCTION synthetic test character"},
}
STYLES: dict[str, dict[str, Any]] = {
    "gentle": {"anticipation": 0.25, "hold": 0.40, "amplitude": 0.8,
               "stylised_gravity_scale": 1.0, "hand_preset": "offering"},
    "snappy": {"anticipation": 0.08, "hold": 0.15, "amplitude": 1.0,
               "stylised_gravity_scale": 1.0, "hand_preset": "open_palm"},
    "held_shy": {"anticipation": 0.30, "hold": 0.50, "amplitude": 0.7,
                 "stylised_gravity_scale": 1.0, "hand_preset": "clutch"},
    "stylised_float": {"anticipation": 0.20, "hold": 0.30, "amplitude": 0.9,
                       "stylised_gravity_scale": 0.35, "hand_preset": "hair_tuck"},
}
SCENE_CONTEXTS: dict[str, dict[str, Any]] = {
    "quiet_room": {"gravity": 9.8, "wind": 0.0},
    "garden_breeze": {"gravity": 9.8, "wind": 2.5},
    "stage": {"gravity": 9.8, "wind": 0.0},
    "moon_set": {"gravity": 1.62, "wind": 0.0},
}
FAULTS = ("identity_drift", "hidden_hand", "merged_fingers", "costume_drift",
          "joint_limit", "continuity_snap", "unbalanced", "memory_contradiction",
          "contract_break", "capacitor_overexpression")

def _finding(req, failure, affected, expected=None, observed=None, correction_text=None):
    return {"requirement": req, "status": "fail", "failure": failure,
            "affected": affected, "expected": expected, "observed": observed,
            "evidence": None, "proposed_correction": correction_text}

def _observed_for(profile: dict[str, Any]) -> dict[str, Any]:
    return {"anchors": dict(profile["anchors"]),
            "proportions": dict(profile["proportions"]),
            "costume": dict(profile["costume"])}

def run_pipeline(instruction: str, *, character_id: str = "miss_shy_lady",
                 self_id: str | None = None, charge: int = 3,
                 style: str = "gentle", scene_context: str = "quiet_room",
                 fps: int = 24, segment_s: float = 2.0,
                 faults: tuple[str, ...] = (),
                 memory_store: memory.ControlledMemory | None = None,
                 correct: bool = True) -> dict[str, Any]:
    """Run the integrated pipeline; return structured result, never raise on
    gate failure (raise only on unknown character/style/context/fault names)."""
    if character_id not in CHARACTERS:
        raise ValueError(f"unknown character {character_id!r}")
    if style not in STYLES:
        raise ValueError(f"unknown style {style!r}")
    if scene_context not in SCENE_CONTEXTS:
        raise ValueError(f"unknown scene_context {scene_context!r}")
    unknown_faults = sorted(set(faults) - set(FAULTS))
    if unknown_faults:
        raise ValueError(f"unknown fault(s) {unknown_faults}")
    profile = CHARACTERS[character_id]
    self_id = self_id or (character_id if character_id in creative.SELF_PARAMS
                          else "steady_caretaker")
    sty, ctx = STYLES[style], SCENE_CONTEXTS[scene_context]
    findings: list[dict[str, Any]] = []
    stages: dict[str, Any] = {}
    blocked: list[str] = []

    # Executive routing (contract-checked)
    route = executive.route("animate_action", budget=10)
    findings += validate_payload("executive", "outputs", route)
    stages["executive"] = route

    # Creative: compound plan + capacitor (contract-checked both ways)
    findings += validate_payload("creative", "inputs",
        {"instruction": instruction, "self_id": self_id, "charge": charge})
    try:
        plan = creative.parse_compound(instruction)
        cap = creative.capacitor_plan(self_id, charge)
    except ValueError as exc:
        findings.append(_finding("creative_plan", str(exc), ["creative"]))
        return _result(False, findings, stages, blocked + ["all_downstream"],
                       instruction, character_id, faults)
    if "capacitor_overexpression" in faults:
        cap = copy.deepcopy(cap)
        for ch in cap["channel_levels"]:
            cap["channel_levels"][ch] = 5
        cap["secondary_cap_respected"] = False
    creative_out = {"segments": plan["segments"], "actions": plan["actions"],
                    "capacitor": cap}
    findings += validate_payload("creative", "outputs", creative_out)
    if not cap["secondary_cap_respected"]:
        findings.append(_finding(
            "capacitor_secondary_cap",
            "non-primary channels exceed secondary cap (overexpression)",
            ["creative"], expected="secondary levels <=1",
            observed=cap["channel_levels"],
            correction_text="Store charge; one primary leak only."))
    stages["creative"] = creative_out

    # Scene construction from compound plan, style amplitude applied
    scene = creative.build_compound_scene(instruction, segment_s=segment_s)
    scene["fps"] = fps
    scene["character"] = {"id": character_id,
                          "identity_anchors": sorted(profile["anchors"])}
    for kf in scene["keyframes"]:
        kf["angles"] = {j: round(d * sty["amplitude"], 6)
                        for j, d in kf["angles"].items()}
    if "joint_limit" in faults and len(scene["keyframes"]) > 1:
        scene["keyframes"][1]["angles"]["elbow_r"] = 999.0
    if "continuity_snap" in faults and len(scene["keyframes"]) > 2:
        # Legal angle, illegal jump: 0 -> 150deg inside one frame interval is
        # prevented by smoothstep over segment; snap via adjacent keyframes.
        mid = scene["keyframes"][len(scene["keyframes"]) // 2]
        scene["keyframes"].append({"t": round(mid["t"] + 1.0 / fps, 6),
                                    "angles": {"shoulder_r": 150.0}})
        scene["keyframes"].sort(key=lambda k: k["t"])
    schema_errors = validate_scene(scene)
    if schema_errors:
        findings.append(_finding("scene_schema_valid", "; ".join(schema_errors),
                                 ["construction"], correction_text="Fix scene fields."))
    stages["scene"] = {"action": scene["action"],
                       "compound_actions": scene.get("compound_actions"),
                       "duration_s": scene["duration_s"], "fps": fps,
                       "keyframes": len(scene["keyframes"]),
                       "unknown_words": _parse_single(instruction)["unknown_words"]}

    # Identity gate (separate; cannot be rescued by acting)
    observed = _observed_for(profile)
    if "identity_drift" in faults:
        first = sorted(observed["anchors"])[0]
        observed["anchors"][first] = "drifted_value"
    findings += validate_payload("identity", "inputs",
                                 {"profile": profile, "observed": observed})
    id_result = identity.identity_score(profile, observed)
    findings += validate_payload("identity", "outputs", id_result)
    if id_result["identity_gate"] != "pass":
        findings.append(_finding("identity_gate",
            f"anchor match {id_result['anchor_match']}, drift "
            f"{id_result['missing_or_changed']}", ["identity"],
            expected="all anchors match", observed=id_result["anchor_match"],
            correction_text="Restore identity anchors; corrector must not invent them."))
        blocked.append("expression_claim")
    stages["identity"] = id_result

    # Anatomy gate (expression locked until zero errors)
    hands = [anatomy.hand_pose(sty["hand_preset"], "l"),
             anatomy.hand_pose(sty["hand_preset"], "r")]
    if "hidden_hand" in faults:
        hands[0] = anatomy.hand_pose(sty["hand_preset"], "l", visible=False)
    if "merged_fingers" in faults:
        hands[1] = copy.deepcopy(hands[1])
        hands[1]["fingers"]["index"]["joints"][-1] = \
            list(hands[1]["fingers"]["middle"]["joints"][-1])
    costume = dict(profile["costume"])
    if "costume_drift" in faults:
        costume["cardigan_buttons"] = costume.get("cardigan_buttons", 3) + 1
    peak_angles: dict[str, float] = {}
    for kf in scene["keyframes"]:
        for j, d in kf["angles"].items():
            if abs(d) > abs(peak_angles.get(j, 0.0)):
                peak_angles[j] = d
    findings += validate_payload("anatomy", "inputs",
        {"angles": peak_angles, "hands": hands, "costume": costume})
    anatomy_result = anatomy.validate_anatomy(peak_angles, hands, costume)
    findings += validate_payload("anatomy", "outputs", anatomy_result)
    if anatomy_result["anatomy_gate"] != "pass":
        findings.append(_finding("anatomy_gate",
            "; ".join(anatomy_result["errors"][:4]), ["anatomy"],
            expected="0 anatomy errors", observed=anatomy_result["error_count"],
            correction_text="Fix construction/hands before expression."))
        blocked.append("expression_claim")
    stages["anatomy"] = anatomy_result

    # Temporal chart locked before construction sampling
    chart = temporal.timing_chart(scene["action"], scene["duration_s"], fps,
                                  anticipation=sty["anticipation"],
                                  hold=sty["hold"])
    findings += validate_payload("temporal", "outputs", chart)
    stages["temporal"] = chart

    # Physics: hair follow-through + balance + explicit stylised flag
    hair = physics.hair_chain(gravity=ctx["gravity"], wind=ctx["wind"])
    com_x = 0.30 if "unbalanced" in faults else 0.0
    balance = physics.balance_check(com_x)
    proj = physics.projectile(gravity=ctx["gravity"], steps=60,
                              stylised_gravity_scale=sty["stylised_gravity_scale"])
    physics_out = {"mode": proj["mode"],
                   "max_segment_error": hair["max_segment_error"],
                   "balanced": balance["balanced"]}
    findings += validate_payload("physics", "outputs", physics_out)
    if hair["max_segment_error"] > 1e-3:
        findings.append(_finding("physics_hair_constraint",
            f"segment error {hair['max_segment_error']:.2e}", ["physics"]))
    if not balance["balanced"]:
        findings.append(_finding("physics_balance",
            "centre of mass outside support", ["physics"],
            expected="balanced", observed=com_x,
            correction_text=balance["proposed_correction"]))
    stages["physics"] = {**physics_out, "scene_context": scene_context,
                         "gravity": ctx["gravity"], "wind": ctx["wind"]}

    # Construction + evaluation
    frames = sample_keyframes(scene["keyframes"], fps, scene["duration_s"])
    findings += validate_payload("construction", "outputs",
                                 {"frames": frames, "frame_count": len(frames)})
    spacing = temporal.spacing_analysis(frames)
    stages["spacing"] = spacing
    eval_findings = evaluate(scene, frames)
    if "contract_break" in faults:
        eval_findings = [{"requirement": "broken", "status": "pass"}]
    findings += validate_payload("evaluation", "outputs",
        {"findings": eval_findings,
         "passed": sum(1 for f in eval_findings if f.get("status") == "pass"),
         "total": len(eval_findings)})
    # A malformed finding (missing structured keys) is itself a failure:
    required_keys = {"requirement", "expected", "observed", "status",
                     "failure", "affected", "evidence", "proposed_correction"}
    for f in eval_findings:
        if not required_keys <= set(f):
            findings.append(_finding("evaluation_finding_structure",
                f"finding missing keys {sorted(required_keys - set(f))}",
                ["evaluation"], correction_text="Evaluator must emit structured findings."))
    eval_fails = [f for f in eval_findings if f.get("status") == "fail"]
    findings += eval_fails
    stages["evaluation"] = {"passed": len(eval_findings) - len(eval_fails),
                            "total": len(eval_findings),
                            "failed_requirements": [f["requirement"] for f in eval_fails]}

    # Correction only for correctable structural failures; identity/anatomy
    # gate failures are NOT auto-corrected away.
    correctable = {"joint_limits_respected", "motion_continuity"}
    if correct and eval_fails and {f["requirement"] for f in eval_fails} <= correctable \
            and not blocked:
        corr = correction.correct_scene(scene)
        findings += validate_payload("correction", "outputs", corr)
        stages["correction"] = {"log": corr["log"], "passed": corr["passed"],
                                "total": corr["total"]}
        if corr["passed"] == corr["total"]:
            findings = [f for f in findings
                        if f["requirement"] not in correctable]
            scene = corr["scene"]
            frames = sample_keyframes(scene["keyframes"], fps, scene["duration_s"])
            stages["evaluation_after_correction"] = {
                "passed": corr["passed"], "total": corr["total"]}
    elif eval_fails:
        stages["correction"] = {"attempted": False,
            "reason": "failure not safely auto-correctable or gate blocked"}

    # Memory: record only verified pass as permanent; contradictions surfaced
    store = memory_store if memory_store is not None else memory.ControlledMemory()
    passed = not findings
    store.add("episodic", f"scene: {instruction} -> {scene['action']}",
              "OBSERVED", verified=passed)
    if "memory_contradiction" in faults:
        store.add("episodic", f"scene: {instruction} -> opposite_action",
                  "OBSERVED", verified=True)
    contradictions = store.contradictions()
    if contradictions:
        findings.append(_finding("memory_contradiction",
            "contradictory episodic entries surfaced, not averaged",
            ["memory"], observed=len(contradictions),
            correction_text="Owner ruling required; never average."))
        passed = False
    stages["memory"] = {"canon_count": len(store.canon()),
                        "contradictions": contradictions,
                        "recorded_verified": passed}
    stages["frames"] = {"frame_count": len(frames),
                        "first_t": frames[0]["t"], "last_t": frames[-1]["t"]}
    return _result(passed, findings, stages, blocked, instruction,
                   character_id, faults, scene=scene)

def _result(passed, findings, stages, blocked, instruction, character_id,
            faults, scene=None):
    return {"passed": passed, "instruction": instruction,
            "character_id": character_id,
            "injected_faults": list(faults),
            "findings": findings,
            "failed_requirements": sorted({f["requirement"] for f in findings}),
            "blocked_claims": sorted(set(blocked)),
            "stages": stages,
            "scene": scene,
            "evidence_class": "EXPERIMENTAL EVIDENCE (synthetic integration)",
            "bound": "descriptor/skeleton pipeline; no likeness, painted "
                     "anatomy, pro animation or general intelligence claim"}

def cross_module_failure_experiment() -> dict[str, Any]:
    """Clean run must pass; each injected fault must fail at its boundary."""
    clean = run_pipeline("Miss Shy Lady waves shyly then bows")
    rows = {}
    for fault in FAULTS:
        r = run_pipeline("Miss Shy Lady waves shyly then bows", faults=(fault,))
        rows[fault] = {"passed": r["passed"],
                       "failed_requirements": r["failed_requirements"],
                       "blocked_claims": r["blocked_claims"],
                       "detected": not r["passed"]}
    return {"clean_passed": clean["passed"],
            "clean_failed_requirements": clean["failed_requirements"],
            "faults": rows,
            "all_faults_detected": all(v["detected"] for v in rows.values()),
            "evidence_class": "EXPERIMENTAL EVIDENCE (synthetic fault injection)",
            "bound": "faults are planted in structured payloads, not in images"}
