"""Step 5 executive: deterministic router, not a new brain.

PURPOSE decides target. Executive decides who works, order,
scope, compute tier, stop/abstain. World predict is never
imported or used; visual/identity slot never read. Recorded
chunks supply direction via choose_chunk. Practise route is
offline scheduling only. No paint/3D/direction-invention/
identity-gate route exists in this module.
"""
import hashlib, json
from dataclasses import dataclass, field
import numpy as np
from .contracts import Ledger, PurposePacket, Unknown, ensures, requires
from .core import SAFE_WARP_PX, choose_chunk
from .representation import Record
from .world import consistency, observe

PRIORITY = {"user": 0, "project": 1, "validity": 2,
            "physics_artistic": 3, "preference": 4}
FORBIDDEN_CAPS = {"paint_pixels", "generate_pixels", "3d",
                  "direction_invent", "identity_gate"}
ABSTAIN_WORDS = {"dance", "sit"}


@dataclass(frozen=True)
class Engine:
    name: str
    capabilities: frozenset
    tier_costs: tuple = (1.0, 2.0, 4.0)  # tier 1,2,3


@dataclass(frozen=True)
class Goal:
    gid: str
    capability: str
    parts: tuple = ()
    window: tuple = (0, 15)
    depends_on: tuple = ()
    unknown_deps: tuple = ()
    word: str = ""
    packet_supplied: bool = True
    required_tier: int = 1  # exam stub truth; router infers tier
    preference_only: bool = False


@dataclass(frozen=True)
class Constraint:
    cid: str
    key: str
    value: str
    priority: str  # key of PRIORITY


@dataclass(frozen=True)
class Task:
    goals: tuple
    engines: tuple
    constraints: tuple = ()
    budget: float = 100.0
    max_retries: int = 2
    failures: tuple = ()  # (gid, engine_name) primary fails once
    repeat_failures: tuple = ()  # (gid, engine_name) fails twice
    user_stop: bool = False
    hard_signal: bool = False


@dataclass(frozen=True)
class Node:
    gid: str
    engine: str
    capability: str
    tier: int
    cost: float
    depends_on: tuple
    parts: tuple
    window: tuple
    level: int
    check: str
    stop: str
    retries: int = 0

    @property
    def node_hash(self):
        return hashlib.sha256(json.dumps(
            [self.gid, self.engine, self.capability, self.tier,
             self.cost, list(self.depends_on), list(self.parts),
             list(self.window), self.level],
            sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class Plan:
    status: str  # PLAN | PARTIAL | ABSTAIN | STOP
    nodes: tuple = ()
    ledger: tuple = ()
    total_cost: float = 0.0
    reason: str = ""
    route: str = ""

    @property
    def plan_hash(self):
        return hashlib.sha256(json.dumps(
            [self.status, [n.node_hash for n in self.nodes],
             list(self.ledger), self.total_cost, self.reason],
            sort_keys=True).encode()).hexdigest()


def _capable(engines, cap):
    return sorted([e for e in engines
                   if cap in e.capabilities
                   and cap not in FORBIDDEN_CAPS],
                  key=lambda e: (e.tier_costs[0], e.name))


def _resolve_conflicts(constraints):
    """Return (kept, ledger, abstain_reason)."""
    by_key = {}
    for c in constraints:
        by_key.setdefault(c.key, []).append(c)
    kept, ledger = [], []
    for key in sorted(by_key):
        group = by_key[key]
        values = {c.value for c in group}
        if len(values) == 1:
            kept.extend(group)
            continue
        ranked = sorted(group, key=lambda c: PRIORITY[c.priority])
        best = ranked[0]
        tied = [c for c in ranked
                if PRIORITY[c.priority] == PRIORITY[best.priority]
                and c.value != best.value]
        if tied:
            return kept, ledger, (
                f"equal-priority conflict on {key}: "
                f"{best.cid} vs {tied[0].cid}; abstain/escalate")
        kept.append(best)
        for loser in ranked[1:]:
            if loser.value != best.value:
                ledger.append(
                    f"conflict {key}: winner {best.cid}="
                    f"{best.value} ({best.priority}) loser "
                    f"{loser.cid}={loser.value} ({loser.priority})")
            else:
                kept.append(loser)
    return kept, ledger, ""


def route_task(task, priority_order=None):
    """Generic capability executive. Deterministic, ledgered."""
    ledger = []
    if task.user_stop:
        return Plan("STOP", (), ("user stop honoured; no execution",),
                    0.0, "user stop", "stop")
    # conflict resolution (priority_order only for C6 control)
    if priority_order is not None:
        global PRIORITY
        saved, PRIORITY = PRIORITY, priority_order
        try:
            kept, cled, abstain = _resolve_conflicts(task.constraints)
        finally:
            PRIORITY = saved
    else:
        kept, cled, abstain = _resolve_conflicts(task.constraints)
    ledger.extend(cled)
    ledger.extend(f"constraint kept {c.cid} {c.key}={c.value} "
                  f"({c.priority})" for c in kept)
    if abstain:
        return Plan("ABSTAIN", (), tuple(ledger), 0.0, abstain,
                    "abstain_conflict")
    goals = {g.gid: g for g in task.goals}
    requires(len(goals) == len(task.goals), "goal ids unique")
    # cycle check
    visiting, done = set(), set()
    def visit(gid, stack):
        if gid in done:
            return ""
        if gid in visiting:
            return f"dependency cycle {'->'.join(stack + [gid])}"
        if gid not in goals:
            return f"missing dependency {gid}"
        visiting.add(gid)
        for d in goals[gid].depends_on:
            r = visit(d, stack + [gid])
            if r:
                return r
        visiting.discard(gid); done.add(gid)
        return ""
    for gid in goals:
        r = visit(gid, [])
        if r:
            return Plan("ABSTAIN", (), tuple(ledger), 0.0, r,
                        "abstain_invalid")
    difficulty = (task.hard_signal or len(task.goals) > 1
                  or bool(cled) or bool(task.failures)
                  or bool(task.repeat_failures)
                  or any(g.unknown_deps for g in task.goals))
    fail_map = {}
    for gid, eng in task.failures:
        fail_map.setdefault(gid, []).append((eng, 1))
    for gid, eng in task.repeat_failures:
        fail_map.setdefault(gid, []).append((eng, 2))
    blocked = {}
    for g in task.goals:
        if g.capability in FORBIDDEN_CAPS:
            blocked[g.gid] = f"forbidden capability {g.capability}"
        elif g.word.lower() in ABSTAIN_WORDS and not g.packet_supplied:
            blocked[g.gid] = f"'{g.word}' no packet: abstain"
        elif not g.packet_supplied and g.word:
            blocked[g.gid] = f"'{g.word}' packet-less goal: abstain"
        elif g.unknown_deps:
            blocked[g.gid] = ("UNKNOWN " + ",".join(g.unknown_deps)
                              + " blocks this goal")
            ledger.append(f"UNKNOWN {','.join(g.unknown_deps)} "
                          f"blocked {g.gid}")
        elif not _capable(task.engines, g.capability):
            blocked[g.gid] = f"no capable engine for {g.capability}"
    # taint through dependencies
    changed = True
    while changed:
        changed = False
        for g in task.goals:
            if g.gid not in blocked and any(
                    d in blocked for d in g.depends_on):
                blocked[g.gid] = "depends on blocked goal"
                ledger.append(f"UNKNOWN taint blocked {g.gid} "
                              "via dependency")
                changed = True
    for gid, why in sorted(blocked.items()):
        ledger.append(f"blocked {gid}: {why}")
    active = [g for g in task.goals if g.gid not in blocked]
    if not active:
        return Plan("ABSTAIN", (), tuple(ledger), 0.0,
                    "all goals blocked/abstain", "abstain")
    # tier: escalate only on named difficulty signal
    tier = 2 if difficulty else 1
    if difficulty:
        ledger.append("escalation signal: multi/conflict/unknown/"
                      "failure -> tier2")
    def build(active_goals, tier_):
        nodes, levels = [], {}
        for g in sorted(active_goals,
                        key=lambda x: (len(x.depends_on), x.gid)):
            levels[g.gid] = (0 if not g.depends_on else
                             1 + max(levels.get(d, 0)
                                     for d in g.depends_on))
        # proper topological levels
        for _ in range(len(active_goals) + 1):
            for g in active_goals:
                if g.depends_on:
                    levels[g.gid] = 1 + max(levels[d]
                                            for d in g.depends_on)
        for g in sorted(active_goals,
                        key=lambda x: (levels[x.gid], x.gid)):
            cands = _capable(task.engines, g.capability)
            chosen, retries = None, 0
            for eng in cands:
                fails = sum(n for e_, n in fail_map.get(g.gid, [])
                            if e_ == eng.name)
                if fails:
                    retries += min(fails, task.max_retries)
                    ledger.append(
                        f"failure {g.gid} on {eng.name} x{fails}; "
                        f"reroute within retry cap "
                        f"{task.max_retries}")
                    if retries > task.max_retries:
                        retries = task.max_retries
                    continue
                chosen = eng
                break
            if chosen is None:
                return None, g.gid
            nodes.append(Node(
                g.gid, chosen.name, g.capability, tier_,
                float(chosen.tier_costs[tier_ - 1]),
                tuple(g.depends_on), tuple(g.parts),
                tuple(g.window), levels[g.gid],
                f"check {g.capability} end-state",
                "stop on goal reached / budget / retry cap",
                retries))
        return nodes, ""
    nodes, failed_gid = build(active, tier)
    if nodes is None:
        ledger.append(f"no fallback for {failed_gid}: abstain goal")
        # transitive dependents of failed also blocked
        dead = {failed_gid}
        changed = True
        while changed:
            changed = False
            for g in active:
                if g.gid not in dead and any(
                        d in dead for d in g.depends_on):
                    dead.add(g.gid); changed = True
        active = [g for g in active if g.gid not in dead]
        if not active:
            return Plan("ABSTAIN", (), tuple(ledger), 0.0,
                        "failure with no fallback", "abstain")
        nodes, failed_gid = build(active, tier)
        if nodes is None:
            return Plan("ABSTAIN", (), tuple(ledger), 0.0,
                        "failure with no fallback", "abstain")
    total = sum(n.cost for n in nodes)
    if total > task.budget:
        # degrade tier, then drop preference-only goals, else abstain
        if tier > 1:
            nodes2, _ = build(active, 1)
            if nodes2 and sum(n.cost for n in nodes2) <= task.budget:
                ledger.append("budget: de-escalated tier2->tier1")
                nodes, tier = nodes2, 1
                total = sum(n.cost for n in nodes)
        if total > task.budget:
            keep = [g for g in active if not g.preference_only]
            dropped = [g.gid for g in active if g.preference_only]
            if dropped and keep:
                nodes2, _ = build(keep, tier)
                if nodes2 and sum(n.cost for n in nodes2) <= task.budget:
                    ledger.append(f"budget: dropped preference "
                                  f"goals {dropped}")
                    nodes, active = nodes2, keep
                    total = sum(n.cost for n in nodes)
        if total > task.budget:
            return Plan("ABSTAIN", (), tuple(ledger), 0.0,
                        f"cannot fit budget {task.budget} "
                        f"(min cost {total}); abstain",
                        "abstain_budget")
    ensures(total <= task.budget, "budget never overrun")
    status = "PARTIAL" if blocked else "PLAN"
    ledger.append(f"total declared cost {total} budget {task.budget}")
    return Plan(status, tuple(nodes), tuple(ledger), float(total),
                "", "route")


def edit_plan(task, old_plan, changed_gids):
    """Local edit: recompute changed + dependents only.
    Unaffected nodes reused object-identical (hash-identical)."""
    dependents = set(changed_gids)
    changed = True
    goals = {g.gid: g for g in task.goals}
    while changed:
        changed = False
        for g in task.goals:
            if g.gid not in dependents and any(
                    d in dependents for d in g.depends_on):
                dependents.add(g.gid); changed = True
    new_plan = route_task(task)
    if new_plan.status in ("ABSTAIN", "STOP"):
        return new_plan, dependents, 0.0
    old_by = {n.gid: n for n in old_plan.nodes}
    merged = []
    for n in new_plan.nodes:
        if n.gid not in dependents and n.gid in old_by:
            merged.append(old_by[n.gid])  # untouched, hash-identical
        else:
            merged.append(n)
    recompute_cost = sum(n.cost for n in merged
                         if n.gid in dependents)
    ledger = new_plan.ledger + (
        f"local edit recomputed {sorted(dependents)}; "
        f"unaffected reused hash-identical",)
    return (Plan(new_plan.status, tuple(merged), ledger,
                 float(sum(n.cost for n in merged)), "",
                 "local_edit"),
            dependents, float(recompute_cost))


# ---- newborn adapter over real servants ----
@dataclass(frozen=True)
class NewbornPlan:
    status: str
    route: str
    reason: str = ""
    packet_hash: str = ""
    record_hash: str = ""
    state_hash: str = ""
    scope_parts: tuple = ()
    budget_scan: int = 0
    scanned: int = 0
    chunk_source: str = ""
    ledger: tuple = ()

    @property
    def plan_hash(self):
        return hashlib.sha256(json.dumps(
            [self.status, self.route, self.reason, self.packet_hash,
             self.record_hash, self.state_hash,
             list(self.scope_parts), self.budget_scan, self.scanned,
             self.chunk_source, list(self.ledger)],
            sort_keys=True).encode()).hexdigest()


def newborn_route(packet_or_unknown, record, library,
                  request="local", serving_parts=(),
                  local_scan_cap=64, full_scan_cap=4096):
    """request: local|full|practise|physics|camera_pan.
    Returns NewbornPlan; abstain is a plan status, not invention."""
    ledger = []
    if isinstance(packet_or_unknown, Unknown):
        return NewbornPlan("ABSTAIN", "abstain",
                           packet_or_unknown.reason,
                           ledger=("packet Unknown: no compute",))
    requires(isinstance(packet_or_unknown, PurposePacket),
             "packet or Unknown")
    pkt = packet_or_unknown
    # packet supplied = owner-confirmed meaning exists; dance/sit
    # abstain only when packet-less (Unknown above), per verifier
    if request in ("physics", "camera_pan"):
        return NewbornPlan(
            "ABSTAIN", "owner_ruling",
            f"no {request} servant exists; must not fake it",
            packet_hash=pkt.packet_hash,
            ledger=(f"{request} conflict -> owner ruling",))
    if float(np.linalg.norm(pkt.target_disp)) > SAFE_WARP_PX:
        return NewbornPlan(
            "ABSTAIN", "owner_ruling",
            "target beyond safe warp 24px; sequence needs "
            "owner-confirmed packets, never scale chunk",
            packet_hash=pkt.packet_hash)
    if record is not None:
        requires(isinstance(record, Record), "record or None")
        sem = record.slots["semantic"]
        if isinstance(sem, Unknown) or \
                sem.get("packet_hash") != pkt.packet_hash:
            return NewbornPlan(
                "ABSTAIN", "abstain",
                "packet/record hash mismatch: notebook and "
                "packet must agree",
                packet_hash=pkt.packet_hash,
                record_hash=record.record_hash)
        cons = consistency(record)
        if cons["verdict"] == "inconsistent":
            return NewbornPlan(
                "ABSTAIN", "abstain",
                f"inconsistent history {cons['field']}: "
                "never plan over shuffled material",
                packet_hash=pkt.packet_hash,
                record_hash=record.record_hash)
        state = observe(record)  # tracker only, no prediction
        state_hash = state.state_hash
        ledger.append("world tracker observe+consistency ok; "
                      "prediction not used")
    else:
        state_hash = ""
    if request == "practise":
        return NewbornPlan(
            "PLAN", "practise_schedule",
            "offline repeated-section schedule only; "
            "no movement claim",
            packet_hash=pkt.packet_hash,
            record_hash=record.record_hash if record else "",
            state_hash=state_hash,
            scope_parts=(pkt.lead_part,) + tuple(serving_parts),
            budget_scan=0, scanned=0,
            ledger=tuple(ledger + ["practise dose ledgered by "
                                   "caller; dream/review dropped"]))
    scope = (pkt.lead_part,) + tuple(serving_parts)
    # local first: scoped sub-library by timing pre-filter
    scoped = [c for c in library
              if c.path.shape[0] == pkt.timing_steps
              and c.max_disp <= SAFE_WARP_PX][:local_scan_cap]
    got = choose_chunk(pkt, scoped) if scoped else Unknown("empty")
    scanned = len(scoped)
    route = "local_chunk"
    if isinstance(got, Unknown) and request in ("local", "full"):
        wider = [c for c in library
                 if c.path.shape[0] == pkt.timing_steps
                 and c.max_disp <= SAFE_WARP_PX][:full_scan_cap]
        if len(wider) > len(scoped):
            ledger.append("local found none; widen once declared, "
                          "tolerance never relaxed")
            got = choose_chunk(pkt, wider)
            scanned = len(wider)
            route = "full_chunk"
    if isinstance(got, Unknown):
        return NewbornPlan(
            "ABSTAIN", "abstain", got.reason,
            packet_hash=pkt.packet_hash,
            record_hash=record.record_hash if record else "",
            state_hash=state_hash, scope_parts=scope,
            budget_scan=full_scan_cap, scanned=scanned,
            ledger=tuple(ledger))
    ledger.append(f"chunk supplies direction: {got.source_loop}")
    return NewbornPlan(
        "PLAN", route, "", packet_hash=pkt.packet_hash,
        record_hash=record.record_hash if record else "",
        state_hash=state_hash, scope_parts=scope,
        budget_scan=(local_scan_cap if route == "local_chunk"
                     else full_scan_cap),
        scanned=scanned, chunk_source=got.source_loop,
        ledger=tuple(ledger))
