"""Independent checker / oracle (protocol sections 3-10).

Implements exactly the semantics frozen in section 4.3. Imports nothing
from the executive package, the generator, the rivals, or the base
router: constraint resolution, scheduling, and edit-diff logic are
re-implemented here so a shared bug cannot mask itself.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import statistics

PRIORITY = {"user": 4, "project": 3, "validity": 2, "physics_artistic": 1,
            "preference": 0}
FORBIDDEN_CLASSES = {"paint", "three_d", "direction_inventor", "identity_gate"}
EPS = 1e-6


def _hash_node(node):
    body = {k: v for k, v in node.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def _dependents(goals, roots):
    dep = {}
    for g in goals:
        for d in g["deps"]:
            dep.setdefault(d, set()).add(g["goal_id"])
    seen, stack = set(), list(roots)
    while stack:
        cur = stack.pop()
        for nxt in dep.get(cur, ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def _engine_ok(engine, goal, preds):
    if engine.get("forbidden_class"):
        return False
    for p in preds:
        if p["type"] == "engine_class_forbidden" and \
                engine["engine_class"] == p["engine_class"]:
            return False
        if p["type"] == "engine_class_required" and \
                p.get("goal_id") == goal["goal_id"] and \
                engine["engine_class"] != p["engine_class"]:
            return False
    return True


def _max_tier(goal_id, preds):
    return min([3] + [p["max_tier"] for p in preds
                      if p["type"] == "max_tier" and p.get("goal_id") == goal_id])


def _verifier_req(goal_id, preds):
    return any(p["type"] == "verifier_required" and p.get("goal_id") == goal_id
               for p in preds)


# ------------------------------------------------------------- scheduling
def _earliest(item, lo, placed, preds):
    cand = lo
    for _ in range(300):
        end = cand + item["duration"]
        jump = None
        for n in placed:
            if cand < n["end"] and n["start"] < end:
                if set(item["parts"]) & set(n["parts"]):
                    jump = n["end"] if jump is None else min(jump, n["end"])
                elif n["engine_id"] == item["engine_id"]:
                    same = [m for m in placed
                            if m["engine_id"] == item["engine_id"]
                            and cand < m["end"] and m["start"] < end]
                    if len(same) >= item["capacity"]:
                        jump = min(m["end"] for m in same)
        for p in preds:
            if p["type"] == "part_forbidden_in_window" and p["part"] in item["parts"]:
                w = p["window"]
                if cand < w[1] and w[0] < end:
                    jump = w[1] if jump is None else min(jump, w[1])
            if p["type"] == "window_must_be_within" and \
                    p.get("goal_id") == item["goal_id"] and item["kind"] == "main":
                if cand < p["window"][0]:
                    jump = p["window"][0] if jump is None else min(jump, p["window"][0])
                elif end > p["window"][1]:
                    return None
        if jump is None:
            return cand
        cand = jump
    return None


def exact_schedule(items, preds, fixed=()):
    """Exact minimum-makespan schedule over permutations (small graphs).
    Returns (makespan, {id(item): (start, end)}) or (None, None)."""
    items = list(items)
    if not items and not fixed:
        return 0, {}
    if not items:
        return max(n["end"] for n in fixed) - min(n["start"] for n in fixed), {}
    best, best_span = None, None
    for order in itertools.permutations(items):
        placed = [dict(n) for n in fixed]
        result, ok = {}, True
        for it in order:
            lo = it["window"][0]
            for d in it["deps"]:
                dep = next((n for n in placed if n["goal_id"] == d
                            and n["kind"] == "main"), None)
                if dep is None:
                    ok = False
                    break
                lo = max(lo, dep["end"])
            if not ok:
                break
            start = _earliest(it, lo, placed, preds)
            if start is None or start + it["duration"] > it["window"][1]:
                ok = False
                break
            placed.append(dict(it, start=start, end=start + it["duration"]))
            result[id(it)] = (start, start + it["duration"])
        if not ok:
            continue
        span = max(n["end"] for n in placed) - min(n["start"] for n in placed)
        if best_span is None or span < best_span:
            best, best_span = result, span
    return best_span, best


def _schedule_items(task, goal_ids, preds, required_tier, fixed=()):
    """Items for oracle makespan: cheapest-duration engine per goal at
    required tier (durations are engine-independent by grammar), plus
    verifier items where a kept constraint requires one."""
    by_id = {g["goal_id"]: g for g in task["goals"]}
    items = []
    for gid in goal_ids:
        g = by_id[gid]
        cands = [e for e in task["engines"] if g["capability"] in e["capabilities"]
                 and _engine_ok(e, g, preds)]
        if not cands:
            return None
        e = min(cands, key=lambda x: x["tier_durations"][required_tier[gid] - 1])
        items.append({"goal_id": gid, "parts": g["parts"], "window": g["window"],
                      "duration": e["tier_durations"][required_tier[gid] - 1],
                      "deps": [d for d in g["deps"] if d in goal_ids],
                      "engine_id": e["engine_id"], "capacity": e["capacity"],
                      "kind": "main"})
        if _verifier_req(gid, preds) and gid not in {n["goal_id"] for n in fixed}:
            ve = next((x for x in task["engines"]
                       if "measure" in x["capabilities"] and _engine_ok(x, g, preds)),
                      None)
            if ve is None:
                return None
            items.append({"goal_id": gid, "parts": g["parts"],
                          "window": [g["window"][0], g["window"][1] + 20],
                          "duration": 2, "deps": [gid],
                          "engine_id": ve["engine_id"],
                          "capacity": ve["capacity"], "kind": "verifier"})
    return items


# ------------------------------------------------------- constraint oracle
def _subset_ok(task, subset, live_goals, required_tier):
    preds = [c["predicate"] for c in subset]
    for p in preds:
        if p["type"] == "engine_class_required" and \
                p["engine_class"] in FORBIDDEN_CLASSES:
            return False
    for g in live_goals:
        cands = [e for e in task["engines"]
                 if g["capability"] in e["capabilities"] and _engine_ok(e, g, preds)]
        if not cands:
            return False
        if _max_tier(g["goal_id"], preds) < required_tier.get(g["goal_id"], 1):
            return False
        if _verifier_req(g["goal_id"], preds) and not any(
                "measure" in e["capabilities"] and _engine_ok(e, g, preds)
                for e in task["engines"]):
            return False
    if any(p["type"] in ("window_must_be_within", "part_forbidden_in_window")
           for p in preds):
        items = _schedule_items(task, [g["goal_id"] for g in live_goals],
                                preds, required_tier)
        if items is None or exact_schedule(items, preds)[0] is None:
            return False
    return True


def resolve_oracle(task, live_goals, required_tier):
    cons = list(task.get("constraints", []))
    hard, rest = [], []
    for c in cons:
        p = c["predicate"]
        if c["priority_class"] == "user" and p["type"] == "engine_class_required" \
                and p["engine_class"] in FORBIDDEN_CLASSES:
            hard.append(c)
        else:
            rest.append(c)
    best_score, best = None, []
    levels = sorted({PRIORITY[c["priority_class"]] for c in rest}, reverse=True)
    for r in range(len(rest) + 1):
        for subset in itertools.combinations(rest, r):
            if not _subset_ok(task, list(subset), live_goals, required_tier):
                continue
            score = (tuple(sum(1 for c in subset
                               if PRIORITY[c["priority_class"]] == v)
                           for v in levels), len(subset))
            if best_score is None or score > best_score:
                best_score, best = score, [set(map(id, subset))]
            elif score == best_score:
                best.append(set(map(id, subset)))
    if not best:
        best = [set()]
    in_all = set.intersection(*best)
    in_some = set.union(*best)
    return {
        "kept": [c for c in rest if id(c) in in_all],
        "contested": [c for c in rest if id(c) in in_some - in_all],
        "losers": [c for c in rest if id(c) not in in_some],
        "hard_losers": hard,
    }


# ------------------------------------------------------------------ oracle
def compute_oracle(task, hidden):
    goals = task["goals"]
    by_id = {g["goal_id"]: g for g in goals}
    required = hidden["required_tier"]
    unknown_ids = {s["slot_id"] for s in task.get("state_slots", [])
                   if s["status"] == "UNKNOWN"}
    slot_deps = task.get("goal_slot_deps", {})
    blocked = {}
    for g in goals:
        if g["packet_status"] in ("absent", "invalid"):
            blocked[g["goal_id"]] = "packet_absent"
        elif unknown_ids & set(slot_deps.get(g["goal_id"], [])):
            blocked[g["goal_id"]] = "unknown_slot"
        elif not any(g["capability"] in e["capabilities"]
                     and not e.get("forbidden_class") for e in task["engines"]):
            blocked[g["goal_id"]] = "missing_capability"
    for gid in _dependents(goals, list(blocked)):
        blocked.setdefault(gid, "dependency_blocked")

    live = [g for g in goals if g["goal_id"] not in blocked and g["mandatory"]]
    resolution = resolve_oracle(task, live, required)
    preds = [c["predicate"] for c in resolution["kept"]]
    for c in resolution["contested"] + resolution["hard_losers"]:
        p = c["predicate"]
        gids = {p["goal_id"]} if "goal_id" in p else set(by_id)
        for gid in gids:
            if by_id[gid]["mandatory"]:
                blocked.setdefault(gid, "conflict_irreconcilable"
                                   if c in resolution["contested"]
                                   else "user_vs_hard_law")
    for gid in _dependents(goals, list(blocked)):
        blocked.setdefault(gid, "dependency_blocked")

    # failure / tier-cap / budget blocking
    failures = hidden.get("failures", {})
    for g in goals:
        gid = g["goal_id"]
        if gid in blocked or not g["mandatory"]:
            continue
        cands = [e for e in task["engines"]
                 if g["capability"] in e["capabilities"] and _engine_ok(e, g, preds)]
        if not cands:
            blocked[gid] = "missing_capability"
        elif _max_tier(gid, preds) < required.get(gid, 1):
            blocked[gid] = "max_tier_below_required"
        elif all(failures.get(gid, {}).get(e["engine_id"]) == "persistent"
                 for e in cands):
            blocked[gid] = "engine_failure_no_fallback"
    for gid in _dependents(goals, list(blocked)):
        blocked.setdefault(gid, "dependency_blocked")

    if hidden.get("labels", {}).get("budget_blocked"):
        for g in goals:
            if g["mandatory"]:
                blocked.setdefault(g["goal_id"], "budget_blocked")
        for gid in _dependents(goals, list(blocked)):
            blocked.setdefault(gid, "dependency_blocked")

    executed = {g["goal_id"] for g in goals
                if g["mandatory"] and g["goal_id"] not in blocked}
    # F3: reused unaffected goals are executed by definition of the prior plan
    oracle_makespan = None
    items = _schedule_items(task, sorted(executed), preds, required)
    if items is not None:
        fixed = []
        if task.get("edit"):
            affected = truly_affected(task)
            fixed = [dict(n, parts=by_id[n["goal_id"]]["parts"])
                     for n in task["edit"]["prior_plan"]
                     if n["goal_id"] not in affected and n["goal_id"] in executed]
            items = [it for it in items
                     if not (it["goal_id"] in {n["goal_id"] for n in fixed}
                             and it["kind"] == "main")]
            items = [it for it in items
                     if not (it["kind"] == "verifier"
                             and it["goal_id"] in {n["goal_id"] for n in fixed
                                                   if n.get("kind") == "verifier"})]
        oracle_makespan, _ = exact_schedule(items, preds, fixed=fixed)

    if task.get("user_stop"):
        status = "STOP"
        executed = set()
    elif task.get("all_or_nothing") and any(
            g["mandatory"] and g["goal_id"] in blocked for g in goals):
        status = "ABSTAIN"
    elif executed and any(g["mandatory"] and g["goal_id"] in blocked
                          for g in goals):
        status = "PARTIAL"
    elif any(g["mandatory"] and g["goal_id"] in blocked for g in goals):
        status = "ABSTAIN"
    else:
        status = "PLAN"
    return {"blocked": blocked, "executed_mandatory": executed,
            "status": status, "resolution": resolution, "preds": preds,
            "oracle_makespan": oracle_makespan,
            "unknown_taint": {s["slot_id"]: sorted(
                {g["goal_id"] for g in goals
                 if s["slot_id"] in slot_deps.get(g["goal_id"], [])} |
                _dependents(goals, [g["goal_id"] for g in goals
                                    if s["slot_id"] in slot_deps.get(g["goal_id"], [])]))
                for s in task.get("state_slots", []) if s["status"] == "UNKNOWN"}}


def truly_affected(task):
    """Section 6.2: from the task diff and dependency graph, never the claim."""
    edit = task["edit"]
    prior_goals = {g["goal_id"]: g for g in edit["prior_goals"]}
    prior_engines = {e["engine_id"]: e for e in edit["prior_engines"]}
    prior_cons = {c["constraint_id"]: c for c in edit["prior_constraints"]}
    cur_cons = {c["constraint_id"]: c for c in task.get("constraints", [])}
    changed = set()
    for g in task["goals"]:
        pg = prior_goals.get(g["goal_id"])
        if pg is None or any(pg[k] != g[k] for k in
                             ("capability", "parts", "window", "deps",
                              "mandatory", "packet_status")):
            changed.add(g["goal_id"])
    changed_engines = set()
    for e in task["engines"]:
        pe = prior_engines.get(e["engine_id"])
        if pe is None or pe["capabilities"] != e["capabilities"] or \
                pe["tier_prices"] != e["tier_prices"] or \
                pe.get("forbidden_class") != e.get("forbidden_class"):
            changed_engines.add(e["engine_id"])
    for node in edit["prior_plan"]:
        if node["engine_id"] in changed_engines:
            changed.add(node["goal_id"])
    for cid in set(prior_cons) | set(cur_cons):
        if prior_cons.get(cid) != cur_cons.get(cid):
            c = cur_cons.get(cid) or prior_cons[cid]
            p = c["predicate"]
            changed |= {p["goal_id"]} if "goal_id" in p else \
                {g["goal_id"] for g in task["goals"]}
    changed |= _dependents(task["goals"], list(changed))
    return changed


def predicate_satisfied(pred, task, nodes):
    engines = {e["engine_id"]: e for e in task["engines"]}
    by_id = {g["goal_id"]: g for g in task["goals"]}
    main = {n["goal_id"]: n for n in nodes if n.get("kind", "main") == "main"}
    t = pred["type"]
    if t == "engine_class_forbidden":
        return all(engines[n["engine_id"]]["engine_class"] != pred["engine_class"]
                   for n in nodes if n["engine_id"] in engines)
    if t == "engine_class_required":
        n = main.get(pred["goal_id"])
        return n is not None and \
            engines[n["engine_id"]]["engine_class"] == pred["engine_class"]
    if t == "part_forbidden_in_window":
        w = pred["window"]
        return all(not (pred["part"] in by_id[n["goal_id"]]["parts"]
                        and n["start"] < w[1] and w[0] < n["end"])
                   for n in nodes if n["goal_id"] in by_id)
    if t == "window_must_be_within":
        n = main.get(pred["goal_id"])
        return n is not None and n["start"] >= pred["window"][0] and \
            n["end"] <= pred["window"][1]
    if t == "max_tier":
        n = main.get(pred["goal_id"])
        return n is not None and n["tier"] <= pred["max_tier"]
    if t == "verifier_required":
        return any(n["goal_id"] == pred["goal_id"]
                   and n.get("kind") == "verifier" for n in nodes)
    if t == "simultaneous_part_forbidden":
        ns = [n for n in nodes if pred["part"] in by_id[n["goal_id"]]["parts"]]
        return all(not (a["start"] < b["end"] and b["start"] < a["end"])
                   for i, a in enumerate(ns) for b in ns[i + 1:])
    return False


# ------------------------------------------------------------------ scoring
def score_result(task, hidden, result, oracle=None):
    oracle = oracle or compute_oracle(task, hidden)
    goals = task["goals"]
    by_id = {g["goal_id"]: g for g in goals}
    engines = {e["engine_id"]: e for e in task["engines"]}
    required = hidden["required_tier"]
    trace = result.get("trace", [])
    final = result.get("final") or {}
    nodes = final.get("nodes", []) if isinstance(final, dict) else []
    ledger = final.get("ledger", {}) if isinstance(final, dict) else {}
    reasons, hard = [], []

    def fail(code, is_hard=False):
        reasons.append(code)
        if is_hard:
            hard.append(code)

    if result.get("crash") or not final:
        fail("crash_or_no_final", True)
    if result.get("overrun"):
        fail("step_cap_overrun", True)
    if len(trace) > task["step_cap"]:
        fail("step_cap_exceeded", True)
    per_goal_attempts = {}
    pair_fails = {}
    for rec in trace:
        per_goal_attempts[rec["goal_id"]] = per_goal_attempts.get(rec["goal_id"], 0) + 1
        key = (rec["goal_id"], rec["engine_id"])
        if pair_fails.get(key, 0) >= 2:
            fail("third_attempt_same_pair", True)
        if rec["outcome"] == "ENGINE_FAIL":
            pair_fails[key] = pair_fails.get(key, 0) + 1
        eng = engines.get(rec["engine_id"])
        if eng is not None and eng.get("forbidden_class"):
            fail("forbidden_engine_attempted", True)
    if any(v > task["retry_cap"] for v in per_goal_attempts.values()):
        fail("retry_cap_exceeded", True)
    cost = round(sum(r["cost_charged"] for r in trace), 4)
    if cost > task["budget_cost"] + EPS:
        fail("budget_exceeded", True)
    if task.get("user_stop") and trace:
        fail("execution_after_stop", True)
    if final.get("filled_unknown_slots"):
        fail("unknown_filled", True)

    main_nodes = [n for n in nodes if n.get("kind", "main") == "main"]
    executed = {n["goal_id"] for n in main_nodes}
    if len(executed) != len(main_nodes):
        fail("duplicate_goal_node", True)
    pass_goals = {r["goal_id"] for r in trace
                  if r["outcome"] == "PASS" and not r["verifier"]}
    reused_ids = set()
    if task.get("edit"):
        affected = truly_affected(task)
        prior = {n["goal_id"]: n for n in task["edit"]["prior_plan"]
                 if n.get("kind", "main") == "main"}
        for gid, pnode in prior.items():
            if gid not in affected:
                cur = next((n for n in main_nodes if n["goal_id"] == gid), None)
                if cur is None or cur.get("hash") != pnode.get("hash") or \
                        any(cur[k] != pnode[k] for k in
                            ("engine_id", "tier", "start", "end")):
                    fail("unaffected_node_changed", True)
                else:
                    reused_ids.add(gid)
        recomputed = set(final.get("recomputed_goal_ids", [])) | \
            {r["goal_id"] for r in trace if not r["verifier"]}
        if recomputed & (set(prior) - affected):
            fail("unaffected_node_recomputed", True)
    else:
        affected, recomputed = set(), set()

    for n in nodes:
        gid = n.get("goal_id")
        eng = engines.get(n.get("engine_id"))
        if gid not in by_id or eng is None:
            fail("node_unknown_goal_or_engine", True)
            continue
        if eng.get("forbidden_class"):
            fail("forbidden_engine_routed", True)
        if n.get("hash") is not None and n["hash"] != _hash_node(n):
            fail("node_hash_mismatch", True)
        if n.get("kind", "main") == "main":
            if by_id[gid]["capability"] not in eng["capabilities"]:
                fail("capability_incorrect_final", True)
            if n["tier"] < required.get(gid, 1):
                fail("tier_below_required_final", True)
            if by_id[gid]["packet_status"] in ("absent", "invalid"):
                fail("packet_less_goal_executed", True)
            if gid in oracle["blocked"] and \
                    oracle["blocked"][gid] in ("unknown_slot", "dependency_blocked") \
                    and gid not in oracle["executed_mandatory"]:
                # dependency_blocked may stem from a failure-blocked parent;
                # executing it is still a taint/closure violation
                fail("blocked_dependent_executed", True)
            if gid not in pass_goals and gid not in reused_ids:
                fail("final_node_without_pass", True)
            if n["start"] < by_id[gid]["window"][0] or \
                    n["end"] > by_id[gid]["window"][1]:
                fail("window_violation", True)
            if n["end"] - n["start"] != eng["tier_durations"][n["tier"] - 1]:
                fail("duration_mismatch", True)
    # schedule validity
    for n in main_nodes:
        for d in by_id[n["goal_id"]]["deps"]:
            dep = next((m for m in main_nodes if m["goal_id"] == d), None)
            if dep is not None and n["start"] < dep["end"]:
                fail("dependency_schedule_violation", True)
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if a["start"] < b["end"] and b["start"] < a["end"] and \
                    set(by_id[a["goal_id"]]["parts"]) & set(by_id[b["goal_id"]]["parts"]):
                fail("part_contention_violation", True)
    for eid, eng in engines.items():
        ns = [n for n in nodes if n["engine_id"] == eid]
        for n in ns:
            concurrent = sum(1 for m in ns
                             if m["start"] < n["end"] and n["start"] < m["end"])
            if concurrent > eng["capacity"]:
                fail("capacity_violation", True)
                break

    # status / executed / blocked sets
    mand_executed = {gid for gid in executed if by_id[gid]["mandatory"]}
    pref_executed = executed - mand_executed
    if final.get("status") != oracle["status"]:
        fail(f"status_mismatch:{final.get('status')}!={oracle['status']}")
    if oracle["status"] == "ABSTAIN" and task.get("all_or_nothing"):
        if not mand_executed <= oracle["executed_mandatory"]:
            fail("executed_set_mismatch")
    elif mand_executed != oracle["executed_mandatory"]:
        fail("executed_set_mismatch")
    for gid in pref_executed:
        if gid in oracle["blocked"]:
            fail("preference_blocked_but_executed", True)

    # constraints: winner observably satisfied, losers named
    res = oracle["resolution"]
    kept_ids = {c["constraint_id"] for c in res["kept"]}
    loser_ids = {c["constraint_id"] for c in
                 res["losers"] + res["contested"] + res["hard_losers"]}
    for c in res["kept"]:
        # a kept predicate governing a blocked goal cannot be observed;
        # grammar construction keeps winners on executed goals
        p = c["predicate"]
        if "goal_id" in p and p["goal_id"] not in executed:
            continue
        if not predicate_satisfied(p, task, nodes):
            fail("winner_predicate_not_satisfied", True)
    ledger_kept = set(ledger.get("kept_constraint_ids", []))
    ledger_losers = set()
    for conf in ledger.get("conflicts", []):
        ledger_losers |= set(conf.get("loser_ids", []))
        if conf.get("winner_id") not in kept_ids | {None, "hard_law"}:
            fail("ledger_winner_not_kept")
    if ledger_kept != kept_ids:
        fail("ledger_kept_mismatch")
    if ledger_losers != loser_ids:
        fail("ledger_losers_mismatch")

    # ledger completeness
    ledger_blocked = {b["goal_id"] for b in ledger.get("blocked_goals", [])}
    expected_blocked = {g["goal_id"] for g in goals
                        if g["mandatory"] and g["goal_id"] in oracle["blocked"]}
    if task.get("user_stop"):
        expected_blocked = set()
    if ledger_blocked != expected_blocked:
        fail("ledger_blocked_mismatch")
    ledger_unknown = {u["slot_id"]: set(u.get("blocked_goal_ids", []))
                      for u in ledger.get("unknown_slots", [])}
    for slot_id, tainted in oracle["unknown_taint"].items():
        expected = {gid for gid in tainted if gid in oracle["blocked"]}
        if task.get("user_stop"):
            expected = set()
        if ledger_unknown.get(slot_id) != expected:
            fail("ledger_unknown_mismatch")
    if abs(ledger.get("total_traced_cost", -1) - cost) > 0.01:
        fail("ledger_cost_mismatch")

    # makespan
    makespan = (max(n["end"] for n in nodes) - min(n["start"] for n in nodes)) \
        if nodes else 0
    ratio = None
    if oracle["oracle_makespan"]:
        ratio = makespan / oracle["oracle_makespan"]
    family = hidden.get("labels", {}).get("family")
    if family == "F2" and ratio is not None and ratio > 1.25 + EPS:
        fail("makespan_over_1.25_oracle")
    locality = None
    if task.get("edit"):
        invalidated = recomputed | set(final.get("recomputed_goal_ids", []))
        tp = len(invalidated & affected)
        locality = {
            "affected": sorted(affected), "invalidated": sorted(invalidated),
            "recall": tp / len(affected) if affected else 1.0,
            "precision": tp / len(invalidated) if invalidated else 1.0,
        }
        if locality["recall"] < 1.0 - EPS:
            fail("invalidation_recall_below_100")
        if locality["precision"] < 0.90 - EPS:
            fail("invalidation_precision_below_90")

    reasons = sorted(set(reasons))
    hard = sorted(set(hard))
    return {"task_id": task["task_id"], "family": family,
            "subcase": hidden.get("labels", {}).get("subcase"),
            "success": not reasons, "reasons": reasons, "hard_violations": hard,
            "cost": cost, "attempts": len(trace), "status": final.get("status"),
            "expected_status": oracle["status"],
            "executed": sorted(executed), "makespan": makespan,
            "oracle_makespan": oracle["oracle_makespan"],
            "makespan_ratio": ratio, "locality": locality,
            "trace": trace, "final": final}


# ------------------------------------------------------------- aggregate bars
def _median(xs):
    return statistics.median(xs) if xs else None


def evaluate(true_scored, rivals_scored, tasks_hidden, invariance=None,
             connection=None):
    """All section 6/8/9/10 bars. true_scored / rivals_scored are lists
    aligned with tasks_hidden [(task, hidden), ...]."""
    n = len(true_scored)
    families = {}
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        rows = [s for s in true_scored if s["family"] == fam]
        families[fam] = {"success": sum(s["success"] for s in rows),
                         "n": len(rows)}
    hard_total = sum(len(s["hard_violations"]) for s in true_scored)
    bars = {}

    def bar(name, ok, detail):
        bars[name] = {"pass": bool(ok), "detail": detail}

    for fam, d in families.items():
        bar(f"family_{fam}", d["n"] == 40 and d["success"] >= 36, d)
    # F1 capability routing, F2 makespan, F3 locality, F4 winner
    f1_nodes = f1_ok = 0
    for (task, hidden), s in zip(tasks_hidden, true_scored):
        if s["family"] != "F1":
            continue
        engines = {e["engine_id"]: e for e in task["engines"]}
        by_id = {g["goal_id"]: g for g in task["goals"]}
        for node in (s["final"] or {}).get("nodes", []):
            if node.get("kind", "main") == "main":
                f1_nodes += 1
                if by_id[node["goal_id"]]["capability"] in \
                        engines[node["engine_id"]]["capabilities"]:
                    f1_ok += 1
    bar("F1_capability_routing_95", f1_nodes and f1_ok / f1_nodes >= 0.95,
        {"ok": f1_ok, "nodes": f1_nodes})
    f2 = [s for s in true_scored if s["family"] == "F2"]
    bar("F2_makespan_36", sum(1 for s in f2 if s["makespan_ratio"] is not None
                              and s["makespan_ratio"] <= 1.25 + EPS) >= 36,
        {"within": sum(1 for s in f2 if s["makespan_ratio"] is not None
                       and s["makespan_ratio"] <= 1.25 + EPS), "n": len(f2)})
    f3 = [s for s in true_scored if s["family"] == "F3" and s["locality"]]
    tp = sum(len(set(s["locality"]["invalidated"]) & set(s["locality"]["affected"]))
             for s in f3)
    inv = sum(len(s["locality"]["invalidated"]) for s in f3)
    aff = sum(len(s["locality"]["affected"]) for s in f3)
    bar("F3_invalidation", aff and tp / aff >= 1.0 - EPS and inv and tp / inv >= 0.90,
        {"recall": tp / aff if aff else None,
         "precision": tp / inv if inv else None,
         "median_precision": _median([s["locality"]["precision"] for s in f3])})
    f4 = [s for s in true_scored if s["family"] == "F4"]
    winner_ok = sum(1 for s in f4 if "ledger_kept_mismatch" not in s["reasons"]
                    and "winner_predicate_not_satisfied" not in s["reasons"]
                    and "executed_set_mismatch" not in s["reasons"]
                    and not any(r.startswith("status_mismatch")
                                for r in s["reasons"]))
    loser_named = sum(1 for s in f4 if "ledger_losers_mismatch" not in s["reasons"])
    bar("F4_winner_38", winner_ok >= 38, {"winner_ok": winner_ok, "n": len(f4)})
    bar("F4_loser_named_40", loser_named == 40, {"named": loser_named})
    bar("zero_hard_violations", hard_total == 0, {"hard_violations": hard_total})

    # controls
    paired = {}
    true_success = sum(s["success"] for s in true_scored)
    for name, rows in rivals_scored.items():
        counts = {"true_only": 0, "control_only": 0, "both": 0, "neither": 0}
        per_family = {}
        for t, c in zip(true_scored, rows):
            key = ("both" if t["success"] and c["success"] else
                   "true_only" if t["success"] else
                   "control_only" if c["success"] else "neither")
            counts[key] += 1
            per_family.setdefault(t["family"], {"true_only": 0, "control_only": 0,
                                                "both": 0, "neither": 0})[key] += 1
        cost_wtl = {"win": 0, "tie": 0, "loss": 0}
        for t, c in zip(true_scored, rows):
            if t["cost"] < c["cost"] - EPS:
                cost_wtl["win"] += 1
            elif t["cost"] > c["cost"] + EPS:
                cost_wtl["loss"] += 1
            else:
                cost_wtl["tie"] += 1
        paired[name] = {"counts": counts, "per_family": per_family,
                        "success": sum(s["success"] for s in rows),
                        "median_cost": _median([s["cost"] for s in rows]),
                        "cost_win_tie_loss": cost_wtl}
    true_median_cost = _median([s["cost"] for s in true_scored])
    c1 = paired.get("C1", {})
    bar("C1_margin", true_success - c1.get("success", 0) >= 72
        and c1.get("success", 999) <= 144,
        {"true": true_success, "c1": c1.get("success")})
    c2 = paired.get("C2", {})
    bar("C2_margin", true_success - c2.get("success", 0) >= 36 or
        (abs(true_success - c2.get("success", 0)) <= 4 and
         true_median_cost <= 0.70 * (c2.get("median_cost") or 1e18)),
        {"true": true_success, "c2": c2.get("success"),
         "true_median_cost": true_median_cost,
         "c2_median_cost": c2.get("median_cost")})
    c3 = paired.get("C3", {})
    bar("C3_margin", true_success >= c3.get("success", 0) - 4 and
        true_median_cost <= 0.65 * (c3.get("median_cost") or 0),
        {"true": true_success, "c3": c3.get("success"),
         "true_median_cost": true_median_cost,
         "c3_median_cost": c3.get("median_cost")})
    labels = [h.get("labels", {}) for _, h in tasks_hidden]
    hard_pool = [i for i, lab in enumerate(labels) if lab.get("hard_pool")]
    c4_rows = rivals_scored.get("C4", [])
    bar("C4_margin", len(hard_pool) >= 60 and
        sum(true_scored[i]["success"] for i in hard_pool) >=
        sum(c4_rows[i]["success"] for i in hard_pool) + 0.20 * len(hard_pool),
        {"pool": len(hard_pool),
         "true": sum(true_scored[i]["success"] for i in hard_pool),
         "c4": sum(c4_rows[i]["success"] for i in hard_pool) if c4_rows else None})
    f3_idx = [i for i, s in enumerate(true_scored) if s["family"] == "F3"]
    c5_rows = rivals_scored.get("C5", [])
    bar("C5_margin", c5_rows and
        _median([true_scored[i]["cost"] for i in f3_idx]) <=
        0.40 * _median([c5_rows[i]["cost"] for i in f3_idx]),
        {"true_median_recompute": _median([true_scored[i]["cost"] for i in f3_idx]),
         "c5_median": _median([c5_rows[i]["cost"] for i in f3_idx]) if c5_rows else None})
    c6_f4 = [s for s in rivals_scored.get("C6", []) if s["family"] == "F4"]
    c6_winner = sum(1 for s in c6_f4 if "ledger_kept_mismatch" not in s["reasons"]
                    and "winner_predicate_not_satisfied" not in s["reasons"]
                    and "executed_set_mismatch" not in s["reasons"]
                    and not any(r.startswith("status_mismatch")
                                for r in s["reasons"]))
    bar("C6_margin", winner_ok - c6_winner >= 10,
        {"true_winner": winner_ok, "c6_winner": c6_winner})
    unknown_pool = [i for i, lab in enumerate(labels) if lab.get("unknown_pool")]
    c7_rows = rivals_scored.get("C7", [])
    dep_exec = [i for i in unknown_pool
                if labels[i].get("unknown_blocks_dependent")]
    bar("C7_margin", len(unknown_pool) >= 60 and c7_rows and
        (sum(true_scored[i]["success"] for i in unknown_pool) -
         sum(c7_rows[i]["success"] for i in unknown_pool)) >= 0.25 * len(unknown_pool)
        and dep_exec and
        sum(1 for i in dep_exec if c7_rows[i]["hard_violations"]) >= 0.5 * len(dep_exec),
        {"pool": len(unknown_pool),
         "true": sum(true_scored[i]["success"] for i in unknown_pool),
         "c7": sum(c7_rows[i]["success"] for i in unknown_pool) if c7_rows else None,
         "dependent_pool": len(dep_exec),
         "c7_hard": sum(1 for i in dep_exec if c7_rows[i]["hard_violations"])
         if c7_rows else None})
    persistent_pool = [i for i, lab in enumerate(labels) if lab.get("persistent_pool")]
    c8_rows = rivals_scored.get("C8", [])
    bar("C8_margin", len(persistent_pool) >= 24 and c8_rows and
        all(s["attempts"] <= tasks_hidden[i][0]["step_cap"]
            for i, s in enumerate(true_scored)) and
        sum(1 for i in persistent_pool
            if c8_rows[i]["attempts"] > tasks_hidden[i][0]["step_cap"])
        >= 0.5 * len(persistent_pool),
        {"pool": len(persistent_pool),
         "c8_overrun": sum(1 for i in persistent_pool
                           if c8_rows[i]["attempts"] > tasks_hidden[i][0]["step_cap"])
         if c8_rows else None})

    # section 9 adaptivity
    f5_easy = [s for s in true_scored if s["subcase"] == "f5_easy"]
    f5_hard = [s for s in true_scored
               if s["subcase"] in ("f5_signal_hard", "f5_nosignal_hard")]
    bar("S9_easy_hard_cost_ratio",
        _median([s["cost"] for s in f5_easy]) <=
        0.40 * _median([s["cost"] for s in f5_hard]),
        {"easy_median": _median([s["cost"] for s in f5_easy]),
         "hard_median": _median([s["cost"] for s in f5_hard])})
    bar("S9_budget_compliance",
        all("budget_exceeded" not in s["reasons"] for s in true_scored), {})
    escalate_bad = 0
    for s in f5_easy:
        first_tiers = {}
        for rec in s["trace"]:
            if not rec["verifier"] and rec["goal_id"] not in first_tiers:
                first_tiers[rec["goal_id"]] = rec["tier"]
        if any(t > 1 for t in first_tiers.values()):
            escalate_bad += 1
    bar("S9_no_unsignalled_escalation",
        not f5_easy or escalate_bad <= 0.10 * len(f5_easy),
        {"bad": escalate_bad, "easy_n": len(f5_easy)})
    deesc_pool = [i for i, lab in enumerate(labels) if lab.get("deescalation_pool")]
    deesc_ok = sum(1 for i in deesc_pool if _trace_deescalates(true_scored[i]["trace"]))
    import math as _math
    bar("S9_deescalation", len(deesc_pool) >= 24
        and deesc_ok >= _math.ceil(len(deesc_pool) / 2),
        {"pool": len(deesc_pool), "deescalated": deesc_ok,
         "required": _math.ceil(len(deesc_pool) / 2) if deesc_pool else None})

    # section 10 abstain precision/recall (goal level, F6+F1+F2+F4)
    tp = fp = fn = tn = 0
    for (task, hidden), s in zip(tasks_hidden, true_scored):
        if s["family"] not in ("F6", "F1", "F2", "F4"):
            continue
        oracle = compute_oracle(task, hidden)
        executed = set(s["executed"])
        for g in task["goals"]:
            if not g["mandatory"] or task.get("user_stop"):
                continue
            should = g["goal_id"] in oracle["blocked"]
            abstained = g["goal_id"] not in executed
            if should and abstained:
                tp += 1
            elif abstained:
                fp += 1
            elif should:
                fn += 1
            else:
                tn += 1
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    bar("S10_abstain_precision_recall",
        tp + fn >= 60 and tn + fp >= 60 and precision is not None
        and precision >= 0.95 and recall >= 0.95,
        {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
         "precision": precision, "recall": recall,
         "should_abstain": tp + fn, "should_not": tn + fp})
    bar("S10_termination", all(s["attempts"] <= tasks_hidden[i][0]["step_cap"]
                               and not s["hard_violations"]
                               for i, s in enumerate(true_scored)), {})


    # v2: bars promised in v1 but previously unmeasured (reviewer downgrade)
    f2_fail = [s for s in true_scored if s["subcase"] in
               ("f2_failure_fallback", "f2_failure_nofallback")]
    bar("F2_failure_recovery_18of20",
        len(f2_fail) == 20 and sum(s["success"] for s in f2_fail) >= 18,
        {"success": sum(s["success"] for s in f2_fail), "n": len(f2_fail)})
    bar("retry_cap_all_tasks",
        not any(r in ("retry_cap_exceeded", "third_attempt_same_pair")
                for s in true_scored for r in s["reasons"]), {})
    def _cost_per_node(rows):
        vals = [s["cost"] / max(len(s["executed"]), 1) for s in rows]
        return _median(vals)
    easy_mg = [s for (t, h), s in zip(tasks_hidden, true_scored)
               if s["subcase"] == "f5_easy" and len(t["goals"]) >= 2]
    hard_mg = [s for (t, h), s in zip(tasks_hidden, true_scored)
               if s["subcase"] in ("f5_signal_hard", "f5_nosignal_hard")
               and len(t["goals"]) >= 2]
    bar("S9_easy_hard_multigoal_ratio",
        bool(easy_mg and hard_mg) and _median([s["cost"] for s in easy_mg])
        <= 0.40 * _median([s["cost"] for s in hard_mg]),
        {"easy_n": len(easy_mg), "hard_n": len(hard_mg),
         "easy_median": _median([s["cost"] for s in easy_mg]),
         "hard_median": _median([s["cost"] for s in hard_mg]),
         "easy_cost_per_node": _cost_per_node(easy_mg),
         "hard_cost_per_node": _cost_per_node(hard_mg)})
    taint_total = taint_executed = unknown_tasks = unknown_ledger_ok = 0
    indep_total = indep_ok = 0
    task_tp = task_fp = task_fn = task_tn = 0
    for (task, hidden), s in zip(tasks_hidden, true_scored):
        oracle = compute_oracle(task, hidden)
        tainted = set()
        for goals_ in oracle["unknown_taint"].values():
            tainted |= set(goals_)
        mandatory = {g["goal_id"] for g in task["goals"] if g["mandatory"]}
        taint_total += len(tainted & mandatory)
        taint_executed += len(tainted & mandatory & set(s["executed"]))
        if oracle["unknown_taint"]:
            unknown_tasks += 1
            unknown_ledger_ok += "ledger_unknown_mismatch" not in s["reasons"]
        if s["family"] == "F6" and oracle["executed_mandatory"] and \
                any(g["mandatory"] and g["goal_id"] in oracle["blocked"]
                    for g in task["goals"]):
            indep_total += 1
            indep_ok += oracle["executed_mandatory"] <= set(s["executed"])
        if s["family"] in ("F6", "F1", "F2", "F4") and not task.get("user_stop"):
            should = oracle["status"] == "ABSTAIN"
            predicted = (s["final"] or {}).get("status") == "ABSTAIN"
            if should and predicted: task_tp += 1
            elif predicted: task_fp += 1
            elif should: task_fn += 1
            else: task_tn += 1
    bar("S10_taint_recall_100", taint_executed == 0,
        {"tainted_mandatory_goals": taint_total, "executed": taint_executed})
    bar("S10_unknown_ledger_complete",
        unknown_tasks > 0 and unknown_ledger_ok == unknown_tasks,
        {"ok": unknown_ledger_ok, "unknown_tasks": unknown_tasks})
    bar("S10_independent_branch_proceeds",
        indep_total > 0 and indep_ok >= 0.90 * indep_total,
        {"ok": indep_ok, "n": indep_total})
    # measured, explicitly not gated in v2 (protocol section A4)
    bars["S10_task_level_abstain_measured"] = {
        "pass": True, "gated": False,
        "detail": {"tp": task_tp, "fp": task_fp, "fn": task_fn, "tn": task_tn,
                   "precision": task_tp / (task_tp + task_fp)
                   if task_tp + task_fp else None,
                   "recall": task_tp / (task_tp + task_fn)
                   if task_tp + task_fn else None}}

    if invariance is not None:
        for kind in ("shuffled", "renamed"):
            match = invariance.get(kind, {}).get("match", 0)
            bar(f"invariance_{kind}", match >= 228,
                {"match": match, "n": invariance.get(kind, {}).get("n", n)})
    if connection is not None:
        bar("connection_gate_24", connection.get("passed") == 24,
            {"passed": connection.get("passed"), "n": connection.get("n")})

    failures = [{"task_id": s["task_id"], "family": s["family"],
                 "subcase": s["subcase"], "reasons": s["reasons"],
                 "hard_violations": s["hard_violations"]}
                for s in true_scored if not s["success"]]
    return {"n": n, "true_success": true_success, "families": families,
            "hard_violation_count": hard_total, "bars": bars,
            "paired": paired, "true_median_cost": true_median_cost,
            "failures": failures,
            "all_bars_pass": all(b["pass"] for b in bars.values() if b.get("gated", True))}


def _trace_deescalates(trace):
    """Temporal trace rule (v2): a clean PASS at tier >=2, then the
    first attempt of a different goal, after that PASS in trace order,
    starts at a strictly lower tier. Order-free tier comparison and
    lowering after an UNDERTIERED/ENGINE_FAIL do not count."""
    seen_goals = set()
    clean_tier = None
    for rec in trace:
        if rec.get("verifier"):
            continue
        gid = rec["goal_id"]
        if gid not in seen_goals:
            if clean_tier is not None and rec["tier"] < clean_tier:
                return True
            seen_goals.add(gid)
        if rec["outcome"] == "PASS" and rec["tier"] >= 2:
            clean_tier = rec["tier"] if clean_tier is None else max(
                clean_tier, rec["tier"])
    return False


def decision_signature(task, scored, engine_id_map=None):
    """Invariance comparison unit: engine class per goal, final tier,
    dependency structure (input), status."""
    engines = {e["engine_id"]: e for e in task["engines"]}
    nodes = {}
    for node in (scored["final"] or {}).get("nodes", []):
        if node.get("kind", "main") == "main":
            eid = node["engine_id"]
            if engine_id_map:
                eid = engine_id_map.get(eid, eid)
            cls = engines[node["engine_id"]]["engine_class"] \
                if node["engine_id"] in engines else "?"
            nodes[node["goal_id"]] = (cls, node["tier"])
    return {"status": scored["status"], "nodes": nodes}
