# Reviewer handoff — newborn-core first lesson (reach-the-mark)

Status: **PASS, BOUNDED — with claim downgraded below protocol
wording; provisional pending owner blind goal-ID.**
Bars B1–B6 as written in `docs/NEWBORN_CORE_PROTOCOL.md` all pass
and recompute exactly. What they prove is narrower than
"endpoint control": final-frame, sign-of-projection control with
median error <6px, driven by horizontal targets, carried
substantially by whole-body co-motion — not isolated lead-part
reach, not timing/hold, not purpose/agency/acting/newborn
learning. Step3 FAIL stands, likeness/anatomy UNKNOWN, Q1–Q4
unanswered, owner eye UNJUDGED.

## Recompute (independent rerun of the trial loop, no results reuse)

Exact match to `examples/newborn/results.json`: true correct
0.85 (68/80), median err 5.09px, abstain 12/80; shuffled-goal
0.0, median 18.99px, abstain 12; shuffled-parts 0.725 (58/80),
median 10.62px; copy err 12px; coverage 0.925; lead share
0.165; other-part motion 8.28px; per-fold idle .875 / making
1.0 / milestone 1.0 / waking .625 / working .75. Protocol
sha256 in results matches the protocol file on disk
(`9faad6ea…`). 8/8 contract tests pass
(`tests/test_newborn.py`, unittest). Library 192 chunks/fold,
sources exclude held loop in every fold.

Diagnostics the headline hides:

- **Answered-conditional correct = 68/68 (100%).** Every failure
  is an abstain; every answered trial measured closer to true
  than opposite. Correct = sign of projection only
  (`err < |end+target|` ⇔ dot(end,target)>0); min answered
  measured projection is 1.73px, median 7.43px.
- **Direction split:** left 20/20, right 20/20, up 16/20,
  down 12/20; all 12 abstains are vertical. Pooled 0.85 is a
  horizontal success plus a vertical partial — as the
  researcher's library stats predicted.
- **Coverage oracle is misdefined:** reported 0.925 omits the
  SAFE_WARP (max_disp ≤24px) eligibility rule. Eligible
  coverage = 0.85 exactly; all 6 excess-coverage abstains had
  only over-range chunks within 6px. So abstains are exactly
  "no eligible chunk", and headline correct = eligible
  coverage. Report eligible coverage, not 0.925.
- **Warp+measurer degradation is real:** chunk-space end error
  median 3.16px (≤5.94 by chooser construction) → measured
  median 4.64px answered; only 44/68 answered within 6px
  measured; projection shrink median ×0.78 (bilinear dilution
  vs zero-flow background/neighbours).
- **Reuse/concentration:** 25 distinct chunks serve 68 answered
  trials; sources milestone 29 + waking 31 = 60/68, working 0,
  making 1. Trials are 20 seeds × 4 targets, not 80
  independent; no cluster interval reported (M9 partial).
- **Excursion:** chosen-chunk max_disp median 18.8px, 50/68
  >16px (researcher envelope), max 23.8px vs SAFE_WARP 24.
  Scoring warps only the final state (`measured_end` 2-frame
  chunk), so path/timing/hold/stop are unscored; the one
  full-path video (idle/reach_up, identity MAE 17.6) is
  illustrative, not evidence.

## Leakage audit

Clean in execution: LOCO library asserted and verified
(source_loop ≠ held); k-means centroids fit on training loops
only; held seed lab/fg/lead from the seed frame only; chooser
receives packet + library + seed lead centroid, never held
future. Lead share 0.13–0.23 (mean 0.165) — not near-global
translation (M4 concern answered on share).

Not clean / not proven:

1. **Design-level tuning on all 5 loops.** Researcher stats
   (all-5-loop library) informed 12px/directions/bars; every
   loop is held in some fold. Protocol does not declare this
   as training tuning (verifier M8). Mild, disclosed-in-handoff
   leakage of design choices, not of trial data.
2. **`confirmed_by_owner=True` is hardcoded in `run.py`.** The
   owner-confirmation contract is faked by the runner; packets
   were not owner-confirmed. Contract test passes, run
   violates its spirit.
3. **No poison test** (M6): held-future independence holds by
   construction/inspection, not by a failing-when-violated
   test. No git history available to verify protocol predated
   scoring; hash binds protocol↔results only.
4. **Measurer floor overstated:** synthetic −11.97px is a
   whole-frame `np.roll` global shift (wrap-around), copy 0 is
   trivial; single seed (idle/0). It does not establish 12px
   resolution for a lead-part-only shift against static
   background. The measured shrink (×0.78) is the honest
   part-level number.

## Remaining tautology

M1 independent measurement kills the exact identity, but
B1/B3/B4 remain near-arithmetic: chooser guarantees chunk
projection ≥6.2px toward the requested target (or abstain =
incorrect), so B1 passes unless warp+measurer flips the sign
(never in 68 trials), and shuffled-goal 0.0 is guaranteed by
the same construction toward the opposite mark. These bars
prove sign preservation through warp rendering, not endpoint
arrival. The genuinely empirical content is: B2 magnitude
(median 5.09 <6, but only 44/68 answered ≤6px), the ×0.78
shrink, vertical abstain pattern, and B5.

B5 is weak evidence for part identity: shuffled-parts still
0.725 (58/68 answered, median projection 3.63px) because
other parts co-move toward the target (mean 8.28px, median
projection 3.86px) — whole-body shift carries the sign; lead
assignment mainly improves magnitude (median err 5.09 vs
10.62). Margin over the bar is 0.125 with one permutation per
trial (seed 19), and 6/68 permutations map lead→itself,
inflating the control. Claim "lead part reaches the mark" is
**not** licensed; "body shifts toward the mark, lead-weighted"
is.

Dance/jump abstain is a word-lookup contract test (M10), not
understanding. Identity reported for one trial only, never
gated — correct per law, but no aggregate identity bound
exists (M7 partial: no numeric warp/identity bounds).

## Claim ceiling (downgraded, verbatim for reporting)

Licensed: "Goal-conditioned retrieval of recorded chunks +
translation warp rendering achieves independently-measured
final-frame endpoint sign control (68/68 answered, 12/80
abstain) with median error 5.09px on held seeds (Exam B),
predominantly horizontal, with whole-body co-motion."
Not licensed: purpose understood, agency, acting, newborn
learning, isolated part reach, timing/hold/stop behaviour,
identity/likeness (UNKNOWN), step3 (FAIL stands), any stage
claim before owner blind goal-ID.

## Required before any stronger claim

Owner blind goal-ID (true vs shuffled, unlabelled); eligible-
coverage reporting; per-direction bars; repeated part-label
permutations excluding lead-identity; full-path scoring if
timing is claimed; aggregate identity/warp bounds; poison
test; remove hardcoded owner confirmation or label packets
unconfirmed. No retuning on this scored set; FAIL-shaped
sub-results (down 12/20, waking .625) stay visible.
