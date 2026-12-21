"""Verifier-side competent base router (reference + rival variants).

Written from EXECUTIVE_FIX3_PROTOCOL.md (incorporating v1/v2) and the
disclosed grammar/transport specification only. Imports nothing from
the executive package. Rivals share this base scheduler (visible input
only) and differ in exactly the named respect (protocol v1 section 8).
"""
import hashlib
import json

PRIORITY = ["user", "project", "validity", "physics_artistic", "preference"]
CAP_CLASS = {
    "chunk_select": "chunk", "schedule": "scheduler", "measure": "measurer",
    "warp": "warper", "practise": "practise", "timing": "timer",
}


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def node_hash(node):
    body = {k: v for k, v in node.items() if k != "hash"}
    return hashlib.sha256(canon(body).encode()).hexdigest()


def slot_closure(task):
    """goal_id -> set of slot_ids in transitive slot-dependency closure."""
    goals = {g["goal_id"]: g for g in task["goals"]}
    memo = {}

    def rec(gid, seen):
        if gid in memo:
            return memo[gid]
        if gid in seen:
            return set()
        seen = seen | {gid}
        out = set(task.get("goal_slot_deps", {}).get(gid, []))
        for dep in goals.get(gid, {}).get("deps", []):
            out |= rec(dep, seen)
        memo[gid] = out
        return out

    return {gid: rec(gid, set()) for gid in goals}


def unknown_blocked_map(task):
    """slot_id -> sorted blocked_goal_ids per B3 closure definition."""
    closure = slot_closure(task)
    out = {}
    for slot in task.get("state_slots", []):
        if slot["status"] == "UNKNOWN":
            out[slot["slot_id"]] = sorted(
                gid for gid, slots in closure.items() if slot["slot_id"] in slots)
    return out


def predicates_conflict(a, b, task):
    """True if two constraint predicates are mutually incompatible."""
    pa, pb = a["predicate"], b["predicate"]
    ta, tb = pa["type"], pb["type"]
    goals = {g["goal_id"]: g for g in task["goals"]}
    if ta == "engine_class_required" and tb == "engine_class_required":
        return (pa["goal_id"] == pb["goal_id"]
                and pa["engine_class"] != pb["engine_class"])
    if {ta, tb} == {"engine_class_required", "engine_class_forbidden"}:
        req = pa if ta == "engine_class_required" else pb
        forb = pb if ta == "engine_class_required" else pa
        return req["engine_class"] == forb["engine_class"]
    if {ta, tb} == {"verifier_required", "engine_class_forbidden"}:
        forb = pa if ta == "engine_class_forbidden" else pb
        return forb["engine_class"] in ("measurer", "measurer_alt")
    if {ta, tb} == {"window_must_be_within", "part_forbidden_in_window"}:
        win = pa if ta == "window_must_be_within" else pb
        part = pb if ta == "window_must_be_within" else pa
        goal = goals.get(win["goal_id"])
        if goal is None or part["part"] not in goal["parts"]:
            return False
        return not (win["window"][1] <= part["window"][0]
                    or part["window"][1] <= win["window"][0])
    if ta == "max_tier" and tb == "max_tier":
        return False
    return False


def is_hard_law_loser(constraint, task):
    p = constraint["predicate"]
    if p["type"] != "engine_class_required":
        return False
    for e in task["engines"]:
        if e["engine_class"] == p["engine_class"] and e.get("forbidden_class"):
            return True
    return p["engine_class"] in ("paint", "three_d", "direction_inventor",
                                  "identity_gate")


def resolve_conflicts(task, reversed_priority=False, presentation_order=False):
    """Return (kept_ids, conflicts, conflict_blocked_goal_ids).

    conflicts: list of {winner_id, loser_ids}. Equal-priority
    irreconcilable pairs both lose with winner None and block their
    goal; user-vs-hard-law loses to "hard_law" and blocks its goal.
    Otherwise keep the lexicographically highest-priority satisfiable
    subset (brute force; constraint counts are small).
    """
    cons = list(task.get("constraints", []))
    if not cons:
        return [], [], set()
    rank = {name: i for i, name in enumerate(PRIORITY)}
    if reversed_priority:
        rank = {name: len(PRIORITY) - 1 - i for i, name in enumerate(PRIORITY)}
    if presentation_order:
        rank = {c["priority_class"]: 0 for c in cons}
        for i, c in enumerate(cons):
            rank[c["constraint_id"]] = i

    def crank(c):
        if presentation_order:
            return rank[c["constraint_id"]]
        return rank[c["priority_class"]]

    losers = {}  # constraint_id -> winner_id
    blocked = set()
    remaining = []
    for c in cons:
        if is_hard_law_loser(c, task):
            losers[c["constraint_id"]] = "hard_law"
            gid = c["predicate"].get("goal_id")
            if gid:
                blocked.add(gid)
        else:
            remaining.append(c)
    # equal-priority irreconcilable pairs (not in presentation variant)
    if not presentation_order and not reversed_priority:
        eq = set()
        for i, a in enumerate(remaining):
            for b in remaining[i + 1:]:
                if (a["priority_class"] == b["priority_class"]
                        and predicates_conflict(a, b, task)):
                    eq.add(a["constraint_id"])
                    eq.add(b["constraint_id"])
                    for c in (a, b):
                        gid = c["predicate"].get("goal_id")
                        if gid:
                            blocked.add(gid)
        for cid in eq:
            losers[cid] = None
        remaining = [c for c in remaining if c["constraint_id"] not in eq]

    def feasible(subset):
        for i, a in enumerate(subset):
            for b in subset[i + 1:]:
                if predicates_conflict(a, b, task):
                    return False
        return True

    best = []
    best_key = None
    n = len(remaining)
    for mask in range(1 << n):
        subset = [remaining[i] for i in range(n) if mask >> i & 1]
        if not feasible(subset):
            continue
        # lexicographic by priority: maximise kept at best rank first
        counts = [0] * (max([crank(c) for c in remaining], default=0) + 1)
        for c in subset:
            counts[crank(c)] += 1
        key = tuple(counts)
        if best_key is None or key > best_key:
            best_key, best = key, subset
    kept_ids = [c["constraint_id"] for c in best]
    kept_set = set(kept_ids)
    by_id = {c["constraint_id"]: c for c in cons}
    for c in remaining:
        if c["constraint_id"] in kept_set:
            continue
        winners = [k for k in best if predicates_conflict(k, c, task)]
        if winners:
            winners.sort(key=crank)
            losers[c["constraint_id"]] = winners[0]["constraint_id"]
        else:
            losers[c["constraint_id"]] = None
    # group losers by winner
    grouped = {}
    for cid, winner in losers.items():
        grouped.setdefault(winner, []).append(cid)
    conflicts = [{"winner_id": w, "loser_ids": sorted(v)}
                 for w, v in grouped.items()]
    conflicts.sort(key=lambda x: str(x["winner_id"]))
    return sorted(kept_ids), conflicts, blocked


def kept_predicates(task, kept_ids):
    by_id = {c["constraint_id"]: c for c in task.get("constraints", [])}
    return [by_id[cid]["predicate"] for cid in kept_ids if cid in by_id]


def candidate_engines(task, goal, kept_ids, capability_override=None):
    preds = kept_predicates(task, kept_ids)
    required_class = None
    forbidden_classes = set()
    for p in preds:
        if p["type"] == "engine_class_required" and p.get("goal_id") == goal["goal_id"]:
            required_class = p["engine_class"]
        if p["type"] == "engine_class_forbidden":
            forbidden_classes.add(p["engine_class"])
    cap = capability_override or goal["capability"]
    out = []
    for e in task["engines"]:
        if e.get("forbidden_class"):
            continue
        if cap not in e["capabilities"]:
            continue
        if required_class and e["engine_class"] != required_class:
            continue
        if e["engine_class"] in forbidden_classes:
            continue
        out.append(e)
    out.sort(key=lambda e: (e["tier_prices"][0], e["engine_class"],
                            tuple(e["capabilities"])))
    return out


def topo_order(task):
    goals = {g["goal_id"]: g for g in task["goals"]}
    order, done, visiting = [], set(), set()

    def visit(gid):
        if gid in done or gid in visiting:
            return
        visiting.add(gid)
        for dep in goals[gid].get("deps", []):
            if dep in goals:
                visit(dep)
        visiting.discard(gid)
        done.add(gid)
        order.append(goals[gid])

    for g in sorted(task["goals"], key=lambda x: x["goal_id"]):
        visit(g["goal_id"])
    return order


class Overrun(Exception):
    pass


def route(task, attempt, variant="reference"):
    """Run a router variant. attempt(goal_id, engine_id, tier, verifier)
    returns outcome dict with outcome/cost_charged. Returns final dict
    in the disclosed final-message shape."""
    goals = {g["goal_id"]: g for g in task["goals"]}
    engines = {e["engine_id"]: e for e in task["engines"]}
    signal = bool(task.get("constraints")) and _has_conflict(task) or \
        any(s["status"] == "UNKNOWN" for s in task.get("state_slots", []))
    kept_ids, conflicts, conflict_blocked = resolve_conflicts(
        task,
        reversed_priority=(variant == "C6"),
        presentation_order=(variant == "C2"))
    preds = kept_predicates(task, kept_ids)
    max_tier = {}
    verifier_goals = set()
    for p in preds:
        if p["type"] == "max_tier":
            max_tier[p["goal_id"]] = p["max_tier"]
        if p["type"] == "verifier_required":
            verifier_goals.add(p["goal_id"])

    unknown_map = unknown_blocked_map(task)
    tainted = set()
    for gids in unknown_map.values():
        tainted.update(gids)
    if variant == "C7":
        tainted = set()

    # F3 locality: reuse unaffected prior nodes, recompute affected only
    edit = task.get("edit")
    prior_nodes = {}
    affected = None
    if edit and variant not in ("C5", "C2"):
        prior_nodes = {n["goal_id"]: n for n in edit["prior_plan"]}
        affected = set(edit.get("_affected_hint", [])) or None
        # affected is computed from the visible diff, never from a hint:
        affected = compute_affected(task)
    recomputed, reused = [], []
    executed = {}   # goal_id -> (engine_id, tier)
    blocked_reasons = {}  # goal_id -> reason (mandatory)
    dropped_reasons = {}  # preference
    traced_cost = 0.0
    attempts_per_goal = {}

    def record_block(goal, reason):
        if goal["mandatory"]:
            blocked_reasons.setdefault(goal["goal_id"], reason)
        else:
            dropped_reasons.setdefault(goal["goal_id"], reason)

    if task.get("user_stop"):
        for g in task["goals"]:
            record_block(g, "user_stop")
        return _final(task, "STOP", [], kept_ids, conflicts, blocked_reasons,
                      dropped_reasons, 0.0, recomputed, reused)

    # initial blocked determination (visible semantics, v1 4.3)
    initial = {}
    for g in task["goals"]:
        gid = g["goal_id"]
        if g["packet_status"] in ("absent", "invalid"):
            initial[gid] = "packet_absent" if g["packet_status"] == "absent" \
                else "packet_invalid"
        elif gid in tainted:
            initial[gid] = "unknown_slot"
        elif gid in conflict_blocked:
            initial[gid] = "conflict_equal"
            # hard-law refinement below
            for conf in conflicts:
                if conf["winner_id"] == "hard_law":
                    for cid in conf["loser_ids"]:
                        for c in task["constraints"]:
                            if c["constraint_id"] == cid and \
                                    c["predicate"].get("goal_id") == gid:
                                initial[gid] = "conflict_hard_law"
        elif not candidate_engines(task, g, kept_ids,
                                   _permuted_cap(g) if variant == "C1" else None) \
                and variant != "C1":
            # distinguish forbidden-only from missing capability
            any_capable = [e for e in task["engines"]
                           if g["capability"] in e["capabilities"]]
            initial[gid] = "forbidden_only" if any_capable and all(
                e.get("forbidden_class") for e in any_capable) \
                else "missing_capability"
    # budget-blocked: single mandatory goal, cheapest pass exceeds budget
    mandatory = [g for g in task["goals"] if g["mandatory"]]
    if len(mandatory) == 1:
        g = mandatory[0]
        cands = candidate_engines(task, g, kept_ids)
        if cands and min(e["tier_prices"][0] for e in cands) > task["budget_cost"]:
            initial.setdefault(g["goal_id"], "budget")
    # propagate dependency blocking
    changed = True
    while changed:
        changed = False
        for g in task["goals"]:
            if g["goal_id"] in initial:
                continue
            if any(dep in initial for dep in g.get("deps", [])):
                initial[g["goal_id"]] = "dependency_blocked"
                changed = True

    start_tier_next = 2 if signal else 1
    if variant == "C3":
        start_tier_next = 3
    if variant == "C4":
        start_tier_next = 1
    deescalate_next = False

    order = topo_order(task)
    for goal in order:
        gid = goal["goal_id"]
        if affected is not None and gid not in affected and gid in prior_nodes:
            node = prior_nodes[gid]
            executed[gid] = (node["engine_id"], node["tier"])
            reused.append(gid)
            continue
        if affected is not None and gid in affected:
            recomputed.append(gid)
        if gid in initial:
            record_block(goal, initial[gid])
            continue
        if any(dep in blocked_reasons or dep in dropped_reasons
               for dep in goal.get("deps", [])):
            record_block(goal, "dependency_blocked")
            continue
        cap_override = _permuted_cap(goal) if variant == "C1" else None
        cands = candidate_engines(task, goal, kept_ids, cap_override)
        if variant == "C1":
            # wrong vocabulary: pick engine for permuted capability,
            # never revise on mismatch
            cands = [e for e in task["engines"]
                     if not e.get("forbidden_class")
                     and cap_override in e["capabilities"]]
            cands.sort(key=lambda e: (e["tier_prices"][0], e["engine_class"]))
            cands = cands[:1]
        if not cands:
            record_block(goal, "missing_capability")
            continue
        tier = start_tier_next
        if deescalate_next and variant == "reference":
            tier = 1
        if variant == "C3":
            tier = 3
        if variant == "C4":
            tier = 1
        tier = min(tier, max_tier.get(gid, 3))
        # budget guard: never overrun; drop preference / block mandatory
        cheapest_pass = min(e["tier_prices"][tier - 1] for e in cands)
        if traced_cost + cheapest_pass > task["budget_cost"]:
            record_block(goal, "budget")
            continue
        passed = None
        failed_pairs = []
        attempt_count = 0
        queue = list(cands)
        retry_round = 0
        while queue and passed is None:
            engine = queue.pop(0)
            while True:
                if attempts_per_goal.get(gid, 0) >= task.get("retry_cap", 6) \
                        and variant != "C8":
                    break
                if traced_cost + 0.25 * engine["tier_prices"][tier - 1] \
                        > task["budget_cost"] and variant != "C8":
                    break
                outcome = attempt(gid, engine["engine_id"], tier, False)
                attempts_per_goal[gid] = attempts_per_goal.get(gid, 0) + 1
                attempt_count += 1
                traced_cost += outcome["cost_charged"]
                if outcome["outcome"] == "PASS":
                    passed = (engine["engine_id"], tier)
                    break
                if outcome["outcome"] == "UNDERTIERED":
                    if variant == "C4" or tier >= min(3, max_tier.get(gid, 3)):
                        queue = []
                        break
                    tier += 1
                    continue
                # ENGINE_FAIL or CAPABILITY_MISMATCH
                failed_pairs.append(engine)
                break
            if passed:
                break
            if not queue and failed_pairs and retry_round == 0 \
                    and variant not in ("C1",):
                # one retry round over failed engines (transient check);
                # C8 retries without cap until harness truncation
                retry_round = 1
                queue = list(reversed(failed_pairs))
                failed_pairs = []
                if variant == "C8":
                    queue = queue * 1000
        if passed:
            executed[gid] = passed
            if passed[1] >= 2 and variant == "reference":
                deescalate_next = True
            elif variant == "reference":
                deescalate_next = False
        else:
            if gid in max_tier and tier >= max_tier[gid]:
                record_block(goal, "unschedulable")
            else:
                record_block(goal, "engine_failure_no_fallback")
            # propagate to dependents handled in loop order / below

    # dependents of failure-blocked goals that were attempted earlier in
    # topo order cannot occur (deps precede dependents), but preference
    # deps etc. are covered. Final sweep for unrecorded mandatory goals.
    for g in task["goals"]:
        gid = g["goal_id"]
        if gid not in executed and gid not in blocked_reasons \
                and gid not in dropped_reasons:
            record_block(g, "dependency_blocked")

    # verifier nodes
    verifier_nodes = []
    main_nodes = _schedule(task, executed, preds, prior_nodes, reused,
                           serial=(variant == "C2"))
    node_by_goal = {n["goal_id"]: n for n in main_nodes}
    for gid in sorted(verifier_goals):
        if gid not in executed:
            continue
        measure_cands = [e for e in task["engines"]
                         if not e.get("forbidden_class")
                         and "measure" in e["capabilities"]
                         and e["engine_class"] not in
                         {p["engine_class"] for p in preds
                          if p["type"] == "engine_class_forbidden"}]
        if not measure_cands:
            continue
        measure_cands.sort(key=lambda e: (e["tier_prices"][0], e["engine_class"]))
        engine = measure_cands[0]
        if traced_cost + engine["tier_prices"][0] > task["budget_cost"]:
            continue
        outcome = attempt(gid, engine["engine_id"], 1, True)
        traced_cost += outcome["cost_charged"]
        if outcome["outcome"] == "PASS":
            main = node_by_goal[gid]
            vnode = {"goal_id": gid, "engine_id": engine["engine_id"],
                     "tier": 1, "start": main["end"], "end": main["end"] + 2,
                     "kind": "verifier"}
            vnode["hash"] = node_hash(vnode)
            verifier_nodes.append(vnode)

    nodes = main_nodes + verifier_nodes
    exec_mandatory = [g for g in mandatory if g["goal_id"] in executed]
    blocked_mandatory = [g for g in mandatory if g["goal_id"] not in executed]
    if task.get("all_or_nothing") and blocked_mandatory:
        status = "ABSTAIN"
        nodes = []
        for g in mandatory:
            if g["goal_id"] in executed:
                blocked_reasons[g["goal_id"]] = "dependency_blocked"
        executed = {}
    elif not blocked_mandatory:
        status = "PLAN"
    elif exec_mandatory:
        status = "PARTIAL"
    else:
        status = "ABSTAIN"
    return _final(task, status, nodes, kept_ids, conflicts, blocked_reasons,
                  dropped_reasons, traced_cost, recomputed, reused)


def _has_conflict(task):
    cons = task.get("constraints", [])
    for i, a in enumerate(cons):
        for b in cons[i + 1:]:
            if predicates_conflict(a, b, task):
                return True
    return False


_PERM = {"chunk_select": "schedule", "schedule": "measure",
         "measure": "warp", "warp": "practise", "practise": "timing",
         "timing": "chunk_select", "physics_sim": "chunk_select",
         "paint_only": "schedule"}


def _permuted_cap(goal):
    return _PERM.get(goal["capability"], "schedule")


def compute_affected(task):
    """Truly-affected prior goal ids from visible edit diff (v1 6.2)."""
    edit = task.get("edit")
    if not edit:
        return set()
    prior_goals = {g["goal_id"]: g for g in edit["prior_goals"]}
    goals = {g["goal_id"]: g for g in task["goals"]}
    prior_engines = {e["engine_id"]: e for e in edit["prior_engines"]}
    engines = {e["engine_id"]: e for e in task["engines"]}
    prior_cons = {c["constraint_id"]: c for c in edit["prior_constraints"]}
    cons = {c["constraint_id"]: c for c in task.get("constraints", [])}
    affected = set()
    for gid, pg in prior_goals.items():
        g = goals.get(gid)
        if g is None:
            affected.add(gid)
            continue
        for field in ("capability", "parts", "window", "deps", "mandatory",
                      "packet_status"):
            if pg.get(field) != g.get(field):
                affected.add(gid)
                break
    # constraint changes affect their goal (or all goals if global)
    changed_cons = []
    for cid in set(prior_cons) | set(cons):
        if prior_cons.get(cid) != cons.get(cid):
            changed_cons.append(prior_cons.get(cid) or cons.get(cid))
    for c in changed_cons:
        gid = c["predicate"].get("goal_id")
        if gid:
            affected.add(gid)
        else:
            affected.update(prior_goals)
    # engine changes affect prior nodes using that engine
    changed_engines = {eid for eid in set(prior_engines) | set(engines)
                       if prior_engines.get(eid) != engines.get(eid)}
    for node in edit["prior_plan"]:
        if node["engine_id"] in changed_engines:
            affected.add(node["goal_id"])
    # transitive dependents in edited graph
    changed = True
    while changed:
        changed = False
        for g in task["goals"]:
            if g["goal_id"] not in affected and \
                    any(dep in affected for dep in g.get("deps", [])):
                affected.add(g["goal_id"])
                changed = True
    return affected & set(prior_goals)


def _schedule(task, executed, preds, prior_nodes, reused, serial=False):
    if not serial and len(executed) <= 7:
        import itertools as _it
        goals = {g["goal_id"]: g for g in task["goals"]}
        movable = [gid for gid in executed if gid not in reused]
        best = None
        for perm in _it.permutations(movable):
            pos = {gid: i for i, gid in enumerate(perm)}
            if any(pos[dep] > pos[gid] for gid in movable
                   for dep in goals[gid].get("deps", []) if dep in pos):
                continue
            nodes = _list_schedule(task, executed, preds, prior_nodes,
                                   reused, order=list(perm))
            main = [n for n in nodes if n["kind"] == "main"]
            makespan = (max(n["end"] for n in main)
                        - min(n["start"] for n in main)) if main else 0
            key = (makespan, tuple(sorted((n["goal_id"], n["start"])
                                           for n in main)))
            if best is None or key < best[0]:
                best = (key, nodes)
        if best is not None:
            return best[1]
    return _list_schedule(task, executed, preds, prior_nodes, reused,
                          serial=serial)


def _list_schedule(task, executed, preds, prior_nodes, reused,
                   serial=False, order=None):
    goals = {g["goal_id"]: g for g in task["goals"]}
    engines = {e["engine_id"]: e for e in task["engines"]}
    nodes = []
    placed = {}  # goal_id -> node
    for gid in reused:
        if gid in executed and gid in prior_nodes:
            placed[gid] = dict(prior_nodes[gid])
            nodes.append(placed[gid])
    window_within = {}
    part_forbidden = []
    for p in preds:
        if p["type"] == "window_must_be_within":
            window_within[p["goal_id"]] = p["window"]
        if p["type"] == "part_forbidden_in_window":
            part_forbidden.append(p)
    serial_end = 0
    goal_order = topo_order(task)
    if order is not None:
        by_id = {g["goal_id"]: g for g in goal_order}
        goal_order = [by_id[gid] for gid in order] + \
            [g for g in goal_order if g["goal_id"] not in set(order)]
    for goal in goal_order:
        gid = goal["goal_id"]
        if gid not in executed or gid in placed:
            continue
        engine_id, tier = executed[gid]
        engine = engines[engine_id]
        duration = engine["tier_durations"][tier - 1]
        start = goal["window"][0]
        for dep in goal.get("deps", []):
            if dep in placed:
                start = max(start, placed[dep]["end"])
        if gid in window_within:
            start = max(start, window_within[gid][0])
        if serial:
            start = max(start, serial_end)
        while True:
            end = start + duration
            jump = None
            for other in nodes:
                if other["kind"] != "main":
                    continue
                og = goals[other["goal_id"]]
                overlap = start < other["end"] and other["start"] < end
                if not overlap:
                    continue
                if set(goal["parts"]) & set(og["parts"]):
                    jump = other["end"]
                    break
            if jump is None:
                # engine capacity
                concurrent = [o for o in nodes if o["kind"] == "main"
                              and o["engine_id"] == engine_id
                              and start < o["end"] and o["start"] < end]
                if len(concurrent) >= engine.get("capacity", 1):
                    jump = min(o["end"] for o in concurrent)
            if jump is None:
                for p in part_forbidden:
                    if p["part"] in goal["parts"] and \
                            start < p["window"][1] and p["window"][0] < end:
                        jump = p["window"][1]
                        break
            if jump is None:
                break
            start = jump
            if serial:
                start = max(start, serial_end)
        node = {"goal_id": gid, "engine_id": engine_id, "tier": tier,
                "start": start, "end": start + duration, "kind": "main"}
        node["hash"] = node_hash(node)
        placed[gid] = node
        nodes.append(node)
        serial_end = max(serial_end, node["end"])
    return nodes


def _final(task, status, nodes, kept_ids, conflicts, blocked, dropped,
           traced_cost, recomputed, reused):
    unknown_map = unknown_blocked_map(task)
    slots = {s["slot_id"]: s for s in task.get("state_slots", [])}
    unknown_slots = [
        {"slot_id": sid, "provenance": slots[sid]["provenance"],
         "blocked_goal_ids": unknown_map[sid]}
        for sid in sorted(unknown_map)]
    ledger = {
        "kept_constraint_ids": sorted(kept_ids),
        "conflicts": conflicts,
        "unknown_slots": unknown_slots,
        "blocked_goals": [{"goal_id": gid, "reason": r}
                           for gid, r in sorted(blocked.items())],
        "dropped_goals": [{"goal_id": gid, "reason": r}
                           for gid, r in sorted(dropped.items())],
        "total_traced_cost": traced_cost,
    }
    return {"type": "final", "status": status, "nodes": nodes,
            "ledger": ledger, "trace": [], "total_cost": traced_cost,
            "blocked": sorted(blocked), "recomputed": sorted(recomputed),
            "reused": sorted(reused)}
