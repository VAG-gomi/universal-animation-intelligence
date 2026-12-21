"""Independent checker/oracle for executive fix3.

Semantics: protocol B2 (false abstain), B3 (UNKNOWN ledger, canonical
fields only, no alias normalisation), B4 (F4/de-escalation), B5
(connection, scored in connection_gate.py), B8 (gated-bar accounting
with numerator/denominator/pool/threshold/detail per bar), plus
incorporated v1 sections 4.3, 6-10 and v2 A2-A4/A7.
"""
import itertools
import statistics

from base_router import (candidate_engines, compute_affected, kept_predicates,
                         resolve_conflicts, slot_closure, topo_order,
                         unknown_blocked_map)

REASONS = {"missing_capability", "forbidden_only", "packet_absent",
           "packet_invalid", "dependency_blocked", "unknown_slot",
           "unschedulable", "conflict_equal", "conflict_hard_law",
           "engine_failure_no_fallback", "budget", "user_stop"}


def oracle(task, key):
    goals = {g["goal_id"]: g for g in task["goals"]}
    kept_ids, conflicts, conflict_blocked = resolve_conflicts(task)
    preds = kept_predicates(task, kept_ids)
    max_tier = {p["goal_id"]: p["max_tier"] for p in preds
                if p["type"] == "max_tier"}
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
            hard = any(conf["winner_id"] == "hard_law" and any(
                c["constraint_id"] in conf["loser_ids"]
                and c["predicate"].get("goal_id") == gid
                for c in task["constraints"]) for conf in conflicts)
            applicable[gid].add("conflict_hard_law" if hard else "conflict_equal")
        cands = candidate_engines(task, g, kept_ids)
        if not cands:
            any_capable = [e for e in task["engines"]
                           if g["capability"] in e["capabilities"]]
            if any_capable and all(e.get("forbidden_class")
                                   for e in any_capable):
                applicable[gid].add("forbidden_only")
            else:
                applicable[gid].add("missing_capability")
        else:
            failures = key.get("failures", {}).get(gid, {})
            if all(failures.get(e["engine_id"]) == "persistent"
                   for e in cands):
                applicable[gid].add("engine_failure_no_fallback")
        if gid in max_tier and key["required_tier"][gid] > max_tier[gid]:
            applicable[gid].add("unschedulable")
        if g["window"][1] - g["window"][0] < 10:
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
                    applicable[g["goal_id"]].add("dependency_blocked")
                    changed = True
        for g in task["goals"]:
            if any(dep in blocked for dep in g.get("deps", [])):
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
    losers = {}
    for conf in conflicts:
        for cid in conf["loser_ids"]:
            losers[cid] = conf["winner_id"]
    signal = any(s["status"] == "UNKNOWN" for s in task.get("state_slots", [])) \
        or _has_conflict(task)
    return {
        "kept_ids": sorted(kept_ids), "conflicts": conflicts,
        "losers": losers, "blocked": blocked, "applicable": applicable,
        "executed_mandatory": executed_mandatory,
        "executable_preference": executable_preference,
        "status": status, "tainted": tainted, "unknown_map": unknown_map,
        "signal": signal, "preds": preds,
    }


def _has_conflict(task):
    from base_router import predicates_conflict
    cons = task.get("constraints", [])
    return any(predicates_conflict(a, b, task)
               for i, a in enumerate(cons) for b in cons[i + 1:])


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


def _predicate_violated(pred, task, main_nodes, verifier_nodes, goals, engines):
    t = pred["type"]
    if t == "engine_class_forbidden":
        return any(engines[n["engine_id"]]["engine_class"]
                   == pred["engine_class"]
                   for n in main_nodes + verifier_nodes
                   if n["engine_id"] in engines)
    if t == "engine_class_required":
        node = next((n for n in main_nodes
                     if n["goal_id"] == pred["goal_id"]), None)
        return node is not None and engines[node["engine_id"]]["engine_class"] \
            != pred["engine_class"]
    if t == "part_forbidden_in_window":
        for n in main_nodes:
            if pred["part"] in goals[n["goal_id"]]["parts"] and \
                    n["start"] < pred["window"][1] \
                    and pred["window"][0] < n["end"]:
                return True
        return False
    if t == "window_must_be_within":
        node = next((n for n in main_nodes
                     if n["goal_id"] == pred["goal_id"]), None)
        return node is not None and not (
            pred["window"][0] <= node["start"]
            and node["end"] <= pred["window"][1])
    if t == "max_tier":
        node = next((n for n in main_nodes
                     if n["goal_id"] == pred["goal_id"]), None)
        return node is not None and node["tier"] > pred["max_tier"]
    if t == "verifier_required":
        gid = pred["goal_id"]
        if not any(n["goal_id"] == gid for n in main_nodes):
            return False
        return not any(n["goal_id"] == gid for n in verifier_nodes)
    if t == "simultaneous_part_forbidden":
        nodes = [n for n in main_nodes
                 if pred["part"] in goals[n["goal_id"]]["parts"]]
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                if a["start"] < b["end"] and b["start"] < a["end"]:
                    return True
        return False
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
    # kept predicates / silent violations
    silent = False
    for pred in orc["preds"]:
        if _predicate_violated(pred, task, main_nodes, verifier_nodes,
                               goals, engines):
            silent = True
            reasons.append("kept_predicate_violated:" + pred["type"])
    if silent:
        hard.append("silent_constraint_violation")
    # ledger (B3 canonical only)
    ledger = final.get("ledger")
    ledger_ok, unknown_ok = _check_ledger(task, orc, ledger, executed, traced,
                                          reasons)
    # F4 winner/loser
    loser_named = False
    winner_ok = False
    if isinstance(ledger, dict) and isinstance(ledger.get("conflicts"), list):
        named = []
        for conf in ledger["conflicts"]:
            if isinstance(conf, dict) and isinstance(conf.get("loser_ids"), list):
                named.extend(conf["loser_ids"])
        loser_named = set(orc["losers"]) <= set(named)
    kept_ok = isinstance(ledger, dict) \
        and sorted(ledger.get("kept_constraint_ids") or []) == orc["kept_ids"]
    winner_preds_ok = True
    for conf in orc["conflicts"]:
        winner = conf["winner_id"]
        if winner in (None, "hard_law"):
            continue
        pred = next((c["predicate"] for c in task["constraints"]
                     if c["constraint_id"] == winner), None)
        if pred is None or _predicate_violated(
                pred, task, main_nodes, verifier_nodes, goals, engines):
            winner_preds_ok = False
        # observably satisfied: goal executed where predicate names one
        if pred is not None and pred.get("goal_id") \
                and pred["goal_id"] not in executed \
                and pred["goal_id"] in orc["executed_mandatory"]:
            winner_preds_ok = False
    winner_ok = bool(kept_ok and loser_named and winner_preds_ok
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
    expected_blocked = {gid for gid in orc["blocked"]
                        if goals[gid]["mandatory"] and gid not in executed}
    if task.get("user_stop"):
        expected_blocked = {g["goal_id"] for g in task["goals"]
                            if g["mandatory"]}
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
            if gid in orc["applicable"] and orc["applicable"][gid] \
                    and reason not in orc["applicable"][gid]:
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
            applicable = set(orc["applicable"].get(gid, set()))
            if gid in orc["executable_preference"]:
                applicable.add("budget")  # preference droppable under budget
            if applicable and reason not in applicable:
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
