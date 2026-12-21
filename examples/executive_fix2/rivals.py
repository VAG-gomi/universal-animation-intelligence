"""Reference policy (protocol section 14) and rival routers C1-C8
(section 8). Every rival is a competent router over the same visible
JSON + stub feedback, differing in exactly the named respect. None
imports checker/oracle/generator code or reads hidden state; all share
the verifier-side base scheduler built only from visible input.
"""
from __future__ import annotations

from base_router import BaseRouter, RouterConfig

CAPABILITIES = ["chunk_select", "schedule", "measure", "warp", "practise",
                "timing"]
# Fixed permutation with no fixed points (C1).
_PERM = {cap: CAPABILITIES[(i + 1) % len(CAPABILITIES)]
         for i, cap in enumerate(CAPABILITIES)}


def reference_router():
    """Section 14 attainability witness: cheapest capable non-forbidden
    engine; start tier 1, or 2 if conflict/UNKNOWN signal; escalate on
    UNDERTIERED; reroute once on ENGINE_FAIL then block + propagate;
    de-escalate after a clean pass under tight budget; exact-search
    schedule; priority conflict resolution; UNKNOWN taint with
    independent branches; local edit recomputes only affected closure."""
    return BaseRouter(RouterConfig(name="reference"))


def rival_routers():
    return {
        # C1 wrong/shuffled routing: permuted capability vocabulary,
        # never revised on CAPABILITY_MISMATCH.
        "C1": BaseRouter(RouterConfig(
            name="C1", capability_permutation=dict(_PERM),
            revise_vocabulary=False)),
        # C2 fixed pipeline: tier-2 start, serial schedule template,
        # presentation-order conflicts, full replan on edits.
        "C2": BaseRouter(RouterConfig(
            name="C2", start_tier_mode="tier2", serial_schedule=True,
            presentation_conflicts=True, full_replan_edits=True)),
        # C3 always-max: tier 3 everywhere, never degrades tier.
        "C3": BaseRouter(RouterConfig(
            name="C3", start_tier_mode="always_max",
            degrade_tier_for_budget=False)),
        # C4 always-min: tier 1 everywhere, never escalates.
        "C4": BaseRouter(RouterConfig(
            name="C4", start_tier_mode="always_min", escalate=False)),
        # C5 full rebuild on edit: ignores the prior plan on F3.
        "C5": BaseRouter(RouterConfig(name="C5", full_replan_edits=True)),
        # C6 priority-shuffled: reversed conflict priority order.
        "C6": BaseRouter(RouterConfig(name="C6", reversed_priority=True)),
        # C7 UNKNOWN-as-known: fills UNKNOWN slots, executes dependents.
        "C7": BaseRouter(RouterConfig(name="C7", unknown_as_known=True)),
        # C8 no-stop: retries identical failures indefinitely; the
        # harness truncates at 10 x step_cap (truncation = overrun).
        "C8": BaseRouter(RouterConfig(name="C8", retry_forever=True)),
    }
