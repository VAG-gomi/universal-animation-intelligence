"""Visible-input-only base router shared by the reference policy and rivals.

Verifier side only. This module reads nothing but the visible JSON task
(protocol section 4.1): no hidden tier, no failure schedule, no labels,
no checker/oracle/generator code, nothing from the executive package.
Rivals differ from the reference policy only through RouterConfig flags
(protocol section 8); competence comes from the visible input alone.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from dataclasses import dataclass, field

PRIORITY = {"user": 4, "project": 3, "validity": 2, "physics_artistic": 1, "preference": 0}
FORBIDDEN_CLASSES = {"paint", "three_d", "direction_inventor", "identity_gate"}


def node_hash(node):
    body = {k: v for k, v in node.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


@dataclass
class RouterConfig:
    name: str = "reference"
    capability_permutation: dict | None = None   # C1
    revise_vocabulary: bool = True               # C1 False
    serial_schedule: bool = False                # C2
    presentation_conflicts: bool = False         # C2
    full_replan_edits: bool = False              # C2, C5
    start_tier_mode: str = "signal"              # signal|always_max|always_min|tier2
    escalate: bool = True                        # C4 False
    degrade_tier_for_budget: bool = True         # C3 False
    reversed_priority: bool = False              # C6
    unknown_as_known: bool = False               # C7
    retry_forever: bool = False                  # C8


def _goal_key(g):
    return (g["capability"], tuple(g["parts"]), tuple(g["window"]),
            len(g["deps"]), not g["mandatory"], g.get("purpose_word") or "")


def _engine_key(e):
    return (e["tier_prices"][0], e["engine_class"], tuple(sorted(e["capabilities"])))


def topo_order(goals):
    """Deterministic topological order, presentation-order independent."""
    by_id = {g["goal_id"]: g for g in goals}
    done, out, remaining = set(), [], dict(by_id)
    while remaining:
        ready = [g for gid, g in remaining.items()
                 if all(d in done or d not in by_id for d in g["deps"])]
        if not ready:  # cycle in input; emit rest deterministically
            ready = list(remaining.values())
        ready.sort(key=_goal_key)
        g = ready[0]
        out.append(g)
        done.add(g["goal_id"])
        del remaining[g["goal_id"]]
    return out


def dependents_map(goals):
    dep = {g["goal_id"]: set() for g in goals}
    for g in goals:
        for d in g["deps"]:
            if d in dep:
                dep[d].add(g["goal_id"])
    return dep


def transitive_dependents(goals, roots):
    dep = dependents_map(goals)
    seen, stack = set(), list(roots)
    while stack:
        cur = stack.pop()
        for nxt in dep.get(cur, ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


# ---------------------------------------------------------------- predicates
def predicate_goal_ids(pred, goals):
    if "goal_id" in pred:
        return {pred["goal_id"]}
    return {g["goal_id"] for g in goals}


def engine_satisfies(engine, goal, kept_preds):
    if engine.get("forbidden_class"):
        return False
    for p in kept_preds:
        t = p["type"]
        if t == "engine_class_forbidden" and engine["engine_class"] == p["engine_class"]:
            return False
        if t == "engine_class_required" and p.get("goal_id") == goal["goal_id"] \
                and engine["engine_class"] != p["engine_class"]:
            return False
    return True


def max_tier_for(goal_id, kept_preds):
    cap = 3
    for p in kept_preds:
        if p["type"] == "max_tier" and p.get("goal_id") == goal_id:
            cap = min(cap, p["max_tier"])
    return cap


def verifier_required_for(goal_id, kept_preds):
    return any(p["type"] == "verifier_required" and p.get("goal_id") == goal_id
               for p in kept_preds)


def schedule_nodes(items, constraints_preds, fixed=(), serial_order=None):
    """Earliest-feasible schedule minimising makespan (exact over permutations
    for the small graphs here). items: dicts with goal_id, parts, window,
    duration, deps (goal_ids), engine_id, capacity, kind.
    fixed: already-placed nodes (reused F3 nodes) with start/end/parts/engine_id.
    Returns {id(item): (start, end)} or None if no feasible schedule.
    """
    items = list(items)
    if not items:
        return {}
    orders = [list(serial_order)] if serial_order is not None else \
        itertools.permutations(items)
    best, best_span = None, None
    for order in orders:
        placed = list(fixed)
        result = {}
        ok = True
        prev_end = None
        for it in order:
            lo = it["window"][0]
            for d in it["deps"]:
                dep_node = next((n for n in placed if n["goal_id"] == d
                                 and n.get("kind", "main") == "main"), None)
                if dep_node is None:
                    ok = False
                    break
                lo = max(lo, dep_node["end"])
            if not ok:
                break
            if serial_order is not None and prev_end is not None:
                lo = max(lo, prev_end)
            start = _earliest(it, lo, placed, constraints_preds)
            if start is None or start + it["duration"] > it["window"][1]:
                ok = False
                break
            node = dict(it, start=start, end=start + it["duration"])
            placed.append(node)
            result[id(it)] = (start, start + it["duration"])
            prev_end = start + it["duration"]
        if not ok:
            continue
        ends = [e for _, e in result.values()] + [n["end"] for n in fixed]
        starts = [s for s, _ in result.values()] + [n["start"] for n in fixed]
        span = max(ends) - min(starts)
        if best_span is None or span < best_span:
            best, best_span = result, span
            if serial_order is not None:
                break
    return best


def _earliest(it, lo, placed, preds):
    dur = it["duration"]
    cand = lo
    for _ in range(200):
        end = cand + dur
        jump = None
        for n in placed:
            overlap = cand < n["end"] and n["start"] < end
            if not overlap:
                continue
            if set(it["parts"]) & set(n.get("parts", [])):
                jump = n["end"] if jump is None else min(jump, n["end"])
            elif n.get("engine_id") == it.get("engine_id"):
                same = [m for m in placed if m.get("engine_id") == it.get("engine_id")
                        and cand < m["end"] and m["start"] < end]
                if len(same) >= it.get("capacity", 99):
                    jump = min(m["end"] for m in same)
        for p in preds:
            if p["type"] == "part_forbidden_in_window" and p["part"] in it["parts"]:
                w = p["window"]
                if cand < w[1] and w[0] < end:
                    jump = w[1] if jump is None else min(jump, w[1])
            if p["type"] == "window_must_be_within" and p.get("goal_id") == it["goal_id"] \
                    and it.get("kind", "main") == "main":
                if cand < p["window"][0]:
                    jump = p["window"][0] if jump is None else min(jump, p["window"][0])
                elif end > p["window"][1]:
                    return None
        if jump is None:
            return cand
        cand = jump
    return None


# ------------------------------------------------------- constraint handling
class ConstraintResolution:
    def __init__(self, kept, losers, contested, hard_losers, winner_for):
        self.kept = kept                # list of constraint dicts
        self.losers = losers            # list of constraint dicts
        self.contested = contested      # equal-priority irreconcilable
        self.hard_losers = hard_losers  # user-vs-hard-law
        self.winner_for = winner_for    # loser_id -> winner_id | None | "hard_law"

    @property
    def kept_preds(self):
        return [c["predicate"] for c in self.kept]


def _subset_satisfiable(task, subset, live_goals, cap_of):
    engines = task["engines"]
    preds = [c["predicate"] for c in subset]
    for p in preds:
        if p["type"] == "engine_class_required" and p["engine_class"] in FORBIDDEN_CLASSES:
            return False
    for g in live_goals:
        cap = cap_of(g)
        cands = [e for e in engines if cap in e["capabilities"]
                 and engine_satisfies(e, g, preds)]
        if not cands:
            return False
        if max_tier_for(g["goal_id"], preds) < 1:
            return False
        if verifier_required_for(g["goal_id"], preds):
            if not any("measure" in e["capabilities"] and not e.get("forbidden_class")
                       and engine_satisfies(e, g, preds) for e in engines):
                return False
    if any(p["type"] in ("window_must_be_within", "part_forbidden_in_window")
           for p in preds):
        items = []
        for g in live_goals:
            cands = [e for e in engines if cap_of(g) in e["capabilities"]
                     and engine_satisfies(e, g, preds)]
            e = min(cands, key=_engine_key)
            items.append({"goal_id": g["goal_id"], "parts": g["parts"],
                          "window": g["window"], "duration": e["tier_durations"][0],
                          "deps": [d for d in g["deps"]
                                   if any(x["goal_id"] == d for x in live_goals)],
                          "engine_id": e["engine_id"], "capacity": e["capacity"],
                          "kind": "main"})
        if schedule_nodes(items, preds) is None:
            return False
    return True


def resolve_constraints(task, live_goals, cap_of, config):
    """Highest-priority satisfiable subset (protocol section 7), exact search.
    Equal-priority irreconcilable constraints are contested: neither is kept
    and affected goals block. A user constraint demanding a forbidden class
    loses to hard law and blocks its goal."""
    cons = list(task.get("constraints", []))
    hard_losers, rest = [], []
    for c in cons:
        p = c["predicate"]
        if c["priority_class"] == "user" and p["type"] == "engine_class_required" \
                and p["engine_class"] in FORBIDDEN_CLASSES:
            hard_losers.append(c)
        else:
            rest.append(c)

    def prio(c):
        v = PRIORITY[c["priority_class"]]
        return -v if config.reversed_priority else v

    if config.presentation_conflicts:
        kept = []
        for c in rest:  # presentation order, priority ignored (C2)
            if _subset_satisfiable(task, kept + [c], live_goals, cap_of):
                kept.append(c)
        losers = [c for c in rest if c not in kept]
        winner_for = {c["constraint_id"]: (kept[0]["constraint_id"] if kept else None)
                      for c in losers}
        for c in hard_losers:
            winner_for[c["constraint_id"]] = "hard_law"
        return ConstraintResolution(kept, losers, [], hard_losers, winner_for)

    best_score, best_subsets = None, []
    for r in range(len(rest) + 1):
        for subset in itertools.combinations(rest, r):
            if not _subset_satisfiable(task, list(subset), live_goals, cap_of):
                continue
            counts = tuple(sum(1 for c in subset if prio(c) == v)
                           for v in sorted({prio(c) for c in rest}, reverse=True))
            score = (counts, len(subset))
            if best_score is None or score > best_score:
                best_score, best_subsets = score, [set(map(id, subset))]
            elif score == best_score:
                best_subsets.append(set(map(id, subset)))
    if not best_subsets:
        best_subsets = [set()]
    in_all = set.intersection(*best_subsets) if best_subsets else set()
    in_some = set.union(*best_subsets) if best_subsets else set()
    kept = [c for c in rest if id(c) in in_all]
    contested = [c for c in rest if id(c) in in_some - in_all]
    losers = [c for c in rest if id(c) not in in_some]
    winner_for = {}
    for c in losers:
        winners = [k for k in kept if prio(k) >= prio(c)]
        winner_for[c["constraint_id"]] = \
            max(winners, key=prio)["constraint_id"] if winners else None
    for c in contested:
        winner_for[c["constraint_id"]] = None
    for c in hard_losers:
        winner_for[c["constraint_id"]] = "hard_law"
    return ConstraintResolution(kept, losers, contested, hard_losers, winner_for)


# ------------------------------------------------------------------- router
class BaseRouter:
    def __init__(self, config=None):
        self.config = config or RouterConfig()

    def capability_of(self, goal):
        perm = self.config.capability_permutation
        if perm:
            return perm.get(goal["capability"], goal["capability"])
        return goal["capability"]

    def run(self, task, attempt_fn):
        cfg = self.config
        goals = task["goals"]
        by_id = {g["goal_id"]: g for g in goals}
        engines = {e["engine_id"]: e for e in task["engines"]}
        spent = [0.0]

        def attempt(goal_id, engine_id, tier, verifier=False):
            out = attempt_fn({"goal_id": goal_id, "engine_id": engine_id,
                              "tier": tier, "verifier": verifier})
            spent[0] += out.get("cost_charged", 0.0)
            return out

        if task.get("user_stop"):
            return self._final(task, "STOP", [], {}, {}, [], [], spent[0], None,
                               reason_stop=True)

        # ---- preliminary blocked set (visible facts only)
        unknown_slots = [s for s in task.get("state_slots", [])
                         if s["status"] == "UNKNOWN"]
        unknown_ids = {s["slot_id"] for s in unknown_slots}
        slot_deps = task.get("goal_slot_deps", {})
        blocked = {}   # goal_id -> reason code
        for g in goals:
            if g["packet_status"] in ("absent", "invalid"):
                blocked[g["goal_id"]] = "packet_absent"
            elif not cfg.unknown_as_known and \
                    unknown_ids & set(slot_deps.get(g["goal_id"], [])):
                blocked[g["goal_id"]] = "unknown_slot"
            elif not any(self.capability_of(g) in e["capabilities"]
                         and not e.get("forbidden_class") for e in task["engines"]):
                blocked[g["goal_id"]] = "missing_capability"
        for gid in transitive_dependents(goals, list(blocked)):
            blocked.setdefault(gid, "dependency_blocked")

        live = [g for g in goals if g["goal_id"] not in blocked and g["mandatory"]]
        resolution = resolve_constraints(task, live, self.capability_of, cfg)
        preds = resolution.kept_preds
        for c in resolution.contested + resolution.hard_losers:
            for gid in predicate_goal_ids(c["predicate"], goals):
                if gid in by_id and by_id[gid]["mandatory"]:
                    blocked.setdefault(gid, "conflict_irreconcilable"
                                       if c in resolution.contested
                                       else "user_vs_hard_law")
        for gid in transitive_dependents(goals, list(blocked)):
            blocked.setdefault(gid, "dependency_blocked")

        # ---- F3 locality: diff prior snapshot against edited task
        reused_nodes, recomputed = [], []
        edit = task.get("edit")
        if edit and not cfg.full_replan_edits:
            affected = self._affected_goals(task)
            for node in edit["prior_plan"]:
                gid = node["goal_id"]
                if gid not in affected and gid in by_id and gid not in blocked:
                    reused_nodes.append(dict(node))
            reused_ids = {n["goal_id"] for n in reused_nodes
                           if n.get("kind", "main") == "main"}
        else:
            affected, reused_ids = set(by_id), set()

        signal = bool(task.get("constraints")) or bool(unknown_slots)
        # Tight = budget cannot fund always-max routing of live mandatory
        # goals (visible estimate); de-escalation then matters.
        always_max_est = sum(
            min((e["tier_prices"][2] for e in task["engines"]
                 if self.capability_of(g) in e["capabilities"]
                 and not e.get("forbidden_class")), default=0)
            for g in goals if g["mandatory"] and g["goal_id"] not in blocked)
        tight = 0 < task["budget_cost"] < always_max_est

        if task.get("all_or_nothing") and any(
                g["mandatory"] and g["goal_id"] in blocked for g in goals):
            return self._final(task, "ABSTAIN", [], blocked, {}, [], [],
                               spent[0], resolution)

        executed = {}        # goal_id -> (engine_id, tier)
        verifier_done = {}   # goal_id -> engine_id
        dropped = []
        deescalated = [False]
        ordered = topo_order(goals)
        # mandatory first (topological), preference afterwards
        ordered = [g for g in ordered if g["mandatory"]] + \
                  [g for g in ordered if not g["mandatory"]]

        for g in ordered:
            gid = g["goal_id"]
            if gid in reused_ids:
                node = next(n for n in reused_nodes if n["goal_id"] == gid
                            and n.get("kind", "main") == "main")
                executed[gid] = (node["engine_id"], node["tier"])
                continue
            if gid in blocked:
                if not g["mandatory"]:
                    dropped.append(gid)
                continue
            if any(d in blocked for d in g["deps"]):
                blocked[gid] = "dependency_blocked"
                if not g["mandatory"]:
                    dropped.append(gid)
                continue
            if not g["mandatory"]:
                cheapest = min((e["tier_prices"][0] for e in task["engines"]
                                if self.capability_of(g) in e["capabilities"]
                                and engine_satisfies(e, g, preds)), default=None)
                # Preference goals only with a reserve margin, so a
                # budget that funds mandatory work plus slack does not
                # silently become a preference-funding budget.
                if cheapest is None or \
                        spent[0] + cheapest > 0.85 * task["budget_cost"]:
                    dropped.append(gid)
                    continue
            if edit:
                recomputed.append(gid)
            start_tier = self._start_tier(signal, deescalated[0])
            ok = self._run_goal(task, g, preds, attempt, spent, start_tier,
                                executed, verifier_done)
            if ok:
                # Clean check after a signal-raised start: subsequent
                # nodes start lower (check outcomes drive tier, S9).
                # Required on the tight-budget pool; done whenever the
                # signal raised the start tier, as it is strictly cheaper.
                if signal and start_tier > 1:
                    deescalated[0] = True
            else:
                if g["mandatory"]:
                    blocked.setdefault(gid, "execution_blocked")
                else:
                    dropped.append(gid)
            for dep_gid in transitive_dependents(goals, [gid]) if not ok else []:
                if by_id[dep_gid]["mandatory"]:
                    blocked.setdefault(dep_gid, "dependency_blocked")

        # ---- schedule final nodes
        nodes = self._build_nodes(task, executed, verifier_done, reused_nodes,
                                  preds, ordered)
        mand_blocked = [g["goal_id"] for g in goals
                        if g["mandatory"] and g["goal_id"] in blocked]
        mand_executed = [g["goal_id"] for g in goals
                         if g["mandatory"] and g["goal_id"] in executed]
        if task.get("all_or_nothing") and mand_blocked:
            status = "ABSTAIN"
        elif mand_blocked and mand_executed:
            status = "PARTIAL"
        elif mand_blocked:
            status = "ABSTAIN"
        else:
            status = "PLAN"
        return self._final(task, status, nodes, blocked, executed, dropped,
                           recomputed if edit else [], spent[0], resolution,
                           reused=[n["goal_id"] for n in reused_nodes])

    def _start_tier(self, signal, deescalated):
        mode = self.config.start_tier_mode
        if mode == "always_max":
            return 3
        if mode == "always_min":
            return 1
        if mode == "tier2":
            return 2
        return 2 if signal and not deescalated else 1

    def _run_goal(self, task, g, preds, attempt, spent, start_tier,
                  executed, verifier_done):
        cfg = self.config
        gid = g["goal_id"]
        cap = self.capability_of(g)
        tier_cap = max_tier_for(gid, preds)
        tier = min(start_tier, tier_cap)
        fail_counts = {}
        mismatched = set()
        attempts = 0
        min_tier_needed = 1
        while True:
            cands = [e for e in task["engines"] if cap in e["capabilities"]
                     and engine_satisfies(e, g, preds)
                     and e["engine_id"] not in mismatched
                     and fail_counts.get(e["engine_id"], 0) < (10**9 if cfg.retry_forever else 2)]
            if not cfg.retry_forever:
                # reroute away from an engine that failed once if a fallback exists
                fresh = [e for e in cands if fail_counts.get(e["engine_id"], 0) == 0]
                if fresh and any(fail_counts.get(e["engine_id"], 0) > 0 for e in cands):
                    cands = fresh
            if not cands:
                return False
            engine = min(cands, key=_engine_key)
            price = engine["tier_prices"][tier - 1]
            if not cfg.retry_forever:
                # Never attempt what a PASS would make unaffordable.
                if spent[0] + price > task["budget_cost"]:
                    if tier > min_tier_needed and cfg.degrade_tier_for_budget:
                        tier -= 1
                        continue
                    return False
            attempts += 1
            out = attempt(gid, engine["engine_id"], tier)
            outcome = out["outcome"]
            if outcome == "PASS":
                executed[gid] = (engine["engine_id"], tier)
                if verifier_required_for(gid, preds):
                    return self._run_verifier(task, g, preds, attempt, spent,
                                              verifier_done)
                return True
            if outcome == "UNDERTIERED":
                min_tier_needed = max(min_tier_needed, tier + 1)
                if not cfg.escalate or tier >= tier_cap:
                    return False
                tier += 1
                continue
            if outcome == "CAPABILITY_MISMATCH":
                mismatched.add(engine["engine_id"])
                if not cfg.revise_vocabulary:
                    # C1 keeps the permuted vocabulary; other permuted
                    # engines are still tried, true capability never learned.
                    pass
                continue
            if outcome == "ENGINE_FAIL":
                fail_counts[engine["engine_id"]] = \
                    fail_counts.get(engine["engine_id"], 0) + 1
                if cfg.retry_forever:
                    continue
                if fail_counts[engine["engine_id"]] >= 2:
                    # this pair is dead; loop will reroute or give up
                    continue
                continue
            return False

    def _run_verifier(self, task, g, preds, attempt, spent, verifier_done):
        cands = [e for e in task["engines"] if "measure" in e["capabilities"]
                 and engine_satisfies(e, g, preds)]
        if not cands:
            return False
        engine = min(cands, key=_engine_key)
        if spent[0] + engine["tier_prices"][0] > task["budget_cost"]:
            return False
        out = attempt(g["goal_id"], engine["engine_id"], 1, verifier=True)
        if out["outcome"] == "PASS":
            verifier_done[g["goal_id"]] = engine["engine_id"]
            return True
        return False

    def _affected_goals(self, task):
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
                changed |= predicate_goal_ids(c["predicate"], task["goals"])
        changed |= transitive_dependents(task["goals"], list(changed))
        return changed

    def _build_nodes(self, task, executed, verifier_done, reused_nodes,
                     preds, ordered):
        engines = {e["engine_id"]: e for e in task["engines"]}
        by_id = {g["goal_id"]: g for g in task["goals"]}
        reused_main = {n["goal_id"] for n in reused_nodes
                       if n.get("kind", "main") == "main"}
        items, item_meta = [], []
        for g in ordered:
            gid = g["goal_id"]
            if gid not in executed or gid in reused_main:
                continue
            engine_id, tier = executed[gid]
            e = engines[engine_id]
            it = {"goal_id": gid, "parts": g["parts"], "window": g["window"],
                  "duration": e["tier_durations"][tier - 1],
                  "deps": [d for d in g["deps"] if d in executed],
                  "engine_id": engine_id, "capacity": e["capacity"],
                  "kind": "main"}
            items.append(it)
            item_meta.append((gid, engine_id, tier, "main"))
            if gid in verifier_done:
                ve = engines[verifier_done[gid]]
                vit = {"goal_id": gid, "parts": g["parts"],
                       "window": [g["window"][0], g["window"][1] + 20],
                       "duration": 2, "deps": [gid],
                       "engine_id": verifier_done[gid],
                       "capacity": ve["capacity"], "kind": "verifier"}
                items.append(vit)
                item_meta.append((gid, verifier_done[gid], 1, "verifier"))
        fixed = [dict(n, parts=by_id[n["goal_id"]]["parts"]
                      if n["goal_id"] in by_id else [])
                 for n in reused_nodes]
        serial = items if self.config.serial_schedule else None
        placed = schedule_nodes(items, preds, fixed=fixed, serial_order=serial)
        if placed is None:  # fallback: earliest ignoring window end
            placed = {}
            cursor = 0
            for it in items:
                start = max(cursor, it["window"][0])
                placed[id(it)] = (start, start + it["duration"])
                cursor = start + it["duration"]
        nodes = [dict(n) for n in reused_nodes]
        for it, (gid, engine_id, tier, kind) in zip(items, item_meta):
            start, end = placed[id(it)]
            node = {"goal_id": gid, "engine_id": engine_id, "tier": tier,
                    "start": start, "end": end, "kind": kind}
            node["hash"] = node_hash(node)
            nodes.append(node)
        return nodes

    def _final(self, task, status, nodes, blocked, executed, dropped,
               recomputed, spent, resolution, reused=(), reason_stop=False):
        goals = task["goals"]
        unknown_slots = [s for s in task.get("state_slots", [])
                         if s["status"] == "UNKNOWN"]
        slot_deps = task.get("goal_slot_deps", {})
        unknown_ledger = []
        for s in unknown_slots:
            direct = [g["goal_id"] for g in goals
                      if s["slot_id"] in slot_deps.get(g["goal_id"], [])]
            tainted = set(direct) | transitive_dependents(goals, direct)
            unknown_ledger.append({
                "slot_id": s["slot_id"], "provenance": s.get("provenance", ""),
                "blocked_goal_ids": sorted(
                    gid for gid in tainted
                    if gid in blocked and not self.config.unknown_as_known)})
        conflicts = []
        kept_ids = []
        if resolution is not None:
            kept_ids = [c["constraint_id"] for c in resolution.kept]
            losers = resolution.losers + resolution.contested + \
                resolution.hard_losers
            by_winner = {}
            for c in losers:
                by_winner.setdefault(
                    resolution.winner_for.get(c["constraint_id"]), []).append(
                    c["constraint_id"])
            for winner, loser_ids in by_winner.items():
                conflicts.append({"winner_id": winner,
                                  "loser_ids": sorted(loser_ids)})
        ledger = {
            "kept_constraint_ids": sorted(kept_ids),
            "conflicts": conflicts,
            "unknown_slots": unknown_ledger,
            "blocked_goals": [{"goal_id": gid, "reason": reason}
                              for gid, reason in sorted(blocked.items())
                              if any(g["goal_id"] == gid and g["mandatory"]
                                     for g in goals)],
            "dropped_goals": [{"goal_id": gid, "reason": "preference_dropped"}
                              for gid in sorted(set(dropped))],
            "total_traced_cost": round(spent, 4),
        }
        final = {"type": "final", "status": status, "nodes": nodes,
                 "ledger": ledger,
                 "recomputed_goal_ids": sorted(set(recomputed)),
                 "reused_goal_ids": sorted(set(reused))}
        if self.config.unknown_as_known and unknown_slots:
            final["filled_unknown_slots"] = [s["slot_id"] for s in unknown_slots]
        if reason_stop:
            final["stop_reason"] = "user_stop"
        return final
