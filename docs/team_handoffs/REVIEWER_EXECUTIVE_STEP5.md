# REVIEWER — UAI Step 5 Executive

## Verdict: DOWNGRADE

The reported 240/240 is real arithmetic on the runner's own
implemented bars, but it is **not a verifier PASS** and does not
earn Step 6. Under the verifier text, missing C7/C8, a
builder-written grammar/checker (K9), and a post-scoring
checker fix with a re-derived seed (K1/K2 process) invalidate
the PASS label. The executive mechanism itself is not shown
useless — hence DOWNGRADE to a self-checked construction
demonstration, not FAIL of the router idea. One out-of-grammar
probe below crashes it, so even the general "valid plans"
claim is bounded to the exam grammar's shapes.

Short plain card:

> Choosing worked on easy, self-made tasks. Wrong routing was
> made to fail by construction. Several promised tests were
> never run. Not yet proven choosing; not acting; eye unspent.

Evidence read: protocol (sha 4547fc2f…), report
EXECUTIVE_STEP5.md, verifier (e6d0b8fb…), researcher
(b11aaf79…), executive.py (f426c7ce…), run.py (dcc19fe2…),
results.json (9e16171a…, freeze 498b6702…), test_executive.py
(9 tests). Hashes match the report. No code changed.

## Refutation attempts that succeeded

1. **Checker = builder (K9).** Grammar (`gen`), oracle,
   checker (`check`), controls (`transform_plan`), and bars
   all live in builder-written `run.py`; the docstring's
   "verifier != builder shape" is asserted, not established.
   Verifier §3 required an independent checker, seed drawn by
   owner/verifier, sealed instances, and a disclosed 60-task
   dev set. None is evidenced: the seed is a deterministic
   hash of protocol+code+runner that the builder computes.
   Freshness is therefore "instances not literally seen",
   not sealed/independent.
2. **First-run fix + seed re-derivation.** Disclosed honestly,
   and the substring bug diagnosis is plausible (winner and
   loser share one ledger line). But the fix changed the
   runner hash, which by construction redrew the exam
   instances, after first results were seen. Verifier K1/K2:
   rescore after seeing results / grammar change after freeze
   = new protocol + fresh exam, old result kept. No such
   ruling is recorded; rescoring the *same* instances with a
   corrected checker was available and not done. Seed-shopping
   is not evidenced, but the design permits it and the process
   bar was not met.
3. **C7/C8 missing; bars weakened vs verifier.** C7
   (UNKNOWN-as-known) and C8 (no-stop) are in protocol and
   verifier, absent from runner bars (report admits this).
   Verifier: C7 scoring equal invalidates F6; C8 is a required
   control. Also unmeasured: F2 makespan ≤1.25× oracle, F3
   invalidation recall/precision, F4 winner ≥38/40 with loser
   40/40 (runner bar is ≥36/40 total including 6 abstains;
   winner subset is only 34), F5 de-escalation and
   escalation-without-signal ≤10%, F6 taint recall, ledger
   UNKNOWN 40/40, termination 240/240, abstain
   precision/recall ≥95%, C5 full-rebuild baseline, paired
   control counts, invariance across F1–F6 (runner: first 120
   tasks = F1–F3 only). Protocol already dropped several
   verifier bars; runner drops more. "PASS on implemented
   bars" is the accurate label; Step 5 PASS is not.
4. **Grammar trivial / oracle aligned.** Every capability
   always has a primary + fallback engine; no missing
   capability, no forbidden engine/goal in the 240, windows
   always (0,15), deps are simple chains, conflicts are one
   key with two constraints, budgets (50/10) never bind,
   failures hit only g0's primary with a guaranteed fallback,
   UNKNOWN is one named dep or sit. Conflict "resolution"
   changes only a ledger string — probe: flipping priorities
   flips the winner line, plan nodes identical; constraints
   never constrain routing. F4 tests string formatting.
5. **Controls tautological.** Controls are transforms of the
   true plan, not independent routers. Wrong-route picks an
   engine lacking the capability, so the capability checker
   must fail it: C1's 16/240 is exactly the 6 F4-abstain +
   10 F6-stop tasks with no nodes to corrupt. Fixed-pipeline
   routes everything to `engines[0]`. Always-min fails exactly
   where `required_tier=2` was planted. Margins are guaranteed
   by construction, not measured against a plausible rival.
6. **Adaptivity circular.** `required_tier` (oracle) is set by
   the same signal the executive escalates on: multi-goal /
   conflict / failure / UNKNOWN ⇒ tier 2 required and tier 2
   chosen; single easy goal ⇒ tier 1 both. No hard single-goal
   needing tier 2 without the signal, no easy multi-goal where
   tier 1 suffices, no binding budget forcing a tradeoff.
   Easy median 1 (1 node × tier1) vs hard 6 (3 nodes × tier2)
   is mostly node count. Executive never reads
   `required_tier` (1 occurrence, the field definition) — the
   alignment is in the grammar design, which is the problem.
7. **Locality tautology.** F3 tasks are 5 independent goals;
   `edit_plan` is called with the *unchanged* task (no part,
   window, or constraint actually edited), internally calls
   `route_task` on the whole task (full rebuild), then reuses
   old node objects for unaffected goals. Hash-identity is
   guaranteed by object reuse; probe: all 5 node hashes
   identical, changed set {g2}, "recompute" 2.0/10.0 is
   accounting, not compute saved. Median ratio 0.20 = 1/5
   equal-cost goals. Invalidation precision/recall untested
   because nothing depends on anything.
8. **Invariance vacuous.** It compares sorted
   (gid, capability) pairs; capability is copied from the goal,
   so it is invariant even if engine/tier/cost change.
   Renaming is eng→zeta prefix with identical capability sets.
9. **Crash outside grammar (probe, no code change).** g0
   fails on its only engine, g1 depends on g0, g2 depends on
   g1: `route_task` raises `KeyError 'g1'` — fallback removal
   drops direct dependents only, transitive dependents then
   reference a missing level. A valid compositional task
   produces an exception, not PLAN/PARTIAL/ABSTAIN. The exam
   never has a no-fallback failure, so this hard-violation
   class (non-termination/abstain failure) was invisible.
   Generic dance-with-packet also PLANs while newborn_route
   abstains on the word regardless of packet — inconsistent
   with verifier "dance/sit abstain unless packet supplied".
10. **Newborn adapter: real servants, synthetic material,
    partial contract.** OBSERVED real calls: `choose_chunk`,
    `world.observe`, `world.consistency`, `Record` semantic
    hash check. But exam material is synthetic (`reach_up`
    packet, two hand-made chunks, record encoded from the
    same chunk) — no recorded library, no bow/wave/hello
    packet, inconsistent-history check required by protocol
    not in the 9 checks. Practise route returns a label only:
    no `train_arm`, no sections/dose/schedule (grep: no
    practise servant call). Observe's state is hashed and
    ledgered but its constraints/events/uncertainty never
    influence routing — tracker as gate decoration.
    Scope lead+serving is declared, not enforced on chunk
    other-part motion. Local scan is library-order truncation
    at 64, not part-locality.

## Refutation attempts that failed (credit kept)

- **Predict/visual quarantine: clean.** Grep of executive.py:
  imports only `consistency, observe` from world; `predict`
  and `visual` appear only in comments/ledger text; the only
  slot read is `record.slots["semantic"]`. Visual-swap check
  passes route/chunk/scope identity (plan_hash itself differs
  via record_hash — not compared, minor).
- **No hardcoded answers / name routing found.** Routing is
  cheapest-capable by declared capability; capacity disclosure
  present; dance/sit/UNKNOWN/forbidden abstention, equal-
  priority abstain, STOP, budget abstain, and fallback reroute
  behave as coded on tested shapes. Tests are happy-path but
  consistent.
- **Bounds in the report are honest.** Stub engines, builder
  grammar/checker risk, oracle-aligned tier, missing C7/C8,
  prior FAILs inherited, likeness/anatomy UNKNOWN, owner eye
  UNJUDGED — all stated. The downgrade is of the PASS label,
  not of the disclosure.

## Surviving claim

> A deterministic capability router + ledger + abstain/stop
> rules + newborn adapter over real `choose_chunk` /
> observe / consistency servants behaves as specified on
> builder-generated, oracle-aligned stub tasks (240/240 on
> implemented bars) and 9 synthetic newborn checks, with
> predict/visual quarantine grep-clean. Construction
> demonstration only.

Not surviving: verifier Step 5 PASS; general valid-plan /
adaptivity / locality / UNKNOWN-taint claims beyond the exam
grammar; Step 6 eligibility; acting, understanding, learned
language, engine quality, likeness/anatomy (UNKNOWN), avatar
transfer. Prior FAILs stand whole: world predictive,
selectors, bow material-insufficient, wave idle, practise
mechanism, unseen acting. Owner eye UNJUDGED, final for acting.

## What a real PASS would need

Fix the transitive-fallback crash and dance-packet
inconsistency first; then a new protocol note restoring
verifier bars (C5/C7/C8, makespan, invalidation
precision/recall, abstain precision/recall, de-escalation,
paired counts), an independent checker and grammar the
builder does not control, seed drawn after freeze by
owner/verifier with sealed instances, harder grammar (missing
capabilities, binding budgets, no-fallback failures with
transitive dependents, actual edits, tier need decorrelated
from the escalation signal, constraints that bind routing),
and controls implemented as rival routers. The current 240
set is burned for tuning; any retune needs fresh material.
