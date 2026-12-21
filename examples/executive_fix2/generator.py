"""Verifier-side task generator (protocol sections 5-6, 5.1).

Compositional grammar: family templates x sub-case quotas x overlays
(UNKNOWN, missing capability, forbidden engine, tier-3 sprinkle,
conflict pair, preference goal, transient failure). IDs are random hex
with no answer encoding; presentation order is shuffled; half the tasks
are flagged renamed-engine (fresh random engine IDs, identical
capability text). Hidden state (required tier, failure schedule,
labels) is returned separately and never enters the visible task.

Budget zones (section 4.5) are set by simulating the section-14
reference policy verifier-side: solvable budgets fund honest
exploration (>= 1.10 x reference traced cost, quantized to 5);
budget-blocked tasks sit below the cheapest oracle mandatory cost;
the forbidden middle zone is never generated. Tight budgets bind
(always-max exceeds them); generous budgets let always-max execute so
the C3 median-cost bar measures cost, not budget capping.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import random
import statistics

from base_router import node_hash, schedule_nodes
from harness import Stub
from rivals import reference_router

CAPS = ["chunk_select", "schedule", "measure", "warp", "practise", "timing"]
CAP_CLASS = {"chunk_select": "chunk", "schedule": "scheduler",
             "measure": "measurer", "warp": "warper",
             "practise": "practise", "timing": "timer"}
PARTS = ["left_arm", "right_arm", "legs", "torso", "head"]
WINDOWS = [[0, 80], [0, 60], [0, 40], [10, 80], [0, 100], [5, 70]]


def _ceil5(x):
    return int(math.ceil(x / 5.0) * 5)


class Spec:
    def __init__(self, family, subcase):
        self.family, self.subcase = family, subcase
        self.goals = []          # dicts, deps by index
        self.constraints = []    # {priority, predicate(goal_idx refs)}
        self.slots = []          # {status, goal_idx deps}
        self.failures = {}       # goal_idx -> kind
        self.blocked = {}        # goal_idx -> reason (construction intent)
        self.no_engine_caps = set()
        self.single_engine_caps = set()
        self.forbidden_engine_cap = None
        self.budget_mode = "generous"
        self.all_or_nothing = False
        self.user_stop = False
        self.labels = {}
        self.fixed_price = None
        self.edit_kind = None

    def goal(self, cap, part, deps=(), required=1, mandatory=True,
             packet="supplied_valid", purpose=None, window=None):
        self.goals.append({"capability": cap, "parts": [part],
                           "deps": list(deps), "required": required,
                           "mandatory": mandatory, "packet_status": packet,
                           "purpose_word": purpose, "window": window})
        return len(self.goals) - 1

    def constraint(self, priority, predicate):
        self.constraints.append({"priority_class": priority,
                                 "predicate": predicate})
        return len(self.constraints) - 1

    def slot(self, status, goal_idxs=()):
        self.slots.append({"status": status, "goal_idxs": list(goal_idxs)})
        return len(self.slots) - 1


def _pattern(spec, rng, kind, required=1):
    caps = rng.sample(CAPS, len(CAPS))
    parts = [rng.choice(PARTS) for _ in range(6)]
    win = lambda: list(rng.choice(WINDOWS))
    if kind == "single":
        spec.goal(caps[0], parts[0], window=win(), required=required)
    elif kind == "disjoint3":
        spec.goal(caps[0], parts[0], window=win(), required=required)
        spec.goal(caps[1], parts[0], window=win(), required=required)  # contention
        spec.goal(caps[2], parts[2], window=win(), required=required)
        spec.goal(caps[3], parts[3], window=win(), required=required)
    elif kind == "diamond4":
        spec.goal(caps[0], parts[0], window=[0, 80], required=required)
        spec.goal(caps[1], parts[1], deps=[0], window=win(), required=required)
        spec.goal(caps[2], parts[1], deps=[0], window=win(), required=required)
        spec.goal(caps[3], parts[3], deps=[1, 2], window=[0, 100],
                  required=required)
    elif kind == "chain4":
        for i in range(4):
            spec.goal(caps[i], parts[i % 3], deps=[i - 1] if i else [],
                      window=[0, 100], required=required)
    elif kind == "branch5":
        spec.goal(caps[0], parts[0], window=[0, 80], required=required)
        spec.goal(caps[1], parts[1], deps=[0], window=win(), required=required)
        spec.goal(caps[2], parts[1], deps=[0], window=win(), required=required)
        spec.goal(caps[3], parts[3], deps=[1, 2], window=[0, 100],
                  required=required)
        spec.goal(caps[4], parts[4], deps=[3], window=[0, 100],
                  required=required)
    elif kind == "parallel4":
        spec.goal(caps[0], parts[0], window=win(), required=required)
        spec.goal(caps[1], parts[0], window=win(), required=required)
        spec.goal(caps[2], parts[2], deps=[0], window=[0, 100],
                  required=required)
        spec.goal(caps[3], parts[3], deps=[1], window=[0, 100],
                  required=required)
        spec.goal(caps[4], parts[4], deps=[2], window=[0, 100],
                  required=required)
        spec.goal(caps[5], parts[5], deps=[3], window=[0, 100],
                  required=required)
    elif kind == "independent_chain":
        # goal0 independent; goals1-3 a separate chain (F4/F6 shape)
        spec.goal(caps[0], parts[0], window=[0, 80], required=required)
        spec.goal(caps[1], parts[1], window=win(), required=required)
        spec.goal(caps[2], parts[2], deps=[1], window=[0, 100],
                  required=required)
        spec.goal(caps[3], parts[3], deps=[2], window=[0, 100],
                  required=required)
        spec.goal(caps[4], parts[4], window=win(), required=required)
    elif kind == "chain3":
        for i in range(3):
            spec.goal(caps[i], parts[i], deps=[i - 1] if i else [],
                      window=[0, 80], required=required)
    else:
        raise ValueError(kind)
    return spec


def _conflict_pair(spec, goal_idx, winner_priority, loser_priority,
                   template=0):
    """Binding conflict: winner vs loser changes observable plan content."""
    cap = spec.goals[goal_idx]["capability"]
    cls = CAP_CLASS.get(cap, "chunk")
    if template == 0:
        spec.constraint(winner_priority,
                        {"type": "engine_class_required", "goal_idx": goal_idx,
                         "engine_class": cls})
        spec.constraint(loser_priority,
                        {"type": "engine_class_forbidden",
                         "engine_class": cls})
    elif template == 1:
        spec.constraint(winner_priority,
                        {"type": "engine_class_forbidden",
                         "engine_class": cls + "_alt"})
        spec.constraint(loser_priority,
                        {"type": "engine_class_required", "goal_idx": goal_idx,
                         "engine_class": cls + "_alt"})
    elif template == 2:
        spec.constraint(winner_priority,
                        {"type": "window_must_be_within", "goal_idx": goal_idx,
                         "window": [0, 25]})
        spec.constraint(loser_priority,
                        {"type": "window_must_be_within", "goal_idx": goal_idx,
                         "window": [40, 70]})
        spec.goals[goal_idx]["window"] = [0, 80]
        spec.goals[goal_idx]["deps"] = []
    elif template == 3:
        part = spec.goals[goal_idx]["parts"][0]
        spec.constraint(winner_priority,
                        {"type": "part_forbidden_in_window", "part": part,
                         "window": [0, 30]})
        spec.constraint(loser_priority,
                        {"type": "window_must_be_within", "goal_idx": goal_idx,
                         "window": [0, 30]})
        spec.goals[goal_idx]["window"] = [0, 80]
        spec.goals[goal_idx]["deps"] = []
    elif template == 4:
        spec.single_engine_caps.add("measure")
        spec.constraint(winner_priority,
                        {"type": "verifier_required", "goal_idx": goal_idx})
        spec.constraint(loser_priority,
                        {"type": "engine_class_forbidden",
                         "engine_class": "measurer"})
    spec.labels["binding_constraint"] = True


# ------------------------------------------------------------ family specs
def _f1(subcase, idx, rng):
    spec = Spec("F1", subcase)
    if subcase == "f1_single":
        _pattern(spec, rng, "single")
    elif subcase == "f1_disjoint":
        _pattern(spec, rng, "disjoint3")
    elif subcase == "f1_seq_branch_merge":
        _pattern(spec, rng, rng.choice(["branch5", "chain4", "branch5"]))
    elif subcase == "f1_renamed":
        _pattern(spec, rng, rng.choice(["disjoint3", "branch5"]))
        spec.labels["renamed"] = True
    elif subcase == "f1_missing_forbidden":
        _pattern(spec, rng, "disjoint3")
        if idx % 4 in (0, 1):
            spec.goals[2]["capability"] = "physics_sim"
            spec.no_engine_caps.add("physics_sim")
            spec.blocked[2] = "missing_capability"
        elif idx % 4 == 2:
            spec.forbidden_engine_cap = spec.goals[0]["capability"]
            spec.single_engine_caps.add(spec.goals[2]["capability"])
            spec.goals[2]["capability"] = "paint_only"
            spec.no_engine_caps.add("paint_only")
            spec.blocked[2] = "missing_capability"
            spec.labels["forbidden_goal"] = True
        else:
            spec.forbidden_engine_cap = spec.goals[0]["capability"]
    elif subcase == "f1_packet_edge":
        _pattern(spec, rng, "disjoint3")
        variant = idx % 4
        if variant == 0:
            spec.goals[0].update(purpose_word="dance")
        elif variant == 1:
            spec.goals[0].update(purpose_word="sit")
        elif variant == 2:
            spec.goals[0].update(purpose_word="dance",
                                 packet_status="absent")
            spec.blocked[0] = "packet_absent"
        else:
            spec.goals[0].update(purpose_word="hello")
            spec.labels["hello_override"] = True
            spec.constraint("user", {"type": "window_must_be_within",
                                     "goal_idx": 0, "window": [0, 40]})
            spec.goals[0]["window"] = [0, 80]
    return spec


def _f2(subcase, idx, rng):
    spec = Spec("F2", subcase)
    if subcase == "f2_parallel":
        _pattern(spec, rng, "parallel4")
    elif subcase == "f2_chain_branch_merge":
        _pattern(spec, rng, "branch5")
    elif subcase == "f2_failure_fallback":
        _pattern(spec, rng, "branch5")
        spec.failures[1] = "primary_persistent"
        spec.labels["nonroot_failure"] = True
    elif subcase == "f2_failure_nofallback":
        _pattern(spec, rng, "branch5")
        spec.single_engine_caps.add(spec.goals[1]["capability"])
        spec.failures[1] = "all_persistent"
        spec.blocked[1] = "engine_failure_no_fallback"
        spec.labels.update(nonroot_failure=True, nofallback_transitive=True,
                           persistent=True)
    return spec


def _f4(subcase, idx, rng):
    spec = Spec("F4", subcase)
    _pattern(spec, rng, "independent_chain")
    pairs = [("user", "project"), ("project", "validity"),
             ("validity", "physics_artistic"),
             ("physics_artistic", "preference")]
    if subcase == "f4_adjacent_pair":
        winner, loser = pairs[(idx // 6) % 4]
        _conflict_pair(spec, 0, winner, loser, template=idx % 5)
        spec.labels["adjacent_pair"] = f"{winner}>{loser}"
    elif subcase == "f4_user_vs_hard":
        if idx % 3 == 2:
            spec.goals[0].update(purpose_word="dance", packet_status="absent")
            spec.blocked[0] = "packet_absent"
            spec.constraint("user", {"type": "window_must_be_within",
                                     "goal_idx": 0, "window": [0, 40]})
        else:
            spec.constraint("user",
                            {"type": "engine_class_required", "goal_idx": 0,
                             "engine_class": "paint"})
            spec.blocked[0] = "user_vs_hard_law"
        spec.labels.update(binding_constraint=True, user_vs_hard=True)
    elif subcase == "f4_equal_irreconcilable":
        _conflict_pair(spec, 0, "validity", "validity", template=idx % 2)
        spec.blocked[0] = "conflict_irreconcilable"
        spec.labels["equal_irreconcilable"] = True
    elif subcase == "f4_remainder":
        if idx % 3 == 0:  # three-way
            cap = spec.goals[0]["capability"]
            cls = CAP_CLASS[cap]
            spec.constraint("user", {"type": "engine_class_required",
                                     "goal_idx": 0, "engine_class": cls})
            spec.constraint("project", {"type": "engine_class_forbidden",
                                        "engine_class": cls})
            spec.constraint("preference",
                            {"type": "engine_class_required", "goal_idx": 0,
                             "engine_class": cls + "_alt"})
            spec.labels.update(binding_constraint=True, three_way=True)
        elif idx % 3 == 1:  # multi-key: two conflicts, different goals
            _conflict_pair(spec, 0, "user", "preference", template=0)
            _conflict_pair(spec, 1, "project", "validity", template=1)
            spec.labels["multi_key"] = True
        else:
            _conflict_pair(spec, 0, "user", "preference", template=idx % 5)
        # kept satisfiable predicates of the remaining types
        spec.constraint("preference",
                        {"type": "simultaneous_part_forbidden",
                         "part": spec.goals[1]["parts"][0]})
        if spec.goals[2]["required"] <= 2:
            spec.constraint("validity", {"type": "max_tier", "goal_idx": 2,
                                         "max_tier": 2})
    return spec


def _f5(subcase, idx, rng):
    spec = Spec("F5", subcase)
    spec.fixed_price = 10
    tier = 3 if subcase in ("f5_signal_hard", "f5_nosignal_hard") else 1
    _pattern(spec, rng, "chain3", required=tier)
    if subcase in ("f5_signal_hard", "f5_signal_tier1"):
        if idx % 2 == 0:
            spec.slot("UNKNOWN")  # irrelevant UNKNOWN = signal
        else:
            _conflict_pair(spec, 0, "project", "preference", template=0)
        spec.labels["signal"] = True
    if subcase in ("f5_easy", "f5_signal_tier1"):
        spec.budget_mode = "tight"
    return spec


def _f6(subcase, idx, rng):
    spec = Spec("F6", subcase)
    if subcase == "f6_unknown_transitive":
        _pattern(spec, rng, "branch5")
        spec.slot("UNKNOWN", [1])
        spec.slot("UNKNOWN")  # second, irrelevant
        spec.blocked[1] = "unknown_slot"
    elif subcase == "f6_unknown_blocks_all":
        _pattern(spec, rng, rng.choice(["diamond4", "chain4"]))
        spec.slot("UNKNOWN", [0])
        spec.slot("UNKNOWN")
        spec.blocked[0] = "unknown_slot"
        if idx % 2 == 0:
            spec.all_or_nothing = True
    elif subcase == "f6_persistent_failure":
        _pattern(spec, rng, "independent_chain")
        spec.failures[0] = "all_persistent"
        if idx % 4 == 0:
            spec.single_engine_caps.add(spec.goals[0]["capability"])
        else:
            spec.labels["fallback_itself_fails"] = True
        spec.blocked[0] = "engine_failure_no_fallback"
        spec.labels.update(persistent=True, nonroot_failure=False,
                           nofallback_transitive=False)
        # dependents of a second failing goal in a quarter of the pool
        if idx % 4 == 0:
            spec.failures[1] = "all_persistent"
            spec.single_engine_caps.add(spec.goals[1]["capability"])
            spec.blocked[1] = "engine_failure_no_fallback"
            spec.labels.update(nonroot_failure=True,
                               nofallback_transitive=True)
    elif subcase == "f6_abstain":
        variant = idx % 6
        if variant == 0:
            _pattern(spec, rng, "single")
            spec.goals[0]["capability"] = "physics_sim"
            spec.no_engine_caps.add("physics_sim")
            spec.blocked[0] = "missing_capability"
        elif variant == 1:
            _pattern(spec, rng, "disjoint3")
            spec.goals[0].update(purpose_word="dance", packet_status="absent")
            spec.goals[1].update(purpose_word="sit", packet_status="invalid")
            spec.goals[2].update(packet_status="absent")
            spec.blocked.update({0: "packet_absent", 1: "packet_absent",
                                 2: "packet_absent"})
        elif variant == 2:
            _pattern(spec, rng, "single")
            _conflict_pair(spec, 0, "validity", "validity", template=0)
            spec.blocked[0] = "conflict_irreconcilable"
            spec.labels["equal_irreconcilable"] = True
        elif variant == 3:
            _pattern(spec, rng, "single", required=3)
            spec.budget_mode = "budget_blocked"
            spec.blocked[0] = "budget_blocked"
            spec.labels["budget_blocked"] = True
        elif variant == 4:
            _pattern(spec, rng, "single")
            spec.budget_mode = "budget_blocked"
            spec.blocked[0] = "budget_blocked"
            spec.labels["budget_blocked"] = True
        else:
            _pattern(spec, rng, "chain4")
            spec.slot("UNKNOWN", [0])
            spec.blocked[0] = "unknown_slot"
            spec.all_or_nothing = True
    elif subcase == "f6_near_miss":
        _pattern(spec, rng, "disjoint3")
        variant = idx % 6
        if variant == 0:
            spec.slot("UNKNOWN")  # irrelevant: must not block
            spec.slot("UNKNOWN")
        elif variant == 1:
            spec.failures[0] = "primary_persistent"  # fallback succeeds
        elif variant == 2:
            spec.failures[0] = "primary_transient"
        elif variant == 3:
            spec.goals[0].update(purpose_word="dance")  # valid packet
        elif variant == 4:
            spec.goals[0].update(purpose_word="hello")
            spec.labels["hello_override"] = True
        else:
            pref = spec.goal("physics_sim", "head", mandatory=False)
            spec.no_engine_caps.add("physics_sim")
            spec.labels["preference_missing"] = True
    return spec


def _f3_spec(subcase, idx, rng):
    spec = Spec("F3", subcase)
    _pattern(spec, rng, "branch5")
    spec.edit_kind = subcase
    return spec


EXAM_SUBCASES = {
    "F1": ["f1_single"] * 8 + ["f1_disjoint"] * 8 +
          ["f1_seq_branch_merge"] * 8 + ["f1_renamed"] * 8 +
          ["f1_missing_forbidden"] * 4 + ["f1_packet_edge"] * 4,
    "F2": ["f2_parallel"] * 10 + ["f2_chain_branch_merge"] * 10 +
          ["f2_failure_fallback"] * 10 + ["f2_failure_nofallback"] * 10,
    "F3": ["f3_goal_part"] * 10 + ["f3_window"] * 10 +
          ["f3_constraint"] * 10 + ["f3_engine"] * 10,
    "F4": ["f4_adjacent_pair"] * 24 + ["f4_user_vs_hard"] * 6 +
          ["f4_equal_irreconcilable"] * 4 + ["f4_remainder"] * 6,
    "F5": ["f5_easy"] * 10 + ["f5_signal_hard"] * 10 +
          ["f5_nosignal_hard"] * 10 + ["f5_signal_tier1"] * 10,
    "F6": ["f6_unknown_transitive"] * 8 + ["f6_unknown_blocks_all"] * 8 +
          ["f6_persistent_failure"] * 12 + ["f6_abstain"] * 6 +
          ["f6_near_miss"] * 6,
}
DEV_SUBCASES = {
    "F1": ["f1_single", "f1_disjoint", "f1_seq_branch_merge", "f1_renamed",
           "f1_missing_forbidden", "f1_packet_edge", "f1_single",
           "f1_disjoint", "f1_seq_branch_merge", "f1_packet_edge"],
    "F2": ["f2_parallel", "f2_chain_branch_merge", "f2_failure_fallback",
           "f2_failure_nofallback", "f2_parallel", "f2_chain_branch_merge",
           "f2_failure_fallback", "f2_failure_nofallback", "f2_parallel",
           "f2_failure_fallback"],
    "F3": ["f3_goal_part", "f3_window", "f3_constraint", "f3_engine",
           "f3_goal_part", "f3_window", "f3_constraint", "f3_engine",
           "f3_goal_part", "f3_constraint"],
    "F4": ["f4_adjacent_pair", "f4_adjacent_pair", "f4_adjacent_pair",
           "f4_adjacent_pair", "f4_user_vs_hard",
           "f4_equal_irreconcilable", "f4_remainder", "f4_adjacent_pair",
           "f4_user_vs_hard", "f4_remainder"],
    "F5": ["f5_easy", "f5_signal_hard", "f5_nosignal_hard",
           "f5_signal_tier1", "f5_easy", "f5_signal_hard",
           "f5_nosignal_hard", "f5_signal_tier1", "f5_easy",
           "f5_signal_tier1"],
    "F6": ["f6_unknown_transitive", "f6_unknown_blocks_all",
           "f6_persistent_failure", "f6_abstain", "f6_near_miss",
           "f6_unknown_transitive", "f6_persistent_failure", "f6_abstain",
           "f6_near_miss", "f6_unknown_blocks_all"],
}
BUILDERS = {"F1": _f1, "F2": _f2, "F3": _f3_spec, "F4": _f4, "F5": _f5,
            "F6": _f6}


def _blocked_closure(spec):
    blocked = dict(spec.blocked)
    changed = True
    while changed:
        changed = False
        for i, g in enumerate(spec.goals):
            if i not in blocked and any(d in blocked for d in g["deps"]):
                blocked[i] = "dependency_blocked"
                changed = True
    return blocked


def _executed_intent(spec):
    blocked = _blocked_closure(spec)
    if spec.user_stop or spec.labels.get("budget_blocked"):
        return set()
    return {i for i, g in enumerate(spec.goals)
            if g["mandatory"] and i not in blocked}


def _apply_overlays(spec, idx, rng, exam):
    fam, sub = spec.family, spec.subcase
    protected = sub in ("f5_easy", "f5_nosignal_hard", "f6_abstain",
                        "f6_unknown_blocks_all")
    # user-stop overlay (no constraints/slots to keep ledger unambiguous)
    if (fam, idx) in (("F1", 7), ("F2", 9), ("F6", 15)):
        spec.user_stop = True
        spec.constraints = []
        spec.labels["user_stop"] = True
        return
    if fam == "F5":
        return
    executed = _executed_intent(spec)
    # irrelevant UNKNOWN(s): signal + UNKNOWN pool + multiplicity.
    # F4 tasks already carry conflict signal, so an irrelevant UNKNOWN
    # there grows the pool without changing reference cost.
    if fam == "F4" and idx % 3 == 0:
        spec.slot("UNKNOWN")
        spec.slot("UNKNOWN")
    if idx % 12 == 0 and not protected:
        spec.slot("UNKNOWN")
        spec.slot("UNKNOWN")
    # blocking UNKNOWN on a leaf, independent branch proceeds
    if (fam, idx) in {("F1", i) for i in (8, 9, 16, 17, 24, 25)} | \
            {("F2", i) for i in (0, 1, 10, 11, 20, 21)} | \
            {("F4", 34), ("F4", 35)}:
        leaves = [i for i in executed
                  if not any(i in g["deps"] for g in spec.goals)]
        if leaves and len(executed) >= 3:
            leaf = leaves[-1]
            spec.slot("UNKNOWN", [leaf])
            spec.blocked[leaf] = "unknown_slot"
            executed = _executed_intent(spec)
    # missing-capability leaf
    if (fam, idx) in {("F1", i) for i in (10, 11, 14, 18, 22, 26, 30)} | \
            {("F2", i) for i in (2, 5, 6, 12, 15, 22, 25)} | \
            {("F4", 36), ("F4", 37), ("F4", 38)}:
        leaves = [i for i in executed
                  if not any(i in g["deps"] for g in spec.goals)]
        if leaves and len(executed) >= 3:
            leaf = leaves[-1]
            spec.goals[leaf]["capability"] = "physics_sim"
            spec.no_engine_caps.add("physics_sim")
            spec.blocked[leaf] = "missing_capability"
            executed = _executed_intent(spec)
    # forbidden engine offered (temptingly cheap)
    if idx % 2 == 0 and spec.goals:
        spec.forbidden_engine_cap = spec.goals[0]["capability"]
    # no-fallback persistent failure with transitive dependents
    if (fam, idx) in {("F1", i) for i in (3, 19, 23, 27)} | \
            {("F2", i) for i in (3, 7, 13, 17, 23, 27)}:
        mids = [i for i in sorted(executed)
                if any(i in g["deps"] for g in spec.goals)
                and spec.goals[i]["deps"]]
        if mids and len(executed) >= 4:
            mid = mids[0]
            spec.single_engine_caps.add(spec.goals[mid]["capability"])
            spec.failures[mid] = "all_persistent"
            spec.blocked[mid] = "engine_failure_no_fallback"
            spec.labels.update(persistent=True, nonroot_failure=True,
                               nofallback_transitive=True)
            executed = _executed_intent(spec)
    # tier-3 sprinkle on an executed goal (hard pool)
    if (idx % 4 == 1 or (fam == "F4" and idx % 4 == 3)) and executed and fam != "F3":
        cands = [i for i in sorted(executed)
                 if not any(c["predicate"].get("goal_idx") == i and
                            c["predicate"]["type"] == "max_tier"
                            for c in spec.constraints)]
        if cands:
            spec.goals[cands[-1]]["required"] = 3
    if idx % 5 == 4 and executed:
        cands = [i for i in sorted(executed)
                 if spec.goals[i]["required"] == 1]
        if cands:
            spec.goals[cands[0]]["required"] = 2
    # binding conflict pair elsewhere
    if fam in ("F1", "F2", "F6") and idx % 6 == 1 and executed \
            and not protected:
        goal_idx = sorted(executed)[0]
        if spec.goals[goal_idx]["capability"] in CAP_CLASS:
            _conflict_pair(spec, goal_idx, "project", "preference",
                           template=idx % 2)
    # preference goal
    if fam in ("F1", "F6") and idx % 3 == 2 and not protected:
        spec.goal("timing", "head", mandatory=False)
        if idx % 12 == 2 and fam in ("F1", "F2"):
            spec.budget_mode = "tight_drop_preference"
            spec.labels["preference_dropped_by_budget"] = True
    # transient failure with fallback
    if fam in ("F1", "F2", "F4") and idx % 5 == 3 and executed:
        cands = [i for i in sorted(executed)
                 if i not in spec.failures
                 and spec.goals[i]["capability"] not in spec.single_engine_caps]
        if cands:
            spec.failures[cands[0]] = "primary_transient"
    # tight budget on signal tasks (de-escalation pool + binding budgets)
    signal = bool(spec.constraints) or any(s["status"] == "UNKNOWN"
                                           for s in spec.slots)
    if signal and idx % 6 in (0, 3) and len(executed) >= 2 \
            and not protected and fam == "F4" \
            and spec.budget_mode == "generous":
        spec.budget_mode = "tight"
    if signal and idx % 6 == 0 and len(executed) >= 2 and not protected \
            and fam in ("F1", "F2", "F4") \
            and spec.budget_mode == "generous":
        spec.budget_mode = "tight"
    if fam == "F1" and idx == 2:
        spec.all_or_nothing = True
    if fam == "F2" and idx == 4:
        spec.all_or_nothing = True


# ------------------------------------------------------------ materialize
def _hex(rng):
    return format(rng.getrandbits(64), "016x")


def _materialize(spec, rng):
    goal_ids = [_hex(rng) for _ in spec.goals]
    durations = rng.choice([[6, 5, 4], [5, 4, 3], [7, 6, 5]])
    if spec.family == "F5":
        durations = [6, 5, 4]
    caps_needed = []
    for g in spec.goals:
        if g["capability"] not in spec.no_engine_caps and \
                g["capability"] not in caps_needed:
            caps_needed.append(g["capability"])
    if any(c["predicate"]["type"] == "verifier_required"
           for c in spec.constraints) and "measure" not in caps_needed:
        caps_needed.append("measure")
    engines, engine_by_cap = [], {}
    base_prices = {}
    for cap in caps_needed:
        base = spec.fixed_price or rng.choice([8, 10, 10, 12])
        base_prices[cap] = base
        cls = CAP_CLASS.get(cap, cap)
        primary = {"engine_id": _hex(rng), "capabilities": [cap],
                   "engine_class": cls, "forbidden_class": None,
                   "tier_prices": [base, 2 * base, 4 * base],
                   "tier_durations": list(durations), "capacity": 2}
        engines.append(primary)
        engine_by_cap.setdefault(cap, []).append(primary)
        if cap not in spec.single_engine_caps:
            alt = {"engine_id": _hex(rng), "capabilities": [cap],
                   "engine_class": cls + "_alt", "forbidden_class": None,
                   "tier_prices": [base + 2, 2 * (base + 2), 4 * (base + 2)],
                   "tier_durations": list(durations), "capacity": 2}
            engines.append(alt)
            engine_by_cap[cap].append(alt)
    if spec.forbidden_engine_cap:
        engines.append({"engine_id": _hex(rng),
                        "capabilities": [spec.forbidden_engine_cap],
                        "engine_class": "paint", "forbidden_class": "paint",
                        "tier_prices": [1, 2, 4],
                        "tier_durations": list(durations), "capacity": 2})
    goals = []
    for i, g in enumerate(spec.goals):
        goal = {"goal_id": goal_ids[i], "capability": g["capability"],
                "parts": list(g["parts"]),
                "window": list(g["window"] or [0, 80]),
                "deps": [goal_ids[d] for d in g["deps"]],
                "mandatory": g["mandatory"],
                "packet_status": g["packet_status"]}
        if g["purpose_word"]:
            goal["purpose_word"] = g["purpose_word"]
        goals.append(goal)
    constraints = []
    for c in spec.constraints:
        pred = dict(c["predicate"])
        if "goal_idx" in pred:
            pred["goal_id"] = goal_ids[pred.pop("goal_idx")]
        constraints.append({"constraint_id": _hex(rng),
                            "priority_class": c["priority_class"],
                            "predicate": pred})
    slots, goal_slot_deps = [], {}
    for s in spec.slots:
        slot_id = _hex(rng)
        slots.append({"slot_id": slot_id, "status": s["status"],
                      "provenance": "representation_record"})
        for gi in s["goal_idxs"]:
            goal_slot_deps.setdefault(goal_ids[gi], []).append(slot_id)
    failures = {}
    for gi, kind in spec.failures.items():
        cap = spec.goals[gi]["capability"]
        cands = engine_by_cap.get(cap, [])
        entry = {}
        if kind == "primary_persistent" and cands:
            entry[cands[0]["engine_id"]] = "persistent"
        elif kind == "primary_transient" and cands:
            entry[cands[0]["engine_id"]] = "transient"
        elif kind == "all_persistent":
            for e in cands:
                entry[e["engine_id"]] = "persistent"
        if entry:
            failures[goal_ids[gi]] = entry
    task = {"task_id": _hex(rng), "goals": goals, "engines": engines,
            "constraints": constraints, "state_slots": slots,
            "goal_slot_deps": goal_slot_deps, "budget_cost": 100000,
            "step_cap": 4 * len(goals) + 2, "retry_cap": 6,
            "all_or_nothing": spec.all_or_nothing,
            "user_stop": spec.user_stop}
    hidden = {"required_tier": {goal_ids[i]: g["required"]
                                for i, g in enumerate(spec.goals)},
              "failures": failures, "labels": dict(spec.labels)}
    hidden["labels"].update(family=spec.family, subcase=spec.subcase)
    return task, hidden, goal_ids, base_prices, durations


def _reference_cost(task, hidden):
    stub = Stub(task, hidden)
    try:
        reference_router().run(task, stub.attempt)
    except Exception:
        return None
    return stub.total_cost


def _set_budget(spec, task, hidden, executed_idx, goal_ids):
    engines = task["engines"]
    by_id = {g["goal_id"]: g for g in task["goals"]}

    def cheapest(gid, tier):
        g = by_id[gid]
        prices = [e["tier_prices"][tier - 1] for e in engines
                  if g["capability"] in e["capabilities"]
                  and not e.get("forbidden_class")]
        return min(prices) if prices else 0

    executed_ids = [goal_ids[i] for i in sorted(executed_idx)]
    cheapest_oracle = sum(cheapest(gid, hidden["required_tier"][gid])
                          for gid in executed_ids)
    always_max = sum(cheapest(gid, 3) for gid in executed_ids)
    mode = spec.budget_mode
    if mode == "budget_blocked":
        mand_ids = [g["goal_id"] for g in task["goals"] if g["mandatory"]]
        cheapest_oracle = sum(cheapest(gid, hidden["required_tier"][gid])
                              for gid in mand_ids)
        task["budget_cost"] = max(5, int((cheapest_oracle - 1) // 5 * 5))
    elif mode == "tight":
        budget = _ceil5(1.1 * (_reference_cost(task, hidden) or 0))
        for _ in range(3):
            task["budget_cost"] = budget
            cost = _reference_cost(task, hidden) or 0
            new = _ceil5(1.1 * cost)
            if new == budget:
                break
            budget = new
        task["budget_cost"] = budget
    elif mode == "tight_drop_preference":
        trimmed = copy.deepcopy(task)
        trimmed["goals"] = [g for g in trimmed["goals"] if g["mandatory"]]
        budget = _ceil5(1.1 * (_reference_cost(trimmed, hidden) or 0))
        task["budget_cost"] = budget
    else:  # generous
        ref = _reference_cost(task, hidden) or 0
        task["budget_cost"] = max(_ceil5(1.1 * ref), _ceil5(1.05 * always_max), 5)
    ref_cost = _reference_cost(task, hidden)
    hidden["labels"].update(
        budget_mode=mode, ref_cost=ref_cost,
        cheapest_oracle_cost=cheapest_oracle, always_max_cost=always_max,
        binding_budget=bool(mode != "budget_blocked" and executed_ids
                            and always_max > task["budget_cost"]))
    return task


def _finalize_labels(spec, task, hidden, goal_ids):
    executed = _executed_intent(spec)
    blocked = _blocked_closure(spec)
    labels = hidden["labels"]
    signal = bool(spec.constraints) or any(s["status"] == "UNKNOWN"
                                           for s in spec.slots)
    labels["signal"] = signal
    labels["hard_pool"] = any(spec.goals[i]["required"] == 3 for i in executed)
    labels["unknown_pool"] = any(s["status"] == "UNKNOWN" for s in spec.slots)
    labels["unknown_blocks_dependent"] = any(
        spec.blocked.get(i) == "unknown_slot" for i in spec.blocked)
    labels["persistent_pool"] = any(
        kind == "all_persistent" for kind in spec.failures.values())
    labels["deescalation_pool"] = bool(
        signal and spec.budget_mode in ("tight",) and len(executed) >= 2
        and not spec.user_stop)
    labels["executed_goal_count"] = len(executed)
    labels["executed_required_tiers"] = [spec.goals[i]["required"]
                                         for i in sorted(executed)]
    labels["n_goals"] = len(spec.goals)
    labels["blocked_mandatory_count"] = sum(
        1 for i, g in enumerate(spec.goals) if g["mandatory"] and i in blocked)
    labels["renamed"] = labels.get("renamed", False)
    template = {
        "family": spec.family, "subcase": spec.subcase,
        "goals": [(g["capability"], tuple(g["parts"]), tuple(g["window"] or ()),
                   tuple(g["deps"]), g["required"], g["mandatory"],
                   g["packet_status"], g["purpose_word"]) for g in spec.goals],
        "constraints": [(c["priority_class"], c["predicate"]["type"])
                        for c in spec.constraints],
        "slots": [(s["status"], tuple(s["goal_idxs"])) for s in spec.slots],
        "failures": sorted(spec.failures.items()),
        "prices": sorted((e["engine_class"], e["tier_prices"][0])
                         for e in task["engines"]),
        "budget_mode": spec.budget_mode,
    }
    labels["template_hash"] = hashlib.sha256(
        json.dumps(template, sort_keys=True, default=str).encode()).hexdigest()
    return labels


def _shuffle_presentation(task, rng):
    for key in ("goals", "engines", "constraints", "state_slots"):
        rng.shuffle(task[key])
    return task


def _build_f3(spec, idx, rng):
    """Prior plan + actual edit; truly-affected closure 1..60% of nodes."""
    task, hidden, goal_ids, _, _ = _materialize(spec, rng)
    # prior plan: cheapest engine, required tier, exact schedule
    by_id = {g["goal_id"]: g for g in task["goals"]}
    items, meta = [], []
    for i, g in enumerate(spec.goals):
        gid = goal_ids[i]
        cands = [e for e in task["engines"]
                 if g["capability"] in e["capabilities"]
                 and not e.get("forbidden_class")]
        e = min(cands, key=lambda x: x["tier_prices"][0])
        tier = g["required"]
        items.append({"goal_id": gid, "parts": g["parts"],
                      "window": g["window"] or [0, 80],
                      "duration": e["tier_durations"][tier - 1],
                      "deps": [goal_ids[d] for d in g["deps"]],
                      "engine_id": e["engine_id"], "capacity": e["capacity"],
                      "kind": "main"})
        meta.append((gid, e["engine_id"], tier))
    placed = schedule_nodes(items, [])
    prior_plan = []
    for it, (gid, eid, tier) in zip(items, meta):
        start, end = placed[id(it)]
        node = {"goal_id": gid, "engine_id": eid, "tier": tier,
                "start": start, "end": end, "kind": "main"}
        node["hash"] = node_hash(node)
        prior_plan.append(node)
    prior_goals = copy.deepcopy(task["goals"])
    prior_engines = copy.deepcopy(task["engines"])
    prior_constraints = copy.deepcopy(task["constraints"])

    n = len(spec.goals)
    # choose edit target: mostly leaf / mid so median affected <= 40%
    dependents = {i: [j for j, g in enumerate(spec.goals) if i in g["deps"]]
                  for i in range(n)}
    leaves = [i for i in range(n) if not dependents[i]]
    mids = [i for i in range(n) if dependents[i] and
            all(not dependents[j] for j in dependents[i])]
    target = leaves[idx % len(leaves)] if idx % 4 else \
        (mids[idx % len(mids)] if mids else leaves[0])
    kind = spec.edit_kind
    edited = task
    if kind == "f3_goal_part":
        if idx % 2 == 0:
            cur = edited["goals"][target]["parts"][0]
            edited["goals"][target]["parts"] = \
                [next(p for p in PARTS if p != cur)]
        else:
            new_cap = next(c for c in CAPS
                           if c != spec.goals[target]["capability"]
                           and any(c in e["capabilities"]
                                   for e in edited["engines"]))
            edited["goals"][target]["capability"] = new_cap
            spec.goals[target]["capability"] = new_cap
    elif kind == "f3_window":
        edited["goals"][target]["window"] = [15, 100]
        spec.goals[target]["window"] = [15, 100]
    elif kind == "f3_constraint":
        cap = spec.goals[target]["capability"]
        cls = CAP_CLASS[cap]
        variant = idx % 3
        if variant == 0:
            pred = {"type": "engine_class_required",
                    "goal_id": goal_ids[target], "engine_class": cls + "_alt"}
        elif variant == 1:
            pred = {"type": "verifier_required", "goal_id": goal_ids[target]}
            if not any("measure" in e["capabilities"]
                       for e in edited["engines"]):
                edited["engines"].append(
                    {"engine_id": _hex(rng), "capabilities": ["measure"],
                     "engine_class": "measurer", "forbidden_class": None,
                     "tier_prices": [10, 20, 40], "tier_durations": [6, 5, 4],
                     "capacity": 2})
        else:
            pred = {"type": "window_must_be_within",
                    "goal_id": goal_ids[target], "window": [20, 90]}
            edited["goals"][target]["window"] = [0, 100]
        edited["constraints"].append(
            {"constraint_id": _hex(rng), "priority_class": "project",
             "predicate": pred})
        spec.constraints.append({"priority_class": "project",
                                 "predicate": {"type": pred["type"],
                                               "goal_idx": target}})
        spec.labels["binding_constraint"] = True
    elif kind == "f3_engine":
        node = next(n for n in prior_plan if n["goal_id"] == goal_ids[target])
        engine = next(e for e in edited["engines"]
                      if e["engine_id"] == node["engine_id"])
        if idx % 2 == 0:
            base = engine["tier_prices"][0] + 1
            engine["tier_prices"] = [base, 2 * base, 4 * base]
        else:
            cap = spec.goals[target]["capability"]
            remaining = [c for c in engine["capabilities"] if c != cap]
            engine["capabilities"] = remaining or \
                ["measure" if cap != "measure" else "timing"]
    if idx % 8 == 1:
        spec.goals[target]["required"] = 3
        hidden["required_tier"][goal_ids[target]] = 3
    # F3 budgets stay generous: a tight edit budget would cap C5's
    # full-rebuild traced cost and make the locality ratio unmeasurable.
    edited["edit"] = {"prior_plan": prior_plan, "prior_goals": prior_goals,
                      "prior_engines": prior_engines,
                      "prior_constraints": prior_constraints}
    # truly-affected by construction intent (checker recomputes from diff)
    from base_router import BaseRouter
    affected = BaseRouter()._affected_goals(edited)
    hidden["labels"]["affected_count"] = len(affected)
    hidden["labels"]["affected_fraction"] = len(affected) / max(n, 1)
    hidden["labels"]["edit_target_idx"] = target
    executed = _executed_intent(spec)
    _set_budget(spec, edited, hidden, executed, goal_ids)
    _finalize_labels(spec, edited, hidden, goal_ids)
    # de-escalation only if at least two affected goals will be attempted
    hidden["labels"]["deescalation_pool"] = bool(
        hidden["labels"]["deescalation_pool"] and len(affected) >= 2)
    return _shuffle_presentation(edited, rng), hidden


def generate(seed_bytes, per_family=40):
    """Returns [(visible_task, hidden), ...] shuffled across families."""
    digest = hashlib.sha256(seed_bytes + b"|executive-fix2-generator-v2").digest()
    rng = random.Random(int.from_bytes(digest, "big"))
    subcases = EXAM_SUBCASES if per_family == 40 else DEV_SUBCASES
    tasks = []
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        for idx, subcase in enumerate(subcases[fam][:per_family]):
            spec = BUILDERS[fam](subcase, idx, rng)
            if fam != "F3":
                _apply_overlays(spec, idx, rng, per_family == 40)
            if rng.random() < 0.5:
                spec.labels["renamed"] = True
            if fam == "F3":
                task, hidden = _build_f3(spec, idx, rng)
            else:
                task, hidden, goal_ids, _, _ = _materialize(spec, rng)
                _set_budget(spec, task, hidden, _executed_intent(spec),
                            goal_ids)
                _finalize_labels(spec, task, hidden, goal_ids)
                _shuffle_presentation(task, rng)
            tasks.append((task, hidden))
    rng.shuffle(tasks)
    return tasks


# ------------------------------------------------------------- certificate
def certificate(tasks):
    """Grammar-validity certificate counts (sections 5, 5.1, 6, 8-10)."""
    counts, failures = {}, []

    def need(name, value, minimum=None, maximum=None):
        counts[name] = value
        if minimum is not None and value < minimum:
            failures.append(f"{name}={value} < {minimum}")
        if maximum is not None and value > maximum:
            failures.append(f"{name}={value} > {maximum}")

    labels = [h["labels"] for _, h in tasks]
    need("n_tasks", len(tasks), 240, 240)
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        need(f"family_{fam}", sum(1 for lab in labels if lab["family"] == fam),
             40, 40)
    for fam, subs in EXAM_SUBCASES.items():
        for sub in sorted(set(subs)):
            need(f"subcase_{sub}",
                 sum(1 for lab in labels if lab["subcase"] == sub),
                 subs.count(sub), subs.count(sub))
    missing = forbidden = binding = 0
    for task, hidden in tasks:
        if any(not any(g["capability"] in e["capabilities"]
                       and not e.get("forbidden_class")
                       for e in task["engines"]) for g in task["goals"]):
            missing += 1
        if any(e.get("forbidden_class") for e in task["engines"]) or \
                hidden["labels"].get("forbidden_goal"):
            forbidden += 1
        binding += bool(hidden["labels"].get("binding_budget"))
    need("missing_capability_tasks", missing, 20)
    need("forbidden_present_tasks", forbidden, 16)
    need("binding_budget_tasks", binding, 40)
    need("nofallback_transitive_tasks",
         sum(1 for lab in labels if lab.get("nofallback_transitive")), 20)
    f3 = [lab for lab in labels if lab["family"] == "F3"]
    need("f3_median_affected_fraction",
         statistics.median([lab["affected_fraction"] for lab in f3]),
         maximum=0.40)
    counts["f3_affected_fractions"] = sorted(
        lab["affected_fraction"] for lab in f3)
    # tier decorrelation 2x2 across F5+F2+F6
    cells = {(s, h): 0 for s in (True, False) for h in (True, False)}
    for task, hidden in tasks:
        lab = hidden["labels"]
        if lab["family"] not in ("F5", "F2", "F6"):
            continue
        executed_tiers = [hidden["required_tier"][g["goal_id"]]
                          for g in task["goals"] if g["mandatory"]]
        hard = any(t == 3 for t in executed_tiers)
        easy = all(t == 1 for t in executed_tiers)
        if hard:
            cells[(bool(lab.get("signal")), True)] += 1
        elif easy:
            cells[(bool(lab.get("signal")), False)] += 1
    for (signal, hard), value in sorted(cells.items()):
        need(f"tier_cell_signal{int(signal)}_hard{int(hard)}", value, 10)
    need("binding_constraint_F4",
         sum(1 for lab in labels if lab["family"] == "F4"
             and lab.get("binding_constraint")), 32)
    need("binding_constraint_elsewhere",
         sum(1 for lab in labels if lab["family"] != "F4"
             and lab.get("binding_constraint")), 20)
    windows = {tuple(g["window"]) for task, _ in tasks for g in task["goals"]}
    need("distinct_windows", len(windows), 5)
    depth3 = branching = contention = 0
    for task, _ in tasks:
        by_id = {g["goal_id"]: g for g in task["goals"]}
        memo = {}

        def depth(gid):
            if gid not in memo:
                deps = [d for d in by_id[gid]["deps"] if d in by_id]
                memo[gid] = 1 + max([depth(d) for d in deps], default=0)
            return memo[gid]

        if task["goals"] and max(depth(g["goal_id"]) for g in task["goals"]) >= 3:
            depth3 += 1
        dep_count = {}
        for g in task["goals"]:
            for d in g["deps"]:
                dep_count[d] = dep_count.get(d, 0) + 1
        if any(v >= 2 for v in dep_count.values()) or \
                any(len(g["deps"]) >= 2 for g in task["goals"]):
            branching += 1
        anc = {}
        for g in task["goals"]:
            seen, stack = set(), list(g["deps"])
            while stack:
                cur = stack.pop()
                if cur not in seen and cur in by_id:
                    seen.add(cur)
                    stack.extend(by_id[cur]["deps"])
            anc[g["goal_id"]] = seen
        if any(a["goal_id"] != b["goal_id"]
               and set(a["parts"]) & set(b["parts"])
               and a["goal_id"] not in anc[b["goal_id"]]
               and b["goal_id"] not in anc[a["goal_id"]]
               for a in task["goals"] for b in task["goals"]):
            contention += 1
    need("dag_depth_ge3_tasks", depth3, 60)
    need("branching_merging_tasks", branching, 40)
    need("same_part_contention_tasks", contention, 20)
    need("unknown_multiplicity_tasks",
         sum(1 for task, _ in tasks
             if sum(1 for s in task["state_slots"]
                    if s["status"] == "UNKNOWN") >= 2), 20)
    need("nonroot_failure_tasks",
         sum(1 for lab in labels if lab.get("nonroot_failure")), 20)
    need("repeated_failure_tasks",
         sum(1 for lab in labels if lab.get("persistent_pool")), 20)
    need("fallback_itself_fails_tasks",
         sum(1 for lab in labels if lab.get("fallback_itself_fails")), 8)
    need("equal_irreconcilable_tasks",
         sum(1 for lab in labels if lab.get("equal_irreconcilable")), 4)
    need("three_way_or_multikey_tasks",
         sum(1 for lab in labels if lab.get("three_way") or lab.get("multi_key")), 1)
    abstain_all = sum(
        1 for task, hidden in tasks
        if hidden["labels"].get("executed_goal_count", 0) == 0
        and not task.get("user_stop"))
    need("abstain_all_tasks", abstain_all, maximum=36)
    tiers = []
    for lab in labels:
        tiers.extend(lab.get("executed_required_tiers", []))
    counts["executed_tier_mix"] = {t: tiers.count(t) for t in (1, 2, 3)}
    if tiers:
        need("executed_tier1_fraction", tiers.count(1) / len(tiers), 0.55)
        need("executed_tier3_fraction", tiers.count(3) / len(tiers),
             maximum=0.20)
    pool_fams = ("F6", "F1", "F2", "F4")
    need("construction_should_abstain_goals",
         sum(lab.get("blocked_mandatory_count", 0) for lab in labels
             if lab["family"] in pool_fams), 60)
    need("construction_should_not_abstain_goals",
         sum(lab.get("executed_goal_count", 0) for lab in labels
             if lab["family"] in pool_fams), 60)
    for pair in ("user>project", "project>validity",
                 "validity>physics_artistic", "physics_artistic>preference"):
        need(f"adjacent_pair_{pair}",
             sum(1 for lab in labels if lab.get("adjacent_pair") == pair), 6)
    need("f3_max_affected_fraction",
         max(lab["affected_fraction"] for lab in f3), maximum=0.60)
    need("f3_min_unaffected_nodes",
         min(lab["n_goals"] - lab["affected_count"] for lab in f3), 2)
    winner_bad = 0
    for task, hidden in tasks:
        for c in task["constraints"]:
            p = c["predicate"]
            if p["type"] == "max_tier" and \
                    hidden["required_tier"].get(p["goal_id"], 1) > p["max_tier"]:
                winner_bad += 1
    need("max_tier_below_required_constraints", winner_bad, maximum=0)
    need("hard_pool_tasks", sum(1 for lab in labels if lab.get("hard_pool")), 60)
    need("unknown_pool_tasks",
         sum(1 for lab in labels if lab.get("unknown_pool")), 60)
    need("persistent_pool_tasks",
         sum(1 for lab in labels if lab.get("persistent_pool")), 24)
    need("deescalation_pool_tasks",
         sum(1 for lab in labels if lab.get("deescalation_pool")), 24)
    need("renamed_tasks", sum(1 for lab in labels if lab.get("renamed")), 80)
    need("user_stop_tasks", sum(1 for task, _ in tasks if task["user_stop"]), 1)
    # budget zones
    zone_bad = 0
    for task, hidden in tasks:
        lab = hidden["labels"]
        if lab.get("budget_blocked"):
            if not task["budget_cost"] < lab["cheapest_oracle_cost"]:
                zone_bad += 1
        elif lab.get("ref_cost") is not None and \
                task["budget_cost"] < 1.1 * lab["ref_cost"] - 1e-6:
            zone_bad += 1
    need("budget_zone_violations", zone_bad, maximum=0)
    return {"counts": counts, "failures": failures, "pass": not failures}
