import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.newborn.contracts import Unknown
from uai.newborn.executive import (Constraint, Engine, Goal, Task,
                                   edit_plan, newborn_route,
                                   route_task)

E = (Engine("a", frozenset({"wave"})),
     Engine("b", frozenset({"walk"})),
     Engine("c", frozenset({"wave", "walk"}), (1.5, 3.0, 6.0)))


class TestExecutive(unittest.TestCase):
    def test_route_capability_and_deps(self):
        p = route_task(Task((Goal("g1", "wave"),
                             Goal("g2", "walk",
                                  depends_on=("g1",))), E))
        self.assertEqual(p.status, "PLAN")
        self.assertLess(p.nodes[0].level, p.nodes[1].level)

    def test_dance_abstain_independent_proceeds(self):
        p = route_task(Task((Goal("g1", "wave", word="dance",
                                  packet_supplied=False),
                             Goal("g2", "walk")), E))
        self.assertEqual(p.status, "PARTIAL")
        self.assertEqual([n.gid for n in p.nodes], ["g2"])

    def test_unknown_taint(self):
        p = route_task(Task((Goal("g1", "wave",
                                  unknown_deps=("facing",)),
                             Goal("g2", "walk",
                                  depends_on=("g1",))), E))
        self.assertEqual(p.status, "ABSTAIN")

    def test_conflict_priority_ledger(self):
        p = route_task(Task((Goal("g1", "wave"),), E,
                            (Constraint("hi", "mode", "A", "user"),
                             Constraint("lo", "mode", "B",
                                        "preference"))))
        self.assertTrue(any("winner hi=A" in x for x in p.ledger))
        self.assertTrue(any("loser lo=B" in x for x in p.ledger))

    def test_equal_conflict_abstains(self):
        p = route_task(Task((Goal("g1", "wave"),), E,
                            (Constraint("a", "mode", "A", "user"),
                             Constraint("b", "mode", "B", "user"))))
        self.assertEqual(p.status, "ABSTAIN")

    def test_stop_and_budget(self):
        self.assertEqual(route_task(Task((Goal("g1", "wave"),), E,
                                         user_stop=True)).status,
                         "STOP")
        self.assertEqual(route_task(Task((Goal("g1", "wave"),), E,
                                         budget=0.5)).status,
                         "ABSTAIN")

    def test_failure_fallback(self):
        p = route_task(Task((Goal("g1", "wave"),), E,
                            failures=(("g1", "a"),)))
        self.assertEqual(p.nodes[0].engine, "c")

    def test_local_edit_hash_identical(self):
        goals = tuple(Goal(f"g{i}", "wave" if i % 2 else "walk")
                      for i in range(5))
        t = Task(goals, E)
        old = route_task(t)
        edited, deps, recomp = edit_plan(t, old, ("g2",))
        for n in edited.nodes:
            if n.gid not in deps:
                self.assertIn(n, old.nodes)
        self.assertLess(recomp, old.total_cost)

    def test_no_fallback_transitive_dependents_no_crash(self):
        only = (Engine("only", frozenset({"wave"})),)
        goals = (Goal("g0", "wave"),
                 Goal("g1", "wave", depends_on=("g0",)),
                 Goal("g2", "wave", depends_on=("g1",)))
        p = route_task(Task(goals, only,
                            failures=(("g0", "only"),)))
        self.assertEqual(p.status, "ABSTAIN")

    def test_forbidden_and_newborn_unknown(self):
        p = route_task(Task((Goal("g1", "paint_pixels"),), E))
        self.assertEqual(p.status, "ABSTAIN")
        self.assertEqual(newborn_route(Unknown("dance"), None,
                                       []).status, "ABSTAIN")


if __name__ == "__main__":
    unittest.main()
