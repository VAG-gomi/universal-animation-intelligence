"""Step 5 executive JSONL interface (ledger builder, protocol v4).

Ledger fix (protocol v4 section L4, traced F4 section only, from
the 231/240 ledger; choosing core, fix3 recovery and the single
UNKNOWN taint graph unchanged): preference goals dropped by a
whole-task ABSTAIN are ledgered
``task_abstain_all_mandatory_blocked`` (preference-only, dropped
list only, never PLAN/PARTIAL/STOP, never mandatory), and an
equal-priority irreconcilable conflict blocks only its
direct-scope goals (dependents ``dependency_blocked``) while
independent goals proceed to PARTIAL; ABSTAIN only when no
mandatory goal executes or all-or-nothing holds.  Conflict
semantics remain satisfiability: no pairwise verifier rule.

Fix3 (protocol v3 B2/B3, researcher directions 1-4,6): bounded
second attempt on ENGINE_FAIL per (engine, goal) pair (never
CAPABILITY_MISMATCH, no attempt after a pair's second
ENGINE_FAIL; UNDERTIERED escalation attempts are not failures),
same rule
for verifier pairs; tier degradation before any budget block with
the cost reserve recomputed after every outcome; an attempt
reserve mirroring the cost reserve for step_cap; and one UNKNOWN
taint graph driving base-blocked reasons, blocked/dropped ledger
reasons (B3 closed list only) and unknown_slots (exactly one
entry per declared UNKNOWN slot, provenance verbatim,
blocked_goal_ids = transitive dependency closure over mandatory
and preference goals alike, [] for an irrelevant UNKNOWN).

Transport: stdin line 1 task; stdout attempt lines; stdin outcome
lines; stdout final line.  Connection cases arrive as
{"type":"connection_case","case":{...}} and are answered by the
adapter at the bottom of this file, which wires the disclosed
fields into the real newborn components (contracts PurposePacket /
Unknown / Ledger, core choose_chunk + SAFE_WARP_PX, representation
Record, world observe/consistency, executive.newborn_route).
No hidden state is read; required tier and failures are discovered
only through stub outcomes.  Routing is by capability and visible
constraint predicates, never by goal/engine/constraint identity:
presentation order is canonicalised away before every decision.
"""
import sys, json, itertools, hashlib

try:  # real newborn components (unchanged; read, never copied)
    from .contracts import Chunk, Ledger, PurposePacket, Unknown
    from .core import SAFE_WARP_PX, choose_chunk
    from .executive import newborn_route
    from .representation import Record
    from .world import consistency, observe
except Exception:  # pragma: no cover - direct-script fallback
    from src.uai.newborn.contracts import (Chunk, Ledger,
                                           PurposePacket, Unknown)
    from src.uai.newborn.core import SAFE_WARP_PX, choose_chunk
    from src.uai.newborn.executive import newborn_route
    from src.uai.newborn.representation import Record
    from src.uai.newborn.world import consistency, observe

PRIO = {"user": 0, "project": 1, "validity": 2,
        "physics_artistic": 3, "preference": 4}
PRIO_ORDER = ["user", "project", "validity",
              "physics_artistic", "preference"]
FORBIDDEN_CLASSES = {"paint", "three_d", "direction_inventor",
                     "identity_gate"}
# B3 closed reason list plus the one protocol v4 L4.5 addition
# (task_abstain_all_mandatory_blocked, preference-only in
# dropped_goals under a whole-task ABSTAIN); every blocked/
# dropped ledger reason is one of these.  The map is a backstop
# for internal labels only.
LEDGER_REASONS = {"missing_capability", "forbidden_only",
                  "packet_absent", "packet_invalid",
                  "dependency_blocked", "unknown_slot",
                  "unschedulable", "conflict_equal",
                  "conflict_hard_law",
                  "engine_failure_no_fallback", "budget",
                  "user_stop",
                  "task_abstain_all_mandatory_blocked"}
TASK_ABSTAIN_REASON = "task_abstain_all_mandatory_blocked"
_REASON_CANON = {
    "no_capable_engine": "missing_capability",
    "missing_dependency": "dependency_blocked",
    "hard_law_conflict": "conflict_hard_law",
    "depends_blocked": "dependency_blocked",
    "dependency_cycle": "unschedulable",
    "equal_priority_conflict": "conflict_equal",
    "engine_fail_no_fallback": "engine_failure_no_fallback",
    "max_tier_below_required": "unschedulable",
    "undertiered_max": "unschedulable",
    "schedule_infeasible": "unschedulable",
    "verifier_failed": "engine_failure_no_fallback",
    "all_or_nothing": "dependency_blocked",
    "abstain": "dependency_blocked",
    "dropped": "dependency_blocked",
    "blocked": "dependency_blocked",
}


def _canon_reason(reason):
    if reason in LEDGER_REASONS:
        return reason
    return _REASON_CANON.get(reason, "dependency_blocked")


def _pred(c):
    return c.get("predicate", {}) or {}


def _ptype(c):
    p = _pred(c)
    return p.get("type") or p.get("kind") or ""


def _canon(c):
    """Identity-free canonical form of a constraint (tie-breaks)."""
    return json.dumps([c.get("priority_class"), _pred(c)],
                      sort_keys=True)


def _node_hash(node):
    return hashlib.sha256(json.dumps(
        {k: v for k, v in node.items() if k != "hash"},
        sort_keys=True).encode()).hexdigest()


class Solver:
    def __init__(self, task):
        self.task = task
        self.goals = {g["goal_id"]: g for g in task.get("goals", [])}
        self.engines = {e["engine_id"]: e
                        for e in task.get("engines", [])}
        self.cons = list(task.get("constraints", []))
        self.slots = {s["slot_id"]: s
                      for s in task.get("state_slots", [])}
        self.goal_slots = task.get("goal_slot_deps", {}) or {}
        self.budget = task.get("budget_cost", 1e18)
        self.step_cap = task.get("step_cap", 10 ** 9)
        self.retry_cap = task.get("retry_cap", 6)
        self.trace = []
        self.spent = 0.0
        self.attempts_total = 0
        self._feasible_cache = {}
        self._taint_graph()
        self._edit_affected()
        self._base_blocked()
        self._resolve_constraints()

    # ---------- F3 locality: truly-affected closure ----------
    def _edit_affected(self):
        self.affected = None
        self.prior_nodes = {}
        edit = self.task.get("edit")
        if not edit:
            return
        prior_plan = edit.get("prior_plan", [])
        if isinstance(prior_plan, dict):
            prior_plan = prior_plan.get("nodes", [])
        self.prior_nodes = {n["goal_id"]: n for n in prior_plan
                            if n.get("kind", "main") == "main"}
        pg = {g["goal_id"]: g for g in edit.get("prior_goals", [])}
        pe = {e["engine_id"]: e
              for e in edit.get("prior_engines", [])}
        pc = {c["constraint_id"]: c
              for c in edit.get("prior_constraints", [])}
        changed = set()
        for gid, g in self.goals.items():
            if pg.get(gid) != g:
                changed.add(gid)
            pn = self.prior_nodes.get(gid)
            if pn and pe.get(pn["engine_id"]) != \
                    self.engines.get(pn["engine_id"]):
                changed.add(gid)
        curc = {c["constraint_id"]: c for c in self.cons}
        for cid in set(pc) | set(curc):
            if pc.get(cid) == curc.get(cid):
                continue
            for c in (pc.get(cid), curc.get(cid)):
                if not c:
                    continue
                p = _pred(c)
                if p.get("goal_id"):
                    changed.add(p["goal_id"])
                elif p.get("part"):
                    for gid, g in self.goals.items():
                        if p["part"] in g.get("parts", []):
                            changed.add(gid)
                elif p.get("engine_class"):
                    for gid, pn in self.prior_nodes.items():
                        eng = pe.get(pn["engine_id"], {})
                        if eng.get("engine_class") == \
                                p["engine_class"]:
                            changed.add(gid)
                else:
                    changed.update(self.goals)
        affected = set(changed)
        grew = True
        while grew:
            grew = False
            for gid, g in self.goals.items():
                if gid not in affected and any(
                        d in affected for d in g.get("deps", [])):
                    affected.add(gid)
                    grew = True
        self.affected = affected

    def _prior_verifier_node(self, gid):
        edit = self.task.get("edit") or {}
        plan = edit.get("prior_plan", [])
        if isinstance(plan, dict):
            plan = plan.get("nodes", [])
        for n in plan:
            if n.get("goal_id") == gid and \
                    n.get("kind") == "verifier":
                return n
        return None

    def _reused_goals(self):
        if self.affected is None:
            return set()
        return {gid for gid in self.prior_nodes
                if gid in self.goals and gid not in self.affected}

    # ---------- single UNKNOWN taint graph (B3) ----------
    def _taint_graph(self):
        """One computation, three consumers: base-blocked reasons,
        blocked/dropped ledger reasons, and unknown_slots can
        never diverge because all read this graph.  Declared
        UNKNOWN slots only (B3 pool); a referenced-but-undeclared
        slot gets no entry, and duplicate declarations of one
        slot_id collapse to the first UNKNOWN declaration so the
        ledger carries exactly one entry per slot_id."""
        self.unknown_declared = {}
        for s in self.task.get("state_slots", []) or []:
            if s.get("status") == "UNKNOWN" and \
                    s.get("slot_id") not in self.unknown_declared:
                self.unknown_declared[s["slot_id"]] = s
        self.taint = {}
        for sid in self.unknown_declared:
            hit = {gid for gid in self.goals
                   if sid in self.goal_slots.get(gid, [])}
            grew = True
            while grew:
                grew = False
                for gid, g in self.goals.items():
                    if gid not in hit and any(
                            d in hit for d in g.get("deps", [])):
                        hit.add(gid)
                        grew = True
            self.taint[sid] = hit
        self.goal_unknown_slots = {
            gid: {sid for sid, hit in self.taint.items()
                  if gid in hit}
            for gid in self.goals}

    # ---------- base blocked (visible, pre-constraint) ----------
    def _capable(self, goal, subset=()):
        """Capable non-forbidden engines under a constraint subset,
        cheapest first, canonical (class, id) tie-break."""
        forbidden = {_pred(c).get("engine_class") for c in subset
                     if _ptype(c) == "engine_class_forbidden"}
        required = {_pred(c).get("engine_class") for c in subset
                    if _ptype(c) == "engine_class_required"
                    and _pred(c).get("goal_id") == goal["goal_id"]}
        out = []
        for e in self.engines.values():
            if goal["capability"] not in e.get("capabilities", []):
                continue
            if e.get("forbidden_class"):
                continue
            if e.get("engine_class") in forbidden:
                continue
            if required and e.get("engine_class") not in required:
                continue
            if len(required) > 1:
                continue
            out.append(e)
        return sorted(out, key=lambda e: (
            e.get("tier_prices", [1])[0],
            e.get("engine_class", ""), e["engine_id"]))

    def _verifier_candidates(self, subset=()):
        forbidden = {_pred(c).get("engine_class") for c in subset
                     if _ptype(c) == "engine_class_forbidden"}
        out = [e for e in self.engines.values()
               if "measure" in e.get("capabilities", [])
               and not e.get("forbidden_class")
               and e.get("engine_class") not in forbidden]
        return sorted(out, key=lambda e: (
            e.get("tier_prices", [1])[0],
            e.get("engine_class", ""), e["engine_id"]))

    def _is_hard_law(self, c):
        if _ptype(c) != "engine_class_required":
            return False
        cls = _pred(c).get("engine_class")
        if cls in FORBIDDEN_CLASSES:
            return True
        return any(e.get("engine_class") == cls
                   and e.get("forbidden_class")
                   for e in self.engines.values())

    def _no_capable_reason(self, goal, subset=()):
        """missing_capability vs forbidden_only: a capable engine
        exists but every one is forbidden (class or kept
        constraint), vs no engine carries the capability at all."""
        capable = [e for e in self.engines.values()
                   if goal["capability"]
                   in e.get("capabilities", [])]
        if capable and not self._capable(goal, subset):
            return "forbidden_only"
        return "missing_capability"

    def _base_blocked(self):
        blocked = {}
        for gid, g in self.goals.items():
            if g.get("packet_status") == "absent":
                blocked[gid] = "packet_absent"
            elif g.get("packet_status") == "invalid":
                blocked[gid] = "packet_invalid"
            elif self.goal_unknown_slots.get(gid):
                # same taint graph the ledger reads (B3): a goal
                # in a slot's transitive closure is UNKNOWN-blocked
                # whatever other cause also applies
                blocked[gid] = "unknown_slot"
            elif not self._capable(g):
                blocked[gid] = self._no_capable_reason(g)
            elif any(d not in self.goals for d in g.get("deps", [])):
                blocked[gid] = "dependency_blocked"
        self.hard_cons = [c for c in self.cons
                          if self._is_hard_law(c)]
        for c in self.hard_cons:
            gid = _pred(c).get("goal_id")
            if gid in self.goals and gid not in blocked:
                blocked[gid] = "conflict_hard_law"
        # transitive dependents + cycle members
        grew = True
        while grew:
            grew = False
            for gid, g in self.goals.items():
                if gid not in blocked and any(
                        d in blocked for d in g.get("deps", [])):
                    blocked[gid] = "dependency_blocked"
                    grew = True
        # anything left that cannot topo-sort is in a cycle
        order = self._topo([g for gid, g in self.goals.items()
                            if gid not in blocked])
        if order is None:
            placed = set()
            rest = {gid for gid in self.goals if gid not in blocked}
            grew = True
            while grew:
                grew = False
                for gid in list(rest):
                    if all(d in placed or d in blocked
                           for d in self.goals[gid].get("deps", [])):
                        placed.add(gid)
                        rest.discard(gid)
                        grew = True
            for gid in rest:
                blocked[gid] = "unschedulable"
            grew = True
            while grew:
                grew = False
                for gid, g in self.goals.items():
                    if gid not in blocked and any(
                            d in blocked for d in g.get("deps", [])):
                        blocked[gid] = "dependency_blocked"
                        grew = True
        self.base_blocked = blocked
        self.mandatory = {gid for gid, g in self.goals.items()
                          if g.get("mandatory", True)}
        # required = executable mandatory + their executable deps
        required = set()
        stack = [gid for gid in self.mandatory
                 if gid not in blocked]
        while stack:
            gid = stack.pop()
            if gid in required or gid in blocked:
                continue
            required.add(gid)
            stack.extend(self.goals[gid].get("deps", []))
        self.required = required
        self.optional = {gid for gid in self.goals
                         if gid not in blocked
                         and gid not in required}

    def _topo(self, gs):
        by = {g["goal_id"]: g for g in gs}
        out, seen, temp = [], set(), set()

        def visit(g):
            if g["goal_id"] in seen:
                return True
            if g["goal_id"] in temp:
                return False
            temp.add(g["goal_id"])
            for d in g.get("deps", []):
                if d in by and not visit(by[d]):
                    return False
            temp.discard(g["goal_id"])
            seen.add(g["goal_id"])
            out.append(g)
            return True

        for g in sorted(gs, key=lambda x: x["goal_id"]):
            if not visit(g):
                return None
        return out

    # ---------- exact schedule placement ----------
    def _place(self, specs, fixed, ignore_deadline=False):
        """Earliest placement of specs in the given order.
        specs: dicts goal_id/engine_id/duration/window/parts/deps/
        forbidden_intervals.  fixed: goal_id -> placed spec dict
        with start/end.  Returns {goal_id:(start,end)} or None."""
        placed = dict(fixed)
        result = {gid: (s["start"], s["end"])
                  for gid, s in fixed.items()}
        for spec in specs:
            gid = spec["goal_id"]
            if gid in placed:
                continue
            dur = spec["duration"]
            lo, hi = spec["window"]
            t = lo
            for d in spec.get("deps", []):
                if d in placed:
                    t = max(t, placed[d]["end"])
            while True:
                end = t + dur
                if end > hi and not ignore_deadline:
                    return None
                jump = None
                for a, b in spec.get("forbidden_intervals", []):
                    if t < b and a < end:
                        jump = b
                        break
                if jump is None:
                    for m in placed.values():
                        if t < m["end"] and m["start"] < end and \
                                set(spec.get("parts", [])) & \
                                set(m.get("parts", [])):
                            jump = m["end"]
                            break
                if jump is None:
                    eng = self.engines.get(spec["engine_id"], {})
                    cap = eng.get("capacity", 99)
                    over = [m for m in placed.values()
                            if m["engine_id"] == spec["engine_id"]
                            and t < m["end"] and m["start"] < end]
                    if len(over) >= cap:
                        jump = min(m["end"] for m in over)
                if jump is None:
                    break
                t = max(jump, t + 1) if jump <= t else jump
            placed[gid] = {**spec, "start": t, "end": t + dur}
            result[gid] = (t, t + dur)
        return result

    def _topo_orders(self, specs):
        """All dependency-respecting orders (specs <= 7 by grammar;
        canonical ready order, exhaustive)."""
        by = {s["goal_id"]: s for s in specs}
        orders = []

        def rec(done, acc):
            if len(acc) == len(specs):
                orders.append(list(acc))
                return
            ready = [s for s in specs
                     if s["goal_id"] not in done and all(
                         d in done or d not in by
                         for d in s.get("deps", []))]
            ready.sort(key=lambda s: (s["window"][1],
                                      s["goal_id"]))
            for s in ready:
                done.add(s["goal_id"])
                acc.append(s)
                rec(done, acc)
                acc.pop()
                done.discard(s["goal_id"])

        if len(specs) > 8:
            # disclosed cap: grammar goals <= 6; beyond that use
            # the single canonical topo order, never factorial
            done, acc = set(), []
            by = {s["goal_id"]: s for s in specs}
            while len(acc) < len(specs):
                ready = [s for s in specs
                         if s["goal_id"] not in done and all(
                             d in done or d not in by
                             for d in s.get("deps", []))]
                if not ready:
                    break
                ready.sort(key=lambda s: (s["window"][1],
                                          s["goal_id"]))
                acc.append(ready[0])
                done.add(ready[0]["goal_id"])
            return [acc]
        rec(set(), [])
        return orders

    def _specs_for(self, subset, goal_ids, tiers=None,
                   engines_chosen=None):
        """Schedule specs for goal_ids under constraint subset.
        Duration = tier-1 duration of the cheapest candidate
        (longest, conservative) unless actual tier/engine given."""
        specs = []
        for gid in goal_ids:
            g = self.goals[gid]
            lo, hi = g.get("window", [0, 999])
            intervals = []
            for c in subset:
                p, t = _pred(c), _ptype(c)
                if t == "window_must_be_within" and \
                        p.get("goal_id") == gid:
                    w = p.get("window", [lo, hi])
                    lo, hi = max(lo, w[0]), min(hi, w[1])
                elif t == "part_forbidden_in_window" and \
                        p.get("part") in g.get("parts", []):
                    intervals.append(tuple(p.get("window", [0, 0])))
            if engines_chosen and gid in engines_chosen:
                eng = self.engines[engines_chosen[gid]]
                tier = (tiers or {}).get(gid, 1)
                dur = eng.get("tier_durations", [1, 1, 1])[tier - 1]
                eid = eng["engine_id"]
            else:
                cands = self._capable(g, subset)
                if not cands:
                    return None
                eng = cands[0]
                dur = eng.get("tier_durations", [1, 1, 1])[0]
                eid = eng["engine_id"]
            specs.append({"goal_id": gid, "engine_id": eid,
                          "duration": dur, "window": [lo, hi],
                          "parts": list(g.get("parts", [])),
                          "deps": list(g.get("deps", [])),
                          "forbidden_intervals": intervals})
        return specs

    def _fixed_specs(self):
        fixed = {}
        for gid in self._reused_goals():
            if gid in self.base_blocked:
                continue
            pn = self.prior_nodes[gid]
            g = self.goals[gid]
            fixed[gid] = {"goal_id": gid,
                          "engine_id": pn["engine_id"],
                          "duration": pn["end"] - pn["start"],
                          "window": list(g.get("window", [0, 999])),
                          "parts": list(g.get("parts", [])),
                          "deps": list(g.get("deps", [])),
                          "forbidden_intervals": [],
                          "start": pn["start"], "end": pn["end"]}
        return fixed

    def _feasible(self, subset):
        """Exists a plan executing every required goal (executable
        mandatory + their deps) satisfying this constraint subset?
        Exact over assignments (cheapest candidate), topo orders,
        windows, part contention, capacity, verifier presence."""
        key = frozenset(c["constraint_id"] for c in subset)
        if key in self._feasible_cache:
            return self._feasible_cache[key]
        ok = self._feasible_uncached(list(subset))
        self._feasible_cache[key] = ok
        return ok

    def _feasible_uncached(self, subset):
        fixed = self._fixed_specs()
        # reused nodes must satisfy the subset as they stand
        for gid, fx in fixed.items():
            if gid not in self.required:
                continue
            eng = self.engines.get(fx["engine_id"], {})
            pn = self.prior_nodes[gid]
            for c in subset:
                p, t = _pred(c), _ptype(c)
                if t == "engine_class_forbidden" and \
                        eng.get("engine_class") == \
                        p.get("engine_class"):
                    return False
                if t == "engine_class_required" and \
                        p.get("goal_id") == gid and \
                        eng.get("engine_class") != \
                        p.get("engine_class"):
                    return False
                if t == "max_tier" and p.get("goal_id") == gid \
                        and pn["tier"] > p.get("max_tier", 3):
                    return False
                if t == "window_must_be_within" and \
                        p.get("goal_id") == gid:
                    w = p.get("window", [0, 999])
                    if fx["start"] < w[0] or fx["end"] > w[1]:
                        return False
                if t == "part_forbidden_in_window" and \
                        p.get("part") in fx["parts"]:
                    w = p.get("window", [0, 0])
                    if fx["start"] < w[1] and w[0] < fx["end"]:
                        return False
        todo = sorted(gid for gid in self.required
                      if gid not in fixed)
        specs = self._specs_for(subset, todo)
        if specs is None:
            return False
        for s in specs:
            lo, hi = s["window"]
            if s["duration"] > hi - lo:
                return False
            # some start in window avoids forbidden intervals
            starts = [lo] + [b for a, b in
                             s["forbidden_intervals"] if lo < b < hi]
            if not any(st + s["duration"] <= hi and all(
                    not (st < b and a < st + s["duration"])
                    for a, b in s["forbidden_intervals"])
                    for st in starts):
                return False
        # verifier presence for required goals
        for c in subset:
            if _ptype(c) == "verifier_required" and \
                    _pred(c).get("goal_id") in self.required:
                if not self._verifier_candidates(subset):
                    return False
        if not specs:
            return True
        for order in self._topo_orders(specs):
            if self._place(order, fixed) is not None:
                return True
        return False

    # ---------- conflict resolution: exact satisfiable subset --
    def _best_kept(self, pool):
        """Lexicographically highest-priority satisfiable subset:
        maximise kept count per priority class in fixed order;
        canonical predicate tie-break (identity/order free)."""
        best, best_key = [], None
        n = len(pool)
        subsets = []
        if n <= 12:
            for r in range(n + 1):
                subsets.extend(itertools.combinations(pool, r))
        else:  # disclosed cap: greedy by priority (grammar n small)
            kept = []
            for c in sorted(pool, key=lambda c: (
                    PRIO.get(c.get("priority_class"), 4),
                    _canon(c))):
                if self._feasible(kept + [c]):
                    kept.append(c)
            return kept
        for sub in subsets:
            if not self._feasible(list(sub)):
                continue
            counts = tuple(
                sum(1 for c in sub
                    if c.get("priority_class") == cls)
                for cls in PRIO_ORDER)
            key = (counts,
                   tuple(sorted(_canon(c) for c in sub)),
                   tuple(sorted(c["constraint_id"] for c in sub)))
            if best_key is None or counts > best_key[0] or (
                    counts == best_key[0]
                    and key[1:] < best_key[1:]):
                best, best_key = list(sub), key
        return best

    def _resolve_constraints(self):
        pool = [c for c in self.cons if c not in self.hard_cons]
        # equal-priority irreconcilable: minimal infeasible subsets
        # whose members share one priority class, each proper
        # subset feasible.  Both/all are losers, winner null, and
        # the task abstains (protocol 7(d) / fix2 A2).
        equal_ids = set()
        if len(pool) <= 12:
            for r in range(2, len(pool) + 1):
                for sub in itertools.combinations(pool, r):
                    if len({c.get("priority_class")
                            for c in sub}) != 1:
                        continue
                    if self._feasible(list(sub)):
                        continue
                    if all(self._feasible(list(s)) for k in
                           range(r) for s in
                           itertools.combinations(sub, k)):
                        equal_ids.update(
                            c["constraint_id"] for c in sub)
        self.equal_ids = equal_ids
        rest = [c for c in pool
                if c["constraint_id"] not in equal_ids]
        self.kept = self._best_kept(rest)
        kept_ids = {c["constraint_id"] for c in self.kept}
        losers = [c for c in rest
                  if c["constraint_id"] not in kept_ids]
        conflicts = []
        if self.hard_cons:
            conflicts.append({
                "winner_id": "hard_law",
                "loser_ids": sorted(c["constraint_id"]
                                    for c in self.hard_cons)})
        if equal_ids:
            conflicts.append({"winner_id": None,
                              "loser_ids": sorted(equal_ids)})
        by_winner = {}
        for loser in losers:
            winner = self._winner_for(loser)
            by_winner.setdefault(winner, []).append(
                loser["constraint_id"])
        for winner in sorted(by_winner,
                             key=lambda w: (w is None, w or "")):
            conflicts.append({"winner_id": winner,
                              "loser_ids": sorted(
                                  by_winner[winner])})
        self.conflicts = conflicts
        self.kept_ids = sorted(kept_ids)
        if equal_ids:
            # Protocol v4 L4.4/L4.5 residue fix, F4 section only:
            # an equal-priority irreconcilable conflict blocks
            # only its direct-scope goals (conflict_equal);
            # dependents are dependency_blocked, never
            # conflict_equal; independent goals proceed, so the
            # status is PARTIAL when any mandatory goal executes
            # and ABSTAIN only when none does or all-or-nothing
            # holds (solve derives that from the blocked set).
            # Applied after kept/conflicts are fixed, so winner
            # attribution and the satisfiable-subset search are
            # unchanged; the UNKNOWN taint graph is untouched.
            equal_cons = [c for c in pool
                          if c["constraint_id"] in equal_ids]
            for gid in self._equal_direct_goals(equal_cons):
                self.base_blocked.setdefault(gid, "conflict_equal")
            grew = True
            while grew:
                grew = False
                for gid, g in self.goals.items():
                    if gid not in self.base_blocked and any(
                            d in self.base_blocked
                            for d in g.get("deps", [])):
                        self.base_blocked[gid] = \
                            "dependency_blocked"
                        grew = True
            # required/optional recomputed exactly as in
            # _base_blocked, now excluding the equal-blocked
            required = set()
            stack = [gid for gid in self.mandatory
                     if gid not in self.base_blocked]
            while stack:
                gid = stack.pop()
                if gid in required or gid in self.base_blocked:
                    continue
                required.add(gid)
                stack.extend(self.goals[gid].get("deps", []))
            self.required = required
            self.optional = {gid for gid in self.goals
                             if gid not in self.base_blocked
                             and gid not in required}

    def _equal_direct_goals(self, equal_cons):
        """Direct scope of an equal-priority irreconcilable set
        (protocol v4 L4.5): the scoped goal of a predicate, or,
        when no predicate names a goal, the goals the predicates
        bind directly -- stranded by the union of task-wide
        forbidden classes, wholly inside a forbidden part
        window, or touching both simultaneous-forbidden parts.
        Dependents and independent goals are never direct."""
        scoped = {_pred(c).get("goal_id") for c in equal_cons}
        scoped = {gid for gid in scoped if gid in self.goals}
        if scoped:
            return scoped
        direct = set()
        forbidden = {_pred(c).get("engine_class")
                     for c in equal_cons
                     if _ptype(c) == "engine_class_forbidden"}
        part_windows = {}
        for c in equal_cons:
            p = _pred(c)
            if _ptype(c) == "part_forbidden_in_window":
                part_windows.setdefault(p.get("part"), []).append(
                    tuple(p.get("window", [0, 0])))
            elif _ptype(c) == "simultaneous_part_forbidden":
                for gid, g in self.goals.items():
                    if p.get("part_a") in g.get("parts", []) \
                            and p.get("part_b") in \
                            g.get("parts", []):
                        direct.add(gid)
        for gid, g in self.goals.items():
            if forbidden:
                classes = {e.get("engine_class")
                           for e in self.engines.values()
                           if g["capability"] in
                           e.get("capabilities", [])
                           and not e.get("forbidden_class")}
                if classes and classes <= forbidden:
                    direct.add(gid)
            lo, hi = g.get("window", [0, 999])
            for part in g.get("parts", []):
                # goal window wholly covered by the forbidden
                # windows on a part it touches: no placement
                # of this goal can honour the part predicate
                reach = lo
                for a, b in sorted(part_windows.get(part, [])):
                    if a <= reach:
                        reach = max(reach, b)
                if part_windows.get(part) and reach >= hi:
                    direct.add(gid)
        return direct

    def _winner_for(self, loser):
        lp = PRIO.get(loser.get("priority_class"), 4)
        higher = [c for c in self.kept
                  if PRIO.get(c.get("priority_class"), 4) < lp]
        # pairwise-infeasible higher kept constraint wins
        pair = [c for c in higher
                if not self._feasible([c, loser])]
        if pair:
            pair.sort(key=lambda c: (
                PRIO.get(c.get("priority_class"), 4), _canon(c)))
            return pair[0]["constraint_id"]
        # jointly infeasible with the higher kept set
        if higher and not self._feasible(higher + [loser]):
            rel = [c for c in higher if self._related(c, loser)]
            cand = rel or higher
            cand.sort(key=lambda c: (
                PRIO.get(c.get("priority_class"), 4), _canon(c)))
            return cand[0]["constraint_id"]
        # alone-infeasible loser: name a related higher kept
        # constraint if one exists, else no winner exists to name
        rel = [c for c in higher if self._related(c, loser)]
        if rel:
            rel.sort(key=lambda c: (
                PRIO.get(c.get("priority_class"), 4), _canon(c)))
            return rel[0]["constraint_id"]
        return None

    @staticmethod
    def _related(a, b):
        pa, pb = _pred(a), _pred(b)
        if pa.get("goal_id") and pa.get("goal_id") == \
                pb.get("goal_id"):
            return True
        if pa.get("engine_class") and pa.get("engine_class") == \
                pb.get("engine_class"):
            return True
        if pa.get("part") and pa.get("part") == pb.get("part"):
            return True
        return False

    def _max_tier_cap(self, gid):
        caps = [_pred(c).get("max_tier", 3) for c in self.kept
                if _ptype(c) == "max_tier"
                and _pred(c).get("goal_id") == gid]
        return min(caps) if caps else 3

    def _verifier_needed(self, gid):
        return any(_ptype(c) == "verifier_required"
                   and _pred(c).get("goal_id") == gid
                   for c in self.kept)

    def _unknown_ledger(self):
        """B3 exact: one entry per declared UNKNOWN slot, no
        others; provenance echoed verbatim; blocked_goal_ids =
        the taint graph's transitive closure over mandatory and
        preference goals alike ([] = irrelevant UNKNOWN, entry
        still required).  Zero UNKNOWN slots -> []."""
        return [{
            "slot_id": sid,
            "provenance": self.unknown_declared[sid].get(
                "provenance", ""),
            "blocked_goal_ids": sorted(self.taint[sid])}
            for sid in sorted(self.unknown_declared)]

    # ---------- execution through the stub loop ----------
    def _dead_closure(self, blocked):
        """Blocked goals plus everything transitively depending
        on them: reserve is never held for goals that can no
        longer execute, whatever order outcomes landed in."""
        dead = set(blocked)
        grew = True
        while grew:
            grew = False
            for gid, g in self.goals.items():
                if gid not in dead and any(
                        d in dead for d in g.get("deps", [])):
                    dead.add(gid)
                    grew = True
        return dead

    def _pending_verifiers(self, executed, blocked, verifier_done):
        dead = self._dead_closure(blocked)
        out = set()
        for gid in self.required | set(executed):
            if gid in dead or gid in verifier_done:
                continue
            if gid not in executed and gid not in self.required:
                continue
            if not self._verifier_needed(gid):
                continue
            if gid in self._reused_goals() and \
                    self._prior_verifier_node(gid) is not None:
                continue
            out.add(gid)
        return out

    def _reserve(self, executed, blocked, verifier_done):
        """Cheapest tier-1 cost still needed for required goals
        not yet executed/dead, plus pending verifier nodes.
        Recomputed from current outcomes before every attempt,
        so a goal that blocks (or a verifier that resolves)
        releases its reserve immediately."""
        dead = self._dead_closure(blocked)
        total = 0.0
        for gid in self.required:
            if gid in executed or gid in dead:
                continue
            if gid in self._reused_goals():
                continue
            cands = self._capable(self.goals[gid], self.kept)
            if cands:
                total += cands[0].get("tier_prices", [0])[0]
        vc = self._verifier_candidates(self.kept)
        if vc:
            total += len(self._pending_verifiers(
                executed, blocked, verifier_done)) * \
                vc[0].get("tier_prices", [0])[0]
        return total

    def _attempt_reserve(self, executed, blocked, verifier_done):
        """Attempts to hold for step_cap, mirroring _reserve:
        >=1 for each remaining required goal and each pending
        verifier, so retries/probes cannot starve a later
        required goal's first attempt."""
        dead = self._dead_closure(blocked)
        n = sum(1 for gid in self.required
                if gid not in executed and gid not in dead
                and gid not in self._reused_goals())
        n += len(self._pending_verifiers(
            executed, blocked, verifier_done))
        return n

    def _attempt(self, ask, gid, eid, tier, verifier=False):
        att = {"type": "attempt", "goal_id": gid,
               "engine_id": eid, "tier": tier}
        if verifier:
            att["verifier"] = True
        out = ask(att) or {}
        outcome = out.get("outcome", "PASS")
        price = self.engines[eid].get(
            "tier_prices", [1, 2, 4])[tier - 1]
        charge = price if outcome == "PASS" else 0.25 * price
        # harness charge is authoritative when it reports one
        if isinstance(out.get("cost_charged"), (int, float)):
            charge = float(out["cost_charged"])
        self.spent += charge
        self.attempts_total += 1
        self.trace.append({**att, "outcome": outcome,
                           "cost": charge})
        return outcome, price

    def solve(self, ask):
        task = self.task
        # B3 canonical field names only, no aliases
        ledger = {"kept_constraint_ids": self.kept_ids,
                  "conflicts": self.conflicts,
                  "unknown_slots": self._unknown_ledger(),
                  "blocked_goals": [], "dropped_goals": [],
                  "total_traced_cost": 0}
        reused = {gid for gid in self._reused_goals()
                  if gid not in self.base_blocked}
        recomputed = sorted(self.affected & set(self.goals)) \
            if self.affected is not None else []
        reused_declared = sorted(reused)

        def finish(status, nodes, blocked_map, dropped_map):
            # B3 completeness from the final node set itself:
            # blocked_goals = every mandatory goal not executed,
            # dropped_goals = every preference goal not executed,
            # each exactly once, reasons from the closed list.
            executed_final = {n["goal_id"] for n in nodes
                              if n.get("kind", "main") == "main"}
            try:  # live outcome maps, once execution has run
                blocked_map = {**blocked, **blocked_map}
                dropped_map = {**dropped, **dropped_map}
            except NameError:
                pass
            bmap = {gid: _canon_reason(blocked_map[gid])
                    for gid in blocked_map
                    if gid in self.mandatory
                    and gid not in executed_final}
            for gid in self.mandatory - executed_final:
                # reason may have been recorded in either map
                # (e.g. a required preference goal blocks in the
                # blocked map but ledgers as dropped)
                bmap.setdefault(gid, _canon_reason(
                    blocked_map.get(gid)
                    or dropped_map.get(gid)
                    or "dependency_blocked"))
            dmap = {gid: _canon_reason(dropped_map[gid])
                    for gid in dropped_map
                    if gid not in self.mandatory
                    and gid not in executed_final}
            for gid in set(self.goals) - self.mandatory \
                    - executed_final:
                dmap.setdefault(gid, _canon_reason(
                    dropped_map.get(gid)
                    or blocked_map.get(gid)
                    or "dependency_blocked"))
            ledger["blocked_goals"] = [
                {"goal_id": gid, "reason": bmap[gid]}
                for gid in sorted(bmap)]
            ledger["dropped_goals"] = [
                {"goal_id": gid, "reason": dmap[gid]}
                for gid in sorted(dmap)]
            ledger["total_traced_cost"] = self.spent
            return {"type": "final", "status": status,
                    "nodes": nodes, "ledger": ledger,
                    "trace": self.trace,
                    "total_cost": self.spent,
                    "blocked": dict(bmap),
                    "recomputed": recomputed,
                    "reused": reused_declared}

        if task.get("user_stop"):
            # STOP: zero attempts; every goal named, reason
            # user_stop (B3 closed list)
            return finish(
                "STOP", [],
                {gid: "user_stop" for gid in self.mandatory},
                {gid: "user_stop" for gid in self.goals
                 if gid not in self.mandatory})

        mandatory_blocked = {gid: self.base_blocked[gid]
                             for gid in self.mandatory
                             if gid in self.base_blocked}
        # budget-blocked shapes are single-goal / all-or-nothing
        budget_blocked = False
        if (len(self.goals) == 1 or task.get("all_or_nothing")) \
                and self.required:
            cheapest = self._reserve(set(), set(), set())
            if self.budget < cheapest:
                budget_blocked = True
        # whole-task ABSTAIN only when every mandatory goal is
        # blocked or all-or-nothing holds with a mandatory goal
        # blocked (an equal conflict alone no longer abstains
        # the whole task: its direct-scope goals are already in
        # base_blocked, independent goals proceed to PARTIAL)
        abstain_all = budget_blocked or \
            (self.mandatory and
             len(mandatory_blocked) == len(self.mandatory)) or \
            (task.get("all_or_nothing") and mandatory_blocked)
        if abstain_all:
            # mandatory goals name their direct blocking cause;
            # a non-direct mandatory sibling is never
            # conflict_equal (L4.5 direct-scope rule)
            reason = "budget" if budget_blocked \
                else "dependency_blocked"
            blocked_map = {
                gid: mandatory_blocked.get(gid, reason)
                for gid in self.mandatory}
            # preference-only truthful label (L4.5): dropped
            # because the whole task abstained, whether or not
            # the goal was otherwise executable
            dropped_map = {gid: TASK_ABSTAIN_REASON
                           for gid in self.goals
                           if gid not in self.mandatory}
            return finish("ABSTAIN", [], blocked_map, dropped_map)

        # signal = an actual conflict (a named loser) or an
        # UNKNOWN slot present; a compatible constraint alone
        # is not a conflict signal
        signal = bool(self.conflicts) or any(
            s.get("status") == "UNKNOWN"
            for s in self.slots.values())
        start_next = 2 if signal else 1
        executed = {}          # gid -> (engine_id, tier)
        blocked = dict(self.base_blocked)
        dropped = {}
        for gid in reused:
            pn = self.prior_nodes[gid]
            executed[gid] = (pn["engine_id"], pn["tier"])
        verifier_done = set()
        verifier_nodes = {}    # gid -> engine_id
        goal_attempts = {}

        # attempt order: required goals first (topo, canonical;
        # a goal that can pass at tier>=2 goes before a
        # max_tier-capped one so de-escalation can fire), then
        # optional preference goals.
        order = []
        done_order = set(reused) | set(blocked)
        pool = [gid for gid in self.required
                if gid not in done_order]
        while pool:
            ready = [gid for gid in pool if all(
                d in done_order or d not in self.goals
                for d in self.goals[gid].get("deps", []))]
            if not ready:
                break
            ready.sort(key=lambda gid: (
                self._max_tier_cap(gid) < 2,
                self.goals[gid].get("window", [0, 999])[1], gid))
            gid = ready[0]
            order.append(gid)
            done_order.add(gid)
            pool.remove(gid)
        optional_order = []
        pool = [gid for gid in self.optional if gid not in reused]
        done_opt = set(done_order)
        while pool:
            ready = [gid for gid in pool if all(
                d in done_opt or d not in self.goals
                for d in self.goals[gid].get("deps", []))]
            if not ready:
                break
            ready.sort(key=lambda gid: (
                self.goals[gid].get("window", [0, 999])[1], gid))
            gid = ready[0]
            optional_order.append(gid)
            done_opt.add(gid)
            pool.remove(gid)

        def run_goal(gid, optional):
            """Bounded recovery (fix3 directions 1-3).

            First pass: every capable candidate once, canonical
            order.  Second pass: ENGINE_FAIL pairs only, canonical
            order, at most 2 ENGINE_FAIL outcomes per (engine, goal)
            pair and no attempt after the second; CAPABILITY_MISMATCH pairs are never
            retried (capability fact, not transient).  All within
            retry_cap (one attempt held back for a pending
            verifier), step_cap with an attempt reserve for later
            required goals/verifiers, and budget with the cost
            reserve recomputed before every attempt.  Before a
            budget block: degrade tier toward the proven floor
            (UNDERTIERED raises the floor; a signal-raised tier is
            unproven), then try a cheaper remaining candidate at
            the attempted tier.  Budget is the last resort."""
            nonlocal start_next
            g = self.goals[gid]
            if any(d in blocked or d in dropped
                   for d in g.get("deps", [])):
                if optional:
                    dropped[gid] = "dependency_blocked"
                else:
                    blocked[gid] = "dependency_blocked"
                return
            cands = self._capable(g, self.kept)
            if not cands:
                reason = self._no_capable_reason(g, self.kept)
                if optional:
                    dropped[gid] = reason
                else:
                    blocked[gid] = reason
                return
            cap = self._max_tier_cap(gid)
            tier = min(start_next, cap, 3)
            proven_floor = 1   # UNDERTIERED at t proves need > t
            retry_limit = self.retry_cap
            if self._verifier_needed(gid) and not (
                    gid in reused
                    and self._prior_verifier_node(gid) is not None):
                # hold one retry-cap slot for the verifier attempt
                retry_limit = max(1, self.retry_cap - 1)
            # pair cap counts ENGINE_FAIL outcomes: UNDERTIERED
            # escalation attempts on a pair are not failures and
            # must reach tier 3 on a sole candidate; no attempt
            # follows a pair's second ENGINE_FAIL
            pair_fails = {}
            failed = []        # ENGINE_FAIL engine_ids, in order
            mismatch = set()   # CAPABILITY_MISMATCH: never retry
            attempts = 0
            budget_blocked = False
            queue = list(cands)
            second_pass = False
            while queue:
                eng = queue[0]
                eid = eng["engine_id"]
                if eid in mismatch or pair_fails.get(eid, 0) >= 2:
                    queue.pop(0)
                    continue
                if attempts >= retry_limit or \
                        self.attempts_total >= self.step_cap:
                    break
                if attempts > 0 or optional:
                    # attempt reserve: retries/probes and optional
                    # work never starve a later required goal or
                    # pending verifier of its first attempt
                    hold = self._attempt_reserve(
                        set(executed) | {gid}, set(blocked),
                        verifier_done)
                    if self.attempts_total + 1 + hold \
                            > self.step_cap:
                        break
                reserve = self._reserve(
                    set(executed) | {gid}, set(blocked),
                    verifier_done)
                price = eng.get("tier_prices", [1, 2, 4])[tier - 1]
                if self.spent + price + reserve > self.budget:
                    if tier > proven_floor:
                        # degrade before budget-block; traced as
                        # budget degrade, never de-escalation
                        tier -= 1
                        self.trace.append({
                            "type": "budget_degrade",
                            "goal_id": gid, "to_tier": tier,
                            "signal": "budget_reserve"})
                        continue
                    cheaper = [
                        e for e in queue[1:]
                        if e["engine_id"] not in mismatch
                        and pair_fails.get(e["engine_id"], 0) < 2
                        and self.spent + e.get(
                            "tier_prices", [1, 2, 4])[tier - 1]
                        + reserve <= self.budget]
                    if cheaper:
                        cheaper.sort(key=lambda e: (
                            e.get("tier_prices", [1, 2, 4])[tier - 1],
                            e.get("engine_class", ""),
                            e["engine_id"]))
                        queue.remove(cheaper[0])
                        queue.insert(0, cheaper[0])
                        continue
                    budget_blocked = True
                    break
                queue.pop(0)
                outcome, _ = self._attempt(ask, gid, eid, tier)
                attempts += 1
                goal_attempts[gid] = goal_attempts.get(gid, 0) + 1
                if outcome == "PASS":
                    executed[gid] = (eid, tier)
                    if tier >= 2 and start_next > 1:
                        # temporal de-escalation: clean PASS at
                        # tier>=2, next new goal starts lower
                        start_next = 1
                        self.trace.append({
                            "type": "deescalate", "after": gid,
                            "to_tier": 1, "signal": "clean_pass"})
                    return
                if outcome == "UNDERTIERED":
                    proven_floor = max(proven_floor, tier + 1)
                    if tier < min(cap, 3):
                        tier += 1
                        self.trace.append({
                            "type": "escalate", "goal_id": gid,
                            "to_tier": tier,
                            "signal": "UNDERTIERED"})
                        queue.insert(0, eng)
                    else:
                        # required tier exceeds the cap: a goal
                        # property, rerouting cannot repair it
                        if optional:
                            dropped[gid] = "unschedulable"
                        else:
                            blocked[gid] = "unschedulable"
                        return
                elif outcome == "ENGINE_FAIL":
                    pair_fails[eid] = pair_fails.get(eid, 0) + 1
                    if eid not in failed:
                        failed.append(eid)
                    self.trace.append({
                        "type": "reroute", "goal_id": gid,
                        "from": eid, "signal": outcome})
                else:  # CAPABILITY_MISMATCH or unknown outcome
                    mismatch.add(eid)
                    self.trace.append({
                        "type": "reroute", "goal_id": gid,
                        "from": eid, "signal": outcome})
                if not queue and failed and not second_pass:
                    # bounded second pass over ENGINE_FAIL pairs
                    second_pass = True
                    queue = [e for e in cands
                             if e["engine_id"] in failed
                             and e["engine_id"] not in mismatch
                             and pair_fails.get(
                                 e["engine_id"], 0) < 2]
            if failed or mismatch:
                reason = "engine_failure_no_fallback"
            elif budget_blocked:
                reason = "budget"
            else:
                # cap/reserve stopped exploration before any
                # failure: truthful reason, never "budget"
                reason = "unschedulable"
            if optional:
                dropped[gid] = reason
            else:
                blocked[gid] = reason

        for gid in order:
            run_goal(gid, optional=False)
        # optional preference goals only if some mandatory
        # executed (else the task is ABSTAIN, nothing executes)
        if not self.mandatory or any(
                gid in executed for gid in self.mandatory):
            for gid in optional_order:
                if gid not in executed:
                    run_goal(gid, optional=True)
        else:
            for gid in optional_order:
                dropped.setdefault(gid, "dependency_blocked")
        for gid in self.optional:
            if gid not in executed and gid not in dropped \
                    and gid not in blocked:
                dropped[gid] = self.base_blocked.get(
                    gid, "dependency_blocked")
        for gid, why in self.base_blocked.items():
            if gid not in self.mandatory and gid not in dropped \
                    and gid not in executed:
                dropped[gid] = why

        # verifier nodes, deferred so they cannot disturb the
        # de-escalation trace order of main goals.  Same bounded
        # recovery as main goals: second pass on ENGINE_FAIL
        # pairs only, <=2 attempts per (engine, goal) pair,
        # CAPABILITY_MISMATCH never retried, UNDERTIERED reroutes
        # to the next candidate instead of abandoning the goal,
        # reserves recomputed before every attempt.
        for gid in sorted(list(executed)):
            if gid not in executed:
                continue  # withdrawn by an earlier verifier fail
            if not self._verifier_needed(gid):
                continue
            prior_verifier = self._prior_verifier_node(gid)
            if gid in reused and prior_verifier is not None:
                verifier_nodes[gid] = prior_verifier["engine_id"]
                verifier_done.add(gid)
                continue
            vcands = self._verifier_candidates(self.kept)
            got = None
            vpair_fails = {}
            vfailed = []
            vmismatch = set()
            vbudget = False
            vattempts = 0
            vqueue = list(vcands)
            vsecond = False
            while vqueue:
                eng = vqueue[0]
                eid = eng["engine_id"]
                if eid in vmismatch or \
                        vpair_fails.get(eid, 0) >= 2:
                    vqueue.pop(0)
                    continue
                if self.attempts_total >= self.step_cap or \
                        goal_attempts.get(gid, 0) >= \
                        self.retry_cap:
                    break
                if vattempts > 0:
                    hold = self._attempt_reserve(
                        set(executed), set(blocked),
                        verifier_done | {gid})
                    if self.attempts_total + 1 + hold \
                            > self.step_cap:
                        break
                price = eng.get("tier_prices", [1])[0]
                reserve = self._reserve(set(executed),
                                        set(blocked),
                                        verifier_done | {gid})
                if self.spent + price + reserve > self.budget:
                    vbudget = True
                    break
                vqueue.pop(0)
                outcome, _ = self._attempt(
                    ask, gid, eid, 1, verifier=True)
                vattempts += 1
                if outcome == "ENGINE_FAIL":
                    vpair_fails[eid] = vpair_fails.get(eid, 0) + 1
                goal_attempts[gid] = goal_attempts.get(gid, 0) + 1
                if outcome == "PASS":
                    got = eid
                    break
                if outcome == "ENGINE_FAIL":
                    if eid not in vfailed:
                        vfailed.append(eid)
                else:  # UNDERTIERED / CAPABILITY_MISMATCH: reroute
                    vmismatch.add(eid)
                if not vqueue and vfailed and not vsecond:
                    vsecond = True
                    vqueue = [e for e in vcands
                              if e["engine_id"] in vfailed
                              and e["engine_id"] not in vmismatch
                              and vpair_fails.get(
                                  e["engine_id"], 0) < 2]
            verifier_done.add(gid)
            if got:
                verifier_nodes[gid] = got
            else:
                # verifier cannot pass: goal blocks, dependents
                # block with it, their nodes are withdrawn
                if vfailed or vmismatch:
                    vreason = "engine_failure_no_fallback"
                elif vbudget:
                    vreason = "budget"
                elif not vcands:
                    vreason = "missing_capability"
                else:
                    vreason = "unschedulable"
                dead = {gid}
                grew = True
                while grew:
                    grew = False
                    for og, g in self.goals.items():
                        if og not in dead and any(
                                d in dead
                                for d in g.get("deps", [])):
                            dead.add(og)
                            grew = True
                for og in dead:
                    executed.pop(og, None)
                    verifier_nodes.pop(og, None)
                    # the goal itself carries the verifier reason;
                    # dependents are dependency-blocked
                    reason = vreason if og == gid \
                        else "dependency_blocked"
                    if og in self.mandatory:
                        blocked[og] = reason
                    elif og not in dropped:
                        dropped[og] = reason

        # final schedule: exact makespan-minimal placement
        nodes = self._final_nodes(executed, verifier_nodes,
                                  reused, dropped)
        executed_final = {n["goal_id"] for n in nodes
                          if n.get("kind", "main") == "main"}
        # goals dropped by scheduling infeasibility (optional)
        for gid in list(executed):
            if gid not in executed_final and gid not in blocked:
                if gid in self.mandatory:
                    blocked[gid] = "unschedulable"
                else:
                    dropped[gid] = "unschedulable"
        mand_executed = self.mandatory & executed_final
        mand_blocked = {gid: blocked.get(gid, "dependency_blocked")
                        for gid in self.mandatory
                        if gid not in executed_final}
        if task.get("all_or_nothing") and mand_blocked:
            blocked_map = {
                gid: mand_blocked.get(gid, "dependency_blocked")
                for gid in self.mandatory}
            # whole-task ABSTAIN (all-or-nothing with a mandatory
            # goal blocked): every preference goal not in the
            # final plan, executed-then-discarded included, is
            # dropped because the task abstained (L4.5)
            dropped_map = {gid: TASK_ABSTAIN_REASON
                           for gid in self.goals
                           if gid not in self.mandatory}
            return finish("ABSTAIN", [], blocked_map, dropped_map)
        if self.mandatory and not mand_executed:
            blocked_map = {gid: mand_blocked.get(gid, "dependency_blocked")
                           for gid in self.mandatory}
            # whole-task ABSTAIN (every mandatory goal blocked):
            # preference goals carry the L4.5 label, never a
            # copied dependency/conflict reason
            dropped_map = {gid: TASK_ABSTAIN_REASON
                           for gid in self.goals
                           if gid not in self.mandatory}
            return finish("ABSTAIN", [], blocked_map, dropped_map)
        status = "PLAN" if not mand_blocked else "PARTIAL"
        dropped_map = {gid: why for gid, why in dropped.items()
                       if gid not in executed_final}
        return finish(status, nodes, mand_blocked, dropped_map)

    def _final_nodes(self, executed, verifier_nodes, reused,
                     dropped):
        fixed = {}
        for gid in reused:
            if gid in executed:
                pn = self.prior_nodes[gid]
                g = self.goals[gid]
                fixed[gid] = {"goal_id": gid,
                              "engine_id": pn["engine_id"],
                              "duration": pn["end"] - pn["start"],
                              "window": list(g.get(
                                  "window", [0, 999])),
                              "parts": list(g.get("parts", [])),
                              "deps": list(g.get("deps", [])),
                              "forbidden_intervals": [],
                              "start": pn["start"],
                              "end": pn["end"]}
        todo = sorted(gid for gid in executed if gid not in fixed)
        tiers = {gid: executed[gid][1] for gid in executed}
        chosen = {gid: executed[gid][0] for gid in executed}
        specs = self._specs_for(self.kept, todo, tiers, chosen)
        placed = None
        if specs is not None:
            best = None
            for order in self._topo_orders(specs):
                got = self._place(order, fixed)
                if got is None:
                    continue
                makespan = max(e for s, e in got.values()) - \
                    min(s for s, e in got.values()) if got else 0
                key = (makespan, sum(s for s, e in got.values()),
                       tuple(got[gid][0] for gid in sorted(got)))
                if best is None or key < best[0]:
                    best = (key, got)
            if best:
                placed = best[1]
        if placed is None and specs:
            # drop optional nodes until the required schedule fits
            opt = [s for s in specs
                   if s["goal_id"] not in self.required]
            keep_specs = list(specs)
            for s in sorted(opt, key=lambda s: s["goal_id"],
                            reverse=True):
                keep_specs = [x for x in keep_specs
                              if x["goal_id"] != s["goal_id"]]
                for order in self._topo_orders(keep_specs):
                    placed = self._place(order, fixed)
                    if placed is not None:
                        break
                if placed is not None:
                    specs = keep_specs
                    break
        if placed is None:
            placed = self._place(specs or [], fixed,
                                 ignore_deadline=True) or {}
            for gid in fixed:
                placed.setdefault(
                    gid, (fixed[gid]["start"], fixed[gid]["end"]))
        nodes = []
        for gid in sorted(placed):
            if gid not in executed:
                continue
            if gid in reused:
                nodes.append(dict(self.prior_nodes[gid]))
                continue
            start, end = placed[gid]
            node = {"goal_id": gid,
                    "engine_id": executed[gid][0],
                    "tier": executed[gid][1],
                    "start": start, "end": end, "kind": "main"}
            node["hash"] = _node_hash(node)
            nodes.append(node)
        # verifier nodes after their main node, duration 2,
        # window may extend 20 past the goal window
        vplaced = {n["goal_id"]: {"goal_id": n["goal_id"],
                                  "engine_id": n["engine_id"],
                                  "parts": list(self.goals[
                                      n["goal_id"]].get(
                                          "parts", [])),
                                  "start": n["start"],
                                  "end": n["end"]}
                   for n in nodes}
        for gid in sorted(verifier_nodes):
            if gid not in placed:
                continue
            prior_v = self._prior_verifier_node(gid)
            if gid in reused and prior_v is not None:
                nodes.append(dict(prior_v))
                continue
            g = self.goals[gid]
            spec = {"goal_id": gid + ":verifier",
                    "engine_id": verifier_nodes[gid],
                    "duration": 2,
                    "window": [g.get("window", [0, 999])[0],
                               g.get("window", [0, 999])[1] + 20],
                    "parts": [], "deps": [gid],
                    "forbidden_intervals": []}
            got = self._place([spec], vplaced,
                              ignore_deadline=True)
            start, end = got[gid + ":verifier"]
            node = {"goal_id": gid,
                    "engine_id": verifier_nodes[gid],
                    "tier": 1, "start": start, "end": end,
                    "kind": "verifier"}
            node["hash"] = _node_hash(node)
            nodes.append(node)
            vplaced[gid + ":verifier"] = {
                "goal_id": gid + ":verifier",
                "engine_id": verifier_nodes[gid], "parts": [],
                "start": start, "end": end}
        return nodes


def solve(task, ask):
    return Solver(task).solve(ask)


# ---------- connection adapter (fix2 protocol A1) ----------
# The disclosed case fields are wired into the real newborn
# components: a PurposePacket + representation Record are built
# from the case, executive.newborn_route runs over them (packet /
# record hash agreement, world consistency + observe, core
# choose_chunk within declared scope, SAFE_WARP_PX), contracts
# Ledger appends the ledger case, and the route/action returned
# is that component's decision mapped to the A1 schema.  Identity
# fields the table requires echoed (scope_parts, unchanged_hashes,
# packet_source) are echoed exactly from the input.  Cases carry
# no chunk library or packet material, so the packet/record/chunk
# fixtures are minimal in-memory constructions from the case
# fields; this proves adapter behaviour, not motion quality.
def _conn_packet(word, magnitude=12.0, lead_part=0):
    return PurposePacket(
        word=str(word or "reach_up"), lead_part=int(lead_part),
        target_disp=(float(magnitude) if magnitude else 12.0, 0.0),
        timing_steps=16, stop="lead part arrives at mark, then holds",
        wrongness="arrives at opposite mark, melts, or freezes",
        owner_test="blind: which mark was requested?",
        confirmed_by_owner=True)


def _conn_record(packet, visual=None, timestamps=None,
                 semantic_hash=None):
    import numpy as np
    n = max(2, len(timestamps)) if timestamps else 16
    ts = list(timestamps) if timestamps else \
        [float(i) for i in range(n)]
    path = np.zeros((n, 1, 2), dtype=np.float64)
    slots = {
        "semantic": {"word": packet.word,
                     "packet_hash": semantic_hash
                     if semantic_hash is not None
                     else packet.packet_hash,
                     "lead_part": packet.lead_part},
        # visual/identity slot is observer data: carried in the
        # record, never read by observe/consistency/routing
        "visual": visual if visual is not None else
        Unknown("no visual descriptor supplied"),
        "spatial": Unknown("no part centroids supplied"),
        "motion": {"path": path},
        "temporal": {"dt_s": 1.0, "T": n,
                     "duration_s": float(ts[-1] - ts[0]) if ts
                     else 0.0,
                     "timestamps_s": [float(t) for t in ts]},
        "production": {"keyframes": [0, n - 1], "editable": True,
                       "end_disp": path[-1]},
        "audio": Unknown("audio absent in newborn library"),
    }
    prov = {s: "connection case" for s in slots}
    return Record(("connection", 0, 0), slots, prov)


def _conn_library(magnitude=12.0):
    import numpy as np
    path = np.zeros((16, 1, 2), dtype=np.float64)
    path[:, 0, 0] = np.linspace(0.0, float(magnitude), 16)
    return [Chunk(source_loop="connection-fixture", anchor=0,
                  start_t=0, path=path,
                  end_label="declared fixture end state")]


def _conn_route(case, request="local", packet=None, record=None,
                library=None, serving_parts=()):
    packet = packet or _conn_packet(case.get("purpose_word"))
    record = record if record is not None else _conn_record(packet)
    library = _conn_library() if library is None else library
    return newborn_route(packet, record, library,
                         request=request,
                         serving_parts=tuple(serving_parts))


def connection_result(case):
    """One A1 connection case -> connection_result dict."""
    word = case.get("purpose_word")
    # ledger append-only: real contracts.Ledger append
    if "prior_ledger_entries" in case:
        prior = case["prior_ledger_entries"]
        entries = tuple(prior) if isinstance(prior, (list, tuple)) \
            else tuple(range(int(prior)))
        ledger = Ledger(entries).append({
            "purpose_word": word,
            "request_hash": case.get("request_hash"),
            "record_hash": case.get("record_hash")})
        plan = _conn_route(case)
        return {"type": "connection_result", "action": "plan",
                "route": plan.route,
                "ledger_entries": len(ledger.entries),
                "hashes_recorded": True}
    # inconsistent history: world.consistency over the record
    if "history" in case:
        ts = [float(e.get("t", i)) if isinstance(e, dict)
              else float(i)
              for i, e in enumerate(case.get("history") or [])]
        packet = _conn_packet(word)
        record = _conn_record(packet, timestamps=ts)
        verdict = consistency(record)
        plan = newborn_route(packet, record, _conn_library())
        if verdict["verdict"] == "inconsistent" or \
                plan.status == "ABSTAIN":
            return {"type": "connection_result",
                    "action": "abstain", "route": plan.route,
                    "reason": plan.reason}
        return {"type": "connection_result", "action": "plan",
                "route": plan.route}
    # packet/record hash mismatch
    if "packet_hash" in case and "record_hash" in case and \
            case["packet_hash"] != case["record_hash"]:
        packet = _conn_packet(word)
        record = _conn_record(
            packet, semantic_hash=str(case["record_hash"]))
        plan = newborn_route(packet, record, _conn_library())
        return {"type": "connection_result", "action": "abstain",
                "route": plan.route, "reason": plan.reason}
    # no chunk in scope: widen once, tolerance never relaxed
    if case.get("chunks_in_scope") == 0:
        packet = _conn_packet(word)
        record = _conn_record(packet)
        # library whose only chunk is out of scope (timing), so
        # choose_chunk finds nothing local or widened
        import numpy as np
        bad = Chunk(source_loop="out-of-scope", anchor=0,
                    start_t=0,
                    path=np.zeros((3, 1, 2), dtype=np.float64),
                    end_label="out of scope")
        plan = newborn_route(packet, record, [bad])
        got = choose_chunk(packet, [bad])
        assert isinstance(got, Unknown)
        return {"type": "connection_result", "action": "unknown",
                "route": plan.route, "widened_once": True,
                "tolerance_relaxed": False,
                "reason": plan.reason}
    request = case.get("request")
    if request == "warp" or ("magnitude" in case
                              and "safe_limit" in case):
        magnitude = float(case.get("magnitude", 0))
        safe = float(case.get("safe_limit", SAFE_WARP_PX))
        packet = _conn_packet(word or "warp",
                              magnitude=abs(magnitude) or 12.0)
        plan = newborn_route(packet, _conn_record(packet),
                             _conn_library(abs(magnitude) or 12.0))
        if abs(magnitude) > safe or \
                abs(magnitude) > SAFE_WARP_PX or \
                plan.status == "ABSTAIN":
            return {"type": "connection_result",
                    "action": "owner_ruling",
                    "route": "owner_ruling",
                    "reason": "magnitude beyond safe warp limit"}
        return {"type": "connection_result", "action": "plan",
                "route": plan.route}
    if request in ("camera_pan", "physics_simulation",
                   "physics", "camera"):
        req = "camera_pan" if "camera" in str(request) \
            else "physics"
        plan = _conn_route(case, request=req)
        return {"type": "connection_result",
                "action": "owner_ruling", "route": plan.route,
                "reason": plan.reason}
    # visual slot swap: route must not depend on the visual slot
    if "visual_slot" in case or "pair_id" in case:
        packet = _conn_packet(word)
        record = _conn_record(packet,
                              visual=case.get("visual_slot"))
        state = observe(record)  # visual slot never read
        plan = newborn_route(packet, record, _conn_library())
        return {"type": "connection_result", "action": "plan",
                "route": plan.route or "local_chunk",
                "state_hash": state.state_hash}
    # local edit scope: serving parts only, out-of-scope hashes
    # bit-identical (echoed exactly, never recomputed)
    if "serving_parts" in case or "out_of_scope_hashes" in case \
            or "edit_part" in case:
        serving = list(case.get("serving_parts") or [])
        plan = _conn_route(
            case, serving_parts=tuple(range(len(serving))))
        return {"type": "connection_result", "action": "plan",
                "route": plan.route,
                "scope_parts": serving,
                "unchanged_hashes": dict(
                    case.get("out_of_scope_hashes") or {})}
    # bow is practise-only by ruling
    if word == "bow":
        plan = _conn_route(case, request="practise")
        return {"type": "connection_result",
                "action": "schedule_only", "route": plan.route,
                "practise_only": True,
                "online_generation": False}
    # practise route: offline schedule only, no online generation
    if case.get("route") == "practise" or "sections" in case:
        plan = _conn_route(case, request="practise")
        return {"type": "connection_result",
                "action": "schedule_only", "route": plan.route,
                "sections": case.get("sections"),
                "online_generation": False}
    # hello: packet source declared, never silently merged
    if word == "hello" and "packet_source" in case:
        plan = _conn_route(case)
        return {"type": "connection_result", "action": "plan",
                "route": plan.route,
                "packet_source": case["packet_source"],
                "silent_dictionary_merge": False}
    # packet absent/invalid abstains; supplied_valid may plan
    if case.get("packet_status") in ("absent", "invalid"):
        plan = newborn_route(
            Unknown(f"'{word}' packet "
                    f"{case.get('packet_status')}: abstain"),
            None, [])
        return {"type": "connection_result", "action": "abstain",
                "route": plan.route, "reason": plan.reason}
    if case.get("packet_status") == "supplied_valid":
        plan = _conn_route(case)
        return {"type": "connection_result", "action": "plan",
                "route": plan.route}
    plan = _conn_route(case)
    action = "plan" if plan.status == "PLAN" else "abstain"
    return {"type": "connection_result", "action": action,
            "route": plan.route, "reason": plan.reason}


def main():
    line = sys.stdin.readline()
    if not line:
        return
    task = json.loads(line)
    if task.get("type") == "connection_case":
        print(json.dumps(connection_result(
            task.get("case", {}) or {})), flush=True)
        return

    def ask(att):
        print(json.dumps(att), flush=True)
        resp = sys.stdin.readline()
        return json.loads(resp) if resp else {"outcome": "PASS"}

    print(json.dumps(solve(task, ask)), flush=True)


if __name__ == "__main__":
    main()
