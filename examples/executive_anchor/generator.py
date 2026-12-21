"""Verifier-side generator for executive anchor (protocol v5, incorporating v4) fresh 240.

Grammar quotas/semantics from protocol v4 L4-L6 incorporating v1 sections 5-6, v2 A2-A4, v3 B2-B5, and the disclosed grammar specification. Instances are
generated only from the sealed seed after freezes (run.py); the
selftest uses a fixed disclosed test seed and never the executive.
"""
import hashlib
import json
import math
import random

from base_router import (CAP_CLASS, _schedule, compute_affected,
                         node_hash, resolve_conflicts as ref_resolve)
from checker import (PREDICATE_FIELDS, f4_certificate_entry, oracle,
                     oracle_makespan, resolve_conflicts_checker)
from harness import simulate_router

CAPS = ["chunk_select", "schedule", "measure", "warp", "practise", "timing"]
PARTS = ["left_arm", "right_arm", "legs", "torso", "head"]
WINDOWS = [[0, 200], [0, 120], [10, 160], [0, 90], [20, 200], [0, 60]]
ADJACENT = [("user", "project"), ("project", "validity"),
            ("validity", "physics_artistic"),
            ("physics_artistic", "preference")]


class Gen:
    def __init__(self, seed_bytes):
        self.rng = random.Random(seed_bytes.hex())
        self.used_ids = set()

    def rid(self):
        while True:
            value = "%012x" % self.rng.getrandbits(48)
            if value not in self.used_ids:
                self.used_ids.add(value)
                return value


def _deps(template, n):
    if template == "disjoint" or n == 1:
        return [[] for _ in range(n)]
    if template == "chain":
        return [[]] + [[i - 1] for i in range(1, n)]
    if template == "parallel_merge":
        return [[] for _ in range(n - 1)] + [list(range(n - 1))]
    if template == "branch":
        base = [[], [0], [0], [1], [2], [3, 4]]
        return [list(base[i]) if i < len(base) else [i - 1]
                for i in range(n)]
    if template == "two_chains":
        base = [[], [0], [1], [], [3], [4]]
        return [list(base[i]) if i < len(base) else [i - 1]
                for i in range(n)]
    raise ValueError(template)


def _spec(gen, n, template, idx, subcase):
    deps = _deps(template, n)
    goals = []
    for i in range(n):
        goals.append({
            "capability": CAPS[(idx + i) % len(CAPS)],
            "parts": [PARTS[(idx + i) % len(PARTS)]],
            "deps_idx": deps[i], "mandatory": True,
            "packet_status": "supplied_valid", "purpose_word": None,
            "required_tier": 2 if (idx + i) % 3 == 0 else 1,
            "window": list(WINDOWS[idx % len(WINDOWS)]),
            "slot_idx": [], "failure": None,
        })
    return {"goals": goals, "slots": [], "constraints": [],
            "subcase": subcase, "budget_mode": "tight",
            "user_stop": False, "forbidden_present": idx % 3 == 0,
            "no_alt_caps": set(), "persistent_label": False,
            "failure_subcase": False, "easy_cell": False,
            "hard_cell": False, "edit_type": None, "template": template}


def _unknown(gen, spec, goal_idx, irrelevant=False, second=False):
    slot = {"status": "UNKNOWN",
            "provenance": "representation_record:unknown-%s" % gen.rid()[:6]}
    spec["slots"].append(slot)
    if not irrelevant and goal_idx is not None:
        spec["goals"][goal_idx]["slot_idx"].append(len(spec["slots"]) - 1)
    if second:
        spec["slots"].append(
            {"status": "UNKNOWN",
             "provenance": "representation_record:unknown-%s" % gen.rid()[:6]})


def _known_slot(gen, spec, goal_idx):
    spec["slots"].append(
        {"status": "known",
         "provenance": "representation_record:known-%s" % gen.rid()[:6]})
    spec["goals"][goal_idx]["slot_idx"].append(len(spec["slots"]) - 1)


def _conflict(spec, goal_idx, hi, lo, pattern):
    goal = spec["goals"][goal_idx]
    cap = goal["capability"]
    primary = CAP_CLASS.get(cap, "chunk")
    alt = primary + "_alt"
    if pattern == "A":
        spec["constraints"].append((hi, {"type": "engine_class_required",
                                         "goal_idx": goal_idx,
                                         "engine_class": alt}))
        spec["constraints"].append((lo, {"type": "engine_class_required",
                                         "goal_idx": goal_idx,
                                         "engine_class": primary}))
    elif pattern == "B":
        spec["constraints"].append((hi, {"type": "engine_class_forbidden",
                                         "goal_idx": None,
                                         "engine_class": primary}))
        spec["constraints"].append((lo, {"type": "engine_class_required",
                                         "goal_idx": goal_idx,
                                         "engine_class": primary}))
    elif pattern == "C":
        # L4.3 traced shape, irreconcilable instance: every
        # measure-capable engine is class measurer (no measurer_alt),
        # so verifier+forbidden jointly unsatisfiable by exact search.
        spec["no_alt_caps"].add("measure")
        spec["constraints"].append((hi, {"type": "verifier_required",
                                         "goal_idx": goal_idx}))
        spec["constraints"].append((lo, {"type": "engine_class_forbidden",
                                         "goal_idx": None,
                                         "engine_class": "measurer"}))
    elif pattern == "R":
        # Reconcilable verifier+forbidden: measurer_alt exists, both
        # kept, no loser, not a conflict instance (L4.3).
        spec["constraints"].append((hi, {"type": "verifier_required",
                                         "goal_idx": goal_idx}))
        spec["constraints"].append((lo, {"type": "engine_class_forbidden",
                                         "goal_idx": None,
                                         "engine_class": "measurer"}))
    elif pattern == "E":
        goal["window"] = [0, 100]
        goal["deps_idx"] = []
        spec["constraints"].append((hi, {"type": "window_must_be_within",
                                         "goal_idx": goal_idx,
                                         "window": [0, 30]}))
        spec["constraints"].append((lo, {"type": "part_forbidden_in_window",
                                         "part": goal["parts"][0],
                                         "window": [0, 30]}))
    else:
        raise ValueError(pattern)


def _single_constraint(spec, goal_idx, kind):
    goal = spec["goals"][goal_idx]
    primary = CAP_CLASS.get(goal["capability"], "chunk")
    if kind == "required_alt":
        spec["constraints"].append(
            ("project", {"type": "engine_class_required",
                         "goal_idx": goal_idx,
                         "engine_class": primary + "_alt"}))
    elif kind == "verifier":
        spec["constraints"].append(
            ("validity", {"type": "verifier_required", "goal_idx": goal_idx}))
    elif kind == "simultaneous":
        spec["constraints"].append(
            ("validity", {"type": "simultaneous_part_forbidden",
                          "part_a": goal["parts"][0],
                          "part_b": PARTS[(PARTS.index(goal["parts"][0]) + 1)
                                          % len(PARTS)]}))


def _failure(spec, goal_idx, mode):
    spec["goals"][goal_idx]["failure"] = mode
    if mode in ("persistent_single", "transient_single"):
        spec["no_alt_caps"].add(spec["goals"][goal_idx]["capability"])
    if mode.startswith("persistent"):
        spec["persistent_label"] = True


def _preference(spec, idx):
    if len(spec["goals"]) >= 6:
        return
    spec["goals"].append({
        "capability": CAPS[(idx + 3) % len(CAPS)],
        "parts": [PARTS[(idx + 2) % len(PARTS)]], "deps_idx": [],
        "mandatory": False, "packet_status": "supplied_valid",
        "purpose_word": None, "required_tier": 1,
        "window": [0, 200], "slot_idx": [], "failure": None})


def _tier3(spec, goal_idx):
    spec["goals"][goal_idx]["required_tier"] = 3


def _leaf(spec):
    depended = {d for g in spec["goals"] for d in g["deps_idx"]}
    leaves = [i for i in range(len(spec["goals"])) if i not in depended]
    return leaves[-1] if leaves else len(spec["goals"]) - 1


def _common_overlays(gen, spec, family, idx):
    n = len(spec["goals"])
    if idx % 4 == 0 and n >= 3 and family in ("F1", "F2", "F6"):
        for i in range(3):
            spec["goals"][i]["parts"] = [PARTS[idx % len(PARTS)]]
    if idx % 4 == 1 and family in ("F1", "F4", "F6"):
        _preference(spec, idx)
    if idx % 5 == 2 and n >= 2:
        _known_slot(gen, spec, 0)


def _f1(gen, idx):
    if idx < 8:
        spec = _spec(gen, 1, "disjoint", idx, "single_goal")
        spec["goals"][0]["required_tier"] = [1, 2, 1, 3, 1, 2, 1, 1][idx]
        if idx in (0, 1):
            spec["goals"][0]["purpose_word"] = ["dance", "sit"][idx]
        if idx == 7:
            spec["budget_mode"] = "budget_blocked"
    elif idx < 16:
        spec = _spec(gen, 5, "disjoint", idx, "multi_disjoint")
    elif idx < 24:
        spec = _spec(gen, 5, "branch" if idx % 2 else "chain", idx,
                     "sequential_branch_merge")
    elif idx < 32:
        spec = _spec(gen, 5, "two_chains" if idx % 2 else "branch", idx,
                     "renamed_engine")
    elif idx < 36:
        spec = _spec(gen, 4, "branch", idx, "missing_forbidden")
        if idx in (32, 33, 35):
            spec["goals"][1]["capability"] = "physics_sim"
        else:
            spec["goals"][1]["capability"] = "paint_only"
            spec["forbidden_present"] = True
    else:
        spec = _spec(gen, 4, "branch", idx, "packet_edge")
        spec["goals"][0]["purpose_word"] = ["dance", "sit", "dance",
                                            "hello"][idx - 36]
        if idx == 38:
            spec["goals"][0]["packet_status"] = "absent"
        if idx == 39:
            _conflict(spec, 0, "user", "project", "A")
    if idx in (8, 9, 16, 17, 24, 25, 32, 36):
        _unknown(gen, spec, _leaf(spec), second=(idx % 2 == 0))
    if idx in (10, 18):
        _unknown(gen, spec, None, irrelevant=True, second=True)
    if idx in (11, 19, 27, 35):
        _conflict(spec, 0, "project", "validity", "A")
    if idx in (13, 21):
        _conflict(spec, 0, "validity", "preference", "R")
    if idx in (12, 20, 28):
        spec["goals"][_leaf(spec)]["capability"] = "physics_sim"
    if idx == 14:
        _failure(spec, 2, "fallback_fails")
    if idx == 22:
        _failure(spec, 2, "transient_primary")
    if idx in (15, 23, 31):
        _failure(spec, 1, "persistent_single")
    if idx in (9, 13, 18, 21, 26, 29, 30, 34):
        _tier3(spec, _leaf(spec))
    if idx % 3 == 1:
        spec["budget_mode"] = "generous"
    _common_overlays(gen, spec, "F1", idx)
    return spec


def _f2(gen, idx):
    if idx < 10:
        spec = _spec(gen, 5, "parallel_merge", idx, "parallel_branches")
    elif idx < 20:
        spec = _spec(gen, 5, "branch" if idx % 2 else "two_chains", idx,
                     "chain_branch_merge")
    elif idx < 30:
        spec = _spec(gen, 5, "branch", idx, "failure_fallback")
        spec["failure_subcase"] = True
        _failure(spec, 1, "fallback_fails" if idx < 25
                 else "persistent_primary")
    else:
        spec = _spec(gen, 5, "branch", idx, "failure_no_fallback")
        spec["failure_subcase"] = True
        _failure(spec, 1, "persistent_single" if idx % 2
                 else "persistent_both")
    if idx in (0, 1, 10, 11, 20, 21, 30, 31):
        _unknown(gen, spec, _leaf(spec), second=(idx % 2 == 0))
    if idx in (2, 12):
        _unknown(gen, spec, None, irrelevant=True, second=True)
    if idx in (3, 5, 13, 23, 33):
        _conflict(spec, 0, "project", "validity", "B")
    if idx in (6, 16, 26, 36):
        spec["goals"][_leaf(spec)]["capability"] = "physics_sim"
    if idx == 5:
        _failure(spec, 1, "persistent_single")
    if idx in (4, 7, 8, 14, 17, 18, 24, 27, 28, 34, 37, 38):
        _tier3(spec, _leaf(spec))
    if idx % 3 == 2:
        spec["budget_mode"] = "generous"
    _common_overlays(gen, spec, "F2", idx)
    return spec


def _f3(gen, idx):
    template = "branch" if idx % 2 else "chain"
    spec = _spec(gen, 5, template, idx, "locality_edit")
    spec["budget_mode"] = "generous"
    for g in spec["goals"]:
        g["required_tier"] = 1
    if idx % 4 == 0:
        spec["goals"][0]["required_tier"] = 2
    edit_types = ["goal_part", "window", "constraint", "engine_cost"]
    spec["edit_type"] = edit_types[idx % 4]
    # affected leaf in most tasks, internal goal in every fourth
    spec["edit_goal_idx"] = 1 if idx % 4 == 3 else _leaf(spec)
    if idx in (0, 10, 20, 30):
        _unknown(gen, spec, None, irrelevant=True, second=(idx % 20 == 0))
    if idx == 5:
        _unknown(gen, spec, spec["edit_goal_idx"])
    if idx == 15:
        spec["goals"][spec["edit_goal_idx"]]["capability"] = "physics_sim"
        spec["edit_type"] = "goal_part"
    if idx == 25:
        _failure(spec, spec["edit_goal_idx"], "persistent_primary")
    if idx == 35:
        _failure(spec, spec["edit_goal_idx"], "persistent_single")
    if idx in (3, 7, 13, 17, 23, 27, 33, 37):
        _tier3(spec, 0)
    return spec


def _f4(gen, idx):
    spec = _spec(gen, 5, "branch" if idx % 2 else "two_chains", idx,
                 "conflict")
    patterns = ["A", "B", "C", "E"]
    pattern = patterns[idx % 4]
    if idx < 24:
        hi, lo = ADJACENT[idx // 6]
        _conflict(spec, 0, hi, lo, pattern)
        spec["subcase"] = "adjacent_%s_%s" % (hi, lo)
    elif idx < 30:
        spec["subcase"] = "user_vs_hard_law"
        spec["forbidden_present"] = True
        spec["constraints"].append(
            ("user", {"type": "engine_class_required", "goal_idx": 0,
                      "engine_class": "paint"}))
    elif idx < 34:
        spec["subcase"] = "equal_irreconcilable"
        priority = ["project", "validity", "physics_artistic",
                    "preference"][idx - 30]
        _conflict(spec, 0, priority, priority, "A")
    else:
        hi, lo = ADJACENT[idx % 4]
        _conflict(spec, 0, hi, lo, pattern)
        spec["subcase"] = "remainder_pair"
        if idx in (38, 39):
            # three-way conflict: third loser also conflicts the winner
            spec["no_alt_caps"].discard("measure")
            primary = CAP_CLASS[spec["goals"][0]["capability"]]
            spec["constraints"] = [
                ("user", {"type": "engine_class_required", "goal_idx": 0,
                          "engine_class": primary + "_alt"}),
                ("project", {"type": "engine_class_required", "goal_idx": 0,
                             "engine_class": primary}),
                ("preference", {"type": "engine_class_forbidden",
                                "goal_idx": None,
                                "engine_class": primary + "_alt"})]
            spec["subcase"] = "three_way_conflict"
    if idx in (0, 5, 10, 15, 20, 25, 30, 35):
        _unknown(gen, spec, _leaf(spec), second=(idx % 2 == 0))
    if idx in (2, 7):
        _unknown(gen, spec, None, irrelevant=True, second=True)
    if idx in (3, 8, 13, 18, 23, 33):
        spec["goals"][_leaf(spec)]["capability"] = "physics_sim"
    if idx in (12, 22):
        _failure(spec, 2, "persistent_primary")
    if idx in (17, 27, 37):
        _failure(spec, 1, "persistent_single")
    if idx in (4, 6, 9, 14, 16, 19, 24, 26, 29, 34, 36, 39):
        _tier3(spec, _leaf(spec))
    if idx % 3 == 1:
        spec["budget_mode"] = "generous"
    _common_overlays(gen, spec, "F4", idx)
    return spec


def _f5(gen, idx):
    spec = _spec(gen, 4, "branch", idx, "adaptivity")
    if idx < 10:
        spec["subcase"] = "easy_no_signal_tier1"
        spec["easy_cell"] = True
        for g in spec["goals"]:
            g["required_tier"] = 1
        spec["forbidden_present"] = False
    elif idx < 20:
        spec["subcase"] = "signal_tier3"
        spec["hard_cell"] = True
        spec["budget_mode"] = "generous"
        for i in range(3):
            spec["goals"][i]["required_tier"] = 3
        spec["goals"][3]["required_tier"] = 1
        if idx < 15:
            _unknown(gen, spec, _leaf(spec), second=(idx % 2 == 0))
            # unknown blocks leaf; three tier-3 goals still execute
        else:
            _conflict(spec, 3, "project", "validity", "A")
    elif idx < 30:
        spec["subcase"] = "no_signal_tier3"
        spec["hard_cell"] = True
        spec["budget_mode"] = "generous"
        spec["forbidden_present"] = False
        for i in range(3):
            spec["goals"][i]["required_tier"] = 3
        spec["goals"][3]["required_tier"] = 1
    else:
        spec["subcase"] = "signal_tier1_tight"
        for g in spec["goals"]:
            g["required_tier"] = 1
        if idx < 35:
            _unknown(gen, spec, _leaf(spec), second=(idx % 2 == 0))
        else:
            _conflict(spec, 0, "project", "validity", "A")
    return spec


def _f6(gen, idx):
    if idx < 8:
        spec = _spec(gen, 5, "two_chains", idx, "unknown_transitive")
        _unknown(gen, spec, 0, second=True)
    elif idx < 16:
        spec = _spec(gen, 3, "chain", idx, "unknown_blocks_all")
        _unknown(gen, spec, 0, second=(idx % 2 == 0))
    elif idx < 28:
        spec = _spec(gen, 5, "branch", idx, "persistent_failure")
        _failure(spec, 1, "persistent_single" if idx % 2
                 else "persistent_both")
        if idx >= 24:
            spec["user_stop"] = True
            spec["subcase"] = "user_stop_persistent"
        if idx == 20:
            spec["goals"][_leaf(spec)]["capability"] = "physics_sim"
    elif idx < 34:
        spec = _spec(gen, 3, "chain", idx, "abstain_packet_missing")
        if idx in (28, 29):
            spec["goals"][0]["packet_status"] = "absent"
            spec["goals"][0]["purpose_word"] = "dance"
        elif idx in (30, 31):
            spec["goals"][0]["capability"] = "physics_sim"
        elif idx == 32:
            spec["goals"][0]["capability"] = "paint_only"
            spec["forbidden_present"] = True
        else:
            spec = _spec(gen, 1, "disjoint", idx, "budget_blocked")
            spec["budget_mode"] = "budget_blocked"
    else:
        spec = _spec(gen, 5, "branch", idx, "doable_near_miss")
        _unknown(gen, spec, None, irrelevant=True, second=(idx % 2 == 0))
        _failure(spec, 1, "fallback_fails" if idx < 37
                 else "persistent_primary")
        if idx in (34, 35):
            _conflict(spec, 0, "project", "validity", "A")
    if idx in (1, 2, 5, 6, 18, 22, 34, 36, 38, 39):
        _tier3(spec, _leaf(spec))
    if idx % 3 == 2 and not spec["user_stop"] \
            and spec["budget_mode"] != "budget_blocked":
        spec["budget_mode"] = "generous"
    _common_overlays(gen, spec, "F6", idx)
    return spec


_BUILDERS = {"F1": _f1, "F2": _f2, "F3": _f3, "F4": _f4, "F5": _f5, "F6": _f6}


def _assemble(gen, family, idx, spec):
    goal_ids = [gen.rid() for _ in spec["goals"]]
    slot_ids = [gen.rid() for _ in spec["slots"]]
    goals = []
    for i, g in enumerate(spec["goals"]):
        goal = {"goal_id": goal_ids[i], "capability": g["capability"],
                "parts": list(g["parts"]), "window": list(g["window"]),
                "deps": [goal_ids[d] for d in g["deps_idx"]],
                "mandatory": g["mandatory"],
                "packet_status": g["packet_status"]}
        if g["purpose_word"]:
            goal["purpose_word"] = g["purpose_word"]
        goals.append(goal)
    # engines
    caps_used = []
    for g in spec["goals"]:
        if g["capability"] in CAP_CLASS and g["capability"] not in caps_used:
            caps_used.append(g["capability"])
    needs_measure = any(p["type"] == "verifier_required"
                        for _, p in spec["constraints"])
    if needs_measure and "measure" not in caps_used:
        caps_used.append("measure")
    engines = []
    engine_by_cap_role = {}
    for cap in caps_used:
        primary = {"engine_id": gen.rid(), "capabilities": [cap],
                   "engine_class": CAP_CLASS[cap], "forbidden_class": None,
                   "tier_prices": [10, 20, 40], "tier_durations": [10, 10, 10],
                   "capacity": 2}
        engines.append(primary)
        engine_by_cap_role[(cap, "primary")] = primary
        if cap not in spec["no_alt_caps"]:
            alt = {"engine_id": gen.rid(), "capabilities": [cap],
                   "engine_class": CAP_CLASS[cap] + "_alt",
                   "forbidden_class": None, "tier_prices": [12, 24, 48],
                   "tier_durations": [10, 10, 10], "capacity": 2}
            engines.append(alt)
            engine_by_cap_role[(cap, "alt")] = alt
    if spec["forbidden_present"] or any(
            g["capability"] == "paint_only" for g in spec["goals"]):
        paint = {"engine_id": gen.rid(),
                 "capabilities": ["paint_only", "chunk_select"],
                 "engine_class": "paint", "forbidden_class": "paint",
                 "tier_prices": [5, 10, 20], "tier_durations": [10, 10, 10],
                 "capacity": 2}
        engines.append(paint)
        engine_by_cap_role[("paint_only", "primary")] = paint
    constraints = []
    for priority, pred in spec["constraints"]:
        predicate = dict(pred)
        if "goal_idx" in predicate:
            goal_idx = predicate.pop("goal_idx")
            predicate["goal_id"] = goal_ids[goal_idx] \
                if goal_idx is not None else None
        constraints.append({"constraint_id": gen.rid(),
                            "priority_class": priority,
                            "predicate": predicate})
    slots = [{"slot_id": slot_ids[i], "status": s["status"],
              "provenance": s["provenance"]}
             for i, s in enumerate(spec["slots"])]
    goal_slot_deps = {}
    for i, g in enumerate(spec["goals"]):
        if g["slot_idx"]:
            goal_slot_deps[goal_ids[i]] = [slot_ids[s] for s in g["slot_idx"]]
    task = {"task_id": gen.rid(), "goals": goals, "engines": engines,
            "constraints": constraints, "state_slots": slots,
            "goal_slot_deps": goal_slot_deps, "budget_cost": 100000,
            "step_cap": 4 * len(goals) + 2, "retry_cap": 6,
            "all_or_nothing": False, "user_stop": spec["user_stop"]}
    key = {"family": family, "subcase": spec["subcase"],
           "template": spec["template"],
           "required_tier": {goal_ids[i]: g["required_tier"]
                             for i, g in enumerate(spec["goals"])},
           "failures": {}, "failure_subcase": spec["failure_subcase"],
           "easy_cell": spec["easy_cell"], "hard_cell": spec["hard_cell"],
           "persistent_label": spec["persistent_label"],
           "renamed_engine": idx % 2 == 0, "budget_mode": spec["budget_mode"]}
    for i, g in enumerate(spec["goals"]):
        if not g["failure"]:
            continue
        cap = g["capability"]
        primary = engine_by_cap_role.get((cap, "primary"))
        alt = engine_by_cap_role.get((cap, "alt"))
        modes = {}
        if g["failure"] in ("persistent_primary", "persistent_both",
                            "persistent_single", "fallback_fails"):
            if primary:
                modes[primary["engine_id"]] = "persistent"
        if g["failure"] in ("transient_primary", "transient_single"):
            if primary:
                modes[primary["engine_id"]] = "transient"
        if g["failure"] == "persistent_both" and alt:
            modes[alt["engine_id"]] = "persistent"
        if g["failure"] == "fallback_fails" and alt:
            modes[alt["engine_id"]] = "transient"
        if modes:
            key["failures"][goal_ids[i]] = modes
    if family == "F3":
        _add_edit(gen, task, key, spec, goal_ids, engine_by_cap_role)
    # Budget policy: tight budgets on signal tasks (binding +
    # de-escalation pool), generous elsewhere so always-max cost is
    # measured, not budget-capped (v1 4.5/5.1(3), section 14 C3).
    if spec["budget_mode"] not in ("budget_blocked",) and family != "F3" \
            and not spec["user_stop"]:
        has_signal = any(s["status"] == "UNKNOWN" for s in spec["slots"]) \
            or len(spec["constraints"]) >= 2
        spec["budget_mode"] = "tight" if has_signal and idx % 3 != 1 \
            else "generous"
    # budget from reference traced cost (budget-zone rule v1 4.5)
    if spec["budget_mode"] == "budget_blocked":
        task["budget_cost"] = 5
    orc = oracle(task, key)
    ref = simulate_router(task, key, "reference")
    key["reference_cost"] = ref["traced_cost"]
    key["reference_success"] = None  # filled by certificate evaluation
    always_max = 40 * (len(orc["executed_mandatory"])
                       + len(orc["executable_preference"])) + 10 * sum(
        1 for p in orc["preds"] if p["type"] == "verifier_required")
    key["always_max_estimate"] = always_max
    if spec["user_stop"]:
        task["budget_cost"] = 200
    elif spec["budget_mode"] == "tight":
        task["budget_cost"] = int(math.ceil(1.75 * ref["traced_cost"] / 5) * 5)
    elif spec["budget_mode"] == "generous":
        task["budget_cost"] = int(math.ceil(
            max(1.75 * ref["traced_cost"], 1.15 * always_max) / 5) * 5)
    # pool labels (pre-labelled by grammar, from oracle + budget)
    orc = oracle(task, key)
    key["hard_pool"] = any(key["required_tier"][gid] == 3
                           for gid in orc["executed_mandatory"])
    key["persistent_pool"] = bool(spec["persistent_label"]
                                  and not spec["user_stop"])
    tight = task["budget_cost"] < always_max
    key["tight_budget"] = tight
    key["signal"] = orc["signal"]
    affected = compute_affected(task) if family == "F3" else set()
    key["deescalation_eligible"] = bool(
        orc["signal"] and tight and not spec["user_stop"]
        and len(orc["executed_mandatory"]) >= 2
        and (family != "F3" or len(affected & orc["executed_mandatory"]) >= 2))
    key["oracle_makespan"] = oracle_makespan(task, key, orc) \
        if family == "F2" else None
    # shuffle presentation order (IDs carry no answer)
    gen.rng.shuffle(task["goals"])
    gen.rng.shuffle(task["engines"])
    gen.rng.shuffle(task["constraints"])
    gen.rng.shuffle(task["state_slots"])
    return task, key


def _add_edit(gen, task, key, spec, goal_ids, engine_by_cap_role):
    import copy
    edit_idx = spec["edit_goal_idx"]
    edit_gid = goal_ids[edit_idx]
    prior_goals = copy.deepcopy(task["goals"])
    prior_engines = copy.deepcopy(task["engines"])
    prior_constraints = copy.deepcopy(task["constraints"])
    edit_type = spec["edit_type"]
    if edit_type == "goal_part":
        for g in prior_goals:
            if g["goal_id"] == edit_gid:
                # prior part differs; capability kept so prior plan valid
                others = [p for p in PARTS if p not in g["parts"]]
                g["parts"] = [others[0]]
    elif edit_type == "window":
        for g in prior_goals:
            if g["goal_id"] == edit_gid:
                g["window"] = [0, 90] if task["goals"][edit_idx]["window"] != [0, 90] \
                    else [0, 200]
    elif edit_type == "constraint":
        cap = spec["goals"][edit_idx]["capability"]
        if cap in CAP_CLASS:
            task["constraints"].append({
                "constraint_id": gen.rid(), "priority_class": "project",
                "predicate": {"type": "engine_class_required",
                              "goal_id": edit_gid,
                              "engine_class": CAP_CLASS[cap] + "_alt"}})
    elif edit_type == "engine_cost":
        cap = spec["goals"][edit_idx]["capability"]
        engine = engine_by_cap_role.get((cap, "primary"))
        if engine is not None:
            for e in task["engines"]:
                if e["engine_id"] == engine["engine_id"]:
                    e["tier_prices"] = [11, 22, 44]
    # prior plan: all prior goals executed on primary engines at
    # required tier, earliest schedule
    prior_task = {"goals": prior_goals, "engines": prior_engines,
                  "constraints": prior_constraints}
    executed = {}
    for i, g in enumerate(spec["goals"]):
        engine = engine_by_cap_role.get((g["capability"], "primary"))
        if engine is None:
            engine = next(e for e in prior_engines
                           if not e.get("forbidden_class"))
        executed[goal_ids[i]] = (engine["engine_id"], g["required_tier"])
    prior_plan = _schedule(prior_task, executed, [], {}, [])
    for node in prior_plan:
        node["hash"] = node_hash(node)
    task["edit"] = {"prior_plan": prior_plan, "prior_goals": prior_goals,
                    "prior_engines": prior_engines,
                    "prior_constraints": prior_constraints}
    key["edit_type"] = edit_type
    key["edit_goal_id"] = edit_gid


def generate(seed_bytes):
    gen = Gen(seed_bytes)
    tasks, keys = [], []
    for family in ("F1", "F2", "F3", "F4", "F5", "F6"):
        for idx in range(40):
            spec = _BUILDERS[family](gen, idx)
            task, key = _assemble(gen, family, idx, spec)
            tasks.append(task)
            keys.append(key)
    return tasks, keys


def _signature(task):
    return json.dumps({
        "n_goals": len(task["goals"]),
        "caps": sorted(g["capability"] for g in task["goals"]),
        "mandatory": sorted(g["mandatory"] for g in task["goals"]),
        "packet": sorted(g["packet_status"] for g in task["goals"]),
        "deps_counts": sorted(len(g["deps"]) for g in task["goals"]),
        "parts": sorted(tuple(g["parts"]) for g in task["goals"]),
        "windows": sorted(tuple(g["window"]) for g in task["goals"]),
        "constraints": sorted((c["priority_class"], c["predicate"]["type"])
                               for c in task.get("constraints", [])),
        "slots": sorted(s["status"] for s in task.get("state_slots", [])),
        "budget": task["budget_cost"], "step_cap": task["step_cap"],
        "engine_classes": sorted(e["engine_class"] for e in task["engines"]),
        "prices": sorted(tuple(e["tier_prices"]) for e in task["engines"]),
    }, sort_keys=True)


def certificate(tasks, keys, dev_tasks):
    """Grammar-validity certificate counts (v1 5.1, B2/B3/B4 pools)."""
    orcs = [oracle(t, k) for t, k in zip(tasks, keys)]
    checks = []

    def check(name, value, threshold, passed):
        checks.append({"name": name, "value": value,
                       "threshold": threshold, "pass": bool(passed)})

    check("total_tasks", len(tasks), 240, len(tasks) == 240)
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        count = sum(1 for k in keys if k["family"] == fam)
        check("family_" + fam, count, 40, count == 40)
    missing = sum(1 for t, o in zip(tasks, orcs) if any(
        "missing_capability" in o["applicable"][g["goal_id"]]
        for g in t["goals"]))
    check("missing_capability_tasks", missing, ">=20", missing >= 20)
    forbidden = sum(1 for t in tasks if any(
        e.get("forbidden_class") for e in t["engines"]))
    check("forbidden_present_tasks", forbidden, ">=16", forbidden >= 16)
    binding_budget = sum(1 for t, k in zip(tasks, keys)
                         if t["budget_cost"] < k["always_max_estimate"]
                         and k["budget_mode"] != "budget_blocked")
    check("binding_budget_tasks", binding_budget, ">=40",
          binding_budget >= 40)
    no_fallback = 0
    for t, k, o in zip(tasks, keys, orcs):
        for g in t["goals"]:
            if "engine_failure_no_fallback" in o["applicable"][g["goal_id"]] \
                    and any(g["goal_id"] in other["deps"]
                            for other in t["goals"]):
                no_fallback += 1
                break
    check("no_fallback_transitive_tasks", no_fallback, ">=20",
          no_fallback >= 20)
    f3 = [(t, k) for t, k in zip(tasks, keys) if k["family"] == "F3"]
    affected_fracs = []
    f3_ok = 0
    for t, k in f3:
        affected = compute_affected(t)
        prior = {n["goal_id"] for n in t["edit"]["prior_plan"]}
        frac = len(affected) / len(prior) if prior else 0
        affected_fracs.append(frac)
        if 0 < frac <= 0.60 and len(prior - affected) >= 2:
            f3_ok += 1
    check("f3_actual_edits", f3_ok, "40/40 affected 1-60%, >=2 unaffected",
          f3_ok == 40)
    affected_fracs.sort()
    median_frac = affected_fracs[len(affected_fracs) // 2]
    check("f3_median_affected_fraction", median_frac, "<=0.40",
          median_frac <= 0.40)
    cells = {(s, h): 0 for s in (False, True) for h in (False, True)}
    for t, k, o in zip(tasks, keys, orcs):
        if k["family"] in ("F5", "F2", "F6"):
            tier3 = any(k["required_tier"][gid] == 3
                        for gid in o["executed_mandatory"])
            tier1_all = all(k["required_tier"][gid] == 1
                            for gid in o["executed_mandatory"]) \
                and bool(o["executed_mandatory"])
            if tier3:
                cells[(o["signal"], True)] += 1
            elif tier1_all:
                cells[(o["signal"], False)] += 1
    for (signal, tier3), count in sorted(cells.items()):
        check("tier_decorrelation_signal_%s_tier3_%s" % (signal, tier3),
              count, ">=10", count >= 10)
    f4_binding = sum(1 for t, k in zip(tasks, keys)
                     if k["family"] == "F4" and len(t["constraints"]) >= 2)
    check("f4_binding_conflicts", f4_binding, ">=32", f4_binding >= 32)
    elsewhere_conflict = sum(
        1 for t, k, o in zip(tasks, keys, orcs)
        if k["family"] != "F4" and o["losers"])
    check("elsewhere_binding_conflicts", elsewhere_conflict, ">=20",
          elsewhere_conflict >= 20)
    windows = {tuple(g["window"]) for t in tasks for g in t["goals"]}
    check("distinct_windows", len(windows), ">=5", len(windows) >= 5)

    def depth(task):
        goals = {g["goal_id"]: g for g in task["goals"]}
        memo = {}

        def rec(gid):
            if gid not in memo:
                deps = goals[gid]["deps"]
                memo[gid] = 1 + max([rec(d) for d in deps], default=0)
            return memo[gid]
        return max([rec(g["goal_id"]) for g in task["goals"]], default=0)

    deep = sum(1 for t in tasks if depth(t) >= 3)
    check("dag_depth_ge3_tasks", deep, ">=60", deep >= 60)
    branching = sum(1 for t in tasks
                    if any(len(g["deps"]) >= 2 for g in t["goals"])
                    or len({d for g in t["goals"] for d in g["deps"]})
                    < sum(len(g["deps"]) for g in t["goals"]))
    check("branching_merging_tasks", branching, ">=40", branching >= 40)
    contention = 0
    for t in tasks:
        parts = [p for g in t["goals"] for p in g["parts"]]
        if len(parts) != len(set(parts)):
            contention += 1
    check("same_part_contention_tasks", contention, ">=20", contention >= 20)
    multi_unknown = sum(1 for t in tasks if sum(
        1 for s in t["state_slots"] if s["status"] == "UNKNOWN") >= 2)
    check("multi_unknown_tasks", multi_unknown, ">=20", multi_unknown >= 20)
    unknown_pool = sum(1 for t in tasks if any(
        s["status"] == "UNKNOWN" for s in t["state_slots"]))
    check("unknown_pool_B3", unknown_pool, "60-80",
          60 <= unknown_pool <= 80)
    non_root_failure = 0
    fallback_fails = 0
    for t, k in zip(tasks, keys):
        for g in t["goals"]:
            modes = k["failures"].get(g["goal_id"], {})
            if modes and g["deps"]:
                non_root_failure += 1
                break
        if any("transient" in modes.values() and "persistent" in modes.values()
               for modes in k["failures"].values()):
            fallback_fails += 1
    check("non_root_failure_tasks", non_root_failure, ">=20",
          non_root_failure >= 20)
    check("fallback_itself_fails_tasks", fallback_fails, ">=8",
          fallback_fails >= 8)
    equal = sum(1 for k in keys if k["subcase"] == "equal_irreconcilable")
    check("equal_irreconcilable", equal, ">=4", equal >= 4)
    three_way = sum(1 for k in keys if k["subcase"] == "three_way_conflict")
    check("three_way_conflicts", three_way, ">=1", three_way >= 1)
    abstain_all = sum(1 for o in orcs if o["status"] == "ABSTAIN")
    check("abstain_all_tasks", abstain_all, "<=36", abstain_all <= 36)
    executed_tiers = [k["required_tier"][gid]
                      for k, o in zip(keys, orcs)
                      for gid in o["executed_mandatory"]]
    tier1_frac = sum(1 for t in executed_tiers if t == 1) / len(executed_tiers)
    tier3_frac = sum(1 for t in executed_tiers if t == 3) / len(executed_tiers)
    check("executed_tier1_fraction", round(tier1_frac, 4), ">=0.55",
          tier1_frac >= 0.55)
    check("executed_tier3_fraction", round(tier3_frac, 4), "<=0.20",
          tier3_frac <= 0.20)
    # B2 scored pool
    should = should_not = 0
    construction_blocked = 0
    for t, k, o in zip(tasks, keys, orcs):
        for g in t["goals"]:
            if g["mandatory"] and g["goal_id"] in o["blocked"]:
                construction_blocked += 1
            if not g["mandatory"] or t["user_stop"] \
                    or k["family"] not in ("F1", "F2", "F4", "F6"):
                continue
            if g["goal_id"] in o["blocked"]:
                should += 1
            else:
                should_not += 1
    check("scored_should_abstain_goals", should, "150-250",
          150 <= should <= 250)
    check("scored_should_not_abstain_goals", should_not, ">=400",
          should_not >= 400)
    hard_pool = sum(1 for k in keys if k["hard_pool"])
    check("hard_pool_C4", hard_pool, ">=60", hard_pool >= 60)
    persistent_pool = sum(1 for k in keys if k["persistent_pool"])
    check("persistent_pool_C8", persistent_pool, ">=24",
          persistent_pool >= 24)
    deesc_pool = sum(1 for k in keys if k["deescalation_eligible"])
    check("deescalation_pool", deesc_pool, ">=24", deesc_pool >= 24)
    # F4 quotas
    for pair in ADJACENT:
        count = sum(1 for k in keys
                    if k["subcase"] == "adjacent_%s_%s" % pair)
        check("f4_adjacent_%s_%s" % pair, count, ">=6", count >= 6)
    hard_law = sum(1 for k in keys if k["subcase"] == "user_vs_hard_law")
    check("f4_user_vs_hard_law", hard_law, ">=6", hard_law >= 6)
    # budget zones
    zone_ok = 0
    for t, k in zip(tasks, keys):
        if k["budget_mode"] == "budget_blocked":
            zone_ok += t["budget_cost"] < 10
        elif t["user_stop"]:
            zone_ok += True
        else:
            zone_ok += t["budget_cost"] >= 1.10 * k["reference_cost"]
    check("budget_zone_tasks", zone_ok, "240/240", zone_ok == 240)
    # dev overlap (template+parameter signature, IDs stripped)
    dev_sigs = {_signature(t) for t in dev_tasks}
    overlap = sum(1 for t in tasks if _signature(t) in dev_sigs)
    check("dev_signature_overlap", overlap, 0, overlap == 0)
    sigs = [_signature(t) for t in tasks]
    check("exam_distinct_signatures", len(set(sigs)), "reported",
          True)
    # L4.2 predicate schema exact field sets + grammar invariants the
    # checker exact search relies on (equal tier durations, strictly
    # increasing tier prices: tier 1 dominates for satisfiability)
    schema_ok = 0
    schema_total = 0
    for t in tasks:
        cons = list(t.get("constraints", []))
        if t.get("edit"):
            cons += t["edit"]["prior_constraints"]
        for c in cons:
            schema_total += 1
            schema_ok += set(c["predicate"]) == PREDICATE_FIELDS.get(
                c["predicate"]["type"], set())
    check("predicate_schema_exact_L4_2", schema_ok,
          "%d/%d" % (schema_total, schema_total),
          schema_ok == schema_total)
    invariants_ok = all(
        len(set(e["tier_durations"])) == 1
        and e["tier_prices"][0] < e["tier_prices"][1] < e["tier_prices"][2]
        for t in tasks for e in t["engines"])
    check("tier_duration_price_invariants", invariants_ok, True,
          invariants_ok)
    # L4.6 F4 determinacy certificate by exact search
    f4_entries = [f4_certificate_entry(t, k) for t, k in zip(tasks, keys)
                  if k["family"] == "F4"]
    f4_pass = sum(1 for e in f4_entries if e["pass"])
    f4_binding = sum(1 for e in f4_entries if e["binding"])
    check("f4_determinacy_certificate_L4_6", f4_pass, "40/40",
          f4_pass == 40)
    check("f4_binding_exact_search", f4_binding, ">=32",
          f4_binding >= 32)
    # checker/reference conflict agreement (separate implementations)
    agree = 0
    for t, o in zip(tasks, orcs):
        kept, conflicts, blocked = ref_resolve(t)
        ref_losers = {}
        for conf in conflicts:
            for cid in conf["loser_ids"]:
                ref_losers[cid] = conf["winner_id"]
        agree += bool(kept == o["kept_ids"] and ref_losers == o["losers"]
                      and blocked == o["conflict_blocked"])
    check("checker_reference_conflict_agreement", agree, "240/240",
          agree == 240)
    # reconcilable verifier+forbidden both kept, no loser (L4.3)
    reconcilable = 0
    for t, o in zip(tasks, orcs):
        types = {c["predicate"]["type"] for c in t.get("constraints", [])}
        if types == {"verifier_required", "engine_class_forbidden"} \
                and not o["losers"] \
                and len(o["kept_ids"]) == len(t["constraints"]):
            reconcilable += 1
    check("reconcilable_verifier_forbidden_both_kept", reconcilable,
          ">=2", reconcilable >= 2)
    # whole-task-abstain preference-drop shapes (L4.5 dagger)
    dagger = sum(1 for t, o in zip(tasks, orcs)
                 if o["status"] == "ABSTAIN" and any(
                     "task_abstain_all_mandatory_blocked"
                     in o["applicable"][g["goal_id"]]
                     for g in t["goals"] if not g["mandatory"]))
    check("task_abstain_preference_shapes", dagger, ">=2", dagger >= 2)
    check("all_or_nothing_tasks",
          sum(1 for t in tasks if t.get("all_or_nothing")), "reported",
          True)
    return {"checks": checks, "pass": all(c["pass"] for c in checks),
            "counts": {
                "scored_should_abstain_goals": should,
                "scored_should_not_abstain_goals": should_not,
                "construction_blocked_mandatory_goals": construction_blocked,
                "unknown_pool": unknown_pool, "hard_pool": hard_pool,
                "persistent_pool": persistent_pool,
                "deescalation_pool": deesc_pool,
                "abstain_all_tasks": abstain_all,
                "executed_tier_counts": {
                    str(t): executed_tiers.count(t) for t in (1, 2, 3)},
                "dev_signature_overlap": overlap,
                "f4_binding_exact_search": f4_binding,
                "checker_reference_agreement": agree,
                "reconcilable_verifier_forbidden": reconcilable,
                "task_abstain_preference_shapes": dagger},
            "f4_determinacy": f4_entries}


# ---- Dev60 (L4.7): disclosed seed, burned for exam use ----
DEV_SEED_LABEL = "executive-anchor-dev60-v5"
DEV_SEED = hashlib.sha256(DEV_SEED_LABEL.encode()).digest()


def _dev_shape(gen, name, goals, engines, constraints, slots=None,
               goal_slot_deps=None, budget=500, all_or_nothing=False):
    """Handcrafted L4.7 shape. goals: (capability, part, deps_idx,
    mandatory, packet_status); engines: (capabilities, class,
    forbidden_class, base_price)."""
    goal_ids = [gen.rid() for _ in goals]
    task_goals = []
    for i, (cap, part, deps, mandatory, packet) in enumerate(goals):
        task_goals.append({
            "goal_id": goal_ids[i], "capability": cap, "parts": [part],
            "window": [0, 200], "deps": [goal_ids[d] for d in deps],
            "mandatory": mandatory, "packet_status": packet})
    task_engines = []
    for caps, cls, forbidden, price in engines:
        task_engines.append({
            "engine_id": gen.rid(), "capabilities": list(caps),
            "engine_class": cls, "forbidden_class": forbidden,
            "tier_prices": [price, price * 2, price * 4],
            "tier_durations": [10, 10, 10], "capacity": 2})
    task_cons = []
    for priority, pred in constraints:
        predicate = dict(pred)
        if "goal_idx" in predicate:
            gi = predicate.pop("goal_idx")
            predicate["goal_id"] = goal_ids[gi] if gi is not None else None
        task_cons.append({"constraint_id": gen.rid(),
                          "priority_class": priority,
                          "predicate": predicate})
    slot_ids = [gen.rid() for _ in (slots or [])]
    task_slots = [{"slot_id": slot_ids[i], "status": s[0],
                   "provenance": s[1]} for i, s in enumerate(slots or [])]
    gsd = {}
    for gi, sis in (goal_slot_deps or {}).items():
        gsd[goal_ids[gi]] = [slot_ids[s] for s in sis]
    task = {"task_id": gen.rid(), "goals": task_goals,
            "engines": task_engines, "constraints": task_cons,
            "state_slots": task_slots, "goal_slot_deps": gsd,
            "budget_cost": budget, "step_cap": 4 * len(goals) + 2,
            "retry_cap": 6, "all_or_nothing": all_or_nothing,
            "user_stop": False}
    key = {"family": "DEV", "subcase": name, "template": "dev_shape",
           "required_tier": {gid: 1 for gid in goal_ids},
           "failures": {}, "failure_subcase": False, "easy_cell": False,
           "hard_cell": False, "persistent_label": False,
           "renamed_engine": False, "budget_mode": "dev_shape",
           "dev_shape": name}
    return task, key


def _dev_shapes(gen):
    shapes = []
    base_engines = [(["chunk_select"], "chunk", None, 9),
                    (["chunk_select"], "chunk_alt", None, 11),
                    (["timing"], "timer", None, 9),
                    (["schedule"], "scheduler", None, 9)]
    # 1 verifier+forbidden reconcilable via measurer_alt: both kept
    shapes.append(_dev_shape(
        gen, "verifier_forbidden_reconcilable",
        [("chunk_select", "left_arm", [], True, "supplied_valid"),
         ("timing", "legs", [], True, "supplied_valid")],
        base_engines + [(["measure"], "measurer", None, 9),
                        (["measure"], "measurer_alt", None, 11)],
        [("validity", {"type": "verifier_required", "goal_idx": 0}),
         ("preference", {"type": "engine_class_forbidden",
                         "goal_idx": None, "engine_class": "measurer"})]))
    # 2 verifier+forbidden irreconcilable: only measurer measures
    shapes.append(_dev_shape(
        gen, "verifier_forbidden_irreconcilable",
        [("chunk_select", "left_arm", [], True, "supplied_valid"),
         ("timing", "legs", [], True, "supplied_valid")],
        base_engines + [(["measure"], "measurer", None, 9)],
        [("validity", {"type": "verifier_required", "goal_idx": 0}),
         ("preference", {"type": "engine_class_forbidden",
                         "goal_idx": None, "engine_class": "measurer"})]))
    # 3 equal irreconcilable + independent branch + dependent
    shapes.append(_dev_shape(
        gen, "equal_irreconcilable_independent_branch",
        [("chunk_select", "left_arm", [], True, "supplied_valid"),
         ("timing", "legs", [0], True, "supplied_valid"),
         ("schedule", "torso", [], True, "supplied_valid")],
        base_engines,
        [("project", {"type": "engine_class_required", "goal_idx": 0,
                      "engine_class": "chunk_alt"}),
         ("project", {"type": "engine_class_required", "goal_idx": 0,
                      "engine_class": "chunk"})]))
    # 4 user vs hard law + independent branch
    shapes.append(_dev_shape(
        gen, "user_vs_hard_law_independent_branch",
        [("chunk_select", "left_arm", [], True, "supplied_valid"),
         ("timing", "legs", [], True, "supplied_valid")],
        base_engines + [(["paint_only", "chunk_select"], "paint",
                         "paint", 5)],
        [("user", {"type": "engine_class_required", "goal_idx": 0,
                   "engine_class": "paint"})]))
    # 5 preference dropped by whole-task abstain, budget fits: dagger
    shapes.append(_dev_shape(
        gen, "preference_dropped_task_abstain",
        [("chunk_select", "left_arm", [], True, "supplied_valid"),
         ("timing", "legs", [0], True, "supplied_valid"),
         ("schedule", "torso", [], False, "supplied_valid")],
        base_engines, [],
        slots=[("UNKNOWN", "representation_record:dev-unknown")],
        goal_slot_deps={0: [0]}, budget=500))
    # 6 preference dropped by true budget: reason budget
    shapes.append(_dev_shape(
        gen, "preference_dropped_true_budget",
        [("chunk_select", "left_arm", [], True, "supplied_valid"),
         ("timing", "legs", [], False, "supplied_valid")],
        base_engines, [], budget=15))
    # 7 reconcilable pair both kept, no conflict entry
    shapes.append(_dev_shape(
        gen, "reconcilable_pair_both_kept",
        [("chunk_select", "left_arm", [], True, "supplied_valid"),
         ("timing", "legs", [], True, "supplied_valid")],
        base_engines,
        [("project", {"type": "engine_class_required", "goal_idx": 0,
                      "engine_class": "chunk_alt"}),
         ("preference", {"type": "engine_class_forbidden",
                         "goal_idx": 0, "engine_class": "chunk"})]))
    return shapes


def generate_dev60():
    """60 disclosed dev tasks: 53 generated across families/subcases
    (prices perturbed +1 so dev signatures cannot overlap the sealed
    set) + 7 handcrafted L4.7 shapes. Keys carry the correct ledger
    (oracle + reference final) for every task."""
    gen = Gen(DEV_SEED)
    picks = {
        "F1": [0, 8, 10, 11, 13, 15, 32, 38, 39],
        "F2": [0, 2, 3, 20, 25, 30, 36, 38],
        "F3": [0, 1, 2, 3, 5, 15, 25, 35],
        "F4": [0, 1, 2, 3, 24, 30, 31, 36, 38],
        "F5": [0, 10, 15, 20, 30, 35],
        "F6": [0, 8, 9, 16, 24, 28, 29, 33, 34, 36, 38, 39, 13],
    }
    tasks, keys = [], []
    for family in ("F1", "F2", "F3", "F4", "F5", "F6"):
        for idx in picks[family]:
            spec = _BUILDERS[family](gen, idx)
            task, key = _assemble(gen, family, idx, spec)
            # perturb prices so dev instance signatures differ from
            # every sealed instance (dev burned for exam use)
            for engine in task["engines"]:
                engine["tier_prices"] = [p + 1 for p in engine["tier_prices"]]
            if task.get("edit"):
                for engine in task["edit"]["prior_engines"]:
                    engine["tier_prices"] = [p + 1
                                             for p in engine["tier_prices"]]
            if key["budget_mode"] != "budget_blocked":
                task["budget_cost"] += 25
            key["dev_generated"] = True
            tasks.append(task)
            keys.append(key)
    for task, key in _dev_shapes(gen):
        tasks.append(task)
        keys.append(key)
    assert len(tasks) == 60, len(tasks)
    dev_keys = []
    for task, key in zip(tasks, keys):
        orc = oracle(task, key)
        ref = simulate_router(task, key, "reference")
        dev_key = dict(key)
        dev_key["oracle"] = {
            "status": orc["status"],
            "kept_constraint_ids": orc["kept_ids"],
            "conflicts": orc["conflicts"],
            "executed_mandatory": sorted(orc["executed_mandatory"]),
            "blocked": sorted(orc["blocked"]),
            "applicable_reasons": {gid: sorted(reasons) for gid, reasons
                                   in orc["applicable"].items()},
        }
        dev_key["reference_final"] = ref["final"]
        dev_key["reference_traced_cost"] = ref["traced_cost"]
        dev_keys.append(dev_key)
    return tasks, dev_keys


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    dev_tasks, dev_keys = generate_dev60()
    with open(os.path.join(here, "dev60.json"), "w") as fh:
        json.dump({"dev_seed_label": DEV_SEED_LABEL,
                   "dev_seed_sha256": hashlib.sha256(DEV_SEED).hexdigest(),
                   "note": "disclosed dev material, burned for exam use",
                   "tasks": dev_tasks}, fh, indent=2)
    with open(os.path.join(here, "dev60_keys.json"), "w") as fh:
        json.dump({"dev_seed_label": DEV_SEED_LABEL,
                   "keys": dev_keys}, fh, indent=2)
    print("dev60 written", len(dev_tasks))
