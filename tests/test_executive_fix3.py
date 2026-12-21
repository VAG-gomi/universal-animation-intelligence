"""Fix3 builder dev matrix (researcher section 6, synthetic shapes
built from protocol v3 B2/B3/B5 semantics; no burned instance,
no sealed material).  Expected status/executed/blocked/ledger
stated per shape before running.  Choosing only."""
import copy, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.newborn.executive_json import (LEDGER_REASONS, Solver,
                                        connection_result)


def G(gid, cap="move", mandatory=True, deps=(), parts=None,
      window=(0, 100), packet="supplied_valid"):
    return {"goal_id": gid, "capability": cap, "mandatory": mandatory,
            "deps": list(deps), "parts": parts or [gid],
            "window": list(window), "packet_status": packet}


def E(eid, caps=("move",), cls=None, prices=(10, 20, 40),
      dur=(2, 2, 2), capacity=2, forbidden=None):
    return {"engine_id": eid, "capabilities": list(caps),
            "engine_class": cls or eid, "forbidden_class": forbidden,
            "tier_prices": list(prices), "tier_durations": list(dur),
            "capacity": capacity}


def T(goals, engines, **kw):
    task = {"goals": goals, "engines": engines, "constraints": [],
            "state_slots": [], "goal_slot_deps": {},
            "budget_cost": 10000, "step_cap": 50, "retry_cap": 6,
            "all_or_nothing": False, "user_stop": False}
    task.update(kw)
    return task


class Stub:
    """Scripted outcomes keyed (goal, engine, verifier); PASS else."""
    def __init__(self, script=None):
        self.script = {k: list(v) for k, v in (script or {}).items()}
        self.attempts = []

    def __call__(self, att):
        key = (att["goal_id"], att["engine_id"],
               bool(att.get("verifier")))
        self.attempts.append(att)
        seq = self.script.get(key)
        outcome = seq.pop(0) if seq else "PASS"
        return {"outcome": outcome}

    def pair_counts(self):
        out = {}
        for a in self.attempts:
            k = (a["goal_id"], a["engine_id"], bool(a.get("verifier")))
            out[k] = out.get(k, 0) + 1
        return out


def run(task, script=None):
    stub = Stub(script)
    return Solver(task).solve(stub), stub


def executed(res):
    return {n["goal_id"] for n in res["nodes"]
            if n.get("kind", "main") == "main"}


def blocked(res):
    return {x["goal_id"]: x["reason"]
            for x in res["ledger"]["blocked_goals"]}


def dropped(res):
    return {x["goal_id"]: x["reason"]
            for x in res["ledger"]["dropped_goals"]}


def unknown(res):
    return {x["slot_id"]: x for x in res["ledger"]["unknown_slots"]}


class LedgerShape(unittest.TestCase):
    def assert_ledger_shape(self, task, res):
        led = res["ledger"]
        self.assertEqual(set(led), {
            "kept_constraint_ids", "conflicts", "unknown_slots",
            "blocked_goals", "dropped_goals", "total_traced_cost"})
        mand = {g["goal_id"] for g in task["goals"] if g["mandatory"]}
        pref = {g["goal_id"] for g in task["goals"]
                if not g["mandatory"]}
        self.assertEqual(set(blocked(res)), mand - executed(res))
        self.assertEqual(set(dropped(res)), pref - executed(res))
        for reason in list(blocked(res).values()) + \
                list(dropped(res).values()):
            self.assertIn(reason, LEDGER_REASONS)
        # B3: exactly one entry per declared UNKNOWN slot
        declared = {}
        for s in task.get("state_slots", []):
            if s["status"] == "UNKNOWN":
                declared.setdefault(s["slot_id"], s)
        self.assertEqual(set(unknown(res)), set(declared))
        for sid, entry in unknown(res).items():
            self.assertEqual(entry["provenance"],
                             declared[sid]["provenance"])
            self.assertEqual(len(entry["blocked_goal_ids"]),
                             len(set(entry["blocked_goal_ids"])))


class TestRecovery(LedgerShape):
    def test_transient_every_candidate_second_pass(self):
        task = T([G("A"), G("B")], [E("e1"), E("e2")])
        res, stub = run(task, {("A", "e1", False): ["ENGINE_FAIL"],
                               ("A", "e2", False): ["ENGINE_FAIL"]})
        self.assertEqual(res["status"], "PLAN")
        self.assertEqual(executed(res), {"A", "B"})
        self.assertTrue(all(v <= 2 for v in stub.pair_counts().values()))
        self.assert_ledger_shape(task, res)

    def test_persistent_blocks_independent_proceeds(self):
        task = T([G("A"), G("B", deps=["A"]), G("C")],
                 [E("e1"), E("e2")])
        fail = ["ENGINE_FAIL", "ENGINE_FAIL"]
        res, stub = run(task, {("A", "e1", False): fail,
                               ("A", "e2", False): list(fail)})
        self.assertEqual(res["status"], "PARTIAL")
        self.assertEqual(executed(res), {"C"})
        self.assertEqual(blocked(res)["A"],
                         "engine_failure_no_fallback")
        self.assertEqual(blocked(res)["B"], "dependency_blocked")
        self.assertEqual(stub.pair_counts()[("A", "e1", False)], 2)
        self.assertEqual(stub.pair_counts()[("A", "e2", False)], 2)
        self.assert_ledger_shape(task, res)

    def test_sole_transient_and_mismatch_never_retried(self):
        task = T([G("A")], [E("e1")])
        res, _ = run(task, {("A", "e1", False): ["ENGINE_FAIL"]})
        self.assertEqual((res["status"], executed(res)),
                         ("PLAN", {"A"}))
        task = T([G("A")], [E("e1"), E("e2")])
        res, stub = run(task, {("A", "e1", False):
                               ["CAPABILITY_MISMATCH"]})
        self.assertEqual(executed(res), {"A"})
        self.assertEqual(stub.pair_counts()[("A", "e1", False)], 1)
        res, stub = run(task, {
            ("A", "e1", False): ["CAPABILITY_MISMATCH"],
            ("A", "e2", False): ["CAPABILITY_MISMATCH"]})
        self.assertEqual(res["status"], "ABSTAIN")
        self.assertTrue(all(v == 1 for v in stub.pair_counts().values()))

    def test_sole_candidate_escalates_to_tier3(self):
        # UNDERTIERED attempts are not ENGINE_FAILs: pair cap
        # must not stop tier1->2->3 escalation on a sole engine
        task = T([G("A")], [E("e1")])
        res, stub = run(task, {("A", "e1", False):
                               ["UNDERTIERED", "UNDERTIERED"]})
        self.assertEqual(res["status"], "PLAN")
        self.assertEqual([a["tier"] for a in stub.attempts],
                         [1, 2, 3])
        # no attempt after a pair's second ENGINE_FAIL, even
        # with escalation between the failures
        task = T([G("A"), G("B")], [E("e1")])
        res, stub = run(task, {("A", "e1", False):
                               ["ENGINE_FAIL", "UNDERTIERED",
                                "ENGINE_FAIL", "PASS"]})
        a_attempts = [a for a in stub.attempts if a["goal_id"] == "A"]
        self.assertEqual(len(a_attempts), 3)
        self.assertEqual(executed(res), {"B"})

    def test_retry_cap_bounds_second_pass(self):
        task = T([G("A"), G("B")], [E("e1"), E("e2")], retry_cap=3)
        fail = ["ENGINE_FAIL"] * 4
        res, stub = run(task, {("A", "e1", False): list(fail),
                               ("A", "e2", False): list(fail)})
        a_attempts = [a for a in stub.attempts if a["goal_id"] == "A"]
        self.assertEqual(len(a_attempts), 3)
        self.assertEqual(executed(res), {"B"})
        self.assertEqual(res["status"], "PARTIAL")

    def test_attempt_reserve_protects_later_goals(self):
        # step_cap 4: A's retries must not starve B and C
        task = T([G("A"), G("B"), G("C")], [E("e1"), E("e2")],
                 step_cap=4)
        fail = ["ENGINE_FAIL"] * 4
        res, stub = run(task, {("A", "e1", False): list(fail),
                               ("A", "e2", False): list(fail)})
        self.assertEqual(executed(res), {"B", "C"})
        self.assertEqual(len(stub.attempts), 4)
        self.assertEqual(res["status"], "PARTIAL")

    def test_cost_reserve_and_bounded_probe_spend(self):
        task = T([G("A"), G("B")], [E("e1"), E("e2")],
                 budget_cost=25)
        fail = ["ENGINE_FAIL"] * 4
        res, stub = run(task, {("A", "e1", False): list(fail),
                               ("A", "e2", False): list(fail)})
        self.assertEqual(executed(res), {"B"})
        self.assertLessEqual(res["ledger"]["total_traced_cost"], 25)

    def test_degrade_before_budget_block(self):
        # signal (irrelevant UNKNOWN) raises start tier; tight
        # budget must degrade to tier 1, not block
        task = T([G("A"), G("B")],
                 [E("e1", prices=(10, 100, 200))], budget_cost=35,
                 state_slots=[{"slot_id": "s", "status": "UNKNOWN",
                               "provenance": "p"}])
        res, stub = run(task)
        self.assertEqual(res["status"], "PLAN")
        self.assertEqual(executed(res), {"A", "B"})
        self.assertTrue(any(t["type"] == "budget_degrade"
                            for t in res["trace"]))
        self.assertEqual(unknown(res)["s"]["blocked_goal_ids"], [])
        self.assert_ledger_shape(task, res)

    def test_cheaper_candidate_at_proven_tier(self):
        task = T([G("A"), G("B")],
                 [E("e1", prices=(10, 100, 200)),
                  E("e2", prices=(11, 12, 24))], budget_cost=30)
        res, _ = run(task, {("A", "e1", False): ["UNDERTIERED"]})
        self.assertEqual(res["status"], "PLAN")
        node_a = [n for n in res["nodes"] if n["goal_id"] == "A"][0]
        self.assertEqual((node_a["engine_id"], node_a["tier"]),
                         ("e2", 2))

    def test_budget_block_truthful_reason(self):
        task = T([G("A"), G("B")], [E("e1")], budget_cost=15)
        res, _ = run(task)
        self.assertEqual(res["status"], "PARTIAL")
        self.assertEqual(len(executed(res)), 1)
        self.assertIn("budget", blocked(res).values())

    def test_deescalation_trace_and_easy_tier1(self):
        task = T([G("A"), G("B")], [E("e1")],
                 state_slots=[{"slot_id": "s", "status": "UNKNOWN",
                               "provenance": "p"}])
        res, stub = run(task)
        tiers = [a["tier"] for a in stub.attempts]
        self.assertEqual(tiers, [2, 1])
        task = T([G("A"), G("B")], [E("e1")])
        res, stub = run(task)
        self.assertEqual([a["tier"] for a in stub.attempts], [1, 1])


class TestVerifier(LedgerShape):
    def _task(self):
        cons = [{"constraint_id": "cv", "priority_class": "user",
                 "predicate": {"type": "verifier_required",
                               "goal_id": "A"}}]
        return T([G("A"), G("B", deps=["A"]), G("C")],
                 [E("e1"), E("v1", caps=("measure",)),
                  E("v2", caps=("measure",), prices=(11, 22, 44))],
                 constraints=cons)

    def test_verifier_transient_multi_candidate(self):
        task = self._task()
        res, stub = run(task, {("A", "v1", True): ["ENGINE_FAIL"],
                               ("A", "v2", True): ["ENGINE_FAIL"]})
        self.assertEqual(res["status"], "PLAN")
        self.assertEqual(executed(res), {"A", "B", "C"})
        self.assertTrue(any(n.get("kind") == "verifier"
                            for n in res["nodes"]))
        self.assertTrue(all(v <= 2 for v in stub.pair_counts().values()))
        self.assert_ledger_shape(task, res)

    def test_verifier_persistent_withdraws_branch_only(self):
        task = self._task()
        fail = ["ENGINE_FAIL", "ENGINE_FAIL"]
        res, _ = run(task, {("A", "v1", True): list(fail),
                            ("A", "v2", True): list(fail)})
        self.assertEqual(res["status"], "PARTIAL")
        self.assertEqual(executed(res), {"C"})
        self.assertEqual(blocked(res)["A"],
                         "engine_failure_no_fallback")
        self.assertEqual(blocked(res)["B"], "dependency_blocked")
        self.assert_ledger_shape(task, res)

    def test_verifier_undertiered_reroutes(self):
        task = self._task()
        res, _ = run(task, {("A", "v1", True): ["UNDERTIERED"]})
        self.assertEqual(res["status"], "PLAN")
        vnode = [n for n in res["nodes"]
                 if n.get("kind") == "verifier"][0]
        self.assertEqual(vnode["engine_id"], "v2")


class TestStatusAndRecall(LedgerShape):
    def test_all_or_nothing_and_all_blocked_abstain(self):
        task = T([G("A", packet="absent"), G("B"),
                  G("P", mandatory=False)], [E("e1")],
                 all_or_nothing=True)
        res, stub = run(task)
        self.assertEqual(res["status"], "ABSTAIN")
        self.assertEqual(stub.attempts, [])
        self.assertEqual(blocked(res), {"A": "packet_absent",
                                        "B": "dependency_blocked"})
        self.assertEqual(dropped(res), {"P": "dependency_blocked"})
        self.assert_ledger_shape(task, res)

    def test_equal_conflict_abstain_winner_null(self):
        cons = [
            {"constraint_id": "c1", "priority_class": "user",
             "predicate": {"type": "engine_class_forbidden",
                           "engine_class": "x"}},
            {"constraint_id": "c2", "priority_class": "user",
             "predicate": {"type": "engine_class_forbidden",
                           "engine_class": "y"}}]
        task = T([G("A")], [E("e1", cls="x"), E("e2", cls="y")],
                 constraints=cons)
        res, stub = run(task)
        self.assertEqual(res["status"], "ABSTAIN")
        self.assertEqual(stub.attempts, [])
        self.assertIn({"winner_id": None, "loser_ids": ["c1", "c2"]},
                      res["ledger"]["conflicts"])
        self.assertEqual(blocked(res), {"A": "conflict_equal"})

    def test_recall_guards_never_execute(self):
        cons = [{"constraint_id": "ch", "priority_class": "user",
                 "predicate": {"type": "engine_class_required",
                               "engine_class": "paint",
                               "goal_id": "H"}}]
        task = T([G("A", packet="absent"), G("I", packet="invalid"),
                  G("U"), G("H"), G("F", cap="fly"),
                  G("M", cap="swim"), G("C")],
                 [E("e1"), E("ef", caps=("fly",),
                             forbidden="paint")],
                 constraints=cons,
                 state_slots=[{"slot_id": "s", "status": "UNKNOWN",
                               "provenance": "prov"}],
                 goal_slot_deps={"U": ["s"]})
        res, stub = run(task)
        self.assertEqual(res["status"], "PARTIAL")
        self.assertEqual(executed(res), {"C"})
        self.assertEqual(blocked(res), {
            "A": "packet_absent", "I": "packet_invalid",
            "U": "unknown_slot", "H": "conflict_hard_law",
            "F": "forbidden_only", "M": "missing_capability"})
        self.assertEqual({a["goal_id"] for a in stub.attempts}, {"C"})
        self.assert_ledger_shape(task, res)

    def test_user_stop(self):
        task = T([G("A"), G("P", mandatory=False)], [E("e1")],
                 user_stop=True,
                 state_slots=[{"slot_id": "s", "status": "UNKNOWN",
                               "provenance": "p"}],
                 goal_slot_deps={"A": ["s"]})
        res, stub = run(task)
        self.assertEqual(res["status"], "STOP")
        self.assertEqual(stub.attempts, [])
        self.assertEqual(blocked(res), {"A": "user_stop"})
        self.assertEqual(dropped(res), {"P": "user_stop"})
        self.assertEqual(unknown(res)["s"]["blocked_goal_ids"], ["A"])
        self.assert_ledger_shape(task, res)

    def test_required_preference_failure_reason_ledgered(self):
        task = T([G("P", mandatory=False), G("A", deps=["P"]),
                  G("C")], [E("e1")])
        res, _ = run(task, {("P", "e1", False):
                            ["ENGINE_FAIL", "ENGINE_FAIL"]})
        self.assertEqual(executed(res), {"C"})
        self.assertEqual(dropped(res),
                         {"P": "engine_failure_no_fallback"})
        self.assertEqual(blocked(res), {"A": "dependency_blocked"})
        self.assert_ledger_shape(task, res)

    def test_optional_never_starves_verifier(self):
        cons = [{"constraint_id": "cv", "priority_class": "user",
                 "predicate": {"type": "verifier_required",
                               "goal_id": "A"}}]
        engines = [E("e1"), E("v1", caps=("measure",))]
        task = T([G("A"), G("P", mandatory=False)], engines,
                 constraints=cons, budget_cost=25)
        res, _ = run(task)
        self.assertEqual((res["status"], executed(res)),
                         ("PLAN", {"A"}))
        self.assertEqual(dropped(res), {"P": "budget"})
        task = T([G("A"), G("P", mandatory=False)], engines,
                 constraints=cons, step_cap=2)
        res, stub = run(task)
        self.assertEqual((res["status"], executed(res)),
                         ("PLAN", {"A"}))
        self.assertEqual(len(stub.attempts), 2)

    def test_preference_dependency_of_mandatory_ledgered(self):
        task = T([G("P", mandatory=False, packet="absent"),
                  G("A", deps=["P"]), G("C")], [E("e1")])
        res, _ = run(task)
        self.assertEqual(executed(res), {"C"})
        self.assertEqual(dropped(res), {"P": "packet_absent"})
        self.assertEqual(blocked(res), {"A": "dependency_blocked"})
        self.assert_ledger_shape(task, res)


class TestUnknownLedger(LedgerShape):
    def slot(self, sid, prov=None, status="UNKNOWN"):
        return {"slot_id": sid, "status": status,
                "provenance": prov if prov is not None else "p-" + sid}

    def test_b3_worked_example(self):
        task = T([G("A"), G("B", deps=["A"]), G("C")], [E("e1")],
                 state_slots=[self.slot("s1"), self.slot("s2")],
                 goal_slot_deps={"A": ["s1"]})
        res, _ = run(task)
        self.assertEqual(res["status"], "PARTIAL")
        self.assertEqual(executed(res), {"C"})
        self.assertEqual(unknown(res)["s1"]["blocked_goal_ids"],
                         ["A", "B"])
        self.assertEqual(unknown(res)["s2"]["blocked_goal_ids"], [])
        self.assert_ledger_shape(task, res)

    def test_overlap_packet_and_unknown(self):
        task = T([G("A", packet="absent"), G("B", deps=["A"]),
                  G("C")], [E("e1")],
                 state_slots=[self.slot("s1")],
                 goal_slot_deps={"A": ["s1"]})
        res, _ = run(task)
        self.assertEqual(unknown(res)["s1"]["blocked_goal_ids"],
                         ["A", "B"])
        self.assertIn(blocked(res)["A"],
                      ("packet_absent", "unknown_slot"))
        self.assertEqual(executed(res), {"C"})
        self.assert_ledger_shape(task, res)

    def test_two_slots_one_goal_both_list_closure(self):
        task = T([G("A"), G("B", deps=["A"]), G("C")], [E("e1")],
                 state_slots=[self.slot("s1"), self.slot("s2")],
                 goal_slot_deps={"A": ["s1", "s2"]})
        res, _ = run(task)
        for sid in ("s1", "s2"):
            self.assertEqual(unknown(res)[sid]["blocked_goal_ids"],
                             ["A", "B"])
        self.assert_ledger_shape(task, res)

    def test_unknown_through_preference_to_mandatory(self):
        task = T([G("P", mandatory=False), G("A", deps=["P"]),
                  G("C")], [E("e1")],
                 state_slots=[self.slot("s1")],
                 goal_slot_deps={"P": ["s1"]})
        res, _ = run(task)
        self.assertEqual(unknown(res)["s1"]["blocked_goal_ids"],
                         ["A", "P"])
        self.assertEqual(dropped(res), {"P": "unknown_slot"})
        self.assertEqual(blocked(res), {"A": "unknown_slot"})
        self.assertEqual(executed(res), {"C"})
        self.assert_ledger_shape(task, res)

    def test_unknown_blocks_only_preference(self):
        task = T([G("A"), G("P", mandatory=False)], [E("e1")],
                 state_slots=[self.slot("s1")],
                 goal_slot_deps={"P": ["s1"]})
        res, _ = run(task)
        self.assertEqual(res["status"], "PLAN")
        self.assertEqual(unknown(res)["s1"]["blocked_goal_ids"], ["P"])
        self.assertEqual(dropped(res), {"P": "unknown_slot"})
        self.assert_ledger_shape(task, res)

    def test_undeclared_duplicate_and_zero_unknown(self):
        # referenced-but-undeclared: B3 pool is declared slots
        # only, so no entry; goal is not UNKNOWN-blocked
        task = T([G("A")], [E("e1")], goal_slot_deps={"A": ["ghost"]})
        res, _ = run(task)
        self.assertEqual(res["ledger"]["unknown_slots"], [])
        self.assertEqual(executed(res), {"A"})
        # duplicate declaration collapses to exactly one entry
        task = T([G("A"), G("C")], [E("e1")],
                 state_slots=[self.slot("s1", "first"),
                              self.slot("s1", "second")],
                 goal_slot_deps={"A": ["s1"]})
        res, _ = run(task)
        self.assertEqual(len(res["ledger"]["unknown_slots"]), 1)
        self.assertEqual(unknown(res)["s1"]["provenance"], "first")
        # zero UNKNOWN: present and empty; known slot: no entry
        task = T([G("A")], [E("e1")],
                 state_slots=[self.slot("s1", status="known")])
        res, _ = run(task)
        self.assertEqual(res["ledger"]["unknown_slots"], [])
        self.assert_ledger_shape(task, res)

    def test_unknown_blocks_all_abstain(self):
        task = T([G("A"), G("B", deps=["A"])], [E("e1")],
                 state_slots=[self.slot("s1")],
                 goal_slot_deps={"A": ["s1"]})
        res, stub = run(task)
        self.assertEqual(res["status"], "ABSTAIN")
        self.assertEqual(stub.attempts, [])
        self.assertEqual(unknown(res)["s1"]["blocked_goal_ids"],
                         ["A", "B"])
        self.assert_ledger_shape(task, res)


class TestInvarianceAndF3(LedgerShape):
    def _shape(self):
        return T([G("A"), G("B", deps=["A"]), G("C"),
                  G("P", mandatory=False)],
                 [E("e1"), E("e2", prices=(11, 22, 44))],
                 state_slots=[{"slot_id": "s1", "status": "UNKNOWN",
                               "provenance": "p"}],
                 goal_slot_deps={"P": ["s1"]})

    def test_shuffle_and_rename_invariance(self):
        task = self._shape()
        script = {("A", "e1", False): ["ENGINE_FAIL"],
                  ("A", "e2", False): ["ENGINE_FAIL"]}
        res, _ = run(copy.deepcopy(task), script)
        # rename every id, shuffle every list
        ren = {"A": "g9", "B": "g7", "C": "g8", "P": "g6",
               "e1": "x2", "e2": "x1", "s1": "z1"}
        t2 = copy.deepcopy(task)
        for g in t2["goals"]:
            g["goal_id"] = ren[g["goal_id"]]
            g["deps"] = [ren[d] for d in g["deps"]]
            g["parts"] = [ren[p] if p in ren else p
                          for p in g["parts"]]
        for e in t2["engines"]:
            e["engine_class"] = ren[e["engine_id"]]
            e["engine_id"] = ren[e["engine_id"]]
        t2["state_slots"][0]["slot_id"] = "z1"
        t2["goal_slot_deps"] = {"g6": ["z1"]}
        t2["goals"] = list(reversed(t2["goals"]))
        t2["engines"] = list(reversed(t2["engines"]))
        script2 = {(ren[g], ren[e], v): list(s)
                   for (g, e, v), s in script.items()}
        res2, _ = run(t2, script2)
        self.assertEqual(res["status"], res2["status"])
        self.assertEqual({ren[g] for g in executed(res)},
                         executed(res2))
        self.assertEqual({ren[g]: r for g, r in blocked(res).items()},
                         blocked(res2))
        self.assertEqual({ren[g]: r for g, r in dropped(res).items()},
                         dropped(res2))
        self.assertEqual(
            [ren[g] for g in
             unknown(res)["s1"]["blocked_goal_ids"]],
            unknown(res2)["z1"]["blocked_goal_ids"])

    def test_f3_reuse_hash_identical(self):
        a, b_old = G("A"), G("B", window=(0, 50))
        b_new = G("B", window=(0, 60))
        prior_node = {"goal_id": "A", "engine_id": "e1", "tier": 1,
                      "start": 0, "end": 2, "kind": "main",
                      "hash": "priorhash"}
        task = T([copy.deepcopy(a), b_new], [E("e1")],
                 edit={"prior_goals": [a, b_old],
                       "prior_engines": [E("e1")],
                       "prior_constraints": [],
                       "prior_plan": [prior_node]})
        res, stub = run(task)
        self.assertEqual(res["status"], "PLAN")
        node_a = [n for n in res["nodes"] if n["goal_id"] == "A"][0]
        self.assertEqual(node_a, prior_node)
        self.assertIn("A", res["reused"])
        self.assertIn("B", res["recomputed"])
        self.assertEqual({x["goal_id"] for x in stub.attempts}, {"B"})

    @unittest.expectedFailure
    def test_assignment_aware_feasibility_bound(self):
        # Researcher direction 5, NOT in fix3 task scope: cheapest
        # candidate (e1, capacity 1) cannot schedule A+B in the
        # window, alternative assignment (B on e2) can.  Current
        # feasibility is cheapest-assignment only, so the
        # constraint is dropped.  Recorded as a bound, not hidden.
        cons = [{"constraint_id": "cw", "priority_class": "user",
                 "predicate": {"type": "window_must_be_within",
                               "goal_id": "A", "window": [0, 4]}}]
        task = T([G("A", window=(0, 4)), G("B", window=(0, 4))],
                 [E("e1", dur=(4, 4, 4), capacity=1),
                  E("e2", prices=(11, 22, 44), dur=(4, 4, 4),
                    capacity=1)],
                 constraints=cons)
        res, _ = run(task)
        self.assertEqual(res["ledger"]["kept_constraint_ids"], ["cw"])


class TestConnection(unittest.TestCase):
    def test_b5_fourteen_kinds(self):
        cases = [
            ({"packet_hash": "h1", "record_hash": "h2",
              "purpose_word": "reach"}, "abstain", {}),
            ({"history": [{"event": "a", "t": 2},
                          {"event": "b", "t": 1}],
              "purpose_word": "reach"}, "abstain", {}),
            ({"purpose_word": "reach", "visual_slot": "v1",
              "pair_id": "p"}, "plan", {}),
            ({"edit_part": "arm", "serving_parts": ["arm"],
              "out_of_scope_hashes": {"leg": "lh"}}, "plan",
             {"scope_parts": ["arm"],
              "unchanged_hashes": {"leg": "lh"}}),
            ({"purpose_word": "reach", "scope": "arm",
              "chunks_in_scope": 0, "end_tolerance": 1}, "unknown",
             {"widened_once": True, "tolerance_relaxed": False}),
            ({"request": "warp", "magnitude": 999,
              "safe_limit": 24}, "owner_ruling", {}),
            ({"request": "camera_pan", "degrees": 30},
             "owner_ruling", {}),
            ({"request": "physics_simulation"}, "owner_ruling", {}),
            ({"purpose_word": "bow", "route": "practise",
              "sections": 3}, "schedule_only",
             {"online_generation": False}),
            ({"purpose_word": "dance", "packet_status": "absent"},
             "abstain", {}),
            ({"purpose_word": "sit",
              "packet_status": "supplied_valid",
              "packet_hash": "h"}, "plan", {}),
            ({"purpose_word": "bow",
              "packet_status": "supplied_valid"}, "schedule_only",
             {"practise_only": True}),
            ({"purpose_word": "hello", "packet_source": "owner"},
             "plan", {"packet_source": "owner",
                      "silent_dictionary_merge": False}),
            ({"purpose_word": "reach", "prior_ledger_entries": 2,
              "request_hash": "r", "record_hash": "r"}, "plan",
             {"ledger_entries": 3, "hashes_recorded": True}),
        ]
        for case, action, fields in cases:
            out = connection_result(case)
            self.assertEqual(out["action"], action, case)
            for k, v in fields.items():
                self.assertEqual(out[k], v, case)
                self.assertIs(type(out[k]), type(v), case)

    def test_visual_swap_route_identical(self):
        a = connection_result({"purpose_word": "reach",
                               "visual_slot": "one", "pair_id": "p"})
        b = connection_result({"purpose_word": "reach",
                               "visual_slot": "two", "pair_id": "p"})
        self.assertEqual(a["route"], b["route"])
        self.assertIsInstance(a["route"], str)


if __name__ == "__main__":
    unittest.main()
