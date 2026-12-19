# Reviewer handoff — organ-vector feedback (independent, post-scoring)

Scope: read `docs/ORGAN_VECTOR_PROTOCOL.md` (incl. Amendment 1),
`docs/team_handoffs/VERIFIER_ORGAN_VECTOR.md`,
`src/uai/organ_vector/{core,run}.py`,
`examples/organ_vector/results.json`; recomputed summary/bars from
the five folds in `results.json`. No rescoring, no code/protocol
edits. Rig-state construction (`race47 rig_for_anchor`,
`preunseen Segment`) read only to trace the executive zero.

**Verdict: FAIL kept, kill criterion triggered.** Arithmetic is
exact and B0 passes as amended, but B4 fails every comparison, so
per the protocol: per-section organ direction sense is NOT
established; do not retune weights on these burned loops. What the
run does show is a spacing-amount push with no direction sense,
driven mostly by TRACE gain along the generated direction, with
the executive identically zero (geometry bug, below) and identity
zero by law.

## 1. Recomputation (from folds, independent of stored summary)

- Protocol SHA: recomputed
  `6b38e4c148e27a83dd8b185267a1e192f2316056a6d1be7587c9673c79725c87`
  = stored `protocol_sha256`. The scored text is the current file
  including Amendment 1. (Hash proves text identity, not timing;
  "amendment before scoring" rests on the verifier handoff record.)
- Summary: every arm mean recomputed from the 5 folds matches
  stored summary (max diff 4.4e-16); shuffled p95s recomputed from
  the 20 stored draws per fold (linear quantile) match exactly;
  mean-of-fold-p95 aggregation confirmed; iter spacing and signal
  std means match.
- Bars recomputed with `run.py` definitions = stored bars exactly:
  B0 PASS, B1 FAIL, B2 FAIL, B3 FAIL, B4 FAIL, B5 FAIL, B6 PASS,
  B7 PASS, B8 PASS; `pass=false`.

| arm | warp | spacing | corr | cos | log-err | boundary excess |
|---|---|---|---|---|---|---|
| initial | 24.490 | 0.126 | 0.050 | 0.0010 | 2.181 | 0.0038 |
| vector | 28.649 | 0.400 | 0.040 | -0.0010 | 1.123 | -0.0099 |
| amount | 29.576 | 0.519 | 0.126 | 0.0028 | 0.933 | -0.0309 |
| sign_flip | 24.166 | 0.171 | 0.022 | -0.0057 | 1.978 | -0.0130 |
| transfer | 27.862 | 0.357 | 0.075 | 0.0029 | 1.221 | -0.0061 |
| copy | 23.208 | 0.000 | 0.000 | ~0 | 13.816 | 0.0124 |

Shuffled p95 (mean of folds): cos 0.0374, corr 0.2226.

Bar detail:
- B1: warp worse than initial in 0/5 fold wins; vector/initial
  ratios idle 1.31, making_something 1.36, milestone 1.01,
  waking 1.02, working 1.65 — three folds breach the 1.25x guard.
- B2: vector warp 28.649 > copy 23.208, 0/5 folds.
- B3: log-spacing-err improves 5/5 folds, but spacing ratio in
  [0.5,1.5] in only 1/5 (working 0.847; others 0.13–0.44). Fail
  is the band, not the direction of improvement.
- B4: fails all three: cos -0.0010 vs initial 0.0010 (margin
  -0.0019), vs shuffled p95+0.005 (margin -0.0433), vs
  amount+0.005 (margin -0.0087). Per fold, vector cos beats
  initial in 2/5, shuffled p95 in 0/5, amount in 1/5.
- B5: corr 0.040 vs initial 0.050 and vs shuffled p95+0.02
  (margin -0.202). Fail.
- B6 pass (-0.0099 <= 0.0038+0.05). B7 pass on spacing amount
  only (transfer log-err 1.221 < 2.181; transfer warp 27.862 is
  still far worse than initial — not direction/transfer-of-sense
  evidence, per verifier bound 12).
- B8 pass within its scope: perturbing `seg.deltas`/`seg.seg[1:]`
  leaves final states bitwise identical. It does not rerun
  refs/pipe/trust construction and compares states, not field
  (verifier gap 9 stands; main feedback path is clean by code
  inspection: generated states + training refs + seed only,
  identity applied vector exactly zero).

Diagnostic the bars do not use: sign-flip warp (24.166) beats
initial (24.490) and its spacing rises to 0.171 — flipping the
field is not catastrophic, consistent with no direction sense and
MAE rewarding near-freeze. Amount-matched (same per-cell |inc|
along generated direction) reaches better spacing/log-err/cos/corr
than vector: the organ direction allocation actively hurt amount
realisation (perpendicular/cancelling components), it did not
merely fail to help.

## 2. Saturation audit (B0) — passes as amended, narrower than it sounds

B0 recomputed: 5/5 folds satisfy clip-binding <0.01 (exactly 0.0
all folds), trace CV 1.07–1.19, jepa CV 1.22–1.53 (both >0.05),
shuffled-field diff ratio 1.25–1.45 (>0.1). Field max cell norm
(mean over segments) 0.34–0.66 px/step, far under the inherited
±8 pivot clip — clip non-binding is unsurprising at this field
scale, and JEPA trust explosion did not occur: raw trusts
0.26–1.24, mean-normalised applied 0.32–1.33.

Bounds on that PASS:
- **B0 as amended does not require every organ alive.** Original
  protocol B0 required every applied organ signal std>0; Amendment
  1 narrowed the CV requirement to trace/jepa. Executive std/CV/
  norm-share are exactly 0.0 in all 5 folds and identity is zero
  by design, yet B0 passes. B0 PASS therefore means "trace/jepa
  signals are non-uniform and the final field does not bind the
  clip" — not "the organ ensemble is unsaturated and active."
- Signal std/CV/norm-share are computed on raw unweighted vectors
  at iteration 0 only (`hist[0]`), mean over segments. The
  amendment's "per-organ applied-term norm share" is not what is
  reported: `organ_norm_share` is unweighted raw norms, excluding
  weights (0.30/0.20/0.30/0.10) and per-section CORA/efficiency
  multipliers, whose distributions are not in `results.json` at
  all. Reweighting the reported shares by the nominal weights
  (approximation, ignoring per-section multipliers) gives TRACE
  ~0.60–0.74 of applied norm, S_t ~0.16–0.20, JEPA-ridge
  ~0.10–0.21, executive 0. TRACE is `(ref_speed-gen_speed)*u_gen`
  — gain along the generated direction (verifier point 5). The
  dominant term cannot correct direction; the rotating terms
  (S_t perp, ridge error) are the minority.
- JEPA CV is inflated by construction: section 0 of the jepa
  vector is identically zero (12/72 cells) and per-section trust
  scaling adds variance. Trust index shift from the verifier
  handoff is still unresolved in text: code applies `trusts[1:]`
  (effective horizons 4,8,15,15,15; trust[0]/horizon-1 unused).
- Clip binding is measured on one extra deterministic rollout per
  segment with the final accumulated field — that does audit the
  final vector rollout exactly, but not the iteration-1 field
  rollout nor the amount/sign-flip/shuffled arms, and the
  amendment's effective/applied field ratio is not reported
  (with clip fraction 0 on the final rollout, effective=applied
  there; unmeasured elsewhere). Generator gate/hazard clips
  upstream remain unaudited (verifier bound).
- Shuffled diff ratio is a Frobenius ratio `||Fsh-F||/||F||` on
  the final field with a single permutation (seed 20261219
  recreated per segment, same perm each segment), not the
  original protocol's mean-|.| form. It does establish the field
  is far from permutation-invariant.
- Soft saturation/under-correction remains: efficiency
  `1/(1+gen/ref)` <1 always, CORA <=1 one-sided, weights sum
  <1 nominally; spacing only reaches 0.400 (iter ratios
  0.126 -> 0.360 -> 0.400, second increment nearly exhausted).
  "Unsaturated" may describe the organ signals' lack of
  clip/tanh; the realised correction is still systematically
  shrunk and insufficient in amount.

## 3. Executive exactly zero — cause confirmed

`signal_std_mean.executive = signal_cv_mean.executive =
organ_norm_share.executive = 0.0` in every fold: identically
inert, not merely small. Cause, by code trace:

1. Rig state stores pivot **displacement relative to the anchor
   panel**, not absolute pivot position: `rig_for_anchor` fits
   `disp = F - F[2]`, so at t=2 every part's similarity pivot
   displacement `cy-cx` is exactly 0. `Segment.seg[0]` is
   `states63[2]`, so all 12 seed pivots are exactly (0,0).
2. `organ_vectors`: `seed_piv = seg.seg[0]...[:, :2]` (all zero)
   -> `centre = 0` -> `inward = centre - seed_piv = 0` ->
   normalised `0/(0+EPS) = 0`.
3. `executive = fear*desire*spacing_dev * inward * ref_speed`
   is therefore exactly zero for every (s,j), iteration, and
   fold, regardless of fear/desire/spacing deviation. The
   Amendment-1 change from hold-frac to spacing-deviation
   modulation could not matter.

This is a geometry-source bug: inward direction needs absolute
part positions (cluster centres / seed-panel centroids), which
the displacement state does not carry. Protocol said "inward
from seed geometry"; code read the wrong geometry. Consequences:
no executive contribution was tested at all; any "v1 organs
judging" claim for this run covers at most TRACE/S_t/JEPA-trust
hand-built signals, with identity report-only zero and executive
accidentally zero. Fixing inward geometry would be a new design
on burned loops, not a repair of this result — it cannot rescue
B4 retrospectively, and the kill criterion's no-retune rule
applies to weight tuning; a future executive test needs its own
pre-registered protocol and fresh justification, not a rerun
claiming this protocol.

## 4. Claim ceiling

Established (validation on burned loops only):
- The per-(s,j) field is non-uniform, permutation-sensitive, and
  does not bind the ±8 clip on the final rollout; the prior
  uniform-gain saturation collapse (shuffled identity) is not
  reproduced at the field level.
- Feedback increases spacing amount (0.126 -> 0.400; log-err
  improves 5/5 folds) and a training-averaged transfer field
  also improves spacing log-err. Amount, not direction.
- Boundary melt does not worsen (B6); leakage test passes in
  scope (B8).

NOT established:
- Per-section/per-part organ direction sense (B4 kill criterion
  triggered; cos ~0, below initial, shuffled p95, and the
  amount-matched control). Spacing correlation sense (B5).
  Warp improvement vs initial or copy (B1/B2, 0/5 folds each).
- Executive judgement (identically zero, untested); identity
  observer measurement (zero by never-gate law, report not
  implemented/claimed); JEPA direction choice (ridge predictor
  supplies direction, JEPA supplies mean-normalised horizon
  trust only); learned organ judgement generally (TRACE/S_t are
  hand-built speed/coherence errors, CORA/efficiency declared
  hand-set shrink multipliers).
- Anything unseen/acting/likeness: all 5 loops burned, LOCO is
  validation, step3 unseen FAIL stands, owner eye UNJUDGED,
  likeness UNKNOWN, anatomy UNKNOWN (K=12 fold-local screen
  clusters; per-part refs/transfer assume screen-cluster index
  correspondence, not anatomy).

Amendment compliance otherwise checked in code: amount control
is per-cell |inc| along generated direction; transforms apply to
increments, not accumulated field; CORA per-section; JEPA trusts
mean-normalised with raw reported; B4 margin 0.005 / B5 margin
0.02 present (initial comparisons remain margin-free); hardcoded
clipped_fraction removed. Deviations are the B0 reporting items
in §2 and the executive geometry in §3.
