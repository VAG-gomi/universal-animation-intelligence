# Reviewer — small practise (independent)

Verdict: **FAIL kept, kill triggered. Pass = false.** Recomputed
from `examples/small_practise/results.json` against
`docs/SMALL_PRACTISE_PROTOCOL.md` (sha256 in results matches the
protocol file on disk; protocol mtime precedes results mtime,
consistent with pre-registration, timing not independently
provable — no git repo here). Code audited:
`src/uai/newborn/small_practise.py`, `run_small_practise.py`;
handoffs `VERIFIER_SMALL_PRACTISE.md`,
`RESEARCHER_SMALL_PRACTISE.md`. Unit tests 3/3 pass
(`python3 -m unittest tests.test_small_practise`).

## Recomputed bars (pooled = mean of 5 fold means, 4 held sections each)

| Bar | Result | Evidence |
|---|---|---|
| B1 params/ledger | PASS | 3 theta scalars ≤ 8; dose ledger exact in code (below) |
| B2 repeated beats single/freeze/extrap | FAIL | MAE repeated 2.2747 vs single 2.2476 (+0.0271), freeze 2.2310 (+0.0437), extrap 2.7274 (−0.4527). Wins 0/5 vs single, 0/5 vs freeze, 5/5 vs extrap (need ≥4/5 each) |
| B3 spacing / no overshoot | FAIL | Repeated spacing per fold 0.239/0.2416/0.2635/0.1869/0.2692 — **every fold below the 0.35 floor** (under-motion, not overshoot). Dose480 spacing ≤0.2895 and MAE ratio 480/160 = 1.006 ≤ 1.05: no-overshoot sub-clauses pass, floor kills it |
| B4 direction | FAIL | dir_cos repeated −0.1281 (< 0.30) and below shuffled_prefix −0.0547 + 0.10. Both clauses fail; predicted mean displacement is anti-aligned |
| B5 endpoint < freeze | FAIL | 5.1767 vs 5.1037 |
| B6 dose not monotonic worse | FAIL | 16: 2.2476 < 48: 2.2575 < 160: 2.2747 < 480: 2.2883 — worsening at every dose step, the step-3 pattern in miniature |
| B7 eta sensitivity | PASS (perverse) | Sign(repeated−single) = + at eta/2 (+0.0232) and 2eta (+0.0250): the *failure* is eta-stable, not a benefit. Licenses nothing positive |
| B8 retention (optional) | FAIL | Delta favours repeated (mean 0.0064 vs 0.0207) but post-interference MAE is worse in **5/5 folds** (2.2811 vs 2.2683) — the inertia trap both-criteria exists to catch |

Pass logic in code is correct (B1–B7, B8 excluded) despite a
convoluted expression. Bars are computed on 4-dp rounded fold
metrics; no bar is near enough to a tie for rounding to flip it.

Kill conditions triggered: loses to freeze (MAE and endpoint,
0/5 folds), spacing out of band every fold, direction below
shuffled control. Per protocol: FAIL kept, no retune on these
burned loops.

## Dose / params / leak audit

- **Dose exact.** One presentation = one sequential update;
  `presentations` increments before the abstain check, `train`
  asserts total = epochs×16. Single/dose48/repeated/dose480 are
  snapshots at 16/48/160/480 of one run — a true dose prefix,
  no hidden repeats. Massed asserted 160; shuffled/eta arms
  assert via `train`; retention +64 asserted via `train`.
  Caveat: order is not matched across arms — the dose run
  reseeds per epoch (`seed=ep`), eta/shuffled use one continuing
  rng (`seed=0`). B7 and shuffled comparisons carry a small
  order confound; margins are large enough that it cannot
  rescue any failed bar.
- **Params = 3, honestly scoped.** theta=(a_c,a_i,c) is the only
  learned state in the practise learner; basis/box/eta are fixed
  constants. But "3" excludes the upstream rig: k-means
  centroids fitted per fold on train loops only, held loop
  assigned through them. That is representation, not practise,
  and held data never enters centroid fitting or training —
  no leak found, but the count must be quoted as learner-only.
- **Leak: none found.** `features()` reads only prefix points
  0..3; no test label of any kind (declared deviation from the
  verifier's categorical label; mean_label arm correctly banned
  as 2,880 stored scalars). Training target is the train
  sections' own continuation. Shuffled-prefix control is real:
  prefix permuted across train sections, target kept — its
  theta collapses to c≈0.72–1.00 (pull-to-origin), as expected.
- **B1 is hardcoded `True`** in the runner, not computed from
  the ledger. Independently verified above from code + asserts,
  so the verdict stands, but the bar field itself is an
  assertion, not a measurement. Same for `params: 3` (literal).
- **Spacing metric is prefix-contaminated:** the ratio includes
  the 3 actual prefix steps of 14, so freeze scores 0.223
  pooled despite zero predicted motion. Repeated (0.240) barely
  exceeds freeze. A corrected spacing would be lower still —
  the B3 failure is understated, not manufactured.
- **dir_cos freeze = 0 by convention** (zero displacement
  excluded, empty mean → 0). Repeated −0.128 is genuinely
  worse than no direction claim at all.
- **Abstain never fired** (0 in every fold/arm): the
  mean||v||<0.05 path is exercised only by the synthetic unit
  test. No abstention claim is tested on real sections.
- **Eta arms are clip-bound:** eta/2 and 2eta thetas land almost
  on the repeated theta, consistent with the 0.02/presentation
  trust clip dominating step size. B7 therefore tests clip
  stability more than eta sensitivity.
- Theta repeated is interior to the box in all folds
  (a_c 0–0.219, a_i 0.028–0.209, c 0.051–0.216): the box is not
  what limits motion. This is the researcher's pre-named
  "freeze shrinkage" failure: shared-gain optimum on these
  sections is near freeze, and every added presentation moves
  theta away from it. Fixed extrapolation (1,1,0) overshoots
  badly (MAE 2.7274); practise calibrates toward stillness and
  repetition overshoots that optimum from below.

## Claim downgrade

The results' claim ceiling ("shared-dynamics calibration on
burned loops, continuation") is **not earned** — calibration
that worsens held MAE, endpoint, and direction at every dose
is not calibration. Downgraded to exactly:

> A 3-scalar sequential practise learner with exact dose
> accounting was built leak-free on the burned 5 loops (LOCO).
> Repetition monotonically worsened held continuation
> (16→480 presentations), lost to freeze in 0/5 folds, moved
> too little in every fold (spacing 0.19–0.27 vs floor 0.35),
> and pointed the wrong way (dir_cos −0.128, below the
> shuffled-prefix control). It beat only hand-set extrapolation
> and, on MAE only, shuffled prefix; massed was worse than
> spaced but both lost to freeze, so no spacing benefit is
> licensed. No overshoot occurred even at 480 — the defect is
> the opposite: freeze shrinkage.

Not established: repetition helps, retention (delta-only,
absolute worse 5/5), direction, purpose, acting, unseen
(step3 unseen FAIL stands), likeness/anatomy UNKNOWN, owner
UNJUDGED, Q1–Q4 unanswered. The owner's repetition claim is
neither established nor generally refuted — this substrate
(3 shared scalars, prefix-only cue, burned loops) cannot carry
it, and no retune on these loops is permitted. Next step needs
fresh/purpose-labelled material or a substrate whose optimum is
not freeze; that is an owner ruling, not a parameter tweak.
