"""Race-5 Part A: schema extension for learned verbs + blended
parallel composition for shared joints.

Protocol docs/RACE5_PROTOCOL.md (Part A sections) sha256
c14ccd35a9a3c0a7dff87f7e81fc5ea27d024796bde3cd57db1450d371f5b480
pre-registered before implementation/scoring; no tuning after.
Old model/planner/evaluate/race-4 code is not edited: schema "1.1"
is an opt-in learned-verb form, "1.0" preset behaviour is unchanged
and the old validator still rejects learned verbs (reported).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import re
import struct
import tempfile
from pathlib import Path

import numpy as np

from ..curves import _angles_at, sample_keyframes
from ..evaluate import evaluate as evaluate_scene
from ..model import validate_scene
from ..planner import ACTIONS, JOINTS, JOINT_LIMITS, parse_instruction
from ..race4.core import (
    ABSTAIN_DISTANCE,
    FRACTIONS,
    classify_vector,
    continuity_metrics,
    known_prototype,
    learn_verbs,
    scene_vector,
    signature_ranges,
    template_scene,
    verb_example,
)
from ..render import export_project
from ..stage3.creative import local_edit

ROOT = Path.home() / "workspace/uai"
PROTOCOL_SHA = (
    "c14ccd35a9a3c0a7dff87f7e81fc5ea27d024796bde3cd57db1450d371f5b480"
)
LEARNED_VERBS = ("dance", "jump", "clap", "spin")
VERB_FORMS = {
    "dance": "dance", "dances": "dance", "dancing": "dance",
    "jump": "jump", "jumps": "jump", "jumping": "jump",
    "clap": "clap", "claps": "clap", "clapping": "clap",
    "spin": "spin", "spins": "spin", "spinning": "spin",
}
# Mirrors planner strong keywords (weak shy/shyly handled by delegation).
PRESET_FORMS = {
    "wave": "wave", "waves": "wave", "waving": "wave",
    "bow": "bow", "bows": "bow", "bowing": "bow",
    "reach": "reach", "reaches": "reach", "reaching": "reach",
    "idle": "idle", "stand": "idle", "stands": "idle",
    "standing": "idle", "wait": "idle", "waits": "idle",
    "waiting": "idle", "hide": "shy_hide", "hides": "shy_hide",
    "hiding": "shy_hide", "shy_hide": "shy_hide",
}
PROVENANCE_FIELDS = frozenset({
    "kind", "verb", "prototype_sha256", "training_seeds",
    "examples_kept", "examples_excluded_unverified", "stored_values",
})
ADMISSION_MIN_KEPT = 15
MOVED_THRESHOLD_DEG = 5.0
BLEND_ARMS = ("ownership", "additive_clamped", "mean", "max_abs")
PRIMARY_ARM = "additive_clamped"
BLEND_INSTRUCTIONS = (
    "wave while bow", "bow while reaching", "hide while wave then bow",
    "reach while hide", "wave while wave", "wave while hide",
    "dance while wave", "clap while bow", "spin while hide then jump",
)
RACE4_INSTRUCTIONS = BLEND_INSTRUCTIONS[:5]


class UnknownVerbError(ValueError):
    """Unknown/ambiguous verb: abstain, never silently default idle."""


def prototype_sha256(vector) -> str:
    vals = [float(v) for v in np.asarray(vector, dtype=float).ravel()]
    if len(vals) != 80:
        raise ValueError(f"prototype must have 80 values, got {len(vals)}")
    return hashlib.sha256(struct.pack("<80d", *vals)).hexdigest()


class LearnedVerbRegistry:
    """Admitted learned verbs with provenance. Admission (protocol
    A1): template passes 7 motion checks AND >=15/20 examples kept."""

    def __init__(self):
        self.entries: dict[str, dict] = {}
        self.rejected: dict[str, dict] = {}

    def register(self, verb, prototype, *, examples_kept,
                 examples_excluded_unverified, template_verified) -> bool:
        proto = np.asarray(prototype, dtype=float).ravel()
        info = {
            "verb": verb,
            "examples_kept": int(examples_kept),
            "examples_excluded_unverified": int(examples_excluded_unverified),
            "template_verified_motion_checks": bool(template_verified),
        }
        if proto.size != 80 or not np.all(np.isfinite(proto)):
            self.rejected[verb] = {**info, "reason": "prototype not 80 finite values"}
            return False
        if not template_verified or examples_kept < ADMISSION_MIN_KEPT:
            self.rejected[verb] = {
                **info,
                "reason": "admission failed: template motion checks or "
                          f"kept < {ADMISSION_MIN_KEPT}/20",
            }
            return False
        self.entries[verb] = {
            **info,
            "prototype": proto,
            "prototype_sha256": prototype_sha256(proto),
            "training_seeds": [2000, 2019],
            "stored_values": 80,
        }
        return True

    def __contains__(self, verb):
        return verb in self.entries

    def provenance(self, verb) -> dict:
        e = self.entries[verb]
        return {
            "kind": "learned_prototype",
            "verb": verb,
            "prototype_sha256": e["prototype_sha256"],
            "training_seeds": list(e["training_seeds"]),
            "examples_kept": e["examples_kept"],
            "examples_excluded_unverified": e["examples_excluded_unverified"],
            "stored_values": e["stored_values"],
        }

    def summary(self) -> dict:
        return {
            verb: {k: v for k, v in e.items() if k != "prototype"}
            for verb, e in self.entries.items()
        }


def build_registry() -> LearnedVerbRegistry:
    """Registry from race-4 learn_verbs() exactly (regression source)."""
    prototypes, info = learn_verbs()
    registry = LearnedVerbRegistry()
    for verb in LEARNED_VERBS:
        registry.register(
            verb, prototypes[verb],
            examples_kept=info[verb]["kept"],
            examples_excluded_unverified=info[verb]["excluded_unverified"],
            template_verified=info[verb]["template_verified_motion_checks"],
        )
    return registry


def learned_scene(verb, registry, *, instruction=None, fps=24,
                  duration_s=2.0) -> dict:
    if verb not in registry:
        raise UnknownVerbError(f"learned verb not in registry: {verb!r}")
    proto = registry.entries[verb]["prototype"].reshape(5, len(JOINTS))
    return {
        "version": "1.1",
        "instruction": instruction or verb,
        "character": {"id": "character",
                      "identity_anchors": ["unspecified_identity_anchor"]},
        "action": verb,
        "duration_s": float(duration_s),
        "fps": int(fps),
        "keyframes": [
            {"t": round(f * duration_s, 6),
             "angles": {j: float(proto[i][k]) for k, j in enumerate(JOINTS)}}
            for i, f in enumerate(FRACTIONS)
        ],
        "constraints": {"joint_limits": {
            j: [lo, hi] for j, (lo, hi) in JOINT_LIMITS.items()}},
        "learned_verb": registry.provenance(verb),
        "matched_keyword": verb,
        "unknown_words": [],
    }


def validate_scene_extended(scene, registry) -> list[str]:
    """Old validation rules, with preset-action enumeration replaced
    by version/action/provenance rules (protocol A1)."""
    if not isinstance(scene, dict):
        return [f"scene must be a dict, got {type(scene).__name__}"]
    errors = [e for e in validate_scene(scene)
              if not e.startswith("action must be one of")]
    version = scene.get("version")
    action = scene.get("action")
    block = scene.get("learned_verb")
    if version == "1.0":
        if action not in ACTIONS:
            errors.append(
                f"version 1.0 action must be a preset {list(ACTIONS)}, "
                f"got {action!r}")
        if block is not None:
            errors.append("version 1.0 scene must not carry learned_verb block")
    elif version == "1.1":
        if action in ACTIONS:
            errors.append(
                f"version 1.1 action must be a registered learned verb, "
                f"got preset {action!r}")
        elif action not in registry:
            errors.append(f"learned verb not in registry: {action!r}")
        if not isinstance(block, dict):
            errors.append("version 1.1 scene requires learned_verb block")
        else:
            if set(block) != PROVENANCE_FIELDS:
                errors.append(
                    f"learned_verb fields must be exactly "
                    f"{sorted(PROVENANCE_FIELDS)}, got {sorted(block)}")
            elif action in registry and block != registry.provenance(action):
                errors.append(
                    "learned_verb provenance does not match registry "
                    f"entry for {action!r}")
    else:
        errors.append(f"version must be '1.0' or '1.1', got {version!r}")
    return errors


def evaluate_extended(scene, frames, registry) -> list[dict]:
    """8-check evaluator; only scene_schema_valid recomputed extended."""
    findings = evaluate_scene(scene, frames)
    errors = validate_scene_extended(scene, registry)
    for finding in findings:
        if finding["requirement"] == "scene_schema_valid":
            finding.update({
                "expected": "no extended validation errors",
                "observed": f"{len(errors)} validation error(s)",
                "status": "pass" if not errors else "fail",
                "failure": "; ".join(errors) or None,
                "evidence": errors,
                "proposed_correction": None if not errors else
                "Fix the listed scene fields and re-validate.",
            })
    return findings


def _resolve_tokens(tokens, registry):
    """Return ('learned'|'preset', name) or raise UnknownVerbError."""
    learned = {VERB_FORMS[t] for t in tokens if t in VERB_FORMS}
    preset = {PRESET_FORMS[t] for t in tokens if t in PRESET_FORMS}
    unregistered = learned - set(registry.entries)
    if unregistered:
        raise UnknownVerbError(
            f"learned verb(s) not in registry: {sorted(unregistered)}")
    if len(learned) > 1:
        raise UnknownVerbError(f"ambiguous learned verbs: {sorted(learned)}")
    if learned and preset:
        raise UnknownVerbError(
            f"mixed learned {sorted(learned)} and preset {sorted(preset)} "
            "without while/then structure")
    if learned:
        return "learned", next(iter(learned))
    if len(preset) > 1:
        raise UnknownVerbError(f"ambiguous preset actions: {sorted(preset)}")
    if preset:
        return "preset", next(iter(preset))
    raise UnknownVerbError(f"no known verb in tokens {tokens}")


def parse_learned_instruction(text, registry, *, fps=24) -> dict:
    """Single-action parse; unknown verb abstains (no idle default)."""
    if not isinstance(text, str) or not text.strip():
        raise UnknownVerbError("instruction text must be non-empty")
    tokens = re.findall(r"[a-z_]+", text.lower())
    if not any(t in VERB_FORMS or t in PRESET_FORMS
               or t in ("shy", "shyly") for t in tokens):
        raise UnknownVerbError(f"unknown verb in instruction: {text!r}")
    if any(t in VERB_FORMS for t in tokens):
        _, verb = _resolve_tokens(tokens, registry)
        return learned_scene(verb, registry, instruction=text, fps=fps)
    return parse_instruction(text, fps=fps)


# ---- A2: blended parallel composition ----

def action_scene(action, registry, *, duration_s=2.0, fps=24) -> dict:
    if action in ACTIONS:
        return parse_instruction(action, duration_s=duration_s, fps=fps)
    return learned_scene(action, registry, fps=fps, duration_s=duration_s)


def moved_joints(action, registry) -> set:
    if action in ACTIONS:
        moved = set()
        for kf in parse_instruction(action)["keyframes"]:
            moved |= set(kf["angles"])
        return moved
    proto = registry.entries[action]["prototype"].reshape(5, len(JOINTS))
    return {j for k, j in enumerate(JOINTS)
            if float(np.max(np.abs(proto[:, k]))) > MOVED_THRESHOLD_DEG}


def parse_blend(text, registry) -> dict:
    parts = re.split(r"\bthen\b|\bafter that\b|\band then\b", text.lower())
    segments = []
    for part in parts:
        actions = []
        for sub in re.split(r"\bwhile\b", part):
            if sub.strip():
                _, name = _resolve_tokens(
                    re.findall(r"[a-z_]+", sub), registry)
                actions.append(name)
        if actions:
            segments.append({"sequential": actions[0],
                             "parallel": actions[1:]})
    if not segments:
        raise UnknownVerbError(f"no action found in {text!r}")
    return {"instruction": text, "segments": segments,
            "actions": [s["sequential"] for s in segments]}


def _combine(values, arm, joint):
    """values: mover angles in action order. Returns (value, exceed)."""
    if arm == "ownership":
        value = values[-1]
    elif arm == "additive_clamped":
        value = sum(values)
    elif arm == "mean":
        value = sum(values) / len(values)
    elif arm == "max_abs":
        value = max(values, key=abs)
    else:
        raise ValueError(f"unknown blend arm {arm!r}")
    lo, hi = JOINT_LIMITS[joint]
    exceed = max(0.0, value - hi, lo - value)
    if arm == "additive_clamped":
        value = min(hi, max(lo, value))
    return value, exceed


def build_blended_scene(text, registry, *, arm=PRIMARY_ARM,
                        segment_s=2.0, fps=24) -> dict:
    if arm not in BLEND_ARMS:
        raise ValueError(f"unknown blend arm {arm!r}")
    plan = parse_blend(text, registry)
    keyframes, shared_log, dedup_log, clamp_log = [], [], [], []
    t0 = 0.0
    for seg_idx, seg in enumerate(plan["segments"]):
        raw = [seg["sequential"]] + list(seg["parallel"])
        actions, duplicates = [], []
        for a in raw:
            (duplicates if a in actions else actions).append(a)
        if duplicates:
            dedup_log.append({"segment": seg_idx, "duplicates_removed": duplicates})
        scenes = [action_scene(a, registry, duration_s=segment_s, fps=fps)
                  for a in actions]
        moved = [moved_joints(a, registry) for a in actions]
        shared = [j for j in JOINTS if sum(j in m for m in moved) > 1]
        shared_log.append({
            "segment": seg_idx, "actions": actions,
            "shared_joints": shared,
            "moved_joints_by_action": {a: sorted(m) for a, m in zip(actions, moved)},
        })
        fractions = sorted({round(kf["t"] / segment_s, 6)
                            for sc in scenes for kf in sc["keyframes"]})
        events, max_exceed = 0, 0.0
        for f in fractions:
            per_action = [_angles_at(sc["keyframes"], f * segment_s)
                          for sc in scenes]
            angles = {}
            for joint in JOINTS:
                movers = [float(per_action[i].get(joint, 0.0))
                          for i in range(len(actions)) if joint in moved[i]]
                if not movers:
                    continue
                if len(movers) == 1:
                    value = movers[0]
                else:
                    value, exceed = _combine(movers, arm, joint)
                    if exceed > 0:
                        events += 1
                        max_exceed = max(max_exceed, exceed)
                if value != 0.0:
                    angles[joint] = value
            keyframes.append({
                "t": round(t0 + f * segment_s, 6), "angles": angles,
                "segment_action": seg["sequential"],
                "parallel_actions": actions[1:]})
        clamp_log.append({"segment": seg_idx,
                          "limit_exceedance_events": events,
                          "clamp_events_applied": events if arm == "additive_clamped" else 0,
                          "max_exceedance_deg": float(max_exceed)})
        t0 += segment_s
    merged = []
    for kf in keyframes:
        if merged and merged[-1]["t"] == kf["t"]:
            merged[-1] = kf
        else:
            merged.append(kf)
    first = plan["actions"][0]
    base = action_scene(first, registry, fps=fps)
    return {**base, "instruction": text, "action": first,
            "compound_actions": plan["actions"], "blend_plan": plan["segments"],
            "blend_arm": arm, "shared_joints_by_segment": shared_log,
            "dedup_log": dedup_log, "clamp_log": clamp_log,
            "duration_s": t0, "keyframes": merged}


def _series(frames, joint):
    return np.array([float(f["angles"].get(joint, 0.0)) for f in frames])


def blend_metrics(scene, registry, *, segment_s=2.0, fps=24) -> dict:
    frames = sample_keyframes(scene["keyframes"], fps, scene["duration_s"])
    findings = evaluate_extended(scene, frames, registry)
    seg0 = [f for f in frames if f["t"] <= segment_s + 1e-9]
    actions = scene["shared_joints_by_segment"][0]["actions"]
    shared = scene["shared_joints_by_segment"][0]["shared_joints"]
    moved = {a: moved_joints(a, registry) for a in actions}
    solos = {}
    for a in actions:
        sc = action_scene(a, registry, duration_s=segment_s, fps=fps)
        solos[a] = sample_keyframes(sc["keyframes"], fps, segment_s)
    pairs, ratios, corrs = {}, [], []
    for a in actions:
        for joint in shared:
            if joint not in moved[a]:
                continue
            solo, blended = _series(solos[a], joint), _series(seg0, joint)
            solo_range = float(solo.max() - solo.min())
            blended_range = float(blended.max() - blended.min())
            ratio = blended_range / solo_range if solo_range > 0 else None
            corr = (float(np.corrcoef(solo, blended)[0, 1])
                    if solo.std() > 0 and blended.std() > 0 else None)
            pairs[f"{a}:{joint}"] = {
                "solo_range_deg": solo_range,
                "blended_range_deg": blended_range,
                "range_ratio": ratio, "correlation": corr}
            if ratio is not None:
                ratios.append(ratio)
            if corr is not None:
                corrs.append(corr)
    nonshared_diffs = []
    for joint in JOINTS:
        owners = [a for a in actions if joint in moved[a]]
        if len(owners) == 1:
            nonshared_diffs.extend(
                np.abs(_series(seg0, joint) - _series(solos[owners[0]], joint)))
    return {
        "evaluation_passed": sum(f["status"] == "pass" for f in findings),
        "evaluation_total": len(findings),
        "evaluation_failures": [f["requirement"] for f in findings
                                if f["status"] != "pass"],
        "max_velocity_deg_s": continuity_metrics(frames)["max_velocity_deg_s"],
        "clamp_events_applied": sum(c["clamp_events_applied"]
                                    for c in scene["clamp_log"]),
        "limit_exceedance_events": sum(c["limit_exceedance_events"]
                                       for c in scene["clamp_log"]),
        "max_exceedance_deg": max(c["max_exceedance_deg"]
                                  for c in scene["clamp_log"]),
        "signature_ranges_segment0": signature_ranges(seg0),
        "shared_joint_pairs": pairs,
        "mean_shared_range_ratio": float(np.mean(ratios)) if ratios else None,
        "mean_shared_correlation": float(np.mean(corrs)) if corrs else None,
        "n_shared_pairs": len(pairs),
        "nonshared_mad_deg": (float(np.mean(nonshared_diffs))
                              if nonshared_diffs else None),
    }


# ---- experiment runner ----

def _tamper_battery(registry) -> dict:
    dance = learned_scene("dance", registry)
    cases = {}
    swim = template_scene("swim")
    cases["swim_never_trained"] = swim
    fly = copy.deepcopy(dance); fly["action"] = "fly"
    fly["learned_verb"]["verb"] = "fly"; cases["arbitrary_verb_fly"] = fly
    v10 = copy.deepcopy(dance); v10["version"] = "1.0"
    cases["learned_at_version_1_0"] = v10
    noblock = copy.deepcopy(dance); del noblock["learned_verb"]
    cases["learned_without_provenance"] = noblock
    wrong = copy.deepcopy(dance)
    wrong["learned_verb"]["prototype_sha256"] = "0" * 64
    cases["wrong_hash"] = wrong
    other = copy.deepcopy(dance)
    other["learned_verb"]["prototype_sha256"] = \
        registry.entries["jump"]["prototype_sha256"]
    cases["other_verbs_hash"] = other
    extra = copy.deepcopy(dance); extra["learned_verb"]["extra"] = 1
    cases["extra_provenance_field"] = extra
    missing = copy.deepcopy(dance); del missing["learned_verb"]["stored_values"]
    cases["missing_provenance_field"] = missing
    preset11 = parse_instruction("wave"); preset11["version"] = "1.1"
    cases["preset_at_version_1_1"] = preset11
    preset_block = parse_instruction("wave")
    preset_block["learned_verb"] = registry.provenance("dance")
    cases["preset_carrying_learned_block"] = preset_block
    nonfinite = copy.deepcopy(dance)
    nonfinite["keyframes"][1]["angles"]["spine"] = math.inf
    cases["nonfinite_angle"] = nonfinite
    return {name: {"rejected": bool(validate_scene_extended(sc, registry)),
                   "errors": validate_scene_extended(sc, registry)}
            for name, sc in cases.items()}


def run_experiment(out_path) -> dict:
    registry = build_registry()
    results = {
        "part": "race5-A schema extension + blending",
        "protocol": "docs/RACE5_PROTOCOL.md Part A sections",
        "protocol_sha256_at_registration": PROTOCOL_SHA,
        "protocol_file_sha256_now": hashlib.sha256(
            (ROOT / "docs/RACE5_PROTOCOL.md").read_bytes()).hexdigest(),
        "stored_parameters_learned": 4 * 5 * 16,
        "blend_learned_parameters": 0, "imported_parameters": 0,
        "deviations": [],
    }

    # A1
    learned, preset_regression = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        for verb in LEARNED_VERBS:
            scene = learned_scene(verb, registry)
            frames = sample_keyframes(scene["keyframes"], 24, 2.0)
            findings = evaluate_extended(scene, frames, registry)
            p = export_project(scene, frames, Path(tmp) / f"learned_{verb}.json")
            reloaded = json.loads(Path(p).read_text())
            learned[verb] = {
                "extended_validation_errors": validate_scene_extended(scene, registry),
                "old_validation_errors": validate_scene(scene),
                "evaluation_passed": sum(f["status"] == "pass" for f in findings),
                "evaluation_total": len(findings),
                "reload_scene_equal": reloaded["scene"] == scene,
            }
        for action in ACTIONS:
            scene = parse_instruction(action)
            frames = sample_keyframes(scene["keyframes"], 24, scene["duration_s"])
            findings = evaluate_extended(scene, frames, registry)
            preset_regression[action] = {
                "old_valid": not validate_scene(scene),
                "extended_valid": not validate_scene_extended(scene, registry),
                "evaluation_passed": sum(f["status"] == "pass" for f in findings),
                "evaluation_total": len(findings),
            }
    tamper = _tamper_battery(registry)

    # race-4 regression: classification + abstention (exact expected)
    all_protos = {v: registry.entries[v]["prototype"] for v in LEARNED_VERBS}
    for action in ACTIONS:
        all_protos[action] = known_prototype(action)
    correct = total = 0
    per_verb = {}
    for verb in LEARNED_VERBS:
        c = sum(classify_vector(scene_vector(verb_example(verb, s)),
                                all_protos)[0] == verb
                for s in range(3000, 3020))
        per_verb[verb] = {"correct": int(c), "held_out": 20}
        correct += c; total += 20
    abstained, nearest = 0, []
    for s in range(4000, 4020):
        best, dists = classify_vector(scene_vector(verb_example("swim", s)),
                                      all_protos)
        nearest.append({"nearest": best, "distance": dists[best]})
        abstained += int(dists[best] > ABSTAIN_DISTANCE)

    planner_cases = {}
    for text in ("she dances", "jumping", "claps", "spin", "she waves",
                 "she swims", "hello", "dance wave"):
        try:
            planner_cases[text] = {"action":
                                   parse_learned_instruction(text, registry)["action"]}
        except UnknownVerbError as exc:
            planner_cases[text] = {"abstained": True, "error": str(exc)}

    results["a1_schema_extension"] = {
        "registry": registry.summary(), "registry_rejected": registry.rejected,
        "learned_scenes": learned, "preset_regression": preset_regression,
        "tamper_battery": tamper,
        "race4_regression_classification": {
            "per_verb": per_verb, "correct": int(correct), "total": total},
        "race4_regression_swim_abstention": {
            "abstained": int(abstained), "examples": 20,
            "threshold_distance": ABSTAIN_DISTANCE,
            "nearest_distance_min": min(n["distance"] for n in nearest),
            "nearest_distance_max": max(n["distance"] for n in nearest)},
        "planner_cases": planner_cases,
        "bound": "opt-in schema 1.1; old validator still rejects learned "
                 "verbs; provenance attests origin, not immutability; "
                 "synthetic templates, not language understanding",
    }

    # A2
    blend = {}
    with tempfile.TemporaryDirectory() as tmp:
        for text in BLEND_INSTRUCTIONS:
            blend[text] = {}
            for arm in BLEND_ARMS:
                scene = build_blended_scene(text, registry, arm=arm)
                entry = blend_metrics(scene, registry)
                entry["blend_plan"] = scene["blend_plan"]
                entry["shared_joints_by_segment"] = scene["shared_joints_by_segment"]
                entry["dedup_log"] = scene["dedup_log"]
                if len(scene["blend_plan"]) > 1:
                    frames = sample_keyframes(scene["keyframes"], 24,
                                              scene["duration_s"])
                    p = export_project(scene, frames, Path(tmp) / "blend.json")
                    entry["reload_scene_equal"] = \
                        json.loads(Path(p).read_text())["scene"] == scene
                    edited = local_edit(scene, 0, "idle")
                    outside = lambda sc: [kf for kf in sc["keyframes"]
                                          if not (0 < kf["t"] < 2.0)]
                    entry["local_edit_outside_bit_identical"] = \
                        outside(scene) == outside(edited)
                blend[text][arm] = entry
    def arm_mean(arm, key, instructions):
        vals = [blend[t][arm][key] for t in instructions
                if blend[t][arm][key] is not None]
        return float(np.mean(vals)) if vals else None
    summary = {arm: {
        "mean_shared_range_ratio_race4_five": arm_mean(
            arm, "mean_shared_range_ratio", RACE4_INSTRUCTIONS),
        "mean_shared_correlation_race4_five": arm_mean(
            arm, "mean_shared_correlation", RACE4_INSTRUCTIONS),
        "mean_shared_range_ratio_all_nine": arm_mean(
            arm, "mean_shared_range_ratio", BLEND_INSTRUCTIONS),
        "mean_shared_correlation_all_nine": arm_mean(
            arm, "mean_shared_correlation", BLEND_INSTRUCTIONS),
        "evaluation_8of8_count": sum(
            blend[t][arm]["evaluation_passed"] == 8 for t in BLEND_INSTRUCTIONS),
        "total_clamp_events_applied": sum(
            blend[t][arm]["clamp_events_applied"] for t in BLEND_INSTRUCTIONS),
        "total_limit_exceedance_events": sum(
            blend[t][arm]["limit_exceedance_events"] for t in BLEND_INSTRUCTIONS),
    } for arm in BLEND_ARMS}
    results["a2_blending"] = {
        "primary_arm": PRIMARY_ARM, "instructions": blend,
        "arm_summary": summary,
        "bound": "angle-signature preservation only; clamp distortion "
                 "and small-contributor range-ratio inflation are "
                 "measured costs; compound scenes whose first action "
                 "is preset carry learned parallel actions in "
                 "blend_plan metadata, not a top-level provenance block",
    }

    results["bars"] = {
        "a1_learned_8of8_all": all(
            v["evaluation_passed"] == 8 for v in learned.values()),
        "a1_old_validator_rejects_all_learned": all(
            bool(v["old_validation_errors"]) for v in learned.values()),
        "a1_tamper_all_rejected": all(v["rejected"] for v in tamper.values()),
        "a1_preset_regression_all": all(
            v["old_valid"] and v["extended_valid"]
            and v["evaluation_passed"] == 8
            for v in preset_regression.values()),
        "a1_classification_80of80": correct == 80,
        "a1_swim_abstain_20of20": abstained == 20,
        "a1_reload_all_equal": all(v["reload_scene_equal"]
                                   for v in learned.values()),
        "a2_additive_8of8_all_nine":
            summary[PRIMARY_ARM]["evaluation_8of8_count"] == 9,
        "a2_additive_range_ratio_beats_ownership_race4_five":
            summary[PRIMARY_ARM]["mean_shared_range_ratio_race4_five"]
            > summary["ownership"]["mean_shared_range_ratio_race4_five"],
        "a2_additive_correlation_beats_ownership_race4_five":
            summary[PRIMARY_ARM]["mean_shared_correlation_race4_five"]
            > summary["ownership"]["mean_shared_correlation_race4_five"],
        "a2_clamp_expected_wave_hide": blend["wave while hide"][PRIMARY_ARM]["clamp_events_applied"] > 0,
        "a2_clamp_expected_dance_wave": blend["dance while wave"][PRIMARY_ARM]["clamp_events_applied"] > 0,
        "a2_no_exceedance_other_arms": all(
            summary[a]["total_limit_exceedance_events"] == 0
            for a in BLEND_ARMS if a != PRIMARY_ARM),
        "a2_wave_wave_equals_solo_all_arms": all(
            blend["wave while wave"][a]["signature_ranges_segment0"]
            == blend["wave while wave"][PRIMARY_ARM]["signature_ranges_segment0"]
            and blend["wave while wave"][a]["signature_ranges_segment0"]["shoulder_r"] == 150.0
            for a in BLEND_ARMS),
    }
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(
        ROOT / "examples/race5/schema_blend.json"))
    args = parser.parse_args()
    results = run_experiment(args.out)
    print(json.dumps({"bars": results["bars"],
                      "arm_summary": results["a2_blending"]["arm_summary"]},
                     indent=2))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
