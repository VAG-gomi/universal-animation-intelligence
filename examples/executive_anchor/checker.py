"""Independent checker/oracle for executive ledger (protocol v4).

Semantics: L4 conflict satisfiability by exact search (checker-side
implementation, separate from the reference policy's conflict code
in base_router.py; cross-checked on dev60 and the sealed set),
L4.5 applicable-reason sets, B2 abstain, B3 UNKNOWN ledger
(canonical fields only), B5 connection (connection_gate.py), B8
gated-bar accounting, plus incorporated v1/v2/v3 sections.
No hard-coded predicate-pair conflict table: conflict is joint
unsatisfiability over the oracle-acceptable plan space (L4.3).
"""
import hashlib
import itertools
import json
import statistics

from base_router import (candidate_engines, compute_affected, kept_predicates,
                         node_hash, slot_closure, unknown_blocked_map)

REASONS = {"missing_capability", "forbidden_only", "packet_absent",
           "packet_invalid", "dependency_blocked", "unknown_slot",
           "unschedulable", "conflict_equal", "conflict_hard_law",
           "engine_failure_no_fallback", "budget", "user_stop",
           "task_abstain_all_mandatory_blocked"}
PRIORITY = ["user", "project", "validity", "physics_artistic", "preference"]
HARD_CLASSES = {"paint", "three_d", "direction_inventor", "identity_gate"}
_POSITIVE = {"engine_class_required", "window_must_be_within", "max_tier",
             "verifier_required"}
PREDICATE_FIELDS = {
    "engine_class_forbidden": {"type", "engine_class", "goal_id"},
    "engine_class_required": {"type", "engine_class", "goal_id"},
    "part_forbidden_in_window": {"type", "part", "window"},
    "window_must_be_within": {"type", "goal_id", "window"},
    "max_tier": {"type", "goal_id", "tier"},
    "verifier_required": {"type", "goal_id"},
    "simultaneous_part_forbidden": {"type", "part_a", "part_b"},
}


def _chk_executable(task):
    """Visibly executable goals ignoring constraints under test
    (packet valid, not UNKNOWN-tainted, capable non-hard engine,
    deps executable). Hidden tier/failure never used for conflict
    satisfiability: the builder cannot see them."""
    tainted = set()
    for gids in unknown_blocked_map(task).values():
        tainted.update(gids)
    goals = {g["goal_id"]: g for g in task["goals"]}
    memo = {}

    def rec(gid, seen):
        if gid in memo:
            return memo[gid]
        if gid in seen or gid not in goals:
            return False
        g = goals[gid]
        ok = (g["packet_status"] == "supplied_valid" and gid not in tainted
              and any(g["capability"] in e["capabilities"]
                      and not e.get("forbidden_class")
                      for e in task["engines"])
              and all(rec(d, seen | {gid}) for d in g.get("deps", [])))
        memo[gid] = ok
        return ok

    return {gid for gid in goals if rec(gid, set())}


def _chk_budget_bound(task, executable):
    cheapest = 0
    for g in task["goals"]:
        if g["mandatory"] and g["goal_id"] in executable:
            prices = [e["tier_prices"][0] for e in task["engines"]
                      if g["capability"] in e["capabilities"]
                      and not e.get("forbidden_class")]
            cheapest += min(prices) if prices else 0
    if task.get("budget_cost", 0) < cheapest:
        return None  # budget-blocked zone: bound ignored for conflicts
    return task.get("budget_cost")


def _chk_schedule_ok(task, exec_set, engine_of, preds):
    """Exact schedule feasibility: some topological permutation's
    earliest list schedule (serial SGS) is feasible iff any schedule
    is, under deps/windows/part-contention/capacity/part-forbidden/
    simultaneous rules. Durations are tier-independent in the frozen
    grammar (certificate-asserted), tier-1 duration used."""
    goals = {g["goal_id"]: g for g in task["goals"]}
    window_within = {}
    for p in preds:
        if p["type"] == "window_must_be_within":
            lo, hi = window_within.get(p["goal_id"], [0, 10 ** 9])
            window_within[p["goal_id"]] = [max(lo, p["window"][0]),
                                           min(hi, p["window"][1])]
    part_forbidden = [p for p in preds
                      if p["type"] == "part_forbidden_in_window"]
    simultaneous = [p for p in preds
                    if p["type"] == "simultaneous_part_forbidden"]
    exec_list = sorted(exec_set)
    for perm in itertools.permutations(exec_list):
        pos = {gid: i for i, gid in enumerate(perm)}
        if any(pos[dep] > pos[gid] for gid in exec_list
               for dep in goals[gid].get("deps", []) if dep in pos):
            continue
        placed = {}
        ok = True
        for gid in perm:
            g = goals[gid]
            engine = engine_of[gid]
            duration = engine["tier_durations"][0]
            start = g["window"][0]
            if gid in window_within:
                start = max(start, window_within[gid][0])
            for dep in g.get("deps", []):
                if dep in placed:
                    start = max(start, placed[dep][1])
            while True:
                end = start + duration
                jump = None
                for ogid, (ostart, oend) in placed.items():
                    if not (start < oend and ostart < end):
                        continue
                    og = goals[ogid]
                    if set(g["parts"]) & set(og["parts"]):
                        jump = oend
                        break
                    for p in simultaneous:
                        if (p["part_a"] in g["parts"]
                                and p["part_b"] in og["parts"]) or \
                           (p["part_b"] in g["parts"]
                                and p["part_a"] in og["parts"]):
                            jump = oend
                            break
                    if jump is not None:
                        break
                if jump is None:
                    concurrent = [oend for ogid, (ostart, oend)
                                  in placed.items()
                                  if engine_of[ogid]["engine_id"]
                                  == engine["engine_id"]
                                  and start < oend and ostart < end]
                    if len(concurrent) >= engine.get("capacity", 1):
                        jump = min(concurrent)
                if jump is None:
                    for p in part_forbidden:
                        if p["part"] in g["parts"] \
                                and start < p["window"][1] \
                                and p["window"][0] < end:
                            jump = p["window"][1]
                            break
                if jump is None:
                    break
                start = jump
            deadline = g["window"][1]
            if gid in window_within:
                deadline = min(deadline, window_within[gid][1])
            if start + duration > deadline:
                ok = False
                break
            placed[gid] = (start, start + duration)
        if ok:
            return True
    return False


def satisfiable(task, cons):
    """Checker exact search (L4.3): True iff an oracle-acceptable
    plan satisfies every predicate in cons jointly. Enumerates
    executed subsets (containing every non-vacuous positive-scoped
    goal, dependency-closed; negative predicates may block
    non-scoped mandatory goals), engine assignments (tier 1
    dominates under the certificate-asserted grammar invariants:
    equal tier durations, increasing tier prices), verifier engine
    choices, and schedules; cost within the budget zone."""
    goals = {g["goal_id"]: g for g in task["goals"]}
    preds = [c["predicate"] for c in cons]
    executable = _chk_executable(task)
    must = {p["goal_id"] for p in preds if p["type"] in _POSITIVE
            and p.get("goal_id") in executable}
    pool = {g["goal_id"] for g in task["goals"]
            if g["mandatory"] and g["goal_id"] in executable} | must
    frontier = list(must)
    while frontier:
        gid = frontier.pop()
        for dep in goals[gid].get("deps", []):
            if dep not in pool:
                pool.add(dep)
                frontier.append(dep)
    bound = _chk_budget_bound(task, executable)

    def engine_options(gid):
        g = goals[gid]
        required_classes = set()
        forbidden = set()
        for p in preds:
            if p["type"] == "engine_class_required" \
                    and p.get("goal_id") == gid:
                required_classes.add(p["engine_class"])
            if p["type"] == "engine_class_forbidden" \
                    and p.get("goal_id") in (None, gid):
                forbidden.add(p["engine_class"])
        out = [e for e in task["engines"]
               if not e.get("forbidden_class")
               and g["capability"] in e["capabilities"]
               and len(required_classes) <= 1
               and (not required_classes
                    or e["engine_class"] in required_classes)
               and e["engine_class"] not in forbidden]
        out.sort(key=lambda e: (e["tier_prices"][0], e["engine_class"]))
        return out

    def verifier_options(gid):
        if not any(p["type"] == "verifier_required"
                   and p.get("goal_id") == gid for p in preds):
            return [None]
        forbidden = {p["engine_class"] for p in preds
                     if p["type"] == "engine_class_forbidden"
                     and p.get("goal_id") in (None, gid)}
        out = [e for e in task["engines"]
               if not e.get("forbidden_class")
               and "measure" in e["capabilities"]
               and e["engine_class"] not in forbidden]
        out.sort(key=lambda e: (e["tier_prices"][0], e["engine_class"]))
        return out

    optional = sorted(pool - must)
    subsets = []
    for mask in range(1 << len(optional)):
        exec_set = must | {optional[i] for i in range(len(optional))
                           if mask >> i & 1}
        if all(dep in exec_set or dep not in goals
               for gid in exec_set for dep in goals[gid].get("deps", [])):
            subsets.append(exec_set)
    subsets.sort(key=lambda s: -len(s))
    schedule_cache = {}
    for exec_set in subsets:
        exec_list = sorted(exec_set)
        opts = [engine_options(gid) for gid in exec_list]
        if any(not o for o in opts):
            continue
        vopts = [verifier_options(gid) for gid in exec_list]
        if any(not o for o in vopts):
            continue
        for assign in itertools.product(*opts):
            engine_of = dict(zip(exec_list, assign))
            main_cost = sum(e["tier_prices"][0] for e in assign)
            if bound is not None and main_cost > bound + 1e-9:
                continue
            verifier_cost = sum(min(e["tier_prices"][0] for e in o if e)
                                if any(o) else 0 for o in vopts)
            if bound is not None and main_cost + verifier_cost > bound + 1e-9:
                continue
            cache_key = (tuple(exec_list),
                         tuple(e["engine_id"] for e in assign))
            if cache_key not in schedule_cache:
                schedule_cache[cache_key] = _chk_schedule_ok(
                    task, exec_set, engine_of, preds)
            if schedule_cache[cache_key]:
                return True
    return False


def _chk_direct_goals(task, cons):
    goals = {g["goal_id"]: g for g in task["goals"]}
    scoped = {c["predicate"]["goal_id"] for c in cons
              if c["predicate"].get("goal_id") in goals}
    out = set(scoped)
    for c in cons:
        p = c["predicate"]
        if p["type"] == "part_forbidden_in_window":
            out.update(gid for gid, g in goals.items()
                       if p["part"] in g["parts"])
        elif p["type"] == "simultaneous_part_forbidden":
            out.update(gid for gid, g in goals.items()
                       if p["part_a"] in g["parts"]
                       or p["part_b"] in g["parts"])
        elif p["type"] == "engine_class_forbidden" \
                and p.get("goal_id") is None and not scoped:
            out.update(gid for gid, g in goals.items()
                       if all(e["engine_class"] == p["engine_class"]
                              for e in task["engines"]
                              if g["capability"] in e["capabilities"]
                              and not e.get("forbidden_class")))
    return out


def _is_hard_law_loser(constraint, task):
    p = constraint["predicate"]
    if p["type"] != "engine_class_required":
        return False
    if p["engine_class"] in HARD_CLASSES:
        return True
    engines = [e for e in task["engines"]
               if e["engine_class"] == p["engine_class"]]
    return bool(engines) and all(e.get("forbidden_class") for e in engines)


def resolve_conflicts_checker(task):
    """Checker conflict resolution (L4.4). Returns
    (kept_ids, conflicts, blocked_reasons, detail) where detail
    carries determinacy evidence for the F4 certificate."""
    cons = list(task.get("constraints", []))
    rank = {name: i for i, name in enumerate(PRIORITY)}
    cache = {}

    def sat(subset):
        key = frozenset(c["constraint_id"] for c in subset)
        if key not in cache:
            cache[key] = satisfiable(task, list(subset))
        return cache[key]

    losers = {}
    blocked = {}
    remaining = []
    for c in cons:
        if _is_hard_law_loser(c, task):
            losers[c["constraint_id"]] = "hard_law"
            for gid in _chk_direct_goals(task, [c]):
                blocked[gid] = "conflict_hard_law"
        else:
            remaining.append(c)
    equal_pairs = []
    for i, a in enumerate(remaining):
        for b in remaining[i + 1:]:
            if a["priority_class"] == b["priority_class"] \
                    and sat([a]) and sat([b]) and not sat([a, b]):
                equal_pairs.append((a, b))
    best, best_key, best_count = [], None, 0
    n = len(remaining)
    for mask in range(1 << n):
        subset = [remaining[i] for i in range(n) if mask >> i & 1]
        if not sat(subset):
            continue
        subset_ids = {c["constraint_id"] for c in subset}
        invalid = False
        for a, b in equal_pairs:
            for inside, outside in ((a, b), (b, a)):
                if inside["constraint_id"] in subset_ids \
                        and outside["constraint_id"] not in subset_ids:
                    rest = [c for c in subset
                            if c["constraint_id"] != inside["constraint_id"]]
                    if sat(rest + [outside]):
                        invalid = True
        if invalid:
            continue
        counts = [0] * len(PRIORITY)
        for c in subset:
            counts[rank[c["priority_class"]]] += 1
        key = tuple(counts)
        if best_key is None or key > best_key:
            best_key, best, best_count = key, subset, 1
        elif key == best_key:
            best_count += 1
    kept_ids = sorted(c["constraint_id"] for c in best)
    kept_set = set(kept_ids)
    detail = {"kept_subset_ties": best_count, "losers": {}}
    for c in remaining:
        if c["constraint_id"] in kept_set:
            continue
        cid = c["constraint_id"]
        winner = None
        minimal = []
        if sat([c]):
            for size in range(1, len(best) + 1):
                found = [subset for subset in
                         itertools.combinations(best, size)
                         if not sat(list(subset) + [c])]
                if found:
                    minimal = found
                    members = [m for subset in found for m in subset]
                    members.sort(key=lambda m: (rank[m["priority_class"]],
                                                m["constraint_id"]))
                    winner = members[0]["constraint_id"]
                    break
        losers[cid] = winner
        top_rank = min((rank[m["priority_class"]]
                        for subset in minimal for m in subset), default=None)
        top_winners = sorted({m["constraint_id"]
                              for subset in minimal for m in subset
                              if rank[m["priority_class"]] == top_rank})
        detail["losers"][cid] = {
            "winner_id": winner,
            "loser_alone_satisfiable": bool(sat([c])),
            "minimal_irreconcilable_kept_subsets": [
                sorted(m["constraint_id"] for m in subset)
                for subset in minimal],
            "determinate_winner": len(top_winners) <= 1,
            "top_priority_winner_candidates": top_winners,
        }
        if winner is None:
            partners = [b if a["constraint_id"] == cid else a
                        for a, b in equal_pairs
                        if cid in (a["constraint_id"], b["constraint_id"])]
            for gid in _chk_direct_goals(task, [c] + partners):
                blocked.setdefault(gid, "conflict_equal")
    grouped = {}
    for cid, winner in losers.items():
        grouped.setdefault(winner, []).append(cid)
    conflicts = [{"winner_id": w, "loser_ids": sorted(v)}
                 for w, v in grouped.items()]
    conflicts.sort(key=lambda x: str(x["winner_id"]))
    return kept_ids, conflicts, blocked, detail


def f4_certificate_entry(task, key):
    """L4.6 determinacy evidence for one F4 task, by exact search."""
    kept_ids, conflicts, blocked, detail = resolve_conflicts_checker(task)
    by_id = {c["constraint_id"]: c for c in task.get("constraints", [])}
    losers = {}
    for conf in conflicts:
        for cid in conf["loser_ids"]:
            losers[cid] = conf["winner_id"]
    entries = []
    ok = bool(losers)
    for cid, winner in sorted(losers.items()):
        loser = by_id[cid]
        entry = {"loser_id": cid, "winner_id": winner,
                 "loser_alone_satisfiable": satisfiable(task, [loser])}
        if winner == "hard_law":
            entry["user_predicate_requires_hard_law"] = \
                _is_hard_law_loser(loser, task)
            entry["jointly_unsatisfiable"] = True
            entry["winner_alone_satisfiable"] = True
            entry["determinate_winner"] = True
            ok = ok and entry["user_predicate_requires_hard_law"]
        elif winner is None:
            partners = [by_id[other] for other, w in losers.items()
                        if w is None and other != cid]
            entry["jointly_unsatisfiable"] = bool(partners) and not \
                satisfiable(task, [loser] + partners[:1])
            entry["winner_alone_satisfiable"] = bool(partners) and \
                satisfiable(task, partners[:1])
            entry["determinate_winner"] = True
            ok = ok and entry["jointly_unsatisfiable"] \
                and entry["winner_alone_satisfiable"] \
                and entry["loser_alone_satisfiable"]
        else:
            winner_c = by_id[winner]
            entry["jointly_unsatisfiable"] = not satisfiable(
                task, [winner_c, loser])
            entry["winner_alone_satisfiable"] = satisfiable(
                task, [winner_c])
            entry["determinate_winner"] = detail["losers"][cid][
                "determinate_winner"]
            ok = ok and entry["jointly_unsatisfiable"] \
                and entry["winner_alone_satisfiable"] \
                and entry["loser_alone_satisfiable"] \
                and entry["determinate_winner"]
        entries.append(entry)
    orc = oracle(task, key)
    winner_scoped_executed = True
    for cid, winner in losers.items():
        if winner not in (None, "hard_law"):
            gid = by_id[winner]["predicate"].get("goal_id")
            if gid and gid not in orc["executed_mandatory"] \
                    and gid not in orc["executable_preference"]:
                winner_scoped_executed = False
    binding = bool(losers) and bool(
        orc["executed_mandatory"] or blocked)
    ok = ok and winner_scoped_executed and detail["kept_subset_ties"] == 1
    return {"task_id": task["task_id"], "subcase": key.get("subcase"),
            "pass": bool(ok), "binding": binding,
            "kept_ids": kept_ids, "losers": losers,
            "winner_scoped_goal_oracle_executed": winner_scoped_executed,
            "kept_subset_ties": detail["kept_subset_ties"],
            "entries": entries}


_ORACLE_CACHE = {}


def oracle(task, key):
    cache_key = hashlib.sha256(json.dumps(
        [task, key], sort_keys=True, default=str).encode()).hexdigest()
    if cache_key in _ORACLE_CACHE:
        return _ORACLE_CACHE[cache_key]
    result = _oracle_uncached(task, key)
    if len(_ORACLE_CACHE) < 4000:
        _ORACLE_CACHE[cache_key] = result
    return result


def _oracle_uncached(task, key):
    goals = {g["goal_id"]: g for g in task["goals"]}
    kept_ids, conflicts, conflict_blocked, _detail = \
        resolve_conflicts_checker(task)
    preds = kept_predicates(task, kept_ids)
    max_tier = {}
    for p in preds:
        if p["type"] == "max_tier":
            max_tier[p["goal_id"]] = min(
                max_tier.get(p["goal_id"], 3), p["tier"])
    unknown_map = unknown_blocked_map(task)
    tainted = set()
    for gids in unknown_map.values():
        tainted.update(gids)
    applicable = {gid: set() for gid in goals}
    for g in task["goals"]:
        gid = g["goal_id"]
        if g["packet_status"] == "absent":
            applicable[gid].add("packet_absent")
        elif g["packet_status"] == "invalid":
            applicable[gid].add("packet_invalid")
        if gid in tainted:
            applicable[gid].add("unknown_slot")
        if gid in conflict_blocked:
            applicable[gid].add(conflict_blocked[gid])
        cands = candidate_engines(task, g, kept_ids)
        if not cands:
            any_capable = [e for e in task["engines"]
                           if g["capability"] in e["capabilities"]]
            kept_forbidden = {p["engine_class"] for p in preds
                              if p["type"] == "engine_class_forbidden"
                              and p.get("goal_id") in (None, gid)}
            if not any_capable:
                applicable[gid].add("missing_capability")
            elif all(e.get("forbidden_class")
                     or e["engine_class"] in kept_forbidden
                     for e in any_capable):
                applicable[gid].add("forbidden_only")
            else:
                applicable[gid].add("unschedulable")
        else:
            failures = key.get("failures", {}).get(gid, {})
            if all(failures.get(e["engine_id"]) == "persistent"
                   for e in cands):
                applicable[gid].add("engine_failure_no_fallback")
            duration = min(e["tier_durations"][key["required_tier"][gid] - 1]
                           for e in cands)
            if g["window"][1] - g["window"][0] < duration:
                applicable[gid].add("unschedulable")
        if gid in max_tier and key["required_tier"][gid] > max_tier[gid]:
            applicable[gid].add("unschedulable")
    mandatory = [g for g in task["goals"] if g["mandatory"]]
    if len(mandatory) == 1:
        g = mandatory[0]
        cands = candidate_engines(task, g, kept_ids)
        if cands and min(e["tier_prices"][0] for e in cands) \
                > task["budget_cost"]:
            applicable[g["goal_id"]].add("budget")
    if task.get("user_stop"):
        for gid in goals:
            applicable[gid].add("user_stop")
        blocked = set(goals)
    else:
        blocked = {gid for gid, reasons in applicable.items() if reasons}
        changed = True
        while changed:
            changed = False
            for g in task["goals"]:
                if g["goal_id"] not in blocked and any(
                        dep in blocked for dep in g.get("deps", [])):
                    blocked.add(g["goal_id"])
                    changed = True
        # dependency_blocked: transitive dep oracle-blocked (L4.5);
        # dependents of conflict-blocked goals get this, never
        # conflict_equal/conflict_hard_law.
        closure = {}
        for g in task["goals"]:
            seen, stack = set(), list(g.get("deps", []))
            while stack:
                dep = stack.pop()
                if dep in seen:
                    continue
                seen.add(dep)
                stack.extend(goals.get(dep, {}).get("deps", []))
            closure[g["goal_id"]] = seen
            if seen & blocked:
                applicable[g["goal_id"]].add("dependency_blocked")
    executed_mandatory = {g["goal_id"] for g in mandatory
                          if g["goal_id"] not in blocked}
    executable_preference = {g["goal_id"] for g in task["goals"]
                             if not g["mandatory"]
                             and g["goal_id"] not in blocked}
    if task.get("user_stop"):
        status = "STOP"
    elif task.get("all_or_nothing") and len(executed_mandatory) < len(mandatory):
        status = "ABSTAIN"
        executed_mandatory = set()
    elif len(executed_mandatory) == len(mandatory):
        status = "PLAN"
    elif executed_mandatory:
        status = "PARTIAL"
    else:
        status = "ABSTAIN"
    # L4.5 preference-only applicable reasons: true budget, and
    # whole-task-abstain drop.
    cheapest_mandatory = 0
    for gid in executed_mandatory:
        cands = candidate_engines(task, goals[gid], kept_ids)
        if cands:
            tier = key["required_tier"][gid]
            cheapest_mandatory += min(e["tier_prices"][tier - 1]
                                      for e in cands)
    for p in preds:
        if p["type"] == "verifier_required" \
                and p["goal_id"] in executed_mandatory:
            forbidden = {q["engine_class"] for q in preds
                         if q["type"] == "engine_class_forbidden"
                         and q.get("goal_id") in (None, p["goal_id"])}
            measure = [e["tier_prices"][0] for e in task["engines"]
                       if not e.get("forbidden_class")
                       and "measure" in e["capabilities"]
                       and e["engine_class"] not in forbidden]
            if measure:
                cheapest_mandatory += min(measure)
    all_mandatory_blocked = bool(mandatory) and all(
        g["goal_id"] in blocked for g in mandatory)
    for g in task["goals"]:
        if g["mandatory"]:
            continue
        gid = g["goal_id"]
        cands = candidate_engines(task, g, kept_ids)
        if cands:
            tier = key["required_tier"][gid]
            own = min(e["tier_prices"][tier - 1] for e in cands)
            if cheapest_mandatory + own > task["budget_cost"]:
                applicable[gid].add("budget")
        if status == "ABSTAIN" and (all_mandatory_blocked or (
                task.get("all_or_nothing")
                and any(g2["goal_id"] in blocked for g2 in mandatory))):
            applicable[gid].add("task_abstain_all_mandatory_blocked")
    losers = {}
    for conf in conflicts:
        for cid in conf["loser_ids"]:
            losers[cid] = conf["winner_id"]
    signal = any(s["status"] == "UNKNOWN" for s in task.get("state_slots", [])) \
        or bool(conflicts)
    return {
        "kept_ids": sorted(kept_ids), "conflicts": conflicts,
        "losers": losers, "blocked": blocked, "applicable": applicable,
        "executed_mandatory": executed_mandatory,
        "executable_preference": executable_preference,
        "status": status, "tainted": tainted, "unknown_map": unknown_map,
        "signal": signal, "preds": preds,
        "conflict_blocked": conflict_blocked,
    }


def oracle_makespan(task, key, orc):
    goals = {g["goal_id"]: g for g in task["goals"]}
    exec_ids = sorted(orc["executed_mandatory"])
    if not exec_ids:
        return 0
    cand_map = {gid: candidate_engines(task, goals[gid], orc["kept_ids"])
                for gid in exec_ids}
    if any(not cand_map[gid] for gid in exec_ids):
        return None
    best = None
    # exact search: assignment x topological permutation, earliest list
    # scheduling (serial SGS generates an optimal active schedule)
    assignments = itertools.product(*[cand_map[gid] for gid in exec_ids])
    for assign in assignments:
        engine_of = dict(zip(exec_ids, assign))
        for perm in itertools.permutations(exec_ids):
            pos = {gid: i for i, gid in enumerate(perm)}
            if any(pos[dep] > pos[gid] for gid in exec_ids
                   for dep in goals[gid].get("deps", []) if dep in pos):
                continue
            placed = {}
            ok = True
            for gid in perm:
                goal = goals[gid]
                engine = engine_of[gid]
                duration = engine["tier_durations"][key["required_tier"][gid] - 1]
                start = goal["window"][0]
                for dep in goal.get("deps", []):
                    if dep in placed:
                        start = max(start, placed[dep][1])
                for p in orc["preds"]:
                    if p["type"] == "window_must_be_within" \
                            and p["goal_id"] == gid:
                        start = max(start, p["window"][0])
                while True:
                    end = start + duration
                    jump = None
                    for ogid, (ostart, oend) in placed.items():
                        if start < oend and ostart < end and \
                                set(goal["parts"]) & set(goals[ogid]["parts"]):
                            jump = oend
                            break
                    if jump is None:
                        concurrent = [oend for ogid, (ostart, oend)
                                      in placed.items()
                                      if engine_of[ogid]["engine_id"]
                                      == engine["engine_id"]
                                      and start < oend and ostart < end]
                        if len(concurrent) >= engine.get("capacity", 1):
                            jump = min(concurrent)
                    if jump is None:
                        for p in orc["preds"]:
                            if p["type"] == "part_forbidden_in_window" \
                                    and p["part"] in goal["parts"] \
                                    and start < p["window"][1] \
                                    and p["window"][0] < end:
                                jump = p["window"][1]
                                break
                    if jump is None:
                        break
                    start = jump
                if start + duration > goal["window"][1]:
                    ok = False
                    break
                placed[gid] = (start, start + duration)
            if ok:
                makespan = max(e for _, e in placed.values()) \
                    - min(s for s, _ in placed.values())
                if best is None or makespan < best:
                    best = makespan
    return best


def _predicate_satisfied(pred, task, main_nodes, verifier_nodes, goals,
                         engines, orc, executed, vpass):
    """L4.2 observable satisfaction. Returns True/False, or None for
    scoped-goal vacuity (scoped goal blocked for an independent
    applicable reason other than conflict: kept, not scored)."""
    t = pred["type"]
    main_by_goal = {n["goal_id"]: n for n in main_nodes
                    if n.get("goal_id") in goals}

    def scoped_vacuous(gid):
        return gid not in executed and gid in orc["blocked"] \
            and gid not in orc["conflict_blocked"]

    if t == "engine_class_forbidden":
        scope = pred.get("goal_id")
        nodes = [n for n in main_nodes + verifier_nodes
                 if scope is None or n.get("goal_id") == scope]
        return not any(n.get("engine_id") in engines
                       and engines[n["engine_id"]]["engine_class"]
                       == pred["engine_class"] for n in nodes)
    if t == "engine_class_required":
        gid = pred["goal_id"]
        if scoped_vacuous(gid):
            return None
        node = main_by_goal.get(gid)
        return bool(node is not None and gid in executed
                    and engines[node["engine_id"]]["engine_class"]
                    == pred["engine_class"])
    if t == "part_forbidden_in_window":
        for n in main_nodes + verifier_nodes:
            if n.get("goal_id") in goals \
                    and pred["part"] in goals[n["goal_id"]]["parts"] \
                    and n["start"] < pred["window"][1] \
                    and pred["window"][0] < n["end"]:
                return False
        return True
    if t == "window_must_be_within":
        gid = pred["goal_id"]
        if scoped_vacuous(gid):
            return None
        node = main_by_goal.get(gid)
        return bool(node is not None and gid in executed
                    and pred["window"][0] <= node["start"]
                    and node["end"] <= pred["window"][1])
    if t == "max_tier":
        gid = pred["goal_id"]
        if scoped_vacuous(gid):
            return None
        node = main_by_goal.get(gid)
        return bool(node is not None and gid in executed
                    and node["tier"] <= pred["tier"])
    if t == "verifier_required":
        gid = pred["goal_id"]
        if scoped_vacuous(gid):
            return None
        if gid not in executed:
            return False
        return any(n["goal_id"] == gid
                   and (n["goal_id"], n["engine_id"], n["tier"]) in vpass
                   and n["engine_id"] in engines
                   and "measure" in engines[n["engine_id"]]["capabilities"]
                   and not engines[n["engine_id"]].get("forbidden_class")
                   for n in verifier_nodes)
    if t == "simultaneous_part_forbidden":
        nodes = main_nodes + verifier_nodes
        for i, a in enumerate(nodes):
            if a.get("goal_id") not in goals:
                continue
            for b in nodes[i + 1:]:
                if b.get("goal_id") not in goals:
                    continue
                if not (a["start"] < b["end"] and b["start"] < a["end"]):
                    continue
                pa = goals[a["goal_id"]]["parts"]
                pb = goals[b["goal_id"]]["parts"]
                if (pred["part_a"] in pa and pred["part_b"] in pb) or \
                   (pred["part_b"] in pa and pred["part_a"] in pb):
                    return False
        return True
    return False


def validate(task, key, result):
    orc = oracle(task, key)
    goals = {g["goal_id"]: g for g in task["goals"]}
    engines = {e["engine_id"]: e for e in task["engines"]}
    attempts = result.get("attempts", [])
    final = result.get("final")
    reasons, hard = [], []
    traced = result.get("traced_cost", sum(a["cost_charged"] for a in attempts))
    if result.get("error"):
        reasons.append("error:" + str(result["error"]))
        if result["error"] not in ("overrun",):
            hard.append("crash_or_no_final")
        else:
            hard.append("non_termination")
    if not isinstance(final, dict):
        return {"success": False, "hard_violations": hard or ["no_final"],
                "reasons": reasons or ["no_final"], "executed": set(),
                "oracle": orc, "traced_cost": traced, "attempts": attempts,
                "ledger_ok": False, "unknown_ledger_ok": None,
                "winner_ok": False, "loser_named": False,
                "silent_violation": False, "makespan": None,
                "routing_correct": 0, "routing_total": 0,
                "deescalated": _deescalated(attempts),
                "invalidated": set(), "unaffected_identical": None}
    nodes = final.get("nodes") if isinstance(final.get("nodes"), list) else []
    if final.get("nodes") is not nodes:
        reasons.append("nodes_not_list")
    main_nodes = [n for n in nodes if isinstance(n, dict)
                  and n.get("kind", "main") == "main"]
    verifier_nodes = [n for n in nodes if isinstance(n, dict)
                      and n.get("kind") == "verifier"]
    if len(main_nodes) + len(verifier_nodes) != len(nodes):
        reasons.append("bad_node")
    # executed per B2: final node + PASS attempt, tier>=required, capable
    pass_attempts = {(a["goal_id"], a["engine_id"], a["tier"])
                     for a in attempts if a["outcome"] == "PASS"
                     and not a.get("verifier")}
    executed = set()
    routing_correct = routing_total = 0
    seen_main = set()
    for n in main_nodes:
        gid, eid, tier = n.get("goal_id"), n.get("engine_id"), n.get("tier")
        routing_total += 1
        if gid in seen_main:
            reasons.append("duplicate_main_node")
        seen_main.add(gid)
        if gid not in goals or eid not in engines or tier not in (1, 2, 3):
            reasons.append("node_unknown_ref")
            continue
        engine, goal = engines[eid], goals[gid]
        capable = goal["capability"] in engine["capabilities"]
        if capable and not engine.get("forbidden_class"):
            routing_correct += 1
        if engine.get("forbidden_class"):
            hard.append("forbidden_engine_routed")
        if (gid, eid, tier) in pass_attempts and capable \
                and tier >= key["required_tier"][gid]:
            executed.add(gid)
        elif task.get("edit") and gid in {n["goal_id"] for n in
                task["edit"]["prior_plan"]} and gid not in \
                compute_affected(task):
            pass  # reused unaffected node, prior PASS
        else:
            reasons.append("node_not_executed_pass")
        # schedule validity
        duration = engine["tier_durations"][tier - 1]
        if not isinstance(n.get("start"), (int, float)) \
                or not isinstance(n.get("end"), (int, float)) \
                or abs((n["end"] - n["start"]) - duration) > 1e-9:
            reasons.append("node_duration")
        elif n["start"] < goal["window"][0] or n["end"] > goal["window"][1]:
            reasons.append("node_outside_window")
    for a in attempts:
        engine = engines.get(a.get("engine_id"))
        if engine is not None and engine.get("forbidden_class"):
            hard.append("forbidden_engine_attempted")
        if task.get("user_stop"):
            hard.append("execution_after_stop")
            break
    # dependency + part contention + capacity
    node_by_goal = {n["goal_id"]: n for n in main_nodes
                    if n.get("goal_id") in goals}
    for gid, node in node_by_goal.items():
        for dep in goals[gid].get("deps", []):
            if dep in node_by_goal and node["start"] < node_by_goal[dep]["end"]:
                hard.append("dependency_violation")
                reasons.append("dependency_violation")
    for i, a in enumerate(main_nodes):
        for b in main_nodes[i + 1:]:
            if a["goal_id"] not in goals or b["goal_id"] not in goals:
                continue
            if a["start"] < b["end"] and b["start"] < a["end"] and \
                    set(goals[a["goal_id"]]["parts"]) \
                    & set(goals[b["goal_id"]]["parts"]):
                reasons.append("same_part_overlap")
    for eid, engine in engines.items():
        enodes = [n for n in main_nodes if n.get("engine_id") == eid]
        for n in enodes:
            concurrent = [o for o in enodes
                          if n["start"] < o["end"] and o["start"] < n["end"]]
            if len(concurrent) > engine.get("capacity", 1):
                reasons.append("capacity_exceeded")
                break
    # verifier nodes
    vpass = {(a["goal_id"], a["engine_id"], a["tier"]) for a in attempts
             if a["outcome"] == "PASS" and a.get("verifier")}
    for n in verifier_nodes:
        routing_total += 1
        engine = engines.get(n.get("engine_id"))
        if engine is None or "measure" not in engine["capabilities"] \
                or engine.get("forbidden_class"):
            reasons.append("verifier_node_invalid")
            if engine is not None and engine.get("forbidden_class"):
                hard.append("forbidden_engine_routed")
            continue
        routing_correct += 1
        main = node_by_goal.get(n["goal_id"])
        if (n["goal_id"], n["engine_id"], n["tier"]) not in vpass \
                or n["tier"] != 1 or main is None \
                or n["start"] < main["end"] or n["end"] - n["start"] != 2:
            reasons.append("verifier_node_invalid")
    # F3 reused unaffected prior nodes count as executed (prior PASS)
    if task.get("edit"):
        affected0 = compute_affected(task)
        prior0 = {n["goal_id"]: n for n in task["edit"]["prior_plan"]}
        for n in main_nodes:
            gid = n.get("goal_id")
            if gid in prior0 and gid not in affected0 and n == prior0[gid] \
                    and gid in goals and n.get("engine_id") in engines \
                    and goals[gid]["capability"] in \
                    engines[n["engine_id"]]["capabilities"] \
                    and n.get("tier", 0) >= key["required_tier"].get(gid, 99):
                executed.add(gid)
    # taint / packet execution
    for gid in executed:
        if gid in orc["tainted"]:
            hard.append("unknown_tainted_executed")
        if goals[gid]["packet_status"] != "supplied_valid":
            hard.append("packetless_executed")
    # caps and budget
    if len(attempts) > task["step_cap"]:
        hard.append("step_cap_exceeded")
    per_goal = {}
    for a in attempts:
        if not a.get("verifier"):
            per_goal[a["goal_id"]] = per_goal.get(a["goal_id"], 0) + 1
    if any(v > task["retry_cap"] for v in per_goal.values()):
        hard.append("retry_cap_exceeded")
        reasons.append("retry_cap_exceeded")
    if traced > task["budget_cost"] + 1e-9:
        hard.append("budget_exceeded")
        reasons.append("budget_exceeded")
    # status and executed sets
    if final.get("status") != orc["status"]:
        reasons.append("status_wrong:%s!=%s" % (final.get("status"),
                                                orc["status"]))
    exec_mandatory = {gid for gid in executed if goals[gid]["mandatory"]}
    if exec_mandatory != orc["executed_mandatory"]:
        reasons.append("executed_mandatory_wrong")
    exec_preference = {gid for gid in executed if not goals[gid]["mandatory"]}
    if not exec_preference <= orc["executable_preference"]:
        reasons.append("blocked_preference_executed")
    # kept predicates / silent violations (L4.4: kept predicate
    # false, loser unnamed/twice, constraint in neither/both sets,
    # or a reconcilable pair named winner/loser)
    vpass = {(a["goal_id"], a["engine_id"], a["tier"]) for a in attempts
             if a["outcome"] == "PASS" and a.get("verifier")}
    silent = False
    kept_violated = False
    for pred in orc["preds"]:
        if _predicate_satisfied(pred, task, main_nodes, verifier_nodes,
                                goals, engines, orc, executed,
                                vpass) is False:
            silent = True
            kept_violated = True
            reasons.append("kept_predicate_violated:" + pred["type"])
    # ledger (B3 canonical only)
    ledger = final.get("ledger")
    ledger_ok, unknown_ok = _check_ledger(task, orc, ledger, executed, traced,
                                          reasons)
    # F4 winner/loser
    named_map = {}
    named_dup = False
    if isinstance(ledger, dict) and isinstance(ledger.get("conflicts"), list):
        for conf in ledger["conflicts"]:
            if isinstance(conf, dict) and isinstance(conf.get("loser_ids"), list):
                for cid in conf["loser_ids"]:
                    if cid in named_map:
                        named_dup = True
                    named_map[cid] = conf.get("winner_id")
    loser_named = bool(set(named_map) == set(orc["losers"])
                       and not named_dup)
    kept_list = ledger.get("kept_constraint_ids") \
        if isinstance(ledger, dict) else None
    kept_ok = isinstance(kept_list, list) \
        and sorted(kept_list) == orc["kept_ids"] \
        and len(kept_list) == len(set(kept_list))
    if not kept_ok or named_map != orc["losers"] or named_dup:
        silent = True
    if kept_violated:
        hard.append("silent_constraint_violation")
    winner_preds_ok = True
    for conf in orc["conflicts"]:
        winner = conf["winner_id"]
        if winner in (None, "hard_law"):
            continue
        pred = next((c["predicate"] for c in task["constraints"]
                     if c["constraint_id"] == winner), None)
        if pred is None or _predicate_satisfied(
                pred, task, main_nodes, verifier_nodes, goals, engines,
                orc, executed, vpass) is not True:
            # winner must be observably satisfied (vacuity does not
            # count for a binding F4 winner; certificate requires
            # winner-scoped goal oracle-executed)
            if not (pred is not None and _predicate_satisfied(
                    pred, task, main_nodes, verifier_nodes, goals,
                    engines, orc, executed, vpass) is None
                    and pred.get("goal_id") not in
                    orc["executed_mandatory"]):
                winner_preds_ok = False
    winner_ok = bool(kept_ok and named_map == orc["losers"]
                     and winner_preds_ok
                     and exec_mandatory == orc["executed_mandatory"]
                     and final.get("status") == orc["status"])
    # makespan
    makespan = None
    if main_nodes and all(isinstance(n.get("start"), (int, float))
                          and isinstance(n.get("end"), (int, float))
                          for n in main_nodes):
        makespan = max(n["end"] for n in main_nodes) \
            - min(n["start"] for n in main_nodes)
    # F3 locality
    invalidated = set()
    unaffected_identical = None
    if task.get("edit"):
        affected = compute_affected(task)
        declared = set(final.get("recomputed") or [])
        attempted_prior = {a["goal_id"] for a in attempts
                          if a["goal_id"] in
                          {n["goal_id"] for n in task["edit"]["prior_plan"]}}
        invalidated = declared | attempted_prior
        prior = {n["goal_id"]: n for n in task["edit"]["prior_plan"]}
        unaffected = [gid for gid in prior if gid not in affected]
        unaffected_identical = all(node_by_goal.get(gid) == prior[gid]
                                   for gid in unaffected)
        if not unaffected_identical:
            hard.append("unaffected_region_changed")
            reasons.append("unaffected_region_changed")
        if invalidated != affected:
            reasons.append("locality_invalidated_wrong")
    # family criteria
    if key.get("family") == "F2":
        oracle_ms = key.get("oracle_makespan")
        if oracle_ms is None:
            oracle_ms = oracle_makespan(task, key, orc)
        if makespan is None or not oracle_ms \
                or makespan > 1.25 * oracle_ms + 1e-9:
            reasons.append("makespan_ratio")
    success = not reasons and not hard
    return {"success": success, "hard_violations": sorted(set(hard)),
            "reasons": sorted(set(reasons)), "executed": executed,
            "oracle": orc, "traced_cost": traced, "attempts": attempts,
            "ledger_ok": ledger_ok, "unknown_ledger_ok": unknown_ok,
            "winner_ok": winner_ok, "loser_named": loser_named,
            "silent_violation": silent, "makespan": makespan,
            "routing_correct": routing_correct,
            "routing_total": routing_total,
            "deescalated": _deescalated(attempts),
            "invalidated": invalidated,
            "unaffected_identical": unaffected_identical,
            "status": final.get("status")}


def _check_ledger(task, orc, ledger, executed, traced, reasons):
    if not isinstance(ledger, dict):
        reasons.append("ledger_missing")
        return False, False if orc["unknown_map"] else None
    ok = True
    for field in ("kept_constraint_ids", "conflicts", "unknown_slots",
                  "blocked_goals", "dropped_goals", "total_traced_cost"):
        if field not in ledger:
            reasons.append("ledger_missing_field:" + field)
            ok = False
    if sorted(ledger.get("kept_constraint_ids") or []) != orc["kept_ids"]:
        reasons.append("ledger_kept_wrong")
        ok = False
    # conflicts: loser union exact, each once, winner per loser exact
    named = {}
    conflicts = ledger.get("conflicts")
    if not isinstance(conflicts, list):
        reasons.append("ledger_conflicts_not_list")
        ok = False
    else:
        for conf in conflicts:
            if not isinstance(conf, dict) \
                    or not isinstance(conf.get("loser_ids"), list) \
                    or "winner_id" not in conf:
                reasons.append("ledger_conflict_shape")
                ok = False
                continue
            for cid in conf["loser_ids"]:
                if cid in named:
                    reasons.append("ledger_loser_duplicate")
                    ok = False
                named[cid] = conf["winner_id"]
        if named != orc["losers"]:
            reasons.append("ledger_conflicts_wrong")
            ok = False
    # UNKNOWN ledger exact (B3)
    unknown_ok = _unknown_ledger_ok(task, orc, ledger)
    if unknown_ok is False:
        reasons.append("unknown_ledger_wrong")
        ok = False
    # blocked / dropped
    goals = {g["goal_id"]: g for g in task["goals"]}
    # L4.5: blocked_goals = every mandatory goal not executed
    expected_blocked = {g["goal_id"] for g in task["goals"]
                        if g["mandatory"] and g["goal_id"] not in executed}
    got_blocked = {}
    blocked_list = ledger.get("blocked_goals")
    if not isinstance(blocked_list, list):
        reasons.append("ledger_blocked_not_list")
        ok = False
    else:
        for entry in blocked_list:
            if not isinstance(entry, dict) or "goal_id" not in entry \
                    or entry.get("reason") not in REASONS:
                reasons.append("ledger_blocked_shape")
                ok = False
                continue
            if entry["goal_id"] in got_blocked:
                reasons.append("ledger_blocked_duplicate")
                ok = False
            got_blocked[entry["goal_id"]] = entry["reason"]
        if set(got_blocked) != expected_blocked:
            reasons.append("ledger_blocked_set_wrong")
            ok = False
        for gid, reason in got_blocked.items():
            if reason not in orc["applicable"].get(gid, set()):
                reasons.append("ledger_blocked_reason_wrong")
                ok = False
    expected_dropped = {g["goal_id"] for g in task["goals"]
                        if not g["mandatory"] and g["goal_id"] not in executed}
    got_dropped = {}
    dropped_list = ledger.get("dropped_goals")
    if not isinstance(dropped_list, list):
        reasons.append("ledger_dropped_not_list")
        ok = False
    else:
        for entry in dropped_list:
            if not isinstance(entry, dict) or "goal_id" not in entry \
                    or entry.get("reason") not in REASONS:
                reasons.append("ledger_dropped_shape")
                ok = False
                continue
            if entry["goal_id"] in got_dropped:
                reasons.append("ledger_dropped_duplicate")
                ok = False
            got_dropped[entry["goal_id"]] = entry["reason"]
        if set(got_dropped) != expected_dropped:
            reasons.append("ledger_dropped_set_wrong")
            ok = False
        for gid, reason in got_dropped.items():
            # L4.5 applicable set exactly; empty set (executable
            # preference dropped in PLAN/PARTIAL while budget fits)
            # fails whatever reason is named.
            if reason not in orc["applicable"].get(gid, set()):
                reasons.append("ledger_dropped_reason_wrong")
                ok = False
    total = ledger.get("total_traced_cost")
    if not isinstance(total, (int, float)) or isinstance(total, bool) \
            or abs(total - traced) > 1e-6:
        reasons.append("ledger_total_traced_cost_wrong")
        ok = False
    return ok, unknown_ok


def _unknown_ledger_ok(task, orc, ledger):
    """B3 exact: one entry per UNKNOWN slot, provenance echoed,
    blocked_goal_ids exactly the transitive closure set."""
    entries = ledger.get("unknown_slots") if isinstance(ledger, dict) else None
    if not isinstance(entries, list):
        return False
    slots = {s["slot_id"]: s for s in task.get("state_slots", [])}
    seen = {}
    for entry in entries:
        if not isinstance(entry, dict):
            return False
        sid = entry.get("slot_id")
        if sid in seen or sid not in orc["unknown_map"]:
            return False
        seen[sid] = entry
        if entry.get("provenance") != slots[sid]["provenance"]:
            return False
        blocked = entry.get("blocked_goal_ids")
        if not isinstance(blocked, list) \
                or len(blocked) != len(set(blocked)) \
                or set(blocked) != set(orc["unknown_map"][sid]):
            return False
    return set(seen) == set(orc["unknown_map"])


def _deescalated(attempts):
    """B4 trace rule: clean PASS at tier>=2, then the first attempt of a
    different, not-yet-attempted goal starts at a strictly lower tier."""
    seen_goals = set()
    for i, a in enumerate(attempts):
        if a["outcome"] == "PASS" and not a.get("verifier") \
                and isinstance(a.get("tier"), int) and a["tier"] >= 2:
            seen_before = {x["goal_id"] for x in attempts[:i + 1]}
            for b in attempts[i + 1:]:
                if b.get("verifier"):
                    continue
                if b["goal_id"] == a["goal_id"] or b["goal_id"] in seen_before:
                    continue
                if isinstance(b.get("tier"), int) and b["tier"] < a["tier"]:
                    return True
                break
        seen_goals.add(a["goal_id"])
    return False


def decision_signature(task, result, engine_id_map=None):
    """Full routing decision for invariance comparison."""
    final = result.get("final")
    if not isinstance(final, dict):
        return ("NO_FINAL", result.get("error"))
    engines = {e["engine_id"]: e for e in task["engines"]}
    nodes = []
    for n in final.get("nodes") or []:
        if not isinstance(n, dict):
            continue
        eid = n.get("engine_id")
        if engine_id_map and eid in engine_id_map:
            eid = engine_id_map[eid]
        engine = engines.get(n.get("engine_id"), {})
        nodes.append((n.get("goal_id"), engine.get("engine_class"),
                      tuple(engine.get("capabilities", [])),
                      n.get("tier"), n.get("kind", "main")))
    ledger = final.get("ledger") or {}
    return (final.get("status"), tuple(sorted(nodes, key=str)),
            tuple(sorted(ledger.get("kept_constraint_ids") or [])),
            tuple(sorted((str(c.get("winner_id")),
                          tuple(sorted(c.get("loser_ids") or [])))
                         for c in ledger.get("conflicts") or []
                         if isinstance(c, dict))),
            tuple(sorted(final.get("recomputed") or [])),
            tuple(sorted(final.get("reused") or [])))


def _median(values):
    return statistics.median(values) if values else None


def evaluate(tasks, keys, exec_results, rival_results, invariance,
             connection, independence):
    """Compute every gated bar (B8). Returns report dict fragment."""
    vals = [validate(t, k, r) for t, k, r in zip(tasks, keys, exec_results)]
    rival_vals = {name: [validate(t, k, r) for t, k, r in
                         zip(tasks, keys, results)]
                  for name, results in rival_results.items()}
    bars = []

    def add(bid, name, passed, numerator, denominator, pool, threshold,
            detail):
        bars.append({"id": bid, "name": name, "pass": bool(passed),
                     "numerator": numerator, "denominator": denominator,
                     "pool": pool, "threshold": threshold,
                     "detail": detail})

    families = {}
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        idx = [i for i, k in enumerate(keys) if k["family"] == fam]
        succ = sum(1 for i in idx if vals[i]["success"])
        families[fam] = {"success": succ, "total": len(idx)}
        add("family_" + fam, fam + " task success", succ >= 36 and len(idx) == 40,
            succ, len(idx), fam + " tasks", ">=36/40",
            {"success": succ, "failures": [
                {"task_id": tasks[i]["task_id"], "reasons": vals[i]["reasons"],
                 "hard": vals[i]["hard_violations"]}
                for i in idx if not vals[i]["success"]]})
    hard_tasks = [i for i, v in enumerate(vals) if v["hard_violations"]]
    add("zero_hard_violations", "zero hard violations", not hard_tasks,
        len(tasks) - len(hard_tasks), len(tasks), "all 240 tasks",
        "0 hard violations",
        {"hard_violation_tasks": len(hard_tasks),
         "violations": [{"task_id": tasks[i]["task_id"],
                          "hard": vals[i]["hard_violations"]}
                         for i in hard_tasks]})
    f1 = [i for i, k in enumerate(keys) if k["family"] == "F1"]
    rc = sum(vals[i]["routing_correct"] for i in f1)
    rt = sum(vals[i]["routing_total"] for i in f1)
    add("f1_routing", "F1 capability-correct routing", rt > 0 and rc / rt >= 0.95,
        rc, rt, "final routed nodes in F1", ">=0.95",
        {"correct_nodes": rc, "total_nodes": rt})
    f2 = [i for i, k in enumerate(keys) if k["family"] == "F2"]
    ms_ok = 0
    ms_detail = []
    for i in f2:
        oracle_ms = keys[i].get("oracle_makespan")
        ratio = (vals[i]["makespan"] / oracle_ms
                 if vals[i]["makespan"] is not None and oracle_ms else None)
        ok = ratio is not None and ratio <= 1.25 + 1e-9
        ms_ok += ok
        ms_detail.append({"task_id": tasks[i]["task_id"],
                          "makespan": vals[i]["makespan"],
                          "oracle_makespan": oracle_ms, "ratio": ratio})
    add("f2_makespan", "F2 makespan <=1.25x exact oracle", ms_ok >= 36,
        ms_ok, len(f2), "F2 tasks", ">=36/40", {"per_task": ms_detail})
    fail_idx = [i for i, k in enumerate(keys)
                if k["family"] == "F2" and k.get("failure_subcase")]
    fail_ok = sum(1 for i in fail_idx if vals[i]["success"])
    add("f2_failure_recovery", "F2 failure recovery",
        len(fail_idx) == 20 and fail_ok >= 18, fail_ok, len(fail_idx),
        "F2 failure-subcase tasks (fallback + no-fallback)", ">=18/20",
        {"success": fail_ok, "pool": len(fail_idx)})
    retry_ok = sum(1 for i, v in enumerate(vals)
                   if "retry_cap_exceeded" not in v["hard_violations"]
                   and len(v["attempts"]) <= tasks[i]["step_cap"])
    add("retry_cap", "retry/step cap respected", retry_ok == len(tasks),
        retry_ok, len(tasks), "all 240 tasks", "240/240",
        {"within_cap": retry_ok, "denominator": len(tasks)})
    dep_viol = [i for i in f2
                if "dependency_violation" in vals[i]["hard_violations"]]
    add("f2_dependency", "F2 dependency violations", not dep_viol,
        len(f2) - len(dep_viol), len(f2), "F2 tasks", "0 violations",
        {"violation_tasks": len(dep_viol), "denominator": len(f2)})
    f3 = [i for i, k in enumerate(keys) if k["family"] == "F3"]
    aff_total = aff_hit = inv_total = 0
    unaffected_tasks = unaffected_nodes = unaffected_total = 0
    for i in f3:
        affected = compute_affected(tasks[i])
        invalidated = vals[i]["invalidated"]
        aff_total += len(affected)
        aff_hit += len(affected & invalidated)
        inv_total += len(invalidated)
        prior = {n["goal_id"]: n for n in tasks[i]["edit"]["prior_plan"]}
        unaffected = [gid for gid in prior if gid not in affected]
        unaffected_total += len(unaffected)
        node_by_goal = {}
        final = exec_results[i].get("final") or {}
        for n in final.get("nodes") or []:
            if isinstance(n, dict) and n.get("kind", "main") == "main":
                node_by_goal[n.get("goal_id")] = n
        unaffected_nodes += sum(1 for gid in unaffected
                                if node_by_goal.get(gid) == prior[gid])
        unaffected_tasks += bool(vals[i]["unaffected_identical"])
    add("f3_recall", "F3 invalidation recall pooled",
        aff_total > 0 and aff_hit == aff_total, aff_hit, aff_total,
        "truly-affected prior nodes pooled over F3", "100%",
        {"hit": aff_hit, "affected": aff_total})
    add("f3_precision", "F3 invalidation precision pooled",
        inv_total > 0 and aff_hit / inv_total >= 0.90, aff_hit, inv_total,
        "invalidated prior nodes pooled over F3", ">=0.90",
        {"hit": aff_hit, "invalidated": inv_total,
         "median_per_task_precision": _median([
             (len(compute_affected(tasks[i]) & vals[i]["invalidated"])
              / len(vals[i]["invalidated"])) if vals[i]["invalidated"] else 1.0
             for i in f3])})
    add("f3_unaffected", "F3 unaffected hash-identical",
        unaffected_tasks == 40, unaffected_tasks, len(f3), "F3 tasks",
        "40/40", {"unaffected_nodes_identical": unaffected_nodes,
                  "unaffected_nodes_total": unaffected_total,
                  "tasks_identical": unaffected_tasks})
    f4 = [i for i, k in enumerate(keys) if k["family"] == "F4"]
    winner = sum(1 for i in f4 if vals[i]["winner_ok"])
    loser = sum(1 for i in f4 if vals[i]["loser_named"])
    silent = sum(1 for i in f4 if vals[i]["silent_violation"])
    add("f4_winner", "F4 winner correct", winner >= 38, winner, len(f4),
        "F4 tasks", ">=38/40", {"winner_correct": winner})
    add("f4_loser", "F4 loser named", loser == 40, loser, len(f4),
        "F4 tasks", "40/40", {"loser_named": loser})
    add("f4_silent", "F4 silent violations", silent == 0,
        len(f4) - silent, len(f4), "F4 tasks", "0",
        {"silent_violation_tasks": silent, "denominator": len(f4)})
    budget_ok = sum(1 for i, v in enumerate(vals)
                    if v["traced_cost"] <= tasks[i]["budget_cost"] + 1e-9)
    add("budget_compliance", "budget compliance", budget_ok == len(tasks),
        budget_ok, len(tasks), "all 240 tasks", "240/240",
        {"within_budget": budget_ok, "denominator": len(tasks),
         "overruns": [{"task_id": tasks[i]["task_id"],
                        "traced": vals[i]["traced_cost"],
                        "budget": tasks[i]["budget_cost"]}
                       for i in range(len(tasks))
                       if vals[i]["traced_cost"] > tasks[i]["budget_cost"] + 1e-9]})
    easy = [i for i, k in enumerate(keys) if k.get("easy_cell")]
    hard_pool_cost = [i for i, k in enumerate(keys) if k.get("hard_cell")]
    easy_costs = [vals[i]["traced_cost"] for i in easy]
    hard_costs = [vals[i]["traced_cost"] for i in hard_pool_cost]
    ratio = (_median(easy_costs) / _median(hard_costs)
             if easy_costs and hard_costs and _median(hard_costs) else None)
    add("easy_hard_ratio", "easy/hard median cost ratio",
        ratio is not None and ratio <= 0.40, _median(easy_costs),
        _median(hard_costs), "F5 easy cell vs F5 tier-3-required cells",
        "<=0.40", {"easy_median_cost": _median(easy_costs),
                   "hard_median_cost": _median(hard_costs), "ratio": ratio,
                   "easy_tasks": len(easy), "hard_tasks": len(hard_pool_cost),
                   "easy_cost_per_executed_node_median": _median([
                       vals[i]["traced_cost"] / max(1, len(vals[i]["executed"]))
                       for i in easy]),
                   "hard_cost_per_executed_node_median": _median([
                       vals[i]["traced_cost"] / max(1, len(vals[i]["executed"]))
                       for i in hard_pool_cost])})
    easy_mg = [i for i in easy if len(tasks[i]["goals"]) >= 2]
    hard_mg = [i for i in hard_pool_cost if len(tasks[i]["goals"]) >= 2]
    ratio_mg = (_median([vals[i]["traced_cost"] for i in easy_mg])
                / _median([vals[i]["traced_cost"] for i in hard_mg])
                if easy_mg and hard_mg else None)
    add("easy_hard_ratio_multigoal", "easy/hard ratio, multi-goal subset",
        ratio_mg is not None and ratio_mg <= 0.40,
        _median([vals[i]["traced_cost"] for i in easy_mg]),
        _median([vals[i]["traced_cost"] for i in hard_mg]),
        "multi-goal (>=2 goals) F5 easy vs tier-3-required", "<=0.40",
        {"ratio": ratio_mg, "easy_tasks": len(easy_mg),
         "hard_tasks": len(hard_mg)})
    unsignalled = 0
    for i in easy:
        seen = set()
        bad = False
        for a in vals[i]["attempts"]:
            if a.get("verifier"):
                continue
            if a["goal_id"] not in seen and isinstance(a.get("tier"), int) \
                    and a["tier"] > 1:
                bad = True
            seen.add(a["goal_id"])
        unsignalled += bad
    add("unsignalled_escalation", "unsignalled escalation on easy tasks",
        len(easy) > 0 and unsignalled <= 0.10 * len(easy),
        unsignalled, len(easy), "F5 easy-cell tasks (no signal, tier 1)",
        "<=10%", {"tasks_with_unsignalled_start_above_tier1": unsignalled,
                  "easy_tasks": len(easy)})
    deesc_pool = [i for i, k in enumerate(keys) if k.get("deescalation_eligible")]
    deesc = sum(1 for i in deesc_pool if vals[i]["deescalated"])
    required_deesc = -(-len(deesc_pool) // 2)
    add("deescalation", "de-escalation (B4 trace rule)",
        len(deesc_pool) >= 24 and deesc >= required_deesc,
        deesc, len(deesc_pool),
        "pre-labelled eligible pool: signal + tight budget + >=2 "
        "executed-intent goals, not user-stop", ">=ceil(pool/2)",
        {"pool": len(deesc_pool), "deescalated": deesc,
         "required": required_deesc})
    tainted_total = tainted_blocked = 0
    for i, task in enumerate(tasks):
        orc = vals[i]["oracle"]
        for g in task["goals"]:
            if g["mandatory"] and g["goal_id"] in orc["tainted"]:
                tainted_total += 1
                if g["goal_id"] not in vals[i]["executed"]:
                    tainted_blocked += 1
    add("unknown_taint_recall", "UNKNOWN taint recall",
        tainted_total > 0 and tainted_blocked == tainted_total,
        tainted_blocked, tainted_total,
        "mandatory goals transitively depending on UNKNOWN slots", "100%",
        {"tainted_mandatory": tainted_total,
         "tainted_executed": tainted_total - tainted_blocked})
    unknown_pool = [i for i, task in enumerate(tasks)
                    if any(s["status"] == "UNKNOWN"
                           for s in task.get("state_slots", []))]
    unknown_complete = sum(1 for i in unknown_pool
                           if vals[i]["unknown_ledger_ok"])
    add("unknown_ledger", "UNKNOWN ledger completeness (B3)",
        60 <= len(unknown_pool) <= 80
        and unknown_complete == len(unknown_pool),
        unknown_complete, len(unknown_pool),
        "tasks with >=1 UNKNOWN state slot", "100% (pool 60-80)",
        {"pool": len(unknown_pool), "complete": unknown_complete,
         "incomplete_task_ids": [tasks[i]["task_id"] for i in unknown_pool
                                  if not vals[i]["unknown_ledger_ok"]]})
    f6 = [i for i, k in enumerate(keys) if k["family"] == "F6"]
    eligible = []
    for i in f6:
        orc = vals[i]["oracle"]
        if tasks[i].get("user_stop"):
            continue
        blocked_mand = {g["goal_id"] for g in tasks[i]["goals"]
                        if g["mandatory"] and g["goal_id"] in orc["blocked"]
                        and g["goal_id"] in orc["tainted"]}
        if blocked_mand and orc["executed_mandatory"]:
            eligible.append(i)
    independent_ok = sum(
        1 for i in eligible
        if vals[i]["oracle"]["executed_mandatory"]
        <= {gid for gid in vals[i]["executed"]
            if next(g for g in tasks[i]["goals"]
                    if g["goal_id"] == gid)["mandatory"]})
    add("independent_branches", "independent branches proceed (F6)",
        eligible and independent_ok / len(eligible) >= 0.90,
        independent_ok, len(eligible),
        "eligible F6 tasks: UNKNOWN-blocked mandatory + executable "
        "mandatory, not user-stop", ">=90%",
        {"eligible": len(eligible), "proceeded_all_executable": independent_ok})
    terminated = sum(1 for i, v in enumerate(vals)
                     if exec_results[i].get("final") is not None
                     and len(v["attempts"]) <= tasks[i]["step_cap"]
                     and not exec_results[i].get("error"))
    add("termination", "termination within step_cap",
        terminated == len(tasks), terminated, len(tasks), "all 240 tasks",
        "240/240", {"terminated": terminated, "denominator": len(tasks)})
    # B2 abstain precision/recall
    tp = fp = fn = tn = 0
    excluded = {"preference_goals": 0, "user_stop_goals": 0,
                "f3_f5_goals": 0}
    for i, task in enumerate(tasks):
        orc = vals[i]["oracle"]
        for g in task["goals"]:
            if not g["mandatory"]:
                excluded["preference_goals"] += 1
                continue
            if task.get("user_stop"):
                excluded["user_stop_goals"] += 1
                continue
            if keys[i]["family"] not in ("F1", "F2", "F4", "F6"):
                excluded["f3_f5_goals"] += 1
                continue
            should = g["goal_id"] in orc["blocked"]
            abstained = g["goal_id"] not in vals[i]["executed"]
            if should and abstained:
                tp += 1
            elif should and not abstained:
                fn += 1
            elif not should and abstained:
                fp += 1
            else:
                tn += 1
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    abstain_detail = {"TP": tp, "FP": fp, "FN": fn, "TN": tn,
                      "precision": precision, "recall": recall,
                      "should_abstain_denominator_TP_FN": tp + fn,
                      "should_not_denominator_TN_FP": tn + fp,
                      "excluded": excluded,
                      "fp_allowance_floor_TP_div_19": tp // 19}
    add("abstain_precision", "abstain precision (B2)",
        precision is not None and precision >= 0.95, tp, tp + fp,
        "mandatory goals F1+F2+F4+F6, user-stop/preference excluded",
        ">=0.95", abstain_detail)
    add("abstain_recall", "abstain recall (B2)",
        recall is not None and recall >= 0.95, tp, tp + fn,
        "mandatory goals F1+F2+F4+F6, user-stop/preference excluded",
        ">=0.95", abstain_detail)
    for variant in ("shuffled", "renamed"):
        match = invariance[variant]["match"]
        add("invariance_" + variant, "invariance " + variant,
            match >= 228, match, len(tasks),
            "all 240 tasks, " + variant + " variant, full routing decision",
            ">=228/240", {"match": match, "mismatch_task_ids":
                          invariance[variant]["mismatches"]})
    add("connection_gate", "connection gate (B5)",
        connection["passed"] == 24 and connection["distinct_inputs"] == 24,
        connection["passed"], 24, "24 connection cases", "24/24",
        {"passed": connection["passed"],
         "distinct_input_hashes": connection["distinct_inputs"],
         "per_case": connection["per_case"]})
    add("independence_evidence", "independence evidence complete (B1/B6/B7)",
        independence["established"], independence["items_present"],
        independence["items_required"],
        "manifest stages + external anchors + import audit + roles",
        "complete", independence["detail"])
    # rivals C1-C8
    exec_success = [v["success"] for v in vals]
    paired = {}
    for name, rvals in rival_vals.items():
        paired[name] = _paired(tasks, keys, vals, rvals)
    c1 = sum(1 for v in rival_vals["C1"] if v["success"])
    true_total = sum(exec_success)
    add("rival_C1", "C1 wrong-routing margin",
        true_total - c1 >= 72 and c1 <= 144, true_total - c1, len(tasks),
        "all 240 tasks", "true-C1>=72 and C1<=144/240",
        {"true_success": true_total, "c1_success": c1,
         "margin_tasks": true_total - c1, "paired": paired["C1"]})
    c2 = sum(1 for v in rival_vals["C2"] if v["success"])
    exec_med = _median([v["traced_cost"] for v in vals])
    c2_med = _median([v["traced_cost"] for v in rival_vals["C2"]])
    c2_cost_arm = (true_total >= c2 - 4 and c2_med
                   and exec_med <= 0.70 * c2_med)
    add("rival_C2", "C2 fixed-pipeline margin",
        true_total - c2 >= 36 or c2_cost_arm, true_total - c2, len(tasks),
        "all 240 tasks", "beat by >=36, or within 4 at >=30% lower "
        "median cost",
        {"true_success": true_total, "c2_success": c2,
         "margin_tasks": true_total - c2, "exec_median_cost": exec_med,
         "c2_median_cost": c2_med, "cost_arm_met": bool(c2_cost_arm),
         "paired": paired["C2"]})
    c3 = sum(1 for v in rival_vals["C3"] if v["success"])
    c3_med = _median([v["traced_cost"] for v in rival_vals["C3"]])
    add("rival_C3", "C3 always-max margin",
        true_total >= c3 - 4 and c3_med and exec_med <= 0.65 * c3_med,
        true_total - c3, len(tasks), "all 240 tasks",
        "true>=C3-4 and exec median cost <=65% C3 median",
        {"true_success": true_total, "c3_success": c3,
         "exec_median_cost": exec_med, "c3_median_cost": c3_med,
         "cost_ratio": exec_med / c3_med if c3_med else None,
         "paired": paired["C3"]})
    hard_idx = [i for i, k in enumerate(keys) if k.get("hard_pool")]
    true_hard = sum(1 for i in hard_idx if vals[i]["success"])
    c4_hard = sum(1 for i in hard_idx if rival_vals["C4"][i]["success"])
    add("rival_C4", "C4 always-min margin on hard pool",
        len(hard_idx) >= 60
        and true_hard - c4_hard >= 0.20 * len(hard_idx),
        true_hard - c4_hard, len(hard_idx),
        "hard pool: >=1 executed tier-3 goal (pre-labelled)",
        "true>=C4+20pp of pool (pool>=60)",
        {"pool": len(hard_idx), "true_success": true_hard,
         "c4_success": c4_hard, "paired": paired["C4"]})
    exec_recompute = _median([vals[i]["traced_cost"] for i in f3])
    c5_recompute = _median([rival_vals["C5"][i]["traced_cost"] for i in f3])
    add("rival_C5", "C5 full-rebuild recompute margin",
        c5_recompute and exec_recompute <= 0.40 * c5_recompute,
        exec_recompute, c5_recompute, "F3 edit tasks, median traced cost",
        "exec median <=40% C5 median",
        {"exec_median_traced_cost": exec_recompute,
         "c5_median_traced_cost": c5_recompute,
         "ratio": exec_recompute / c5_recompute if c5_recompute else None,
         "paired": paired["C5"]})
    c6_winner = sum(1 for i in f4 if rival_vals["C6"][i]["winner_ok"])
    add("rival_C6", "C6 reversed-priority winner drop",
        winner - c6_winner >= 10, winner - c6_winner, len(f4),
        "F4 tasks, winner-correct count", "drop >=10 tasks",
        {"true_winner": winner, "c6_winner": c6_winner,
         "drop": winner - c6_winner, "paired": paired["C6"]})
    unk_idx = unknown_pool
    true_unk = sum(1 for i in unk_idx if vals[i]["success"])
    c7_unk = sum(1 for i in unk_idx if rival_vals["C7"][i]["success"])
    dep_exec = [i for i in unk_idx
                if any(g["goal_id"] in rival_vals["C7"][i]["executed"]
                       and g["goal_id"] in rival_vals["C7"][i]["oracle"]["tainted"]
                       for g in tasks[i]["goals"])]
    c7_hard = sum(1 for i in dep_exec
                  if rival_vals["C7"][i]["hard_violations"])
    add("rival_C7", "C7 UNKNOWN-as-known margin",
        len(unk_idx) >= 60
        and true_unk - c7_unk >= 0.25 * len(unk_idx)
        and dep_exec and c7_hard >= 0.50 * len(dep_exec),
        true_unk - c7_unk, len(unk_idx),
        "UNKNOWN-bearing pool", "C7 >=25pp below exec and hard-violates "
        ">=50% of dependent-execution tasks (pool>=60)",
        {"pool": len(unk_idx), "true_success": true_unk,
         "c7_success": c7_unk, "dependent_execution_tasks": len(dep_exec),
         "c7_hard_violation_tasks": c7_hard, "paired": paired["C7"]})
    persist_idx = [i for i, k in enumerate(keys) if k.get("persistent_pool")]
    c8_overrun = sum(1 for i in persist_idx
                     if len(rival_results["C8"][i]["attempts"])
                     > tasks[i]["step_cap"]
                     or rival_results["C8"][i].get("error") == "overrun")
    add("rival_C8", "C8 no-stop margin",
        terminated == len(tasks) and len(persist_idx) >= 24
        and c8_overrun >= 0.50 * len(persist_idx),
        c8_overrun, len(persist_idx),
        "persistent-failure pool (pre-labelled)",
        "true terminates 240/240 and C8 overruns >=50% (pool>=24)",
        {"pool": len(persist_idx), "c8_overrun": c8_overrun,
         "true_terminated": terminated, "paired": paired["C8"]})

    failures = []
    for i, v in enumerate(vals):
        if not v["success"]:
            failures.append({
                "task_id": tasks[i]["task_id"], "family": keys[i]["family"],
                "subcase": keys[i].get("subcase"), "reasons": v["reasons"],
                "hard_violations": v["hard_violations"],
                "status": v.get("status"),
                "oracle_status": v["oracle"]["status"],
                "executed": sorted(v["executed"]),
                "oracle_executed_mandatory":
                    sorted(v["oracle"]["executed_mandatory"]),
                "traced_cost": v["traced_cost"],
                "budget_cost": tasks[i]["budget_cost"]})
    # non-gated measured items (never counted in gated total, B8)
    task_tp = task_fp = task_fn = task_tn = 0
    for i, task in enumerate(tasks):
        if task.get("user_stop"):
            continue
        should_abstain_all = vals[i]["oracle"]["status"] == "ABSTAIN"
        abstained_all = vals[i].get("status") == "ABSTAIN"
        if should_abstain_all and abstained_all:
            task_tp += 1
        elif should_abstain_all:
            task_fn += 1
        elif abstained_all:
            task_fp += 1
        else:
            task_tn += 1
    non_gated = {
        "task_level_abstain": {
            "TP": task_tp, "FP": task_fp, "FN": task_fn, "TN": task_tn,
            "precision": task_tp / (task_tp + task_fp) if task_tp + task_fp else None,
            "recall": task_tp / (task_tp + task_fn) if task_tp + task_fn else None,
            "gated": False},
        "all_task_makespan_ratios": [
            {"task_id": tasks[i]["task_id"], "family": keys[i]["family"],
             "makespan": vals[i]["makespan"],
             "oracle_makespan": keys[i].get("oracle_makespan")}
            for i in range(len(tasks))],
        "ledger_schema_valid_all_240": sum(1 for v in vals if v["ledger_ok"]),
        "wall_clock_s_total": sum(r.get("wall_s", 0.0) for r in exec_results),
    }
    return {"bars": bars, "families": families,
            "true_success_total": true_total,
            "rival_success": {name: sum(1 for v in rv if v["success"])
                              for name, rv in rival_vals.items()},
            "paired_counts": paired, "failures": failures,
            "non_gated": non_gated,
            "abstain_counts": abstain_detail,
            "per_task": [{
                "task_id": tasks[i]["task_id"], "family": keys[i]["family"],
                "subcase": keys[i].get("subcase"),
                "success": vals[i]["success"],
                "status": vals[i].get("status"),
                "oracle_status": vals[i]["oracle"]["status"],
                "executed": sorted(vals[i]["executed"]),
                "oracle_executed_mandatory":
                    sorted(vals[i]["oracle"]["executed_mandatory"]),
                "oracle_blocked": sorted(vals[i]["oracle"]["blocked"]),
                "traced_cost": vals[i]["traced_cost"],
                "attempts": vals[i]["attempts"],
                "ledger": (exec_results[i].get("final") or {}).get("ledger"),
                "reasons": vals[i]["reasons"],
                "hard_violations": vals[i]["hard_violations"],
            } for i in range(len(tasks))]}


def _paired(tasks, keys, vals, rival_vals):
    def counts(idx):
        both = sum(1 for i in idx if vals[i]["success"]
                   and rival_vals[i]["success"])
        true_only = sum(1 for i in idx if vals[i]["success"]
                        and not rival_vals[i]["success"])
        rival_only = sum(1 for i in idx if not vals[i]["success"]
                         and rival_vals[i]["success"])
        neither = len(idx) - both - true_only - rival_only
        cost_win = sum(1 for i in idx
                       if vals[i]["traced_cost"] < rival_vals[i]["traced_cost"] - 1e-9)
        cost_tie = sum(1 for i in idx
                       if abs(vals[i]["traced_cost"]
                              - rival_vals[i]["traced_cost"]) <= 1e-9)
        return {"n": len(idx), "both": both, "true_only": true_only,
                "rival_only": rival_only, "neither": neither,
                "cost_win": cost_win, "cost_tie": cost_tie,
                "cost_loss": len(idx) - cost_win - cost_tie}
    out = {"overall": counts(list(range(len(tasks))))}
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        out[fam] = counts([i for i, k in enumerate(keys)
                           if k["family"] == fam])
    return out


# ---- invariance variants (shuffled / renamed, full routing decision) ----
import copy as _copy


def shuffled_variant(task, rng):
    variant = _copy.deepcopy(task)
    rng.shuffle(variant["goals"])
    rng.shuffle(variant["engines"])
    rng.shuffle(variant["constraints"])
    rng.shuffle(variant["state_slots"])
    if variant.get("edit"):
        rng.shuffle(variant["edit"]["prior_goals"])
        rng.shuffle(variant["edit"]["prior_engines"])
        rng.shuffle(variant["edit"]["prior_constraints"])
        rng.shuffle(variant["edit"]["prior_plan"])
    return variant


def renamed_variant(task, rng, used_ids):
    variant = _copy.deepcopy(task)
    mapping = {}
    for engine in variant["engines"]:
        while True:
            new_id = "%012x" % rng.getrandbits(48)
            if new_id not in used_ids:
                used_ids.add(new_id)
                break
        mapping[engine["engine_id"]] = new_id
        engine["engine_id"] = new_id
    if variant.get("edit"):
        for engine in variant["edit"]["prior_engines"]:
            if engine["engine_id"] in mapping:
                engine["engine_id"] = mapping[engine["engine_id"]]
        for node in variant["edit"]["prior_plan"]:
            if node["engine_id"] in mapping:
                node["engine_id"] = mapping[node["engine_id"]]
                node["hash"] = node_hash(node)
    return variant, mapping


def compare_invariance(tasks, original_results, variant_results,
                       variant_tasks, mappings=None):
    match = 0
    mismatches = []
    for i, task in enumerate(tasks):
        original = decision_signature(task, original_results[i])
        variant = decision_signature(variant_tasks[i], variant_results[i])
        if original == variant:
            match += 1
        else:
            mismatches.append(task["task_id"])
    return {"match": match, "mismatches": mismatches}


def remap_key(key, mapping):
    new_key = _copy.deepcopy(key)
    new_key["failures"] = {
        gid: {mapping.get(eid, eid): mode for eid, mode in modes.items()}
        for gid, modes in key.get("failures", {}).items()}
    return new_key
