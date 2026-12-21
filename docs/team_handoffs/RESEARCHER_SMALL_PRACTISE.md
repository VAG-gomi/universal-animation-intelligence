# RESEARCHER — Smaller practise substrate (tiny, leak-free)

Role: researcher/design only. **No building, no scoring, no
retune of step 3.** Evidence labels: OBSERVED = read in the
files below; CONSTRUCTION = proposal for builder/verifier;
UNKNOWN = not established. Standing bounds unchanged:
step3 unseen-acting FAIL stands, likeness/anatomy UNKNOWN,
Q1–Q4 unanswered (silence is not yes), owner eye UNJUDGED
and not to be spent on this internal substrate.

Sources read: `docs/WATCH_PRACTISE_STEP3.md`,
`docs/WATCH_PRACTISE_STEP3_PROTOCOL.md`,
`docs/team_handoffs/{RESEARCHER,REVIEWER}_WATCH_PRACTISE_STEP3.md`,
`src/uai/newborn/{practise,run_practise,core}.py`,
`src/uai/race47/run.py` (rig extraction),
`tests/test_practise.py`.

## 0. Diagnosis this design answers (OBSERVED)

Step 3 failed in a specific, instructive way; the redesign
must remove each cause by construction, not by tuning:

1. **Capacity >> material.** `features()` emits 36 inputs
   (24 start-displacement + 8 sector one-hot + magnitude +
   cos + sin + bias); `SectionModel.W` is 36 x 360 =
   **12,960 parameters vs 16 training sections/fold**
   (5,760 correlated target scalars). Dose therefore
   overfit amount: path MAE single 2.2868 < freeze 2.3020
   < repeated10 2.3530 < repeated 2.5910 < full 2.6816;
   spacing rose 0.076 -> 0.943 while accuracy fell past
   freeze (B1/B3/B8/B10 FAIL, kill triggered).
2. **Label leak.** `label_of()` computes sector + exact
   magnitude from the held section's own mean end
   displacement and `features()` hands both to the model
   at test. Direction cos 0.7438 / correct-sign 1.00
   largely read the cue back: zero-learning `mean_label`
   scored dir cos 0.965. B2/B4/B9 license label-following
   only. Even with the endpoint given, full lost to
   freeze on endpoint error (5.9047 vs 5.6088).
3. **Dose miscounted, order fictitious.** `epoch()` is
   full-batch GD in blocks of 32; with n=16 every "epoch"
   is one gradient step on all sections, so permutation,
   curriculum order, spacing and massing are mathematically
   indistinguishable. Curriculum orders contained duplicates
   (32/24/16 entries), so true dose was curriculum 90,
   full ~125, "matched" ~142 epoch-equivalents, not the
   declared 60/95/95. B7/B8 were not clean ablations.
4. **Retention confounded.** B6 delta favoured full
   (+0.0225 vs +0.2967) while single was better before
   *and* after interference; interference material was
   selected using held-loop sectors; saturation inertia
   is indistinguishable from retained learning there.
5. **Pooled rescue.** B5 spacing passed pooled (0.943)
   while milestone (0.2847) and working (1.6057) folds
   were outside the band in opposite directions.

Design constants below (timescales, box, dose, step size)
are chosen *after* seeing these burned-loop results. That
is declared selection pressure: any run on the same 5
loops is mechanism exploration, never confirmatory
evidence. Confirmation needs fresh material (Q1–Q4).

## 1. The trade the owner/verifier must see first

CONSTRUCTION, load-bearing: a substrate with params << 16
sections **cannot store section-specific content**. Three
shared scalars can only calibrate *global dynamics* — how
much a movement continues, how much it returns. So the
claim ceiling drops honestly:

> "Repeated presentations calibrate and retain a shared
> continuation/return dynamics on seen material" — if it
> passes. Never: section memory, purpose, acting,
> unseen generalisation, likeness.

If section-specific retention is the claim wanted, this
substrate is the wrong tool and more labelled sections
are the unlock, exactly as step 3 concluded. Do not let
a tiny-model PASS be read as the owner's full repetition
idea established, nor a FAIL as it refuted: it tests the
smallest honest instantiation, which step 3's substrate
was not.

## 2. Primary substrate P3: three shared scalars

### 2.1 Task redefinition: continuation, not generation

Section = existing canonical unit (anchor 0, starts
3/18/33/48, W=15 points, K=12 screen parts, LOCO
16 train / 4 held per fold — OBSERVED, keep unchanged).
Split each section causally:

- **Cue (given, never scored):** prefix points 0..3.
- **Target (scored):** continuation points 4..14
  (11 points x 12 parts x 2 = 264 correlated scalars).
- **No label of any kind at test** (see §4).

This changes the task from whole-section generation to
continuation of an observed beginning — the researcher
handoff's prefix cue, now made the whole design. The
freeze baseline changes accordingly: hold prefix endpoint
`p_k(3)` constant (not zero path). All comparisons must
use continuation freeze; step-3 MAE numbers are not
comparable to continuation MAE and must never be pooled
with them.

### 2.2 Model (CONSTRUCTION)

Per part `k`, from prefix only:

- `p_k(t)`, t=0..3: displacement relative to section start.
- `v_k = (p_k(3) - p_k(0)) / 3` px/step (fixed estimator,
  no smoothing parameter).
- `vbar = mean_k v_k` (common mode), `w_k = v_k - vbar`
  (idiosyncratic mode).

Prediction for tau = 1..11 (point 3+tau):

```
p_hat_k(3+tau) = p_k(3)
               + phi(tau) * (a_c * vbar + a_i * w_k)
               - psi(tau) * c * p_k(3)

phi(tau) = 4 * (1 - exp(-tau/4))    # velocity continuation,
                                    # phi'(0)=1, phi(11)=3.74
psi(tau) = 1 - exp(-tau/10)         # slow return-to-start,
                                    # psi(11)=0.67
theta = (a_c, a_i, c)               # the ONLY learned state
```

Three mechanisms, each falsifiable by zeroing (ablation,
not refit-selection): common-mode continuation `a_c`,
part-specific continuation `a_i`, excursion-return `c`
(race49: acting here is excursion-and-return, so a return
term is the one piece of domain structure worth its
parameter). Basis functions are fixed analytic forms;
timescales 4 and 10 steps are design constants frozen in
the manifest, with 2/8 and 5/20 as pre-registered
sensitivity arms reported in full, never selected from.

Parameter accounting, honestly:

| Item | Learned/stored scalars |
|---|---|
| theta | **3** |
| Fixed basis phi/psi, estimator, box, eta | 0 (design constants) |
| Train-derived templates/PCA/mean paths | **banned** (see below) |
| Rig k-means centres (upstream, train-fold only) | declared, not learner state |

3 params vs 16 sections (ratio 0.19), vs 5,760 target
scalars/fold — but scalars are correlated, so the honest
denominator is sections, and sections cluster in 4 train
loops: 3 params against 4 loops is small, not negligible.
Per-fold theta must be reported; wild fold-to-fold theta
swings downgrade any pooled claim.

**Hidden-parameter ban.** Anything fitted on training
sections and used at test counts toward capacity:
`mean_label` templates (8 x 360 = 2,880 stored scalars),
PCA/low-rank bases, per-sector/per-part/per-loop gains,
train-set normalisation statistics. All banned in P3.
Normalisation uses fixed unit constants (px, steps) only.
Variants that break this (e.g. 8 prefix-octant amplitudes,
12 per-part gains, 6 basis coefficients) may exist only
as separately-manifested diagnostics with their true
count in the headline; per-part gains additionally inherit
fold-relative part identity (anatomy UNKNOWN) and must
never be primary.

### 2.3 Update rule: sequential, bounded, order-real

One **presentation** = one section = one SGD update of
theta on that section's continuation loss. No full-batch
step ever; order, spacing, massing and curriculum become
physically real, which step 3 only pretended.

- Loss per presentation: mean over the 264 scalars of
  Huber error (knee 3 px, fixed) — large genuine
  excursions cannot dominate the gradient.
- NLMS-style normalisation: gradient divided by
  `(s0^2 + mean_j ||F_j||^2)`, `s0 = 2 px` fixed, where
  `F_j` is the 3-vector of basis features for scalar j.
  Step size is then dimensionless and roughly invariant
  to section magnitude: big sections do not shout louder.
- Fixed step `eta` and per-presentation trust clip
  `||delta_theta|| <= 0.02`, both calibrated **on
  synthetic trajectories only** (known ground-truth theta,
  controllable forgetting), frozen before any real-loop
  scoring. No lr/ridge/dose search on scored folds —
  that was step 3's unprovenanced lr=0.05/ridge=1e-3.
- Projection after every update (see §3). Init
  `theta0 = (0,0,0)` = continuation freeze exactly, so
  zero-dose is a named point in parameter space, not a
  separate code path.

## 3. Regularisation by construction (not by penalty search)

Each item removes a step-3 failure mode structurally:

1. **Capacity:** 3 shared scalars across all parts,
   sections, directions, loops, times. Overshoot of the
   step-3 kind (memorising amount per section) is
   impossible; worst case is one global gain too large,
   visible as a single number.
2. **Box projection:** `a_c, a_i in [0, 1.5]`,
   `c in [0, 1]`. No sign-flip invention, no negative
   amplification. Output amount is bounded relative to
   cue: `||p_hat - p(3)|| <= phi(tau)*1.5*(||vbar|| +
   ||w_k||) + psi(tau)*||p_k(3)||`. Melt-amount beyond
   ~1.5x cue-implied motion cannot occur. If theta sits
   on a box face in most folds, the box is doing the
   work — report it, downgrade.
3. **Fixed basis:** temporal shape cannot be fitted to
   the 16 sections; only its three amplitudes can.
4. **Causal cue only:** no start-displacement input
   (anchor-origin artefact dropped), no label (§4).
5. **Bounded, normalised updates:** Huber + NLMS + trust
   clip + dose cap (§5). A single presentation can move
   theta at most 0.02; interference/forgetting remain
   possible because eta does not decay to zero.
6. **Abstention inside the learner:** if prefix motion is
   below a fixed floor (propose mean `||v_k|| < 0.05`
   px/step, frozen in manifest) or cue parts are
   unknown/fallback, emit hold + `Unknown`-style abstain
   flag, counted per fold — never invent a direction.
   Word-only requests (dance/jump/hello/bow) abstain by
   contract: P3 has no purpose input at all. No hardcoded
   `confirmed_by_owner=True` anywhere near this substrate.
7. **No selection on scored material:** dose, basis,
   box, eta, floor frozen pre-scoring; sensitivity arms
   reported whole. Picking the best-looking variant on
   burned loops converts the run to tuning, labelled so.

## 4. Leak-free label policy

Primary design has **no test label**. Training needs none
either: target is the recorded continuation. Banned cues,
each because it is computed from the scored future or the
held fold:

- endpoint sector / exact magnitude / sector cos-sin
  (`label_of`/`features` as-is: banned, delete the args);
- mean-per-label templates, Laban descriptor, peak time,
  return ratio, excursion magnitude of the full section;
- loop name as a feature or semantic label (provenance
  only; a section in `waking` is not thereby "waking");
- interference/curriculum/selection choices that read
  held-fold anything (step 3 selected interference by
  held sectors — banned);
- normalisation or basis statistics from held data;
  dose/basis/box chosen from held scores.

Allowed, declared: prefix-derived descriptors (prefix
velocity octant/magnitude) for *diagnostic grouping only*,
computed from points 0..3; training-side difficulty
ordering from training sections only (counts as order,
never duplicates, §5); rig centres fit on train loops
only (existing upstream practice, OBSERVED).

**Purpose-conditioned variant: not runnable honestly on
current material.** A purpose packet is leak-free only if
authored before the section is extracted/seen, coarse
(cardinal mark, fixed magnitude, `author_purpose` form),
with real owner confirmation. Choosing the packet by
nearest held endpoint is the step-3 leak wearing a packet.
Until fresh, purpose-labelled material exists (Q1–Q4),
this variant abstains. Prefix direction is signal the
model must use, not leak — provided shuffled-prefix
controls (§6) destroy performance; if they do not, the
cue is decoration and the claim dies.

## 5. Exact dose accounting

Unit definitions, frozen in the manifest and ledger:

- **Presentation:** 1 section shown once = 1 update.
  The 264 scalars inside it are correlated; never report
  them as 264 samples.
- **Epoch:** 16 presentations, each train section exactly
  once, order = seeded permutation recorded in the ledger
  (section hashes + order positions + update count).
- **Duplicates are presentations.** Curriculum weighting,
  review upweighting, dream/synthetic items: each extra
  showing increments the ledger under its own category.
  No arm may contain a hidden duplicate (step-3 B7/B8
  defect). Dream/review are excluded from primary P3;
  if ever reintroduced, synthetic presentations count
  toward dose and need a dose-matched real-presentation
  control.
- **Arms (dose = presentations = updates, always equal):**

  | Arm | Presentations | Per section |
  |---|---|---|
  | zero-dose (theta0) | 0 | 0 |
  | fixed-extrapolation theta=(1,1,0), 0 learned | 0 | 0 |
  | single | 16 | 1 |
  | repeated (primary contrast) | 160 | 10 |
  | dose diagnostics 2x, 4x (reported, not selected) | 32, 64 | 2, 4 |
  | massed (same 160, each section 10 consecutive) | 160 | 10 |
  | curriculum-order (same 160, train-difficulty order within epoch, no duplicates) | 160 | 10 |
  | shuffled-order control | 160 | 10 |
  | shuffled-prefix / shuffled-time / sign-flipped prefix | 160 | 10 |

  Primary contrast pre-registered: **single (16) vs
  repeated-spaced (160)**. The 10x dose is a design
  constant informed by burned results, declared as such;
  the dose curve (0/16/32/64/160) is reported whole and
  the best point on it may not be promoted post hoc.
  Massed-vs-spaced at identical dose is the cleanest
  repetition-structure test this substrate can run —
  impossible under step 3's full-batch update.
- **Interference/retention:** after the primary arms,
  +64 presentations (4 epochs) of an interference set
  defined from training material only (e.g. sign-flipped
  prefix/target pairs of train sections, declared
  synthetic, or train sections whose *prefix* direction
  opposes the train-fold median — never held-derived).
  Report **both** MAE delta and absolute post-interference
  MAE, per fold, plus `||theta_after - theta_before||`.
  Retention is credited only if repeated degrades less
  *and* ends no worse than single in absolute terms
  (the B6 trap), and theta movement shows the repeated
  arm was not merely saturated at a box face. Note the
  residual confound: 64 interference presentations are
  4x single's whole training but 0.4x repeated's; a
  filler-matched arm (single + 144 neutral presentations)
  is *not* neutral in a shared-parameter learner — any
  filler trains something — so if used, filler content is
  part of the claim and must be named, not hidden.

## 6. Controls and bars (proposed; verifier freezes)

Controls beside every number: continuation freeze
(theta0), fixed extrapolation (1,1,0) — if practise
cannot beat hand-set extrapolation, it calibrated
nothing — shuffled-prefix, shuffled-time-in-prefix,
sign-flipped prefix, zero prefix. Retrieval/mean-template
ceilings may be shown as ceilings only, with stored-scalar
counts attached, never as arms.

Metrics on continuation points 4..14 only: path MAE,
endpoint error (point 14, reported separately, never
alone), direction cosine of mean continuation
displacement, spacing ratio, abstain rate, theta per fold.
**Per fold first, pooled second; a pooled pass with a
fold outside the band is a fail** (step-3 B5 lesson).

Proposed bar shape (exact margins are verifier's, fixed
before scoring; n=4 held/fold supports sign-consistency
+ relative-margin bars, not pooled precision):

- repeated beats single *and* continuation freeze *and*
  fixed extrapolation on MAE, pooled and in >=4/5 folds;
- repeated spacing ratio inside a frozen band per fold;
- repeated direction cos > shuffled-prefix cos by a
  frozen margin (cue is real, earned from prefix);
- dose curve not monotonically worsening (step-3 B10);
  non-monotonicity recorded, not rescued;
- retention: delta and absolute criteria of §5 both hold;
- massed/spaced/curriculum claims only vs their
  dose-identical controls; equality = decoration, dropped;
- theta interior to box in most folds; abstain rate
  reported, excluded sections are abstentions, not
  silent deletions.

Kill: shuffled-prefix matches repeated, or repeated loses
to freeze/extrapolation, or spacing leaves band per fold
-> practise mechanism not established in this substrate,
stop, no organ added, no retune on burned loops.

## 7. Expected failure modes (named before any run)

| Failure | Signature | Reading |
|---|---|---|
| Freeze shrinkage | theta -> near 0, spacing << band, MAE ~ freeze | Continuation is multimodal/reversing; shared gain optimum is "barely move". Honest negative; do not add capacity to rescue on burned loops. |
| Prefix-noise amplification | `a_i` large, per-part error up, common-mode fine | Rig fallback parts / flow noise in `v_k`; idiosyncratic term is the suspect — ablation `a_i=0` diagnoses, not selects. |
| Reversal after prefix | endpoint error worse than freeze, mid-continuation fine | Excursion peaks inside continuation; `c` too slow (psi timescale) or return is part-specific. Basis mismatch, declared. |
| Still prefix, then onset | abstain/hold misses real movement | Purpose-driven onset is invisible to a prefix cue by construction. This is the purpose gap, not a tuning bug. |
| Common-mode capture | `a_c` dominates, direction = global drift | Camera/global flow, not body motion; anatomy UNKNOWN, claim stays geometric. |
| Part/loop heterogeneity | theta swings per fold, 1–2 folds fail all bars | 3 scalars compromise across unlike loops (milestone/working were weakest before). Pooled mean must not rescue. |
| Box saturation | theta on face most folds | Bound, not learning, sets amount; widening box after seeing this = tuning on burned material. |
| Optimiser artefacts | order-seed variance ~ arm differences; single ~ repeated | eta/clip miscalibrated for real gradient scale; synthetic calibration was supposed to prevent this — if it did not, say so. |
| Huber blindness | large-excursion sections systematically under-predicted | Robust loss downweights the very movements that matter; report error by prefix-magnitude stratum. |
| Retention inertia | small delta, theta barely moves, absolute MAE still worse | Saturation, not memory (B6 repeat). Both-criteria rule (§5) exists for this. |
| Design-constant overfit | P3 passes on 5 loops, fails fresh material | Timescales/box/dose were chosen post-step-3. Only fresh sections (Q1–Q4) can confirm; burned-loop PASS ceiling is mechanism plausibility. |
| Effective-n illusion | tight pooled CIs claimed from 264 scalars/section | Correlated scalars, 16 sections, 4 loops. Report per-section/per-fold, no scalar-count precision. |

## 8. Connection map (build inside, not beside)

```
panels + flow_cache
  -> race47 rig (fold centres, train loops only)   [existing]
  -> canonical sections anchor0 starts 3/18/33/48  [existing]
  -> prefix/continuation split 0..3 | 4..14        [new, causal]
  -> P3 theta(3) sequential practise + ledger      [replaces
       SectionModel/features/label_of in practise.py]
  -> continuation metrics + abstain flag           [runner]
  -> warp_servant visualisation only, owner UNJUDGED
```

Interface requirements for builder (no code here):
`features(start, sector, mag)` and `label_of` must not
survive into the tiny path — cue function takes prefix
points only, so leak is unrepresentable, not merely
unused. Ledger appends every presentation (hash, arm,
order position, category real/synthetic/interference).
Tests required before scoring: parameter-count assert
(=3); dose-ledger assert (presentations = updates, no
duplicates in an epoch); causality test (mutating
continuation frames cannot change the cue); projection/
bound test; order-matters synthetic test (massed !=
spaced on synthetic data — the step-3 full-batch defect
as a regression test); abstain test; shuffled-prefix
synthetic control. Existing toy test (repeated beats
single at 12,960 params on synthetic linear data) is not
evidence for P3 and should not be cited as such.

## 9. Claim ceiling and next step

Ceiling, whatever the outcome: shared-dynamics
calibration/retention mechanism on burned loops,
continuation task, prefix given. Not acting, not purpose,
not section memory, not unseen, likeness/anatomy UNKNOWN,
step3 unseen FAIL stands, owner eye UNJUDGED.

Recommendation: verifier freezes manifest (basis, box,
eta/clip after synthetic calibration, dose table, bars,
kill) *before* builder touches real sections; builder
implements P3 + ledger + tests; one scored run; reviewer
recomputes per fold. If P3 fails by freeze shrinkage or
heterogeneity, the conclusion is the step-3 conclusion
with cleaner evidence: practise needs more labelled
sections (Q1–Q4, owner's ruling) — not a bigger model on
the same 16.
