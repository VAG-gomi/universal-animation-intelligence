# Reviewer — newborn UAI step 2 world model (independent audit)

Verdict: **CONFIRM FAIL** (PREDICTIVE tier, as declared). Not invalid:
no leakage found, and the failing bars fail by margins no audit
correction rescues. But several PASS sub-bars are **downgraded to
NOT ESTABLISHED** — the runner computes weaker checks than the
protocol froze — and B6-real flips to FAIL under the protocol text.
No retune/rerun of the scored set was done; numbers below are
recomputed from `examples/world_model_step2/results.json` aggregates
and read from `world.py` / `run_world.py`. Protocol sha256 in
results matches the file on disk (`4f1d57bd…981b`, verified).

## 1. Leakage audit — clean

- Prefix/future: scorer encodes only `path[:16]`; `production.end_disp`
  is then disp at t. `observe`/`predict` never receive future frames.
  Future-swap check is therefore tautological (identical sliced inputs
  in, identical state out) — it proves the interface, not builder
  causality — but code inspection shows no other future channel.
- Synthetic: calibration seeds 101–124, scored 202–225, disjoint.
  Library = calibration trajectories only; calibration queries exclude
  their own trajectory's windows. Library windows (starts 0/4/8) use
  later frames of *calibration* trajectories — intended recorded
  continuation, not scored leakage.
- Real LOCO: held loop excluded from k-means centres, calibration,
  and library; calibration residuals are inner leave-one-train-loop-out
  (`real_lib_for` excludes the query's loop). Seed-panel centroids are
  from frame anchor+2, before the prefix. Part identity fold-relative,
  anatomy UNKNOWN — as declared.
- Goal: `predict` never reads the goal. (Probe-only wart: scorer
  hand-attaches `target_disp` into the semantic slot, bypassing the
  Record schema, which normally drops it — so goal-distance/arrival
  are not exercised through the real interface.)
- Provenance gap: results hash only the protocol, not `world.py`,
  `run_world.py`, or a manifest. Code-freeze-before-scoring is
  therefore unprovable from artifacts. This weakens PASS claims; it
  does not invalidate a FAIL.

## 2. Bar computation vs protocol — recomputed

B5 skill (ratios recomputed exactly from stored means; all match):

| arm | h | vs persistence (≤0.85) | vs CV (≤0.90) |
|---|---|---|---|
| synth | 4 | 0.611 ✓ | **1.200 ✗** |
| synth | 8 | 0.788 ✓ | 0.881 ✓ |
| real pooled | 4 | **1.080 ✗** | 0.762 ✓ |
| real pooled | 8 | **1.049 ✗** | 0.644 ✓ |

Real predictor beats overshooting CV but loses to freeze/persistence
at both horizons — the races' freeze lesson, again. Synthetic w=0 at
every horizon (calibration chose pure damped-CV; ensemble unused) and
damping loses to plain CV at h=4. FAIL is real on both arms.
CV baseline (mean velocity last 3 frames, undamped) is fair, if
anything harder than last-frame CV. Ensemble window/future indexing
checked: correct, no off-by-one penalising the predictor.

B3 shuffle: frames 24/24, timestamps 24/24, **part_labels 5/24**,
clean false-flag 0. Systematic miss = gate FAIL as written. Cause is
structural: `consistency` jerk statistics and mean uncertainty are
permutation-invariant, so permuting part labels against fixed
centroids is nearly invisible to the detector by construction.
Real-arm B3 (≥95%/type) was never run at all.

B6 uncertainty: runner uses `median_halfwidth ≤ 1.5 × trivial`;
protocol froze `≤ trivial`. Real h=4: 4.709 > 4.218 → **B6-real
FAIL under protocol** (stored PASS is a scorer deviation). Also:
pooled median/trivial are medians of fold medians, not pooled
medians; trivial width lacks the declared per-object scale factor;
shuffled/unknown widen-or-abstain (100%) never computed; pooled
coverage (0.85/0.825) hides per-fold collapse (milestone 0.458/0.438
vs 1.0 elsewhere). Synth B6 passes strictly, but h=8 coverage 0.653
(188/288) sits one object above the 0.65 floor. n counts correlated
objects (288/240), not items (24/20).

Direction: synth cos ≈ 1.000 is **vacuous** — each synthetic part
moves along one fixed unit vector, so any collinear prediction scores
±1 by construction. Real pooled cos is a median of fold medians
(unweighted; milestone n=31 counts same as idle n=6), so the true
pooled median is not recoverable from results.json. Stored h=4
−0.146 (n=24) fails; h=8 0.564 (n=62) is method-unsound. Skill FAIL
already decides the tier regardless.

Downgraded PASSes (probe ≠ protocol bar):
- B1: only key-presence on 1 item + serialize/corrupt + 1 combined
  violation probe. No position/velocity/relative error vs ground
  truth, no event scoring (±1 frame, ≥90%), no false-event rate,
  no pure-hold item. NOT ESTABLISHED.
- B2: 1 item; untouched check covers positions/velocity/uncertainty
  only — not relative offsets, events, constraints, prediction;
  swap-registers = "differs", not ≥ planted delta − tolerance.
- B4: "velocity differs" only — no sign reversal, event-order, or
  prediction-direction check; timescale check is dt arithmetic.
- B7: one spatial+goal-absent probe. Motion/semantic/visual absent,
  frame mismatch, unaffected-object tolerance, prediction
  abstain/widen untested. Code bugs here: motion-Unknown branch emits
  `uncertainty` not `uncertainty_px` and drops anatomy/likeness;
  with a goal present, non-lead objects get **no** `goal_distance_px`
  key at all (not Unknown) — present-or-Unknown violated.
- B8: shuffled-history 24/24 via error-OR-uncertainty-rise, counts
  not separated; uncertainty rise is near-guaranteed by the jerk term.
- B9: visual ablation on 1 item, state-hash only (hash deliberately
  excludes record_hash; prediction/serialised form unchecked).
- Predict abstentions: per-object `abstain` array is ignored by the
  scorer; an abstained part silently falls back to damped-CV and is
  scored as a prediction. Label presence never asserted by scorer.

None of these deviations manufacture the FAIL; every one inflates
PASSes. Correcting them only deepens the failure. Hence confirm
FAIL, not invalid.

## 3. Exact claim ceiling

Licensed: "Step 2 was attempted at the PREDICTIVE tier on the frozen
set and FAILED: B3 part-label shuffle detection 5/24, B5 skill failed
on both arms (synthetic vs CV at h=4; real vs persistence at h=4,8),
B6-real fails under the frozen width rule. No leakage was found.
Tracker-tier bars were only partially probed and are NOT ESTABLISHED;
no post-hoc downgrade to a TRACKER claim from this run (protocol)."
Not licensed: tracker or predictive sentence; purpose/agency/acting/
newborn learning; anatomy/likeness/camera known (UNKNOWN); step3
unseen FAIL stands; Q1–Q4 unanswered; owner eye UNJUDGED; real arm =
same rig extraction, not independent video understanding.

## 4. Next honest step

Keep this FAIL in the ledger; scored synthetic seeds and this real
LOCO configuration are burned for tuning. Before any new scored run:
(1) fix scorer to protocol text (strict B6, raw pooled direction/
medians, full B1 fidelity+events, B3 on real arm, per-field B7,
abstention accounting, goal through the real Record schema);
(2) give the detector a per-object identity-sensitive check or
declare part-label blindness a bound; (3) hash code + manifest +
seeds into results at freeze; (4) fresh synthetic scored seeds, real
arm re-declared as rerun/diagnostic (only 5 loops exist — a fresh
predictive claim on real material needs the Q1–Q4 data ruling).
Step 3 must not build on S_t as verified until a new manifest passes.
