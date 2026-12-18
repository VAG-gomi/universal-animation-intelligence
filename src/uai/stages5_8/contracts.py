"""Stage 5 module contracts (IMPLEMENTATION).

Every cross-module payload is checked at the boundary against a declared
contract: required fields, JSON-ish types, version. A mismatch is a structured
finding, never a silent coercion. This is the integration law that earlier
stages lacked: modules may not invent each other's inputs.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

CONTRACT_VERSION = "1.0"
_TYPES = {"str": str, "int": int, "float": (int, float), "bool": bool,
          "list": list, "dict": dict, "number": (int, float)}

@dataclass(frozen=True)
class ModuleContract:
    module: str
    purpose: str
    inputs: dict[str, str]      # field -> type name
    outputs: dict[str, str]
    failure_conditions: tuple[str, ...]
    update_permission: str = "none (deterministic; no parameter update)"
    version: str = CONTRACT_VERSION
    def to_dict(self) -> dict[str, Any]:
        return {"module": self.module, "purpose": self.purpose,
                "inputs": dict(self.inputs), "outputs": dict(self.outputs),
                "failure_conditions": list(self.failure_conditions),
                "update_permission": self.update_permission,
                "version": self.version}

CONTRACTS: dict[str, ModuleContract] = {c.module: c for c in [
    ModuleContract("creative", "instruction -> compound plan + capacitor plan",
        {"instruction": "str", "self_id": "str", "charge": "int"},
        {"segments": "list", "actions": "list", "capacitor": "dict"},
        ("unknown self_id", "charge outside 0-5", "no action segment")),
    ModuleContract("identity", "descriptor identity separate from pose",
        {"profile": "dict", "observed": "dict"},
        {"anchor_match": "str", "score": "float", "identity_gate": "str"},
        ("anchor mismatch", "proportion drift >0.02", "costume drift")),
    ModuleContract("anatomy", "countable construction/hand gate before expression",
        {"angles": "dict", "hands": "list", "costume": "dict"},
        {"errors": "list", "error_count": "int", "anatomy_gate": "str",
         "expression_unlocked": "bool"},
        ("hidden hand", "merged/elongated fingers", "joint outside limits",
         "costume drift", "not exactly two hands")),
    ModuleContract("temporal", "frame-locked timing chart + spacing analysis",
        {"action": "str", "duration_s": "number", "fps": "int"},
        {"total_frames": "int", "beats": "list", "locked_before_drawing": "bool"},
        ("non-positive duration/fps", "snap delta >30deg")),
    ModuleContract("physics", "physical vs explicitly stylised behaviour",
        {"gravity": "number", "wind": "number", "stylised_gravity_scale": "number"},
        {"mode": "str", "max_segment_error": "float", "balanced": "bool"},
        ("unbalanced centre of mass", "hair segment error >1e-3",
         "stylised mode passed off as physical")),
    ModuleContract("memory", "controlled provenance-labelled memory",
        {"kind": "str", "content": "str", "label": "str"},
        {"canon_count": "int", "contradictions": "list"},
        ("INFERRED promoted to canon", "contradiction averaged away")),
    ModuleContract("executive", "routing/cache; screening never a pass claim",
        {"task": "str", "budget": "int"},
        {"modules": "list", "skipped_by_budget": "list"},
        ("unknown task", "coarse pass reported as full pass")),
    ModuleContract("construction", "scene -> sampled frames (editable project)",
        {"scene": "dict"},
        {"frames": "list", "frame_count": "int"},
        ("invalid scene schema", "non-monotonic keyframes")),
    ModuleContract("evaluation", "structured findings, independent of builder",
        {"scene": "dict", "frames": "list"},
        {"findings": "list", "passed": "int", "total": "int"},
        ("any requirement fail", "evaluator approves own planted error")),
    ModuleContract("perception", "image -> imported pose landmarks + bounded anatomy evaluation; identity never established by pose",
        {"image_path": "str", "model_path": "str"},
        {"pose_detected": "bool", "landmark_count": "int",
         "anatomy_gate": "str", "identity_gate": "str",
         "passed": "int", "total": "int"},
        ("no pose detected", "landmark count != 33",
         "core visibility <0.5", "implausible segment ratio/symmetry",
         "identity claimed from pose"),
        update_permission="none (imported frozen model; no UAI training)"),
    ModuleContract("correction", "bounded local revision; refuses invention",
        {"scene": "dict", "max_iter": "int"},
        {"scene": "dict", "log": "list", "passed": "int", "total": "int"},
        ("identity anchors missing (refuse)", "uncorrectable requirement")),
]}

def _type_ok(value: Any, type_name: str) -> bool:
    expected = _TYPES[type_name]
    if isinstance(value, bool) and type_name != "bool":
        return False
    return isinstance(value, expected)

def validate_payload(module: str, direction: str,
                     payload: Any) -> list[dict[str, Any]]:
    """Return structured contract findings (empty = contract satisfied)."""
    if module not in CONTRACTS:
        return [{"requirement": "contract_known_module", "status": "fail",
                 "failure": f"unknown module {module!r}", "affected": [module],
                 "expected": sorted(CONTRACTS), "observed": module,
                 "evidence": None,
                 "proposed_correction": "Register a contract before integrating."}]
    contract = CONTRACTS[module]
    spec = contract.inputs if direction == "inputs" else contract.outputs
    findings = []
    if not isinstance(payload, dict):
        return [{"requirement": f"contract_{module}_{direction}", "status": "fail",
                 "failure": "payload is not a dict", "affected": [module],
                 "expected": "dict", "observed": type(payload).__name__,
                 "evidence": None,
                 "proposed_correction": "Producer must emit the contracted dict."}]
    for field_name, type_name in spec.items():
        if field_name not in payload:
            findings.append({
                "requirement": f"contract_{module}_{direction}.{field_name}",
                "status": "fail", "failure": "missing required field",
                "affected": [module], "expected": type_name, "observed": None,
                "evidence": {"present_fields": sorted(payload)},
                "proposed_correction": f"Producer of {module} must supply {field_name}."})
        elif not _type_ok(payload[field_name], type_name):
            findings.append({
                "requirement": f"contract_{module}_{direction}.{field_name}",
                "status": "fail", "failure": "field type mismatch",
                "affected": [module], "expected": type_name,
                "observed": type(payload[field_name]).__name__,
                "evidence": {"value_repr": repr(payload[field_name])[:80]},
                "proposed_correction": f"Supply {field_name} as {type_name}; no coercion."})
    return findings

def contract_registry() -> dict[str, Any]:
    return {"version": CONTRACT_VERSION,
            "modules": {name: c.to_dict() for name, c in sorted(CONTRACTS.items())},
            "evidence_class": "IMPLEMENTATION"}
