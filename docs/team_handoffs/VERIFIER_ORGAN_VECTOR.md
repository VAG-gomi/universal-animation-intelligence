# Verifier handoff — organ-vector feedback protocol (pre-scoring)

Separate-context verifier critique of `docs/ORGAN_VECTOR_PROTOCOL.md`
against `docs/ORGAN_FEEDBACK.md` (saturation collapse: uniform gain
x1.278, shuffled identity 4/5 folds), `src/uai/organ_feedback/core.py`,
`feedback_loop/core.py:rollout_theta`, `preunseen/core.py`, and the
already-written `src/uai/organ_vector/{core,run}.py` (protocol/code
alignment is part of the audit). No scoring run, no protocol/code edits.

**Verdict: DO NOT SCORE YET.** The design direction (per-(s,j) vector,
identity zero, joint shuffled + amount controls, kill criterion) is
the right response to the collapse, and held-actual leakage is
designed out in the main path. But as written/implemented, B0 can
pass while saturation is fully reintroduced downstream, and B4 can
pass without any direction sense — the two claims this run exists to
test. Must-fixes below are pre-scoring amendments; bounds cap the
claim even if every bar passes.

## Must-fix before scoring

### Saturation reintroduced / B0 audits the wrong place
1. **Downstream clip.** Protocol: "No clipping… clipped fraction
   must be 0 by construction." But `rollout_field` adds F and then
   `np.clip(raw[:, :2], -8, 8)` per coordinate (inherited from
   `rollout_theta`, angle/scale ±0.05), and `run.py` hardcodes
   `"clipped_fraction": 0.0`. Effective applied field is
   `clip(gen+F) − gen`, not F. If F is large, this is the saturation
   collapse again, invisible to B0. Fix: B0 must measure clip-binding
   fraction over (t,j,coord) in the vector arm (and initial), plus
   `|F_effective|/|F|`; declare the inherited generator bound in the
   protocol and drop "0 by construction." Same generator bound in
   all arms keeps comparison fair; it does not keep the
   "unsaturated" claim true.
2. **Unclipped JEPA trust is the explosion route into that clip.**
   trust = persistence_mse / max(jepa_decoded_mse, 1e-9), no cap, no
   bar; prior clipped trust was 1.0 because the ratio exceeded 1, so
   unclipped values are >1 by an unknown amount. A large trust makes
   `0.30·trust·JEPA` dominate, then the ±8 clip flattens everything
   to a near-uniform field. Fix before scoring: report trusts per
   fold/horizon (training-derived, not scoring), pre-register a
   sanity bound or a field-variance-share cap for the JEPA term, and
   add max|F| (increment and accumulated) as a B0 quantity, not a
   free-floating report. Also fix the index shift: protocol maps
   s→(1,4,8,15,15,15) applied to s+1, code applies `trusts[1:]`
   (effective horizons 4,8,15,15,15; trust[0] unused; JEPA row s=0
   is zero). State which is intended.
3. **B0 std>0 cannot detect near-uniformity.** Any non-constant
   signal passes, however tiny or however uniform (executive varies
   only via section hold × ref_speed; JEPA has a zero section).
   `run.py` audits raw unweighted vectors from iteration 0 only,
   mean over segments. Fix: audit the *applied* weighted terms at
   every iteration: norm share of total field, coefficient of
   variation across (s,j), and parallel-vs-perpendicular fraction
   wrt u_gen (see 5). Identity zero must be explicitly exempted.
   Soft saturation also needs reporting: CORA `exp(−0.1·max(·,0))`
   is one-sided damping only, efficiency `1/(1+gen/ref)` is always
   <1, weights sum <1 — combined systematic under-correction, the
   prior failure mode. Report cora/eff distributions per fold.
   Protocol says CORA is per-section (`excursion_s`); code computes
   one global scalar per rollout. Align protocol and code.

### Controls do not isolate direction (B4 discriminating power)
4. **Amount-matched arm is not what the protocol says, and neither
   version isolates direction.** Protocol: uniform magnitude along
   *generated* direction. Code `amount_transform`: uniform magnitude
   along *F's own* direction — that keeps organ direction assignment
   and tests only magnitude allocation, so B4 vector>amount can be
   earned with zero direction sense. Even the protocol version
   destroys per-cell magnitude allocation, so beating it can be
   earned by magnitude allocation alone. Fix: add/replace with a
   per-cell magnitude-matched direction control, e.g.
   `|F_sj|·u_gen_sj` (same amount in every cell, no organ rotation)
   and/or direction-scrambled F with per-cell magnitudes kept.
   B4 must beat that control for a direction claim.
5. **TRACE cannot correct direction.** `(ref_speed − gen_speed)·u_gen`
   is per-cell gain along the generated (possibly wrong) direction —
   a finer-grained scalar gain, not direction correction. Only S_t
   perp, JEPA-ridge error, and executive rotate. Protocol claim
   "correcting direction, not scalar gain" must be downgraded unless
   the perpendicular share of |F| is reported and B4 beats control 4.
6. **Control transforms are applied to the accumulated field each
   iteration, so arms are not the named transforms.** `vector_loop`:
   `field = transform(field + increment)`. Sign-flip therefore
   yields −a1 then a1−a2′ — not −F; shuffled double-permutes;
   amount re-uniformizes its own field, so total amount is not
   matched to the vector arm. Protocol does not state increment-vs-
   accumulated semantics, nor that field accumulates
   (`field += increment`, cap 2, effective weight up to 2×). Fix:
   pre-register accumulation and apply transforms to each increment
   (`field += transform(increment)`), same cap/rollouts all arms.
7. **Shuffled purity/attribution.** Joint derangement over 72 cells
   destroys section and part assignment together — beating it cannot
   attribute sense to per-section vs per-part, and misallocated
   magnitudes across parts with different ref_speed scales can make
   shuffled worse for scale reasons alone. Either add section-only
   and part-only shuffles, or bound the claim to cell assignment.
   Also: protocol says shuffled = "delta metrics only" but B5 needs
   shuffled spacing corr (code computes it); p95 aggregation is
   mean-of-fold-p95s vs mean cos — state it; 20-draw p95 is a noisy
   order statistic, seeds must be fixed in protocol (code uses
   500+d, and a single same-perm-per-segment draw for the B0 diff
   ratio, whose formula also differs from protocol's
   mean|F_shuf−F| > 0.1·mean|F|).
8. **No margins, mean-only B2/B4/B5/B7.** Prior B5 "passed" by 3e-5
   and was null-equal. B4/B5 as written pass on any epsilon above
   initial/p95/amount, mean over folds masking fold failures
   (regression from the prior verifier's per-fold Pareto demand).
   Fix: pre-register a minimum margin and per-fold win count for
   B4/B5, name the exact cos metric (code: cos_mag_weighted only —
   magnitude-weighted cos can improve by speeding already-aligned
   parts, again amount not rotation; report unweighted too), and
   give sign-flip a bar or a pre-registered interpretation rule
   (currently no bar uses it; prior sign-flip improved warp by
   freezing more).

### Leakage / provenance gaps in B8 (main path is clean)
9. Sound as inspected: organ vectors use generated states + training
   refs + seed (`seg.seg[0]`, `seed_delta_raw`); refs/ridge predictor
   training-only; pipe/centroids training-only, held lab/fg from
   seed panel, fear from t=0..2; JEPA trusts from training-loop S_t
   contracts only; identity applied vector exactly zero.
   Gaps: B8 perturbs only `seg.deltas`/`seg.seg[1:]` and compares
   final states — it does not rerun refs/pipe/trust construction,
   does not perturb `states63`/`unknown`/`viol`/`tot`/panels, and
   compares states not field. `seg.unknown` is counted at t=3
   (first future frame) — report-only, but protocol's identity
   diagnostic must declare it. Fix: scope B8 explicitly (feedback
   field + generated states bitwise, all arms' RNG seeded) and
   state construction provenance (RigCache, race29 contracts incl.
   any normalization/decoder fitting) in the protocol; a bitwise
   test that cannot fail by construction is not evidence.
10. **Identity report-only measurement is not implemented as
    protocolled.** No per-section boundary16/unknown report exists;
    only scoring `boundary_melt` (gen vs actual, median every 10th
    panel). Never-gate law itself is kept (zero vector, multipliers
    shrink only the correction, not base motion; B6 is a claim gate,
    final iteration only — ensure no best-iteration selection).
    Align protocol wording or implement the report; do not claim a
    per-section identity observer ran.

### JEPA / organ honesty
11. Direction vector is a ridge predictor on rig section means;
    JEPA supplies only a scalar trust per section (h15 shared by
    three sections), in decoded-panel MSE units scaling a px-space
    error with no calibration that ratio=1 is the right scale.
    Protocol declares this — keep the declaration in every claim;
    "JEPA vector" naming must not imply JEPA chose directions.
    Likewise TRACE/S_t here are hand-built speed/coherence errors on
    generated rig deltas, not eye TRACE / S_t contract judgement;
    executive is hand-set constants (fear·desire = 0.65·0.3, weight
    0.10 — likely near-inert, and hold_frac is scale-invariant by
    construction, thresholded on the generated median, so it cannot
    detect under-movement amount); CORA exp-formula is a new mapping,
    not the verified melt rule; efficiency is a declared shrink with
    no timing measured. Attachment ceiling: organ-inspired signals,
    several plausibly inert — contribution shares (fix 3) decide.

### Bars / transfer pitfalls
12. B7 transfer: field averaged over training segments (anchors
    0,30; refs include those same loops, in-sample), applied in one
    rollout vs vector arm's iterated accumulation, per-(s,j)
    averaging assumes part-j correspondence across loops that
    "fold-local clusters, anatomy UNKNOWN" denies (screen-region
    correspondence at best — declare it). B7 tests spacing amount
    only; prior B7 passed while sense was not established. It must
    never be cited as direction/transfer-of-sense evidence.
13. Undefined in protocol, defined only in code: copy = seed freeze
    (repeat seg[0]); warp/spacing/corr aggregation (fold means over
    segments; B3 ratio band applies to fold mean, not segments);
    segments/anchors per fold. Move definitions into protocol
    before scoring. Note B1+B2+B3 jointly fight MAE-rewards-laziness
    (copy warp 23.208 < initial 24.490 prior) — honest but likely
    FAIL by construction; that is acceptable, do not soften after
    seeing results. Kill criterion (B4 or B0 fail ⇒ sense not
    established, no retune) is correct and must also trigger if
    fix-4 control is not beaten.

## Bounds (claim ceiling even if all bars pass)
- All 5 loops burned; weights/horizons/formulas were designed after
  seeing organ-feedback failure on the same loops. "Pre-registered
  before scoring" protects this scoring only. LOCO = validation;
  step3 unseen FAIL stands; owner eye final; likeness/anatomy
  UNKNOWN. No unseen, acting, or likeness claim.
- Generator saturations remain in all arms (gate clip [0,2], hazard
  clip [0,1] in `preunseen/core.py`, ±8 pivot clip): feedback
  propagation through prev_raw is bounded by them. "Unsaturated"
  may describe organ signals only, after fix 1's audit.
- Angle/scale channels uncorrected; field is constant per section
  over 10 steps; realized correction ≠ F because the generator
  reacts to the perturbed prev_raw — report realized spacing/cos
  change, not field intent.
- Per-part refs/transfer assume screen-cluster index correspondence
  across loops, not anatomy. Executive/CORA/efficiency are declared
  hand-set mappings, not learned organ judgement.

## What is sound (keep)
Identity zero / never-gate; held actual absent from feedback path;
training-only refs, predictor, trusts, centroids; final-iteration
only; anti-blowup fold guard in B1; melt bar B6; shuffled +
amount + sign-flip + copy + transfer control set in intent; kill
criterion with no-retune on burned loops; honest FAIL kept framing.
