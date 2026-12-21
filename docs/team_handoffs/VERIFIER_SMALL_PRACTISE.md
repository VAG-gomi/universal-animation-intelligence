# Verifier handoff — smaller practise substrate (UAI step 3 redo)

Status: **PRE-REGISTERED BARS — DO NOT SCORE** until the builder
declaration (substrate, parameter count §2, label contract §3,
update rule, learning rate + provenance), manifest, seeds, and
scorer are frozen and hashed (§9). No code built or scored by
verifier. This handoff supersedes the dose/label/capacity terms
of `VERIFIER_WATCH_PRACTISE_STEP3.md` for this redo only; its
standing laws, traps, and claim discipline still apply where
not explicitly replaced below.

Audited: `docs/WATCH_PRACTISE_STEP3.md` (FAIL kept),
`docs/WATCH_PRACTISE_STEP3_PROTOCOL.md`,
`docs/team_handoffs/REVIEWER_WATCH_PRACTISE_STEP3.md`,
`src/uai/newborn/practise.py`, `src/uai/newborn/run_practise.py`.
Owner ruling being implemented: smaller practise substrate, no
overshoot. Dream/review/curriculum are **dropped** from this
substrate (decoration as defined: full lost to matched
no-dream/review in 0/5 folds; curriculum gained 0.0015px at
1.5× dose). Reintroducing any of them needs a new manifest with
matched-dose ablations; they earn no credit here.

## Short card (owner-readable)

> Same sections, much smaller learner: at most 8 numbers it can
> learn from 16 sections, instead of 12,960.
> The cue no longer tells it the exact ending — only a plain
> intention category, like "up-left", given before movement.
> Every practise showing is counted exactly; no hidden repeats.
> It must move the right way, the right amount in every fold
> (no overshoot), and beat staying still, practising once,
> shuffled labels, and a zero-learning average.
> If it cannot, FAIL is kept and nothing is retuned on these loops.

## Why these bars — the four step-3 defects being closed

1. **Capacity.** 36 features → 360 outputs = **12,960 parameters
   vs 16 training sections** (5,760 target scalars). Dose then
   overfit amount: path MAE worsened monotonically with dose
   (single 2.2868 < repeated10 2.3530 < repeated 2.5910 < full
   2.6816; freeze 2.3020). §2 caps capacity so repetition has
   almost nothing to overfit with.
2. **Dose miscount.** Curriculum duplicates made "60 epochs"
   90 epoch-equivalents; full was ~125, declared 95;
   curriculum_matched ~142. Full-batch GD also made order
   meaningless. §5 defines dose in presentations, sequential
   updates, duplicates forbidden, ledger reconstructable.
3. **Label leak.** The cue carried sector + exact magnitude
   `||mean end displacement||` + sector-centre cos/sin computed
   from the held section's own end state. Zero-learning
   `mean_label` reached dir cos 0.965 / sign 0.90, beating full
   (0.7438 / 1.00) on direction. §3 removes every endpoint
   descriptor; §6 makes mean-label a bar the learner must beat
   on path MAE, and direction alone licenses nothing.
4. **Pooling rescue / overshoot.** Pooled spacing 0.943 passed
   band [0.4, 1.6] while folds sat at 0.2847 (milestone,
   near-freeze) and 1.6057 (working, overshoot). §7 gates
   spacing **per fold** with a tighter upper bound, and adds a
   high-dose no-overshoot checkpoint.

Inherited bounds (unchanged): existing 5 avatar loops only, all
burned — no retune claim, no downloads, Q1–Q4 unanswered
(silence ≠ yes); LOCO, held loop never in training or rig
centroid fitting; K=12 screen clusters, anatomy/likeness
UNKNOWN; identity observer never gate; forever-2D, warp own
pixels, code never paints her; step3 unseen-acting FAIL stands;
owner eye final for acting and not spent here; step 2
predictive tier FAIL — no `predict()` output as direction or
ground truth; learn from recorded animation only, never own
output as truth.

## 1. Claim ceiling (verbatim, into the protocol)

Two tiers, declared before scoring. A pass licenses exactly
one sentence and no stronger one:

> SMALL-PRACTISE: "On the burned 5 loops (LOCO, 16 train / 4
> held sections per fold), a practise learner with at most 8
> learnable scalars, cued only by start state and a categorical
> intention label given before movement, practised for exactly
> 160 counted presentations, reproduced held sections with
> lower path MAE than freeze, single-exposure (16
> presentations), shuffled-label, and zero-learning mean-label
> controls, with per-fold spacing inside [0.35, 1.25] and no
> overshoot at 480 presentations — under the frozen protocol.
> The intention label was given, not inferred; this is
> dose-mechanism evidence on burned material, not acting."

> RETENTION (SMALL-PRACTISE bars plus §8): the same sentence
> plus "and after a counted opposite-label interference phase
> it remained better than freeze and than single-exposure after
> the same interference, in absolute terms, per the frozen
> retention gates."

Explicitly **not** licensed by either tier: purpose understood
or inferred; language→purpose; agency; acting or unseen-acting
generalisation; newborn learning in general; retention in any
biological sense; identity/likeness/anatomy; readiness to skip
step 4's gate. Direction/sign success alone licenses nothing —
with a categorical intention cue, direction is partly read back
from the cue (§3); the learning claim rests on path MAE beating
mean-label and single-exposure. Report language promoting this
toward acting is a verification failure, not a wording slip.

## 2. Capacity cap — tiny parameters, counted honestly

**Bar B0 (gate, checked at freeze, before scoring):**

- Learnable scalars **P ≤ 8 total**, identical in every fold.
  That is P / N_train_sections ≤ 8/16 = 0.5, P / target
  scalars ≤ 8/5,760 ≈ 0.0014, and a ≥1,620× reduction from
  12,960. Builder reports the count in a table: every scalar
  named, its role, its initial value/provenance.
- **Everything fitted or stored from data counts, whatever it
  is called.** Per-label, per-part, or per-time tables;
  prototypes; mean templates; basis vectors fitted on training
  sections (e.g. PCA); normalisation statistics; per-fold
  adjustments — every stored scalar is a parameter. A substrate
  that reads a stored mean-label template at test time carries
  8 × 360 = 2,880 scalars and fails B0, even if the template is
  called a "basis" or "prior". Verbatim section store fails B0
  and is invalid (step-3 trap T1).
- **Fixed analytic structure counts zero only if declared
  before scoring and fitted on nothing:** e.g. sector-centre
  unit vectors from the categorical label, an analytic temporal
  ramp, all-parts-equal profile. Each fixed constant/formula is
  listed in the declaration. Any constant whose value was chosen
  by looking at scored-loop results is a tuned hyperparameter:
  declared as such, and the claim ceiling drops to a point
  result on burned material (it already is burned; the point is
  it may not be presented as a priori).
- Hyperparameters (learning rate, decay/ridge, dose, spacing
  band) are frozen in §9 with stated provenance: analytic
  stability bound, or calibration on disjoint synthetic
  material (authored, frozen, then burned for scoring; synthetic
  success says nothing about her motion). No hyperparameter is
  selected on scored folds. Sensitivity slices (§7 B9) are
  reported, never selected from.
- Initial values: same init across arms and folds unless the
  declaration says otherwise a priori; random init uses the
  frozen seed; fitted init counts toward P.

Illustrative only (not mandated, not built, not scored): a
3-scalar shape — global amplitude, temporal curvature,
part-spread — over fixed sector geometry and an analytic ramp
would satisfy B0. The builder may propose any shape within the
cap; the verifier gates the count and the outcomes, not the
shape. If no shape within P ≤ 8 can pass §7, that is a FAIL
result about this substrate on this material, not grounds to
raise the cap after scoring.

## 3. Label / cue contract — endpoint leak removed

The cue at test time, and the label during practise, may contain
**only** information available before movement:

**Allowed:** start state (t=0 rig displacement, (K,2), declared
exactly); one categorical intention label from a frozen label
set (e.g. 8 sector words, or a purpose-packet word + lead-part
category); T, K, dt. Deterministic functions of the categorical
label itself (sector-centre unit vector) are allowed and
declared as label geometry — they add no information beyond
the category.

**Forbidden in cue, label, ordering, or arm construction:**
exact magnitude `||mean end displacement||`; exact angle or
cos/sin of the true angle; `end_disp` / end state / `end_label`
descriptor in any form; mean end displacement; any frame after
t=0 (no prefix beyond start state in this substrate); held-loop
identity; section id, anchor, or start time used as an outcome
key; magnitude-derived curriculum/order (no curriculum here);
interference or filler selection using held-section labels
(step-3 retention leak); label set or sector boundaries chosen
after seeing held outcomes.

**Provenance bound, stated in every report.** If the held
section's categorical label is derived from its recorded
outcome (sector of its mean end displacement), it is an
**oracle-selected intention proxy**: the intention is given,
not inferred, and the category itself carries coarse direction
information (within ±22.5° for 8 sectors). That is the declared
bound that makes direction/sign guards (§7 B6) necessary but
not sufficient, and why beating zero-learning mean-label on
path MAE (B4) is a gate. If instead labels are authored purpose
packets available before movement, their source is stated and
`confirmed_by_owner` is never hardcoded true — unconfirmed
packets are labelled provisional (step-3 B11 defect: abstention
was inherited from `author_purpose`, not the learner; it is not
evidence here either).

Unseen label at test (category absent from training fold):
pre-declared fallback (freeze path, or global-mean path —
chosen at freeze), fallback cases counted and reported per
fold; abstentions, if the learner can abstain, stay in every
denominator and count as the freeze path for MAE. Coverage
floor: a real (non-abstain) path on ≥80% of held probes in the
repeated arm; abstain-everything is absence, not honesty.

## 4. Material and folds (unchanged, no re-cutting)

Existing 5 loops only. LOCO: held loop excluded from training
sections, rig centroid fitting (training loops only), any
calibration, and interference selection for its fold. Anchor 0
only, W=15 non-overlapping sections, starts 3/18/33/48:
4 sections/loop, **16 train / 4 held per fold, 20 held total**.
No new anchors, no overlapping chunks (pseudo-replication), no
section re-cutting after results. Same-extraction bound stated:
held ground truth and cue come from the same rig extraction.
n=20 is small: margins in §7 are descriptive gates, no
significance claim; per-fold and per-section raw values are
reported so any reader can recompute every bar. Pooled =
mean of the 5 fold means (equal fold sizes; section-pooled is
identical and may also be printed).

## 5. Arms and exact dose counting

**Dose unit = one presentation**: one section shown once to the
update rule, producing exactly one sequential update (batch
size 1). Full-batch epochs are forbidden — order and dose must
be real (step-3 defect 2). A closed-form solve (e.g. ridge
regression in one step) makes repetition meaningless and is
invalid for a practise claim. **Epoch = exactly 16
presentations, each training section exactly once** (permutation
without replacement). Duplicates within an epoch are forbidden;
per-section weights ≠ 1 are forbidden in this substrate (a
weight is a hidden dose multiplier). Dream/review/curriculum
presentations = **0** in every arm. Test probes never update
and are counted separately. Every presentation is a ledger
entry (fold, arm, epoch, position, section id, label shown,
update applied y/n); an arm whose dose cannot be reconstructed
from the ledger is unscored. Permutation seeds per fold/epoch
frozen in the manifest; section order is identical across arms
that share a dose prefix (below).

| Arm | Dose (presentations) | Construction |
|---|---|---|
| freeze | 0 | Zero path. Printed beside every number. |
| mean_label (zero-learning) | 0 updates | Mean training path per categorical label; §3 fallback for unseen label. No practise; quantifies what the label alone gives. |
| single | 16 (1 epoch) | Checkpoint of the repeated trajectory after epoch 1 — same init, same order, so single is an exact prefix of repeated. |
| repeated (primary) | **160 (10 epochs)** | Same trajectory continued; primary dose D=10 epochs fixed here, before builder scoring. |
| dose checkpoints | 48 (3 ep), 480 (30 ep) | Checkpoints on the same trajectory; all reported, none selectable as "the" dose after scoring. |
| shuffled_label | 160 (10 epochs) | Fresh reset, same init, same section order; labels permuted across training sections (frozen seed, distribution preserved). |
| retention branches (§8) | +16 interference | State copied at single and repeated checkpoints; interference presentations counted on top. |

Dose rationale, declared honestly: D=10 is an order-of-
magnitude repetition fixed by the verifier a priori, not an
optimum found on these loops; the 1/3/10/30 ladder exists so
the dose curve — including overshoot at high dose — is shown
whole and cannot be cherry-picked. Any builder change to D
after seeing scored outputs is retuning on burned material.

Shuffled-label integrity: permutation reported per fold with
fixed-point count and same-sector swap count (a swap between
two sections of the same sector does not shuffle anything);
effective shuffle rate = fraction of presentations whose shown
label differs from the section's true label, reported and
≥0.75 required or the control is theatre (trap T9). Ordering,
init, learning rate, and section sequence are identical to
repeated; only label pairing differs. Nothing in the shuffled
arm may use true labels (no true-magnitude ordering — there is
no ordering signal at all beyond the frozen permutation).

Duplicate control: same manifest + seed run twice → identical
ledger, final parameters, and predictions, 100%.

## 6. Metrics (definitions frozen)

Per held section, then per fold, then pooled; never pooled
only. Denominators include abstentions/fallbacks.

- **Path MAE (primary)**: mean absolute error in px over
  t=1..14, all K=12 parts, both coordinates. t=0 excluded (it
  is identically zero — a trivial frame that dilutes MAE).
  MAE including t=0 may be printed for step-3 comparability,
  never gated.
- **Mid-path MAE**: t=1..13 (excludes endpoint; guards against
  endpoint-only wins). **Endpoint error**: mean over parts of
  ||pred[T-1] − true[T-1]|| px.
- **Direction cosine**: cos between mean-over-parts end
  displacement of prediction and of recorded section.
  **Correct-sign**: dot product > 0. Both reported per fold
  (mean cos, sign rate) and pooled.
- **Spacing ratio** per section: mean step norm of prediction
  / mean step norm of recorded section. Fold statistic =
  median of its 4 sections; pooled = median of 20. Per-section
  ratios and per-fold means also printed. Max predicted
  displacement reported; warp eligibility max_disp ≤ 24px
  flagged, never clipped or rescaled for scoring (display
  rescaling in step 3 was not evidence and is not repeated).
- Paired wins: count of held sections where repeated path MAE
  < freeze, and < single, out of 20.

## 7. Pre-registered bars — SMALL-PRACTISE tier

All of B0–B9 must pass. Any failure = FAIL kept at this tier;
no dose, cap, band, label, or learning-rate change on these
loops to rescue (a fix needs a new manifest and is labelled
re-run on burned material, never fresh evidence).

- **B0 Capacity.** P ≤ 8 by the §2 counting rules, count table
  in the declaration, verified at freeze.
- **B1 Dose and cue integrity.** Ledger reconstructs 100% of
  presentations; per-arm doses match §5 exactly (single 16,
  repeated/shuffled 160, checkpoints 48/480, interference +16);
  zero duplicates, zero weights ≠ 1, zero dream/review/
  curriculum presentations; cue contains nothing from the §3
  forbidden list (scorer masks and holds recorded sections;
  builder goodwill is not masking); duplicate control identical.
- **B2 Repetition helps path MAE.** Repeated pooled path MAE
  < single pooled path MAE, and repeated < single in ≥4/5
  folds. (Step 3: repetition hurt in 4/5 folds; this is the
  owner's claim, tested where it failed.)
- **B3 Beats freeze without freezing.** Repeated pooled path
  MAE < freeze pooled, repeated < freeze in ≥4/5 folds, paired
  wins vs freeze ≥11/20, and repeated mid-path MAE < freeze
  mid-path MAE pooled. Winning MAE by barely moving is blocked
  by B5's spacing floor; winning by melting is blocked by B5's
  ceiling.
- **B4 Beats zero-learning.** Repeated pooled path MAE <
  mean_label pooled path MAE. If a stored average per label —
  no practise at all — matches or beats the learner, practise
  added nothing, whatever direction says. Mean-label direction
  may still exceed the learner's (it did in step 3); that is
  reported, not gated, and may not be hidden.
- **B5 No overshoot, no freeze — spacing per fold.** Repeated
  spacing median inside **[0.35, 1.25] in every fold** and
  pooled. One fold outside fails B5; pooling may not rescue it
  (step-3 defect 4). Upper bound is the owner's no-overshoot
  requirement; lower bound blocks the near-freeze MAE win
  (step-3 single: spacing 0.076).
- **B6 Direction guard.** Repeated pooled dir cos ≥ 0.50,
  per-fold mean dir cos ≥ 0.30 in every fold, correct-sign
  pooled ≥ 0.80 (≥16/20) and ≥0.75 (≥3/4) in every fold.
  Necessary, not sufficient (§3 provenance bound).
- **B7 Endpoint beats freeze.** Repeated pooled endpoint error
  < freeze pooled endpoint error. (Step-3 kill criterion,
  kept: full 5.9047 vs freeze 5.6088 failed it even with the
  endpoint descriptor handed to it; here the descriptor is
  gone, so this bar is the honest version of the same test.)
- **B8 Shuffled labels worse.** Repeated pooled path MAE
  ≤ 0.95 × shuffled_label pooled path MAE, repeated pooled dir
  cos ≥ shuffled dir cos + 0.30, repeated correct-sign ≥
  shuffled correct-sign + 0.15, with effective shuffle rate
  ≥0.75 (§5). Labels must be load-bearing, not decoration.
- **B9 Dose curve does not blow up; not a learning-rate point.**
  At the 480-presentation checkpoint: spacing median ≤ 1.25 in
  every fold (no late overshoot) and ≥ 0.30 pooled, and path
  MAE ≤ 1.05 × repeated (160) pooled MAE. The 48-presentation
  checkpoint is reported; a non-monotonic ladder beyond these
  tolerances is reported as mechanism-not-understood. Sensitivity:
  pre-declared reruns at lr/2 and 2lr (same doses, counted)
  must preserve the sign of the dose effect pooled
  (repeated MAE < single MAE at each lr) or the result is
  downgraded in the report to a single-learning-rate point
  result and the §1 sentence may not be quoted without that
  bound. Sensitivity arms are never selected from.

## 8. Retention tier (optional, declared before scoring)

Retention is **not** required for SMALL-PRACTISE and may not be
claimed from it. If the builder declares the RETENTION tier at
freeze, all of R1–R3 must also pass; failing them while passing
§7 earns SMALL-PRACTISE only, with the retention failure stated
in the same report. Choosing the tier after seeing results is
retuning.

Interference construction (fixes step-3 B6 confounds): from the
single (16) and repeated (160) checkpoints, copy state and
practise **16 presentations = 1 epoch of the training sections
under opposite-rotated labels** (sector +4 mod 8, or the frozen
label set's declared opposite), order frozen, selection from
training labels only — held labels play no part. Then retest
held sections cue-only. Asymmetry bound stated in the report:
16 interference presentations equal single's entire dose but
10% of repeated's, so degradation deltas alone prove little;
R1 therefore gates **absolute** post-interference performance,
not only the delta (step 3: single degraded more yet beat full
before and after interference — that sentence shape is banned
unless both halves are printed).

- **R1 Absolute retention.** After interference: repeated
  pooled path MAE < freeze pooled and < single-after-interference
  pooled; repeated-after < freeze in ≥4/5 folds.
- **R2 Degradation.** Repeated MAE increase (after − before)
  < single MAE increase, pooled, with per-fold before/after
  table printed (step 3 reported pooled only; per-fold is
  required here).
- **R3 No post-interference overshoot/collapse.** Repeated-after
  spacing median ≤ 1.25 in every fold and ≥ 0.30 pooled;
  correct-sign after ≥ 0.70 pooled.

A dissimilar-filler branch (equal presentations, labels rotated
±2 sectors) may be added at freeze as a reported control; if
added, interference must degrade more than filler or the report
states interference specificity was not established. It is not
gated in this handoff.

## 9. Freeze protocol (before any scored run)

1. Builder declaration frozen/hashed: substrate shape, P count
   table (§2), fixed analytic structure list, update rule,
   learning rate + provenance, init, label set + provenance
   (§3), fallback rule, tier (§1/§8).
2. Manifest frozen/hashed: folds, sections, arms, doses,
   permutation seeds (section order and label shuffle),
   checkpoint doses, interference construction, metric
   definitions (§6), bars (§7–§8) verbatim.
3. Scorer written against a black-box interface (reset /
   present(section, label) / predict(cue) / state_digest);
   scorer holds recorded sections and constructs cues, so
   forbidden fields cannot reach the learner. Pass-field logic
   unit-tested against the bar list (step-3 `pass_B1_B6` gated
   B1–B6 plus B8–B11 while mislabelled — the pass computation
   is itself verified, with a test that flips each bar).
4. Scored run once per declared tier. Failures stay failed.
   Calibration, if any, happens before step 2 on disjoint
   synthetic material and is burned for scoring.
5. Results file: per-section raw metrics for every arm and
   checkpoint, per-fold and pooled summaries, full dose ledger
   (or its hash + counts per arm/fold), shuffle fixed-point /
   effective-rate report, fallback/abstention counts, parameter
   count table, protocol + manifest hashes, claim-ceiling
   sentence for the earned tier or the FAIL statement.

## 10. DO-NOT-SCORE traps (invalid run, not a scored FAIL)

Each trap names its detection procedure; a trap with no
detection in §5–§9 would itself be a verifier defect.

- **T1 Hidden capacity.** Templates/bases/statistics stored
  outside the P count. Detection: §2 count table audited at
  freeze; state_digest size and declaration cross-checked;
  mean-label template in the learner fails B0 by arithmetic.
- **T2 Endpoint descriptor in disguise.** Magnitude, exact
  angle, end state, future frames, or outcome-derived ordering
  reaching the cue. Detection: scorer-constructed cues (§9.3),
  §3 forbidden list checked field by field at freeze.
- **T3 Dose miscount.** Duplicates, weights, full-batch epochs,
  uncounted dream/review/curriculum, test-probe updates.
  Detection: B1 ledger reconstruction; doses must equal §5
  integers exactly.
- **T4 Shuffle theatre.** Fixed points / same-sector swaps
  making the control near-clean, or shuffled arm handicapped
  by different order/init/lr. Detection: effective shuffle
  rate ≥0.75, matched construction (§5), B8 margins are
  behavioural, not hash-only.
- **T5 Pooling rescue.** Pooled spacing/MAE hiding a failed
  fold; abstentions excluded; synthetic pooled with real.
  Detection: B2/B3/B5/B6 per-fold gates; denominators fixed §6.
- **T6 Repetition win by algebra.** Learning rate chosen so
  single must underfit and repeated must win, at one tuned
  point. Detection: lr provenance at freeze (§2), B9
  sensitivity sign check, claim ceiling (§1) names this dose-
  mechanism evidence, not biological practise.
- **T7 Mean-label smuggling / zero-learning win hidden.**
  Learner initialised from, or reading, per-label means; or
  report omitting mean_label. Detection: B0 counting, B4 gate,
  mean_label printed beside every MAE/direction number.
- **T8 Overshoot laundering.** Clipping/rescaling predictions
  to ≤24px or into the spacing band before scoring; spacing
  computed on rescaled paths. Detection: §6 raw-path metrics,
  max_disp flagged never clipped.
- **T9 Retune on burned loops.** Dose/cap/band/lr/label-set
  changed after scored outputs seen; best checkpoint or best
  sensitivity arm reported as the result. Detection: §9 hashes
  predate the run; ladder and sensitivity reported whole.
- **T10 Claim inflation.** Direction/sign quoted as learning;
  retention language without §8; acting/purpose/likeness
  language. Detection: §1 ceiling checked against report text
  before any PASS is announced.
- **T11 Authority invention.** Downloads, new acting data, or
  Q1–Q4 silence treated as yes; owner confirmation hardcoded.
  Detection: §4 material list, §3 provenance statement.

## 11. Kill criteria

Any one, under the frozen protocol, fails the declared tier and
blocks step 4 building on this practise state until fixed and
re-verified under a new manifest:

1. P > 8 by honest counting, or capacity hidden in stored
   templates/bases (B0/T1) — substrate is not the smaller
   substrate the owner ordered.
2. Dose cannot be reconstructed exactly, or duplicates/weights/
   full-batch updates reappear (B1/T3) — run invalid.
3. Repeated does not beat single on path MAE pooled and in
   ≥4/5 folds (B2) — owner's repetition claim not established
   in this substrate; honest FAIL kept, no dose escalation.
4. Repeated loses to freeze on path MAE or endpoint (B3/B7),
   or wins only by near-freeze spacing (B5 floor).
5. Mean-label zero-learning matches or beats repeated path MAE
   (B4) — practise added nothing over the label average.
6. Spacing median > 1.25 in any fold at 160 or 480
   presentations (B5/B9) — overshoot, the owner's named defect,
   is present; pooled spacing may not excuse it.
7. Shuffled labels retain as well as clean labels within B8
   margins — labels are decoration; substrate is not learning
   labelled material.
8. Direction collapses in any fold (B6) while MAE wins —
   amount without direction is melt/freeze in disguise.
9. Retention tier declared and R1–R3 fail, yet retention is
   claimed; or degradation delta quoted without absolute
   before/after values.
10. Report claims beyond the §1 sentence for the earned tier.

## 12. What builder owes verifier

Frozen/hashed declaration + manifest (§9); black-box scorer
access; per-section, per-fold, pooled raw metrics for freeze,
mean_label, single, checkpoints 48/160/480, shuffled_label,
sensitivity arms, and retention branches if declared; dose
ledger; shuffle and fallback reports; P count table. Verifier
recomputes every bar from raw per-section values independently
before any PASS is reported (step-3 reviewer precedent: bars
recomputed from JSON, stored verdicts not trusted). PASS, if
earned, is reported with the §1 sentence, bounds (burned loops,
label given not inferred, anatomy/likeness UNKNOWN, step3
unseen-acting FAIL stands, Q1–Q4 unanswered, owner eye
UNJUDGED — nothing acting shown), and the plain-words summary:
how many numbers it could learn, how many times it practised,
what it beat, spacing per fold, what this does not prove.
Step 3 passing authorises nothing downstream by itself.
