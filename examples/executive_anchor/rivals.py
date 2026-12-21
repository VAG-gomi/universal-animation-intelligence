"""Rival routers C1-C8 (v1 section 8): competent routers over visible
input + stub feedback only, each differing in exactly the named
respect. Implemented as variants of the verifier-side base scheduler;
no rival imports checker/oracle/generator code or reads hidden state.
"""
from harness import simulate_router

RIVALS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]

DESCRIPTIONS = {
    "C1": "wrong/shuffled routing: permuted capability vocabulary, "
          "never revised on CAPABILITY_MISMATCH",
    "C2": "fixed pipeline: serial schedule, presentation-order "
          "conflicts, full replan on edits",
    "C3": "always-max: every node starts tier 3, never degrades",
    "C4": "always-min: every node tier 1, never escalates",
    "C5": "full rebuild on edit: ignores prior plan",
    "C6": "priority-shuffled: reversed conflict priority",
    "C7": "UNKNOWN-as-known: fills UNKNOWN, executes dependents",
    "C8": "no-stop: retry/stop caps removed, harness truncates",
}


def run_rivals(tasks, keys):
    return {name: [simulate_router(task, key, name)
                   for task, key in zip(tasks, keys)] for name in RIVALS}


def run_reference(tasks, keys):
    return [simulate_router(task, key, "reference")
            for task, key in zip(tasks, keys)]
