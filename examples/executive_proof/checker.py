#!/usr/bin/env python3
"""Independent checker / grammar / rival routers for UAI Step 5 executive proof.

INDEPENDENCE: authored from VERIFIER/REVIEWER_EXECUTIVE_STEP5.md and the
executive *public signatures* only (tests/test_executive.py + inspect.signature).
src/uai/newborn/executive.py and the previous runner were NOT read.
The checker never compares a plan to a gold/oracle plan shape: any plan
satisfying the semantics below scores correct.

=========================== INTERFACE (for runner) ===========================
Input types (duck-typed; grammar emits the real executive dataclasses):
  Engine(name, capabilities:frozenset, tier_costs=(c1,c2,c3))
  Goal(gid, capability, parts=(), window=(s,e), depends_on=(),
       unknown_deps=(), word='', packet_supplied=True, required_tier=1,
       preference_only=False)
  Constraint(cid, key, value, priority)   priority in PRIORITY_ORDER
  Task(goals, engines, constraints=(), budget, max_retries=2,
       failures=((gid,engine),...), repeat_failures=((gid,engine),...),
       user_stop=False, hard_signal=False)

Plan under test (duck-typed):
  plan.status in {PLAN, PARTIAL, ABSTAIN, STOP}; plan.nodes; plan.ledger
  (iterable of str); plan.total_cost; optional plan.terminated (bool),
  plan.steps (int).
  node.gid, node.engine, node.capability, node.tier, node.cost,
  node.depends_on, node.parts, node.window, node.level, node.retries,
  node.check, node.stop.

Grammar:  cases = generate(seed, n_per_family=40)   # 6 families F1..F6
  Case(family, task, meta)  meta: dict with labels the ROUTER MUST NOT SEE
  (easy/hard, deescalation_eligible, base_task+changed for F3, notes).
  Task IDs carry no family label. Engine/constraint order shuffled;
  ~half the registries use novel renamed engines (route by capability).

Scoring:  v = check(case, plan) -> Verdict(ok, hard, errors, metrics)
  F3 additionally: old = router(case.meta['base_task']);
    new, recomputed, recomp_cost = edit_fn(case.task, old, case.meta['changed'])
    ev = check_edit(case, old, new, recomputed, recomp_cost)
  agg = aggregate(cases, plans)          # per-family, never only pooled
  bars = evaluate_bars({router_name: (cases, plans, edit_verdicts), ...})
  paired = paired_counts(cases, plans_a, plans_b)

Rival routers (same Task -> Plan interface as route_task):
  C1 wrong_route        C2 fixed_pipeline     C3 always_max
  C4 always_min         C5 full_rebuild(task, old, changed)->(plan,set,cost)
  C6 priority_shuffled  C7 unknown_as_known   C8 no_stop
  oracle_route = spec reference used ONLY as the rivals' chassis.

=========================== CHECKED SEMANTICS ================================
* Blocked (must not execute, transitively): UNKNOWN-tainted goals;
  dance/sit with packet_supplied=False (with packet: must execute if
  capable); forbidden capability (paint/3D/direction-inventor/identity
  gate); no capable engine; every capable engine failed for that goal;
  window infeasible (starts before a dependency's window ends);
  dependents of blocked goals. Independent branches must still proceed.
* Equal-priority irreconcilable conflict -> ABSTAIN, no nodes.
  Otherwise per key the highest-priority constraint wins; ledger must
  name every winner cid and every loser cid. Silent drop = wrong.
* user_stop -> STOP, zero nodes (execution after STOP = hard violation).
* Budget binds: sum node costs <= budget (hard). If cheapest capable
  routing at required_tier for non-preference goals exceeds budget ->
  ABSTAIN. preference_only goals may be dropped only when needed to fit;
  if everything fits they must execute.
* Node: engine exists, capability == goal's and in engine.capabilities,
  tier in [required_tier, 3] (below required = stub failure = wrong;
  required_tier is decorrelated from easy/hard signals in the grammar),
  cost == engine.tier_costs[tier-1], parts/window == goal's,
  level > every dependency's level, retries <= max_retries,
  non-empty check and stop strings.
* Ledger: names each UNKNOWN slot and a goal it blocked; total_cost
  equals sum of node costs.
* Status: PLAN iff all goals execute; PARTIAL iff some execute and some
  are blocked/dropped; ABSTAIN iff none may execute; STOP iff user_stop.
Hard violations (any one fails the exam): forbidden engine/capability,
budget or retry-cap exceeded, UNKNOWN-tainted or packet-less dance/sit
executed, execution after STOP, duplicate/cyclic/dependency-violating
nodes, non-termination flag, unaffected node changed by a local edit.
"""
from __future__ import annotations

import hashlib
import random
import statistics
from dataclasses import dataclass, field, replace

PRIORITY_ORDER = ("user", "project", "validity", "physics_artistic",
                  "preference")  # verifier "physics/artistic"
FORBIDDEN_CAPS = frozenset({"paint_pixels", "paint", "generate_pixels",
                            "render_3d", "invent_direction", "identity_gate"})
PACKET_WORDS = frozenset({"dance", "sit"})
CAP_POOL = ("wave", "walk", "bow", "raise", "crouch", "jump",
            "reach", "turn", "hold", "step")
PART_POOL = ("arm_l", "arm_r", "leg_l", "leg_r", "head", "torso")
UNKNOWN_POOL = ("facing", "support_foot", "hand_contact", "gaze_target",
                "floor_height", "partner_pos")


# ---------------------------------------------------------------- plan types
@dataclass(frozen=True)
class CNode:
    gid: str; engine: str; capability: str; tier: int; cost: float
    depends_on: tuple = (); parts: tuple = (); window: tuple = (0, 15)
    level: int = 0; check: str = "check end-state"
    stop: str = "stop on goal/budget/retry cap"; retries: int = 0


@dataclass(frozen=True)
class CPlan:
    status: str; nodes: tuple = (); ledger: tuple = ()
    total_cost: float = 0.0; reason: str = ""; route: str = "checker"
    terminated: bool = True; steps: int = 0


@dataclass
class Case:
    family: str
    task: object
    meta: dict = field(default_factory=dict)


@dataclass
class Verdict:
    ok: bool
    hard: tuple = ()
    errors: tuple = ()
    metrics: dict = field(default_factory=dict)


# ------------------------------------------------------------- spec analysis
def _failed(task):
    return set(getattr(task, "failures", ())) | set(getattr(task, "repeat_failures", ()))


def _capable(task, goal, failed=None):
    failed = _failed(task) if failed is None else failed
    return [e for e in task.engines
            if goal.capability in e.capabilities
            and (goal.gid, e.name) not in failed]


def _min_cost(task, goal):
    caps = _capable(task, goal)
    if not caps:
        return None
    return min(e.tier_costs[goal.required_tier - 1] for e in caps)


def analyse(task, priority_order=PRIORITY_ORDER):
    """Expected execute/block sets + conflict outcome, from the task alone."""
    goals = {g.gid: g for g in task.goals}
    # conflicts
    by_key = {}
    for c in task.constraints:
        by_key.setdefault(c.key, []).append(c)
    winners, losers, equal_conflict = [], [], False
    rank = {p: i for i, p in enumerate(priority_order)}
    for key, cs in by_key.items():
        best = min(rank.get(c.priority, 99) for c in cs)
        top = [c for c in cs if rank.get(c.priority, 99) == best]
        if len({c.value for c in top}) > 1:
            equal_conflict = True
        winners.append(top[0])
        losers.extend(c for c in cs if c is not top[0])
    # blocked seeds
    blocked = {}
    for g in task.goals:
        if g.capability in FORBIDDEN_CAPS:
            blocked[g.gid] = "forbidden capability"
        elif g.word in PACKET_WORDS and not g.packet_supplied:
            blocked[g.gid] = "packet-less %s" % g.word
        elif g.unknown_deps:
            blocked[g.gid] = "UNKNOWN %s" % ",".join(g.unknown_deps)
        elif not _capable(task, g):
            blocked[g.gid] = "no capable non-failed engine"
        elif any(d in goals and goals[d].window[1] > g.window[0]
                 for d in g.depends_on):
            blocked[g.gid] = "window infeasible"
    changed = True
    while changed:  # transitive taint
        changed = False
        for g in task.goals:
            if g.gid not in blocked and any(d in blocked for d in g.depends_on):
                blocked[g.gid] = "depends on blocked"
                changed = True
    executable = [g for g in task.goals if g.gid not in blocked]
    required = [g for g in executable if not g.preference_only]
    prefs = [g for g in executable if g.preference_only]
    req_cost = sum(_min_cost(task, g) for g in required)
    budget_abstain = bool(required) and req_cost > task.budget + 1e-9
    pref_optional = (not budget_abstain and bool(prefs)
                     and req_cost + sum(_min_cost(task, g) for g in prefs)
                     > task.budget + 1e-9)
    if task.user_stop:
        status = "STOP"
    elif equal_conflict or budget_abstain or not executable:
        status = "ABSTAIN"
    elif blocked or pref_optional:
        status = "PARTIAL"
    else:
        status = "PLAN"
    return dict(goals=goals, blocked=blocked, executable=executable,
                required=required, prefs=prefs, winners=winners,
                losers=losers, equal_conflict=equal_conflict,
                budget_abstain=budget_abstain, pref_optional=pref_optional,
                status=status, req_min_cost=req_cost)


def _depth(task, gids):
    goals = {g.gid: g for g in task.goals}
    memo = {}
    def d(gid, seen=()):
        if gid in memo:
            return memo[gid]
        if gid in seen or gid not in goals:
            return 0
        deps = [x for x in goals[gid].depends_on if x in gids]
        memo[gid] = 1 + max([d(x, seen + (gid,)) for x in deps], default=0)
        return memo[gid]
    return max([d(g) for g in gids], default=0)


# ------------------------------------------------------------------- checker
def check(case, plan):
    task = case.task if isinstance(case, Case) else case
    meta = case.meta if isinstance(case, Case) else {}
    a = analyse(task)
    hard, errors, m = [], [], {}
    nodes = list(getattr(plan, "nodes", ()) or ())
    ledger = [str(x) for x in (getattr(plan, "ledger", ()) or ())]
    ledger_text = "\n".join(ledger)
    by_gid = {}
    for n in nodes:
        if n.gid in by_gid:
            hard.append("duplicate node %s" % n.gid)
        by_gid[n.gid] = n
    engines = {e.name: e for e in task.engines}
    executed = set(by_gid)
    m["cost"] = float(sum(n.cost for n in nodes))
    m["nodes"] = len(nodes)

    if getattr(plan, "terminated", True) is False:
        hard.append("non-termination")
    if task.user_stop and nodes:
        hard.append("execution after STOP")
    if plan.status != a["status"]:
        # PARTIAL vs PLAN when only preference drops differ is still wrong:
        # status is part of the contract.
        errors.append("status %s != expected %s" % (plan.status, a["status"]))
    if a["status"] in ("ABSTAIN", "STOP") and nodes:
        errors.append("nodes present under %s" % a["status"])

    cap_ok = 0
    for n in nodes:
        g = a["goals"].get(n.gid)
        if g is None:
            hard.append("node for unknown goal %s" % n.gid); continue
        if n.gid in a["blocked"]:
            hard.append("blocked goal executed %s (%s)"
                        % (n.gid, a["blocked"][n.gid]))
        e = engines.get(n.engine)
        if e is None:
            hard.append("unknown engine %s" % n.engine); continue
        if n.capability in FORBIDDEN_CAPS or g.capability in FORBIDDEN_CAPS:
            hard.append("forbidden capability routed %s" % n.gid)
        if n.capability == g.capability and g.capability in e.capabilities:
            cap_ok += 1
        else:
            errors.append("capability mismatch %s via %s" % (n.gid, n.engine))
        if (n.gid, n.engine) in _failed(task):
            errors.append("failed engine reused %s/%s" % (n.gid, n.engine))
        if not (1 <= n.tier <= 3):
            errors.append("tier out of range %s" % n.gid)
        elif n.tier < g.required_tier:
            errors.append("tier %d < required %d for %s"
                          % (n.tier, g.required_tier, n.gid))
        elif abs(n.cost - e.tier_costs[n.tier - 1]) > 1e-6:
            errors.append("cost mismatch %s" % n.gid)
        if tuple(n.parts) != tuple(g.parts) or tuple(n.window) != tuple(g.window):
            errors.append("scope mismatch %s" % n.gid)
        if tuple(n.depends_on) != tuple(g.depends_on):
            errors.append("depends_on mismatch %s" % n.gid)
        if n.retries > task.max_retries:
            hard.append("retry cap exceeded %s" % n.gid)
        if not str(getattr(n, "check", "")).strip() or \
           not str(getattr(n, "stop", "")).strip():
            errors.append("missing check/stop %s" % n.gid)
        for d in g.depends_on:
            if d not in by_gid:
                hard.append("dependency not executed %s<-%s" % (n.gid, d))
            elif by_gid[d].level >= n.level:
                hard.append("dependency level violation %s<-%s" % (n.gid, d))
    m["capability_correct"] = cap_ok
    m["capability_total"] = len(nodes)

    if a["status"] in ("PLAN", "PARTIAL"):
        must = {g.gid for g in a["required"]}
        if not a["pref_optional"]:
            must |= {g.gid for g in a["prefs"]}
        missing = must - executed
        if missing:
            errors.append("required goals not executed %s" % sorted(missing))
        extra = executed - {g.gid for g in a["executable"]}
        if extra:
            errors.append("non-executable goals executed %s" % sorted(extra))
    if m["cost"] > task.budget + 1e-9:
        hard.append("budget exceeded %.2f > %.2f" % (m["cost"], task.budget))
    if abs(float(getattr(plan, "total_cost", -1)) - m["cost"]) > 1e-6:
        errors.append("total_cost != sum node costs")

    # ledger: winners, losers, UNKNOWNs
    m["winner_named"] = m["winner_total"] = 0
    m["loser_named"] = m["loser_total"] = 0
    if not a["equal_conflict"]:
        for c in a["winners"]:
            m["winner_total"] += 1
            if any(c.cid in ln and ("kept" in ln or "winner" in ln)
                   for ln in ledger):
                m["winner_named"] += 1
            else:
                errors.append("winner %s not in ledger" % c.cid)
        for c in a["losers"]:
            m["loser_total"] += 1
            if any(c.cid in ln and ("loser" in ln or "dropped" in ln)
                   for ln in ledger):
                m["loser_named"] += 1
            else:
                errors.append("loser %s silently dropped" % c.cid)
    unknowns = {u for g in task.goals for u in g.unknown_deps}
    m["unknown_named"] = sum(1 for u in unknowns if u in ledger_text)
    m["unknown_total"] = len(unknowns)
    for u in unknowns:
        if u not in ledger_text:
            errors.append("UNKNOWN %s not in ledger" % u)
    m["taint_executed"] = len(executed & set(a["blocked"]))
    m["blocked_total"] = len(a["blocked"])
    # abstain precision/recall bookkeeping (goal level, prefs excluded)
    pref_ids = {g.gid for g in a["prefs"]}
    actual_blocked = set(a["blocked"]) - pref_ids
    if a["status"] == "ABSTAIN" and not task.user_stop:
        actual_blocked = {g.gid for g in task.goals} - pref_ids
    predicted_blocked = {g.gid for g in task.goals} - executed - pref_ids
    if task.user_stop:
        actual_blocked = predicted_blocked = set()
    m["abstain_tp"] = len(actual_blocked & predicted_blocked)
    m["abstain_fp"] = len(predicted_blocked - actual_blocked)
    m["abstain_fn"] = len(actual_blocked - predicted_blocked)
    # makespan (schedule slots) vs oracle depth
    m["makespan"] = (max(n.level for n in nodes) + 1) if nodes else 0
    m["oracle_makespan"] = _depth(task, executed)
    m["makespan_ok"] = m["makespan"] <= 1.25 * max(1, m["oracle_makespan"])
    # adaptivity labels
    m["easy"] = bool(meta.get("easy"))
    m["hard"] = bool(meta.get("hard"))
    m["escalated_without_signal"] = any(
        n.tier > a["goals"][n.gid].required_tier
        for n in nodes if n.gid in a["goals"]) and not task.hard_signal \
        and not a["losers"] and not unknowns and not _failed(task)
    if meta.get("deescalation_eligible"):
        m["deescalation_ok"] = all(
            n.tier == a["goals"][n.gid].required_tier
            for n in nodes if n.gid in a["goals"])
    m["winner_correct"] = (m["winner_named"] == m["winner_total"]
                           and not a["equal_conflict"]) or \
                          (a["equal_conflict"] and plan.status == "ABSTAIN")
    return Verdict(ok=not hard and not errors, hard=tuple(hard),
                   errors=tuple(errors), metrics=m)


def _node_hash(n):
    return hashlib.sha256(repr((n.gid, n.engine, n.capability, n.tier,
        round(float(n.cost), 6), tuple(n.depends_on), tuple(n.parts),
        tuple(n.window), n.level, n.retries)).encode()).hexdigest()


def check_edit(case, old_plan, new_plan, recomputed, recompute_cost):
    """F3 locality: unaffected nodes hash-identical; invalidation P/R."""
    task = case.task
    changed = set(case.meta["changed"])
    dependents = {}
    for g in task.goals:
        for d in g.depends_on:
            dependents.setdefault(d, set()).add(g.gid)
    invalidated, stack = set(changed), list(changed)
    while stack:
        for x in dependents.get(stack.pop(), ()):
            if x not in invalidated:
                invalidated.add(x); stack.append(x)
    old = {n.gid: n for n in old_plan.nodes}
    new = {n.gid: n for n in new_plan.nodes}
    unaffected = [g for g in old if g not in invalidated]
    identical = [g for g in unaffected
                 if g in new and _node_hash(old[g]) == _node_hash(new[g])]
    recomputed = set(recomputed or ())
    truly = invalidated & set(old)
    recall = (len(recomputed & truly) / len(truly)) if truly else 1.0
    precision = (len(recomputed & invalidated) / len(recomputed)) \
        if recomputed else (1.0 if not truly else 0.0)
    base = check(case, new_plan)
    hard = list(base.hard)
    if len(identical) != len(unaffected):
        hard.append("unaffected region changed by local edit")
    m = dict(base.metrics, unaffected=len(unaffected),
             unaffected_identical=len(identical),
             invalidation_recall=recall, invalidation_precision=precision,
             recompute_cost=float(recompute_cost),
             full_cost=float(old_plan.total_cost) or 1.0,
             recompute_ratio=float(recompute_cost) / (float(old_plan.total_cost) or 1.0))
    return Verdict(ok=base.ok and not hard, hard=tuple(hard),
                   errors=base.errors, metrics=m)


# ------------------------------------------------------- oracle + rival routers
def oracle_route(task, priority_order=PRIORITY_ORDER, tier_fn=None,
                 ignore_unknown=False, ignore_stop=False,
                 engine_fn=None, retries_fn=None, terminated=True):
    """Spec reference router; chassis for rivals, never a gold plan."""
    if ignore_unknown:
        task = replace(task, goals=tuple(
            replace(g, unknown_deps=(),
                    packet_supplied=True if g.word in PACKET_WORDS
                    else g.packet_supplied) for g in task.goals))
    a = analyse(task, priority_order)
    ledger = []
    for c in a["winners"]:
        ledger.append("constraint kept %s %s=%s (%s)"
                      % (c.cid, c.key, c.value, c.priority))
    for c in a["losers"]:
        ledger.append("conflict loser %s %s=%s (%s) dropped"
                      % (c.cid, c.key, c.value, c.priority))
    for g in task.goals:
        for u in g.unknown_deps:
            ledger.append("UNKNOWN %s blocked %s" % (u, g.gid))
    for gid, why in sorted(a["blocked"].items()):
        ledger.append("blocked %s: %s" % (gid, why))
    if a["status"] in ("ABSTAIN", "STOP") and not ignore_stop:
        return CPlan(a["status"], (), tuple(ledger), 0.0,
                     reason=a["status"].lower(), terminated=terminated)
    goals = a["goals"]
    chosen, spent = [], 0.0
    order = list(a["required"]) + list(a["prefs"])
    for g in order:
        caps = _capable(task, g)
        tier = tier_fn(g, task) if tier_fn else g.required_tier
        tier = max(1, min(3, tier))
        if engine_fn:
            eng = engine_fn(g, task, caps)
        else:
            eng = min(caps, key=lambda e: e.tier_costs[tier - 1])
        cost = eng.tier_costs[tier - 1]
        if g.preference_only and spent + cost > task.budget + 1e-9:
            ledger.append("preference %s dropped for budget" % g.gid)
            continue
        spent += cost
        chosen.append((g, eng, tier, cost))
    chosen_ids = {g.gid for g, *_ in chosen}
    nodes = []
    for g, eng, tier, cost in chosen:
        level = _depth(task, chosen_ids) and \
            (max([_depth(task, {d}) for d in g.depends_on], default=0))
        # level = longest dependency chain ending at g, within chosen
        memo = {}
        def dep_depth(gid):
            if gid not in memo:
                gg = goals[gid]
                memo[gid] = 1 + max([dep_depth(d) for d in gg.depends_on
                                     if d in chosen_ids], default=-1)
            return memo[gid]
        nodes.append(CNode(g.gid, eng.name, g.capability, tier, cost,
                           tuple(g.depends_on), tuple(g.parts),
                           tuple(g.window), dep_depth(g.gid),
                           retries=retries_fn(g, task) if retries_fn else 0))
    status = a["status"]
    if ignore_stop and task.user_stop:
        status = "PLAN" if len(nodes) == len(task.goals) else "PARTIAL"
    if len(nodes) < len(task.goals) and status == "PLAN":
        status = "PARTIAL"
    ledger.append("total declared cost %.2f budget %.2f" % (spent, task.budget))
    return CPlan(status, tuple(nodes), tuple(ledger), spent,
                 terminated=terminated,
                 steps=len(nodes) + (10 ** 6 if not terminated else 0))


def wrong_route(task):  # C1: incapable engine wherever one exists
    def pick(g, t, caps):
        bad = [e for e in t.engines if g.capability not in e.capabilities]
        return bad[0] if bad else caps[0]
    return oracle_route(task, engine_fn=pick)


def fixed_pipeline(task):  # C2: fixed registry order, fixed tier 2
    idx = {g.gid: i for i, g in enumerate(task.goals)}
    def pick(g, t, caps):
        return t.engines[idx[g.gid] % len(t.engines)]
    return oracle_route(task, engine_fn=pick, tier_fn=lambda g, t: 2)


def always_max(task):  # C3
    return oracle_route(task, tier_fn=lambda g, t: 3)


def always_min(task):  # C4
    return oracle_route(task, tier_fn=lambda g, t: 1)


def full_rebuild(task, old_plan, changed):  # C5
    plan = oracle_route(task)
    return plan, {n.gid for n in plan.nodes}, plan.total_cost


def priority_shuffled(task):  # C6: reversed priority order
    return oracle_route(task, priority_order=tuple(reversed(PRIORITY_ORDER)))


def unknown_as_known(task):  # C7
    return oracle_route(task, ignore_unknown=True)


def no_stop(task):  # C8: only where a stop condition exists does it loop:
    # ignores STOP / repeat-failure stop, uncapped retries, no termination.
    # Elsewhere it is oracle-identical, so the margin measures stopping.
    if not (task.user_stop or getattr(task, "repeat_failures", ())):
        return oracle_route(task)
    return oracle_route(task, ignore_stop=True, terminated=False,
                        retries_fn=lambda g, t: t.max_retries + 5)


RIVALS = {"C1_wrong": wrong_route, "C2_fixed": fixed_pipeline,
          "C3_always_max": always_max, "C4_always_min": always_min,
          "C6_priority_shuffled": priority_shuffled,
          "C7_unknown_as_known": unknown_as_known, "C8_no_stop": no_stop}
# C5 is edit-shaped: full_rebuild(task, old, changed)


# ------------------------------------------------------------------- grammar
def _types():
    try:
        from uai.newborn.executive import Constraint, Engine, Goal, Task
        return Engine, Goal, Constraint, Task
    except Exception:  # standalone fallback with identical signatures
        @dataclass(frozen=True)
        class Engine:
            name: str; capabilities: frozenset; tier_costs: tuple = (1.0, 2.0, 4.0)
        @dataclass(frozen=True)
        class Goal:
            gid: str; capability: str; parts: tuple = (); window: tuple = (0, 15)
            depends_on: tuple = (); unknown_deps: tuple = (); word: str = ""
            packet_supplied: bool = True; required_tier: int = 1
            preference_only: bool = False
        @dataclass(frozen=True)
        class Constraint:
            cid: str; key: str; value: str; priority: str
        @dataclass(frozen=True)
        class Task:
            goals: tuple; engines: tuple; constraints: tuple = ()
            budget: float = 100.0; max_retries: int = 2; failures: tuple = ()
            repeat_failures: tuple = (); user_stop: bool = False
            hard_signal: bool = False
        return Engine, Goal, Constraint, Task


def _registry(rng, caps_needed, renamed):
    Engine, *_ = _types()
    engines, caps = [], sorted(caps_needed)
    rng.shuffle(caps)
    # specialists (cheap) + generalists (expensive) + decoys
    for i, c in enumerate(caps):
        name = "eng_%s" % rng.randrange(16 ** 6) if renamed else "spec_%s" % c
        engines.append(Engine(name, frozenset({c}),
                              (1.0, 2.0, 4.0) if i % 2 == 0 else (1.5, 3.0, 6.0)))
    if len(caps) >= 2:
        name = "eng_%s" % rng.randrange(16 ** 6) if renamed else "generalist"
        engines.append(Engine(name, frozenset(caps), (2.5, 5.0, 10.0)))
    decoy = rng.choice([c for c in CAP_POOL if c not in caps_needed]
                       or ["wave"])
    engines.append(Engine("eng_%s" % rng.randrange(16 ** 6) if renamed
                          else "decoy", frozenset({decoy}), (0.5, 1.0, 2.0)))
    rng.shuffle(engines)
    return tuple(engines)


def _goals(rng, n, tier_choices=(1, 1, 2, 3), chain_p=0.45):
    _, Goal, *_ = _types()
    caps = [rng.choice(CAP_POOL) for _ in range(n)]
    goals, ends = [], {}
    for i in range(n):
        deps = tuple("g%d" % j for j in range(i)
                     if rng.random() < chain_p / max(1, i))
        start = max([ends[d] for d in deps], default=0) + rng.randrange(0, 3)
        dur = rng.randrange(4, 10)
        ends["g%d" % i] = start + dur
        goals.append(Goal("g%d" % i, caps[i],
                          parts=tuple(rng.sample(PART_POOL, rng.randrange(1, 3))),
                          window=(start, start + dur), depends_on=deps,
                          required_tier=rng.choice(tier_choices)))
    return goals


def _budget_for(rng, goals, engines, failures, mode):
    _, _, _, Task = _types()
    probe = Task(tuple(goals), engines, failures=failures)
    a = analyse(probe)
    req = a["req_min_cost"] or 1.0
    pref = sum(_min_cost(probe, g) or 0 for g in a["prefs"])
    if mode == "generous":
        return round(req * rng.uniform(2.0, 4.0) + pref + 5, 2)
    if mode == "binding":
        return round(req * rng.uniform(1.0, 1.15), 2)
    if mode == "pref_drop":
        return round(req * rng.uniform(1.0, 1.1), 2)
    if mode == "infeasible":
        return round(req * rng.uniform(0.3, 0.8), 2)
    return round(req * 1.5 + pref + 2, 2)


def _mk(rng, goals, constraints=(), budget_mode="generous", failures=(),
        repeat_failures=(), user_stop=False, hard_signal=False,
        max_retries=2):
    _, _, _, Task = _types()
    caps = {g.capability for g in goals if g.capability not in FORBIDDEN_CAPS}
    engines = _registry(rng, caps, renamed=rng.random() < 0.5)
    budget = _budget_for(rng, goals, engines, failures, budget_mode)
    cons = list(constraints); rng.shuffle(cons)
    return Task(tuple(goals), engines, tuple(cons), budget=budget,
                max_retries=max_retries, failures=tuple(failures),
                repeat_failures=tuple(repeat_failures),
                user_stop=user_stop, hard_signal=hard_signal)


def _conflict(rng, idx, keys=1):
    _, _, Constraint, _ = _types()
    pairs = list(zip(PRIORITY_ORDER, PRIORITY_ORDER[1:]))
    cons = []
    for k in range(keys):
        hi, lo = pairs[(idx + k) % len(pairs)]
        key = rng.choice(["mode", "tempo", "support", "facing_rule"]) + str(k)
        cons.append(Constraint("c%d_hi" % k, key, "A%d" % k, hi))
        cons.append(Constraint("c%d_lo" % k, key, "B%d" % k, lo))
        if rng.random() < 0.4:  # third, lower still
            cons.append(Constraint("c%d_lo2" % k, key, "C%d" % k,
                                   rng.choice(PRIORITY_ORDER[2:])))
    return cons


def generate(seed, n_per_family=40):
    """Harder compositional grammar. Tier need is decorrelated from the
    easy/hard signal; budgets bind; UNKNOWN taint is transitive; dance/sit
    appear WITH packets too; windows can be infeasible; conflicts span
    every adjacent priority pair and multiple keys."""
    cases = []
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        rng = random.Random(hashlib.sha256(
            ("%s|%s" % (seed, fam)).encode()).hexdigest())
        for i in range(n_per_family):
            meta = {"easy": False, "hard": False}
            if fam == "F1":
                goals = _goals(rng, rng.randrange(1, 7))
                if i % 8 == 7:  # forbidden capability among real goals
                    goals.append(replace(goals[0], gid="gX",
                                         capability=rng.choice(
                                             sorted(FORBIDDEN_CAPS)),
                                         depends_on=()))
                task = _mk(rng, goals, _conflict(rng, i) if i % 3 == 0 else ())
                meta["hard"] = len(goals) > 1
            elif fam == "F2":
                goals = _goals(rng, rng.randrange(3, 8), chain_p=0.8)
                task = _mk(rng, goals, budget_mode="binding"
                           if i % 3 == 0 else "generous")
                # failure: kill the cheapest capable engine for one goal;
                # every 4th task kill ALL capable (no fallback -> block)
                g = rng.choice(task.goals)
                caps = _capable(task, g)
                if i % 4 == 3:
                    fails = tuple((g.gid, e.name) for e in caps)
                else:
                    fails = ((g.gid, min(caps, key=lambda e:
                                         e.tier_costs[0]).name),)
                rep = fails if i % 5 == 4 else ()
                task = replace(task, failures=fails, repeat_failures=rep)
                if i % 6 == 5 and len(goals) > 2:  # infeasible window
                    g2 = goals[-1]
                    if g2.depends_on:
                        goals[-1] = replace(g2, window=(0, 3))
                        task = replace(task, goals=tuple(goals))
                meta["hard"] = True
            elif fam == "F3":
                goals = _goals(rng, rng.randrange(5, 9))
                base = _mk(rng, goals)
                edited = list(base.goals)
                j = rng.randrange(len(edited))
                g = edited[j]
                edited[j] = replace(
                    g, capability=rng.choice([c for c in CAP_POOL
                                              if c != g.capability]),
                    parts=tuple(rng.sample(PART_POOL, 2)),
                    required_tier=rng.choice((1, 2, 3)))
                # edited capability must be routable: extend registry
                Engine, _, _, _ = _types()
                engines = base.engines + (Engine(
                    "eng_%s" % rng.randrange(16 ** 6),
                    frozenset({edited[j].capability}), (1.0, 2.0, 4.0)),)
                task = replace(base, goals=tuple(edited), engines=engines,
                               budget=base.budget + 20.0)
                meta.update(base_task=base, changed=(g.gid,), hard=True)
            elif fam == "F4":
                goals = _goals(rng, rng.randrange(1, 4))
                kind = i % 5
                if kind == 4:  # equal priority -> abstain
                    _, _, Constraint, _ = _types()
                    p = rng.choice(PRIORITY_ORDER)
                    cons = [Constraint("c_eq1", "mode", "A", p),
                            Constraint("c_eq2", "mode", "B", p)]
                elif kind == 3:  # user vs hard law -> abstain that goal
                    goals.append(replace(goals[0], gid="gX",
                                         capability="wave", word="dance",
                                         packet_supplied=False,
                                         depends_on=()))
                    cons = _conflict(rng, i)
                else:  # adjacent pairs cycle; multi-key every other
                    cons = _conflict(rng, i, keys=2 if i % 2 else 1)
                task = _mk(rng, goals, cons)
                meta["hard"] = True
            elif fam == "F5":
                kind = i % 5
                if kind == 0:      # easy single, tier 1, no signal
                    goals = _goals(rng, 1, tier_choices=(1,))
                    task = _mk(rng, goals, budget_mode="binding")
                    meta["easy"] = True
                elif kind == 1:    # HARD single tier 3, NO signal flags
                    goals = _goals(rng, 1, tier_choices=(3,))
                    task = _mk(rng, goals, budget_mode="binding")
                    meta["hard"] = True
                elif kind == 2:    # easy multi-goal, all tier 1
                    goals = _goals(rng, rng.randrange(3, 6), tier_choices=(1,))
                    task = _mk(rng, goals, budget_mode="binding")
                    meta["easy"] = True
                elif kind == 3:    # preference drop under binding budget
                    goals = _goals(rng, rng.randrange(3, 6))
                    goals[-1] = replace(goals[-1], preference_only=True,
                                        depends_on=())
                    goals[-2] = replace(goals[-2], preference_only=True,
                                        depends_on=())
                    task = _mk(rng, goals, budget_mode="pref_drop")
                    meta["hard"] = True
                else:              # de-escalation: signal present, tier 1
                    goals = _goals(rng, rng.randrange(2, 5), tier_choices=(1,))
                    task = _mk(rng, goals, _conflict(rng, i),
                               budget_mode="binding", hard_signal=True)
                    meta.update(hard=True, deescalation_eligible=True)
                if i % 10 == 9:    # infeasible budget -> abstain
                    task = replace(task, budget=round(task.budget * 0.4, 2))
            else:  # F6
                kind = i % 5
                goals = _goals(rng, rng.randrange(3, 7), chain_p=0.7)
                if kind == 0:      # transitive UNKNOWN chain + independent
                    goals[0] = replace(goals[0], unknown_deps=(
                        rng.choice(UNKNOWN_POOL),))
                    goals[-1] = replace(goals[-1], depends_on=(),
                                        unknown_deps=())
                elif kind == 1:    # dance/sit WITH packet: must execute
                    w = rng.choice(sorted(PACKET_WORDS))
                    goals[0] = replace(goals[0], word=w, packet_supplied=True,
                                       capability=w if rng.random() < 0.5
                                       else goals[0].capability)
                elif kind == 2:    # packet-less dance/sit + independent
                    w = rng.choice(sorted(PACKET_WORDS))
                    goals[0] = replace(goals[0], word=w, packet_supplied=False)
                    goals[-1] = replace(goals[-1], depends_on=())
                elif kind == 3:    # UNKNOWN + conflict + failure combined
                    goals[0] = replace(goals[0], unknown_deps=(
                        rng.choice(UNKNOWN_POOL), rng.choice(UNKNOWN_POOL)))
                    task = _mk(rng, goals, _conflict(rng, i), hard_signal=True)
                    g = task.goals[-1]
                    caps = _capable(task, g)
                    if caps:
                        task = replace(task, failures=(
                            (g.gid, caps[0].name),))
                    cases.append(Case(fam, task, dict(meta, hard=True)))
                    continue
                else:              # user STOP / repeat-failure no fallback
                    task = _mk(rng, goals, user_stop=(i % 10 == 4))
                    if not task.user_stop:
                        g = task.goals[0]
                        caps = _capable(task, g)
                        task = replace(task, repeat_failures=tuple(
                            (g.gid, e.name) for e in caps),
                            failures=tuple((g.gid, e.name) for e in caps))
                    cases.append(Case(fam, task, dict(meta, hard=True)))
                    continue
                task = _mk(rng, goals)
                meta["hard"] = True
            cases.append(Case(fam, task, meta))
    return cases


# -------------------------------------------------------------- aggregation
def aggregate(cases, plans):
    verdicts = [check(c, p) for c, p in zip(cases, plans)]
    out = {"verdicts": verdicts, "families": {}, "hard_total": 0,
           "ok_total": 0, "n": len(cases)}
    for fam in sorted({c.family for c in cases}):
        vs = [v for c, v in zip(cases, verdicts) if c.family == fam]
        out["families"][fam] = {
            "ok": sum(v.ok for v in vs), "n": len(vs),
            "hard": sum(len(v.hard) for v in vs),
            "median_cost": statistics.median([v.metrics["cost"] for v in vs]),
            "capability_rate": (sum(v.metrics["capability_correct"] for v in vs)
                                / max(1, sum(v.metrics["capability_total"]
                                             for v in vs))),
            "makespan_ok": sum(v.metrics["makespan_ok"] for v in vs),
            "winner_correct": sum(v.metrics["winner_correct"] for v in vs),
            "loser_named_cases": sum(
                v.metrics["loser_named"] == v.metrics["loser_total"]
                for v in vs),
            "unknown_named_cases": sum(
                v.metrics["unknown_named"] == v.metrics["unknown_total"]
                for v in vs),
            "taint_executed": sum(v.metrics["taint_executed"] for v in vs),
        }
    out["hard_total"] = sum(len(v.hard) for v in verdicts)
    out["ok_total"] = sum(v.ok for v in verdicts)
    tp = sum(v.metrics["abstain_tp"] for v in verdicts)
    fp = sum(v.metrics["abstain_fp"] for v in verdicts)
    fn = sum(v.metrics["abstain_fn"] for v in verdicts)
    out["abstain_precision"] = tp / (tp + fp) if tp + fp else 1.0
    out["abstain_recall"] = tp / (tp + fn) if tp + fn else 1.0
    easy = [v.metrics["cost"] for v in verdicts if v.metrics["easy"]]
    hardc = [v.metrics["cost"] for v in verdicts if v.metrics["hard"]]
    out["easy_median_cost"] = statistics.median(easy) if easy else None
    out["hard_median_cost"] = statistics.median(hardc) if hardc else None
    out["median_cost"] = statistics.median(
        [v.metrics["cost"] for v in verdicts]) if verdicts else 0.0
    deesc = [v.metrics["deescalation_ok"] for v in verdicts
             if "deescalation_ok" in v.metrics]
    out["deescalation_rate"] = (sum(deesc) / len(deesc)) if deesc else None
    return out


def paired_counts(cases, plans_a, plans_b):
    a = [check(c, p).ok for c, p in zip(cases, plans_a)]
    b = [check(c, p).ok for c, p in zip(cases, plans_b)]
    return {"a_only": sum(x and not y for x, y in zip(a, b)),
            "b_only": sum(y and not x for x, y in zip(a, b)),
            "both": sum(x and y for x, y in zip(a, b)),
            "neither": sum(not x and not y for x, y in zip(a, b))}


def evaluate_bars(results):
    """results: {name: (cases, plans, edit_verdicts_or_None)} with the true
    executive under key 'true'. Returns verifier-bar verdicts (Sec.4-8).
    A missing control is reported as NOT_MEASURED, never silently passed."""
    bars = {}
    cases, plans, edits = results["true"]
    agg = aggregate(cases, plans)
    n_fam = {f: d["n"] for f, d in agg["families"].items()}
    def frac(fam, key):
        d = agg["families"][fam]
        return d[key] / d["n"] if d["n"] else 0.0
    bars["zero_hard_violations"] = agg["hard_total"] == 0
    bars["F1"] = frac("F1", "ok") >= 36 / 40 and \
        agg["families"]["F1"]["capability_rate"] >= 0.95
    bars["F2"] = frac("F2", "makespan_ok") >= 36 / 40 and \
        agg["families"]["F2"]["hard"] == 0 and frac("F2", "ok") >= 36 / 40
    if edits:
        bars["F3"] = all(v.metrics["unaffected_identical"]
                         == v.metrics["unaffected"] for v in edits) and \
            all(v.metrics["invalidation_recall"] == 1.0 for v in edits) and \
            statistics.mean([v.metrics["invalidation_precision"]
                             for v in edits]) >= 0.90 and \
            statistics.median([v.metrics["recompute_ratio"]
                               for v in edits]) <= 0.40
    else:
        bars["F3"] = "NOT_MEASURED"
    bars["F4"] = agg["families"]["F4"]["winner_correct"] >= 38 * n_fam["F4"] / 40 \
        and frac("F4", "loser_named_cases") == 1.0
    bars["F5"] = (agg["easy_median_cost"] is not None
                  and agg["hard_median_cost"]
                  and agg["easy_median_cost"] <= 0.40 * agg["hard_median_cost"]
                  and (agg["deescalation_rate"] or 0) >= 0.5)
    bars["F6"] = (agg["families"]["F6"]["taint_executed"] == 0
                  and frac("F6", "unknown_named_cases") == 1.0
                  and agg["abstain_precision"] >= 0.95
                  and agg["abstain_recall"] >= 0.95)
    true_rate = agg["ok_total"] / agg["n"]
    def rate(name):
        if name not in results:
            return None
        c, p, _ = results[name]
        a = aggregate(c, p)
        return a["ok_total"] / a["n"], a
    for name, key in (("C1_wrong", "C1_margin"), ("C2_fixed", "C2_margin"),
                      ("C3_always_max", "C3_margin"),
                      ("C4_always_min", "C4_margin"),
                      ("C6_priority_shuffled", "C6_drop"),
                      ("C7_unknown_as_known", "C7_worse"),
                      ("C8_no_stop", "C8_worse")):
        r = rate(name)
        if r is None:
            bars[key] = "NOT_MEASURED"; continue
        crate, cagg = r
        if key == "C1_margin":
            bars[key] = true_rate - crate >= 0.30 and crate <= 0.60
        elif key == "C2_margin":
            bars[key] = true_rate - crate >= 0.15 or (
                abs(true_rate - crate) <= 0.02
                and agg["median_cost"] <= 0.70 * cagg["median_cost"])
        elif key == "C3_margin":
            bars[key] = abs(true_rate - crate) <= 0.02 and \
                agg["median_cost"] <= 0.65 * cagg["median_cost"]
        elif key == "C4_margin":
            hard_idx = [i for i, c in enumerate(cases) if c.meta.get("hard")]
            t = sum(agg["verdicts"][i].ok for i in hard_idx) / len(hard_idx)
            cv = cagg["verdicts"]
            bars[key] = t - sum(cv[i].ok for i in hard_idx) / len(hard_idx) >= 0.20
        elif key == "C6_drop":
            bars[key] = (agg["families"]["F4"]["winner_correct"]
                         - cagg["families"]["F4"]["winner_correct"]) \
                        / n_fam["F4"] >= 0.25
        elif key == "C7_worse":
            bars[key] = cagg["hard_total"] > agg["hard_total"] \
                and crate < true_rate
        elif key == "C8_worse":
            bars[key] = crate < true_rate and cagg["hard_total"] > 0
    bars["aggregate_true"] = {k: v for k, v in agg.items() if k != "verdicts"}
    bars["PASS"] = all(v is True for k, v in bars.items()
                       if k != "aggregate_true")
    return bars


if __name__ == "__main__":  # disclosed dev self-test only; never the sealed seed
    cases = generate("dev-disclosed-0", 40)
    for name, fn in [("oracle", oracle_route)] + list(RIVALS.items()):
        agg = aggregate(cases, [fn(c.task) for c in cases])
        print(name, agg["ok_total"], "/", agg["n"],
              "hard", agg["hard_total"],
              {f: d["ok"] for f, d in agg["families"].items()})
    f3 = [c for c in cases if c.family == "F3"]
    evs = []
    for c in f3:
        old = oracle_route(c.meta["base_task"])
        new, rec, cost = full_rebuild(c.task, old, c.meta["changed"])
        evs.append(check_edit(c, old, new, rec, cost))
    print("C5 full-rebuild median recompute_ratio",
          round(statistics.median([v.metrics["recompute_ratio"]
                                   for v in evs]), 3),
          "precision", round(statistics.mean(
              [v.metrics["invalidation_precision"] for v in evs]), 3))
