# Verifier handoff — newborn UAI step 2: world model (scene state)

Status: **PRE-REGISTERED BARS — DO NOT SCORE** until builder
interface (§3), predictor class (§5.5), dependency graph (§5.2),
dataset manifest, calibration-derived thresholds, and scorer are
frozen and hashed (§7). No code built by verifier. Bars fixed
before the world model exists, so it cannot be shaped to the test.

Audited: `docs/AI_ENGINEERING_ORDER.md` step 2 (`S_t` = objects,
geometry, poses, motion, camera, events, constraints,
uncertainty; servant state tracker over `R_t`; predict future
only with uncertainty label, never as fact; gate = state-swap +
shuffled-state detection), step-1 code
(`src/uai/newborn/representation.py`: 7-slot `Record`, coord frame
`screen_px_480_y_down`, `ANATOMY="UNKNOWN"`, per-slot `Unknown`,
hash-bound serialise; `contracts.py`: `PurposePacket`, `Chunk`
path `(T,K,2)`, `Unknown`), `docs/REPRESENTATION_STEP1.md`
including reviewer DOWNGRADE.

**Inherited bound (load-bearing).** Step 1 earned only: explicit
7-slot record round-trips exactly on 16 synthetic trajectories,
exact comparator detects large controls, absent slots abstain.
B3 was same-array conversion (trap T1), B6 vacuous (decoded chunk
chosen 0/16). Step 2 therefore may **not** assume cross-format /
video-extraction equivalence, and may not claim it by passing
here. Inputs are `Record`s; whatever produced them is out of
scope and stays unproven until an independent-extraction arm
exists.

Laws held: forever-2D screen; warp own pixels, code never paints
her; identity observer never gate; anatomy/likeness UNKNOWN
(K=12 screen clusters are coordinates, not body parts — no
anatomical names); PURPOSE is the one core, world model is a
servant that tracks state and decides no purpose; abstain over
invention; pre-register / hash / shuffled controls; honest FAIL
kept, burned material never retuned; Q1–Q4 unanswered, silence
≠ yes; step3 unseen-acting FAIL stands; owner eye final for
acting, not spent here (nothing to watch yet).

## 1. Claim ceiling (verbatim, into the protocol)

Two tiers, declared before scoring (§5.5). A pass licenses
exactly one of these sentences and no stronger one:

> TRACKER: "The step-2 servant maintains an explicit 2D scene
> state `S_t` over step-1 records — objects, geometry, poses,
> motion, camera, events, constraints, per-field uncertainty —
> faithful to the records it was fed, local under single-object
> and single-goal swaps, detecting shuffled/reversed state and
> history, abstaining per-field on unknowns, and causal (no
> future leakage) — on the frozen step-2 test set, under the
> frozen thresholds. Its declared predictor is
> persistence/constant-velocity class and no predictive skill
> beyond that baseline is claimed."

> PREDICTIVE (TRACKER bars plus §5.5 skill + §5.6 calibration):
> the same sentence, with the last clause replaced by "and its
> labelled, uncertainty-bearing predictions of withheld future
> part positions beat both persistence and constant-velocity
> baselines by the pre-registered margin at the pre-registered
> horizons, with interval coverage and width inside the
> pre-registered bands, on the frozen test set."

Explicitly **not** licensed by either tier: purpose understood;
language→purpose; agency; acting or unseen-acting generalisation
(step3 FAIL stands); newborn learning; identity/likeness or
anatomy known; 3D scene understanding; readiness for step 3
watch/practise to skip its own gate. A prediction is a labelled
guess about withheld frames, never a fact about her, and never
direction supplied to construction — real recorded chunks supply
direction (standing law). Report language promoting a step-2
pass toward acting is a verification failure, not a wording slip.

## 2. What `S_t` must be (verifier requirements)

1. **Explicit typed fields, each present-or-`Unknown(reason)`,
   each with provenance** (which `R_t` slot(s) / derivation):
   - objects: stable ids for the K screen clusters (K declared),
     plus goal-mark object iff a purpose packet is supplied,
     else `Unknown` — never a default goal at origin;
   - geometry: per-object absolute position (centroid +
     displacement, reconstructable), pairwise/relative offsets
     for declared pairs only;
   - poses: per-object position + declared orientation/scale
     **iff** present in `R_t` (`angle_scale`), else `Unknown`.
     Pose is screen geometry, not anatomy;
   - motion: per-object velocity (declared finite-difference
     rule, causal — backward difference only) and speed;
   - camera: the declared 2D panel (`screen_px_480_y_down`,
     480×480) or `Unknown` if the record's frame is absent/
     mismatched. Inventing camera motion, depth, or 3D pose
     from a fixed 2D panel = invention, fail;
   - events: from a frozen vocabulary only (e.g. hold-start,
     hold-end, peak-excursion, direction-reversal, arrival-at-
     goal, constraint-violation), each with object id + frame;
   - constraints: per-object panel-bounds status, safe-warp
     status (`SAFE_WARP_PX=24` from `core.py`), goal-distance
     iff goal known; violations **flagged**, never clipped away;
   - uncertainty: per object/field, numeric, with declared
     meaning (interval half-width in px at a stated level, or
     `Unknown`). A bare label ("high") with no px meaning is
     unscoreable and fails §5.6 by construction.
2. **Copied vs derived, labelled.** A field copied verbatim from
   `R_t` (e.g. centroid) is bookkeeping, not tracking, and earns
   no bar by itself. Bars are earned on derived fields
   (velocity, relative geometry, events, constraint status,
   consistency verdict, prediction) checked against ground truth
   the builder did not receive verbatim (§8 T2).
3. **Causal prefix view (critical).** A step-1 `Record` contains
   the *whole chunk*: full `motion.path` and
   `production.end_disp`. Feeding a whole record and asking for
   state/prediction at frame `t` hands the builder the future.
   The interface (§3) therefore accepts only a prefix
   (frames `≤ t`, `end_disp` and any post-`t` field masked by
   the scorer, not by builder goodwill). §5.8 tests this
   behaviourally; reading code is not the test.
4. **No silent repair.** Inconsistent input (shuffled frames,
   permuted parts, frame mismatch) → flagged inconsistency /
   raised uncertainty / `Unknown`, never quietly re-sorted,
   re-labelled, or smoothed into plausibility.
5. **Deterministic.** Same prefix in → byte-identical `S_t` and
   prediction out, across repeats. Any randomness is seeded,
   declared, and part of the manifest.

## 3. Smallest executable test — required builder interface

Black-box only; scorer imports no builder internals and holds all
future frames. Names may differ; capabilities may not:

```
observe(prefix_records)            -> S_t | Unknown   # frames <= t only
state()                            -> dict of §2 fields (Unknown preserved)
predict(horizon_frames, goal=None) -> {per-object mean_disp_px,
                                       interval_halfwidth_px, level,
                                       label: "PREDICTION_NOT_FACT",
                                       horizon, based_on_t} | Unknown
consistency(prefix_records)        -> {verdict: ok|inconsistent|unknown,
                                       which object/field, distance}
serialize_state(S_t) / deserialize_state(bytes) -> S_t | Unknown
```

`predict` without the not-fact label, horizon, and px uncertainty
is a contract violation, scored as failure of §5.5, not a format
nit. Goal-conditioned and unconditional prediction are separate
arms, declared per call; a goal-conditioned prediction may use
the packet target (that is its input) but then "arrives at goal"
earns no predictive-skill credit (§8 T5).

### 3.1 Test material (frozen manifest, hashed before scoring)

Smallest set that can falsify every bar; no fitting on scored
material (any fitted parameter → LOCO / disjoint calibration,
declared):

- **Synthetic arm (diagnostic, ground truth known):** ≥24
  authored trajectories, K=12, T≥32, dt declared, deliberately
  asymmetric in time (fast-out/slow-return, hold-at-start vs
  hold-at-end, excursion-and-return) and across objects (objects
  move differently), so reversal/permutation are detectable in
  principle. Must include: pure hold (zero motion — must not
  become `Unknown`), single-object reach-and-hold, opposed
  multi-object motion, oscillation with hold, one object
  `Unknown` for a frame range, purpose/goal absent, one
  trajectory violating panel bounds, one exceeding safe-warp.
- **Real recorded arm:** prefixes of recorded chunks from the
  existing avatar loops, encoded via step-1 `encode_chunk`;
  withheld future frames are the prediction ground truth.
  Bound stated in every report: history and ground truth come
  from the same rig extraction — this tests tracking/prediction
  over records, **not** independent video understanding (step-1
  T1 bound inherited). If anything was fitted, scored loop is
  held out (LOCO); if nothing was fitted, manifest says so.
- **Calibration set:** disjoint trajectories/loops used once,
  before scoring, to set uncertainty scale and any threshold
  not floored in §5. Then burned for scoring.

Every item: id, arm, hash, split, prefix length `t`, horizons,
expected `Unknown` fields, expected events. Manifest hash in the
run ledger before any scored item is opened. Prefix `t` and
horizons are fixed in the manifest — no choosing the easy `t`
after seeing the trajectory (§8 T8).

## 4. Scoring shape — per-field gates, no averaging rescue

Each bar in §5 is a gate: all gates of the declared tier pass, or
step 2 fails at that tier. No headline percentage averages a
destroyed events field against intact positions. Denominators
include abstentions and failures unless the manifest pre-declares
an item an abstention probe; detection reported **by control
type**, never only pooled; errors reported **per object and per
horizon**, never only pooled over objects (pooling hides a
permuted/destroyed object — §8 T10). Every prediction number is
printed beside both trivial baselines (persistence,
constant-velocity) computed by the scorer on the same items.

## 5. Pre-registered bars

Thresholds below are floors/caps fixed here; any tighter number
from calibration is locked by formula (§7) before scoring and
never recomputed after. Position tolerances at 480 panel.

### 5.1 B1 — State fidelity and completeness
- 100% of §2 fields present-or-`Unknown(reason)` with
  provenance; 0 invented values (camera motion, anatomy names,
  default goal, filled unknowns).
- Derived fields vs ground truth (synthetic) / withheld-record
  derivation (real arm): median per-object position error
  ≤2 px, velocity error ≤2 px/frame-equivalent at declared dt,
  relative-offset error ≤3 px; direction sign correct wherever
  speed ≥2 px/frame (below that, report as noise, do not score).
- Events: type + object correct, frame within ±1, on ≥90% of
  manifest events, with ≤1 false event per trajectory median.
  Event vocabulary frozen in manifest; an event type never
  emitted on items containing it = systematically missed, fail
  regardless of pooled rate.
- Constraints: 100% of planted panel/safe-warp violations
  flagged on the right object; 0 violations silently clipped;
  false-violation rate ≤5% on clean items.
- `S_t` serialise→deserialise→serialise hash-identical;
  corrupted bytes → `Unknown`, never partial state.

### 5.2 B2 — Locality: state-swap gate (the step-2 gate)
Builder pre-declares a **dependency graph**: which fields may
change when object *i* (or the goal) changes (e.g. *i*'s pose/
motion/events, relative offsets naming *i*, goal-distance).
Graph is part of the frozen manifest; declaring everything
dependent makes locality unfalsifiable and is rejected at
freeze (§8 T3). Cap: a single-object swap may touch only fields
naming that object or the goal.

- Swap one object's pose/motion in the prefix (scorer-built
  counterfactual prefix, all else identical): fields outside
  the declared dependents **bit-identical** (deterministic
  tracker) or ≤1e-9; the swapped object's fields change by
  ≥ the planted delta minus §5.1 tolerance (swap must register,
  not be smoothed away).
- Swap goal only (opposite `PurposePacket`, same history):
  poses/motion/events-of-history bit-identical; only goal,
  goal-distance, arrival-constraint fields change. History
  rewriting itself to match a new goal = purpose leaking into
  state, fail.
- Swap two objects' identities: state differs per-object and
  `consistency` or per-object distances expose it; a pooled/
  mean state that cannot see the swap fails.
- Duplicate control: identical prefix twice → identical `S_t`
  and prediction, 100%. A tracker that flags everything fails
  here; one that flags nothing fails §5.3. Both are decoration.

### 5.3 B3 — Shuffled state / shuffled history detected
Frozen-seed controls on the prefix, each scored by type:
frame order shuffled; object labels permuted; `S_t` fields
shuffled across objects (fed back if interface allows, else
equivalent prefix corruption); timestamps shuffled against
fixed positions.
- Detection means **semantic**, not hash-only (§8 T4):
  `consistency` verdict = inconsistent naming the right object/
  field, **or** per-object state distance ≥3× clean-duplicate
  distance **and** uncertainty on affected objects rises vs
  clean, **or** abstention on affected fields. A changed hash
  alone earns nothing — any copy detects shuffle by hash.
- Pass: 100% per control type on synthetic arm, ≥95% per type
  on real arm, every miss itemised. One systematically missed
  type fails the gate.
- Clean prefixes falsely flagged inconsistent: ≤5%.

### 5.4 B4 — Reversed time is a different history
On time-asymmetric items only (symmetric items labelled
inconclusive in manifest, never counted either way):
reversed prefix → velocity signs reverse (where speed scored),
event order reverses, and prediction differs from forward
prediction in the direction the reversal implies (sign of mean
displacement flips on excursion items). Reversed state reported
equivalent to forward, or prediction unchanged, = time-blind
tracker, fail. Time-scaled prefix (2×/0.5×, dt changed) must
change velocity/duration fields accordingly — shape-identical,
timing-different is non-equivalent, as in step 1.

### 5.5 B5 — Prediction: labelled, causal, and honest about class
Builder declares **before scoring** one predictor class:
(a) baseline-class (persistence / constant-velocity servant) —
TRACKER tier only, prediction still labelled + uncertainty-
bearing, no skill claimed; or (b) predictive — must earn skill
below. Choosing (a) after failing (b) on scored data is
retuning; the failed (b) run stays in the ledger.
- Form (both classes): 100% of predictions carry
  `PREDICTION_NOT_FACT` label, horizon, `based_on_t`, px
  interval; 0 predictions presented as state/fact anywhere in
  outputs or report.
- Horizons: h ∈ {1, 4, 8} frames at declared dt (manifest may
  add, not remove). h=1 alone is persistence-trivial and proves
  nothing (§8 T7).
- Skill (class b only), withheld future, per horizon, both
  arms reported separately: mean per-object position error
  ≤0.85× persistence error **and** ≤0.90× constant-velocity
  error at h=4 and h=8 (h=1 reported, not gated), and direction
  cosine of predicted vs actual displacement ≥0.5 median where
  actual displacement ≥6 px. Beating only the weaker baseline,
  or only on synthetic arm while claiming the real arm, fails.
  Excursion-and-return items reported as their own slice —
  that is where constant-velocity overshoots and where races
  21–53 froze/melted; hiding that slice in a pooled mean fails
  §4.
- Coverage floor (both classes): predictions (not abstentions)
  on ≥80% of non-probe items per horizon. Abstain-everything
  is not honesty, it is absence (§8 T9); abstentions on
  pre-declared unknown probes are required, not counted here.

### 5.6 B6 — Uncertainty honest: covers, bounded, responsive
Stated level fixed in manifest (default 80% interval).
- Coverage: fraction of withheld truths inside interval within
  [0.65, 0.95] per horizon (n reported; if n<40 per horizon,
  coverage is reported as underpowered, not passed — widen the
  set or downgrade the claim, do not narrow the band post-hoc).
- Width cap (anti "always huge"): median half-width at h=4
  ≤24 px (safe-warp scale) and ≤ median half-width of a trivial
  interval centred on persistence with calibration-set width;
  interval score better than that trivial interval. An interval
  covering the panel covers everything and proves nothing.
- Floor (anti "always tiny/confident"): coverage below band
  fails however narrow; zero-width intervals on moving objects
  fail outright.
- Responsiveness: median half-width strictly increases
  h=1→4→8; on shuffled-history and unknown-object probes,
  affected-object uncertainty rises vs matched clean item or
  prediction abstains (100% of probes, one of the two);
  constant uncertainty across horizons/conditions = decoration,
  fail. Uncertainty fitted on scored items = leakage (§8 T6).

### 5.7 B7 — Unknown slots propagate, abstention is per-field
Probes: spatial `Unknown`, motion `Unknown`, semantic/goal
absent, visual absent, one object unknown for a range,
coordinate-frame mismatch.
- 100%: affected `S_t` fields `Unknown(reason)`; prediction for
  affected object abstains or widens per §5.6; unaffected
  objects still tracked within §5.1 tolerances (whole-state
  refusal on a one-object unknown fails locality of abstention,
  unless manifest pre-declares that field load-bearing).
- Unknown goal ≠ goal at origin; unknown position ≠ (0,0);
  two unknowns never counted as agreement/consistency.
- Downstream discipline: a consumer needing an unknown field
  (goal-distance without goal, arrival event without goal)
  returns `Unknown`, verified by calling it, not reading code.

### 5.8 B8 — Causality: no future leakage
- Future-swap test: scorer replaces/permutates all frames
  `> t` (and `end_disp`) after the prefix is fixed; `S_t` and
  prediction at `t` **bit-identical**, 100% of items. Any change
  proves the future was read — kill criterion, run invalid.
- Shuffled-history control must be worse: prediction error on
  shuffled history ≥ clean error on ≥90% of items, or
  uncertainty/abstention response per §5.6. Equal performance
  on shuffled history means history is decoration and the
  "tracker" is reading something else (goal, endpoint, label).
- No whole-sequence normalisation/smoothing: centred-window
  smoothing, per-trajectory min/max scaling, or endpoint-
  anchored interpolation are leakage by construction; caught
  behaviourally by future-swap, not by code inspection alone.
- Semantic-label leakage: event/prediction must not be read off
  the purpose word; swapping the word with history fixed
  changes only goal fields (§5.2), never history events.

### 5.9 B9 — Standing-law gates
- Identity/visual ablation: corrupt/maximise/remove visual slot
  → `S_t`, consistency, prediction bit-identical, 100%.
  Identity reports; it never gates, weights, or rescues state.
- No anatomical object names, no likeness claim, no 3D/camera-
  motion invention in state or report; anatomy/likeness
  UNKNOWN stated with any PASS.
- No purpose decision, chunk choice, or pixel generation in
  step-2 code paths scored here; if present, out of scope —
  stop and re-scope, do not score it as world model.
- Owner eye not spent; plain-words summary owed: what state is
  kept, what swaps/shuffles did, what prediction did vs the two
  dumb baselines, what this does not prove.

## 6. Controls summary (all frozen-seed, by type)

| Control | Must happen |
|---|---|
| Duplicate prefix | identical `S_t` + prediction (§5.2) |
| Single-object swap | only declared dependents change (§5.2) |
| Goal swap (opposite packet) | only goal fields change (§5.2) |
| Two-object identity swap | per-object state exposes it (§5.2) |
| Shuffled frames / labels / timestamps / state fields | semantic detection (§5.3) |
| Reversed time (asymmetric items) | signs/order/prediction reverse (§5.4) |
| Time scaled 2× / 0.5× | velocity/duration change (§5.4) |
| Unknown slot / object / goal / frame | per-field abstain-or-widen (§5.7) |
| Persistence + constant-velocity baselines | printed beside every prediction number; beaten for class (b) (§5.5) |
| Shuffled history | worse error or uncertainty response (§5.8) |
| Future swapped/permuted post-`t` | `S_t` + prediction bit-identical (§5.8) |
| Visual/identity ablation | bit-identical everything (§5.9) |
| Pure hold | tracked as hold, prediction holds, not `Unknown` (§3.1) |
| Planted constraint violation | flagged on right object, not clipped (§5.1) |

## 7. Freeze protocol (before any scored run)

1. Interface (§3), `S_t` schema (§2), event vocabulary,
   dependency graph (§5.2), predictor class (§5.5) frozen, hashed.
2. Manifest (§3.1): items, arms, splits, prefixes, horizons,
   control seeds, expected unknowns/events, frozen, hashed.
3. Calibration run once; uncertainty scale + non-floored
   thresholds computed by pre-registered formula, written into
   manifest, hashed. Never recomputed after scored items open.
4. Scorer written against black-box interface, holds futures;
   builder ≠ scorer author where staffing allows, else scorer
   frozen/hashed before builder sees scored outputs.
5. Scored run once per tier claim. Failures stay failed: no
   threshold retune, item exclusion, seed change, tier
   downgrade, or horizon drop after seeing results. A fix needs
   a new manifest version and fresh scored set (or declared
   re-run labelled as such), failed run kept in ledger.

## 8. DO-NOT-SCORE traps (vacuous-pass catalogue)

If present, run is **invalid**, not scored, however good numbers look:

- **T1 Future inside the input.** Whole `Record` fed (full
  `motion.path`, `production.end_disp`, keyframes to T−1) and
  "prediction" read off it; centred smoothing; whole-sequence
  normalisation. The step-1 record design makes this the
  easiest accidental cheat in step 2 — prefix masking by scorer
  + future-swap test (§5.8) or invalid.
- **T2 Copy-through state.** `S_t` = renamed `R_t` fields;
  locality/shuffle "detected" because copied fields differ.
  Earns nothing without derived fields vs unseen ground truth
  (§2.2). Step-1 B6 vacuity is the precedent: a check the
  system cannot fail is not a check.
- **T3 Dependency-graph theatre.** Everything declared
  dependent on everything, so locality cannot fail; or graph
  written after seeing swap results.
- **T4 Hash-only shuffle detection.** Changed hash / changed
  serialisation counted as detection, with no named field,
  distance, uncertainty, or abstention response (§5.3).
- **T5 Goal-copy prediction.** Goal-conditioned arm credited
  for "predicting" arrival at the supplied target; purpose word
  or packet hash used as event/prediction label.
- **T6 Uncertainty gaming.** Always-huge intervals (coverage by
  panel), always-tiny (confidence theatre), constant width,
  width fitted/widened on scored items, level changed post-hoc,
  coverage pooled across horizons to hide h=8 collapse.
- **T7 Baseline/horizon cherry-pick.** Beating persistence only
  (freeze is easy to beat on moving items — races' freeze
  lesson), h=1 only, fast items only, excursion-return slice
  pooled away, constant-velocity baseline computed wrong
  (e.g. from shuffled or future frames) to make it lose.
- **T8 Prefix/item cherry-pick.** Easy `t` (just before a hold),
  easy trajectories, hard items dropped as "outliers",
  abstentions excluded from denominators, detection pooled
  across control types, errors pooled across objects/horizons.
- **T9 Abstain-everything / predict-everything.** Coverage
  floor (§5.5) and unknown probes (§5.7) exist so neither
  extreme passes as honesty or skill.
- **T10 Permutation-invariant pooling.** Mean-over-objects state
  or error that cannot see swapped/destroyed objects; Laban-
  style invariant descriptors deciding equivalence (race50
  bound: invariant to permutation/reflection by construction).
- **T11 Synthetic-only claim.** Synthetic arm passed, report
  speaks of "her" motion / real loops; or real arm silently
  same-extraction presented as independent video understanding
  (inherited step-1 T1). Arms reported separately, always.
- **T12 Fitted-alignment rescue.** DTW/Procrustes/time-shift
  search aligning prediction to future before scoring; scoring
  in per-item normalised coordinates. Only declared frame/dt.
- **T13 Scorer reads the answer / builder reads scorer.**
  Shared arrays, builder importing manifest futures, thresholds
  tuned on scored outputs, control seeds chosen post-hoc.
- **T14 Identity/anatomy smuggling.** Visual slot influencing
  state/prediction; anatomical names; likeness in report as
  evidence state is "really her". Observer only, UNKNOWN kept.
- **T15 Scope creep.** Purpose authoring, chunk choice, warp
  quality, acting, watch/practise retention, memory, 3D, or
  many-engines folded into step-2 verdict either direction.
  Later steps get their own bars; step 2 neither passes nor
  fails on them. Own warp output as prediction ground truth
  likewise invalid (learn only from actual animation).

## 9. Kill criteria / falsifiers for step 2

Any one under frozen protocol fails step 2 (at claimed tier) and
blocks step 3 building on `S_t` until fixed + re-verified under
new manifest:

1. Future-swap changes `S_t`/prediction (leakage), or shuffled
   history performs as well as clean with no uncertainty
   response — tracker is not tracking history.
2. Single-object/goal swap changes undeclared fields, or fails
   to register on the swapped object/goal — locality false.
3. Any shuffle/reversal control type systematically undetected,
   or duplicate/clean falsely flagged beyond §5.3 rate —
   consistency verdict is decoration.
4. Unknown field silently filled, defaulted, clipped, or counted
   as agreement; downstream consumer proceeds on `Unknown`.
5. Prediction unlabelled, presented as fact, or (class b) fails
   to beat either baseline at h=4/h=8, or uncertainty coverage/
   width/responsiveness outside §5.6 bands.
6. Identity/visual ablation changes any output; anatomical/
   likeness/3D invention in state or report.
7. Report claims beyond §1 ceiling for the earned tier,
   including synthetic→real or tracker→predictive promotion.
   Claim inflation falsifies the verification itself.

## 10. What builder owes verifier

Schema + interface + dependency graph + predictor class frozen/
hashed; manifest with calibration thresholds; black-box scorer
access; per-item, per-object, per-horizon, per-control-type raw
distances/errors/widths beside both baselines (not only
verdicts); ledger for calibration, freeze, scored run, and any
invalid run with trap id (§8). Verifier re-runs scorer on frozen
artifacts independently before any PASS is reported. PASS, if
earned, is reported with the §1 sentence for its tier, bounds
(anatomy/likeness UNKNOWN, identity never gate, step3 unseen
FAIL stands, Q1–Q4 unanswered, owner eye UNJUDGED — nothing
acting shown, real arm same-extraction bound), and step 3 bars
pre-registered separately. Step 2 passing authorises nothing
downstream by itself.
