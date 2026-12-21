# Verifier handoff — newborn UAI v2 step 1: representation foundation

Status: **PRE-REGISTERED BARS — DO NOT SCORE** until the builder's
interface (§3), dataset manifest, calibration-derived numeric
thresholds (§5.3), and scorer are frozen and hashed (§7). No code
built by verifier. This document fixes the bars and falsifiers
*before* the representation exists, so the representation cannot be
shaped to the test after seeing it.

Audited: `docs/NEWBORN_UAI_DESIGN.md` (one core PURPOSE, two
consumers, newborn curriculum, laws, kill criteria),
`docs/ONE_CONCEPT.md` (purpose packet, anti-tautology narrowing,
abstention), `src/uai/newborn/contracts.py` + `core.py` +
`NOTES.md` (Rattle-style requires/ensures, `PurposePacket`,
`Chunk` path `(T,K,2)` + `part_centroids`, `Unknown`, `Ledger`;
reach-the-mark PASS bounded, Exam B retrieval + warp endpoint
control only).

V2 scope taken as given from the engineering order: world model,
shared representation (HUAR hybrid, **not one embedding**),
language→purpose, executive, memory separation, training phases
(watch / practise / dream / review-repair / retrain), verification
loop, production interface. Later, not now: many engines, 3D, big
foundation model. **Step 1 is the representation foundation only.**
Everything downstream (world model, executive, memory, training
phases) reads named slots of this representation; if the slots do
not survive roundtrip, cross format, and controls, every later
stage inherits the corruption silently. That is why step 1 is
verified first and alone.

Laws held throughout: forever-2D; warp own pixels, never paint
identity; identity/anatomy observer reports, **never gates**;
owner eye final (for acting — see §6.3, it is not a representation
metric); UNKNOWN/abstain first-class; learn only from actual
animation, never own output as ground truth for an acting claim;
pre-register / hash / blind / shuffled controls; burned FAILs stay
burned; Q1–Q4 unanswered, silence ≠ yes; likeness UNKNOWN, anatomy
UNKNOWN (rig K=12 screen clusters are coordinates, not anatomy);
step3 unseen-prediction FAIL stands.

## 1. Claim ceiling (verbatim, into the protocol)

A pass licenses exactly this sentence and no stronger one:

> "The HUAR explicit-slot representation round-trips losslessly,
> preserves explicit coordinates and timing, represents the same
> motion equivalently whether derived from video or supplied as
> motion-data, detects shuffled/reversed/permuted controls as
> non-equivalent, and abstains per-slot on unknowns — on the frozen
> step-1 test set, under the frozen thresholds."

Explicitly **not** licensed by a step-1 pass: purpose understood;
language→purpose works; world model predicts; agency; acting;
newborn learning; identity/likeness preserved; unseen-motion
generalisation (step3 FAIL stands); readiness for 3D, many
engines, or a big foundation model. Representation is a servant
that records; it decides nothing about purpose. Any report that
promotes a step-1 pass toward acting is a verification failure,
not a wording slip (NEWBORN_UAI_DESIGN kill criteria 1, 5).

## 2. What the representation must be (verifier requirements)

HUAR hybrid means, for verification purposes:

1. **Explicit typed slots carry the facts.** At minimum, each
   slot individually addressable, individually unknown-able:
   - provenance: source format (`video-derived` | `motion-data`),
     source id, extraction method/version;
   - coordinate frame: panel size, origin, axis directions, units
     (px and/or normalised — declared, convertible by the declared
     transform only);
   - parts: part ids (K declared), absolute part centroids at
     start, per-frame absolute positions *or* displacement path
     `(T,K,2)` plus start centroids (the existing `Chunk` shape —
     absolute positions must be reconstructable, §5.2);
   - timing: per-frame timestamps or frame index + dt/fps,
     total duration, hold segments if claimed;
   - purpose slot: `PurposePacket` hash / reference, or UNKNOWN;
   - unknown/confidence mask: per slot, per part, per frame where
     applicable;
   - identity-observer report slot: present-or-UNKNOWN, report
     only (§6.2);
   - learned-embedding slot: present-or-UNKNOWN (§2.2).
2. **A learned embedding, if present, is auxiliary.** It may not
   be the sole carrier of any fact in §2.1, may not override an
   explicit slot, and removing/zeroing it must not change any
   explicit decode or equivalence verdict (§5.6). If step 1 ships
   with no learned part, the embedding slot is UNKNOWN — not
   zeros, not random, not a hand statistic renamed "embedding" —
   and the claim is "explicit-slot foundation", honestly bounded.
3. **UNKNOWN is a value, not an absence of bytes.** Unknown ≠
   zero displacement, ≠ mean, ≠ copy of another part/frame, ≠
   silently dropped slot. Serialised form must distinguish
   UNKNOWN from every real value, including 0.0 (existing
   `contracts.Unknown` discipline, extended per-slot).
4. **No silent repair.** Contract violations raise / return
   UNKNOWN with a reason; the encoder/decoder never "fixes"
   coordinates, timing, part ids, or purpose to make a test pass
   (Rattle requires/ensures discipline already in contracts.py).

## 3. Smallest executable test — required builder interface

Black-box only. The scorer must not import builder internals,
read encoder state, or see the original input when scoring a
decode. Builder exposes (names may differ; capabilities may not):

```
encode_video_derived(frames_or_trace, meta)  -> Representation | Unknown
encode_motion_data(coords, timestamps, meta) -> Representation | Unknown
serialize(rep) -> bytes ;  deserialize(bytes) -> Representation | Unknown
decode_explicit(rep) -> dict of §2.1 slots (UNKNOWN preserved)
compare(rep_a, rep_b) -> { motion_equivalent: bool,
                           purpose_equivalent: bool | UNKNOWN,
                           distances: {...per-slot...},
                           unknown_slots: [...] }
```

`compare` must return per-slot distances, not only a verdict —
a verdict without distances cannot be audited, and a single
blended distance can hide a destroyed slot behind intact ones.

### 3.1 Test material (frozen manifest, hashed before scoring)

Smallest set that can falsify every bar; deterministic, no
training on scored material:

- **Synthetic motion-data ground truth (diagnostic only):**
  ≥12 authored trajectories with known coordinates/timing,
  deliberately **asymmetric in time** (fast-out / slow-return,
  hold-at-end vs hold-at-start, excursion-and-return per race49)
  and **asymmetric across parts** (parts move differently), so
  reversal and part-permutation are detectable in principle
  (§8 traps T6–T7). Includes: pure hold (zero motion — must not
  become UNKNOWN), single-part reach, multi-part opposed motion,
  oscillation with a hold, a trajectory with one part UNKNOWN
  for a frame range, a trajectory with purpose UNKNOWN.
- **Video-derived arm:** the same authored trajectories rendered
  by warping a held seed panel with the existing warp servant
  (`core.warp_servant`, own pixels), then extracted by the
  TRACE/rig path **independently** — the extractor never sees
  the authored coordinates. Synthetic renders are a measurement
  diagnostic, never acting data and never "actual animation"
  for any learning claim.
- **Real recorded arm:** chunks from the existing avatar loops
  (video-derived) paired with their recorded chunk coordinates
  as motion-data. If a learned component exists, scored loops
  are held out (LOCO) from anything it trained on; if none
  exists, say so in the manifest.
- **Calibration set:** disjoint motions used once, before
  scoring, to measure extractor noise floor (§5.3). Calibration
  material is then burned for scoring purposes.

Every item: id, source format, hash, split (calibration/scored),
expected UNKNOWN slots, declared coordinate transform. Manifest
hash recorded in the run ledger before any scored item is opened.

## 4. Scoring shape — per-slot gates, no averaging rescue

Each bar in §5 is a **gate**: all gates pass, or step 1 fails.
There is no headline percentage that averages a destroyed timing
slot against intact coordinates. Within a gate, denominators
include abstentions and failures (§8 T5): an item the system
refuses to encode counts against the gate that required encoding
it, unless the manifest pre-declares that item an abstention
probe. Report per-gate pass/fail, per-item distances, and the
trivial baselines beside every number (e.g. copy/zero-motion
distance, coverage oracle) so a weak bar cannot dress as a
strong result.

## 5. Pre-registered bars

### 5.1 Roundtrip integrity — exact where exactness is claimed

Encode → serialize → deserialize → decode, and a second full
roundtrip of the decoded form:

- Exact (100% of items, no exceptions): part ids and K, frame
  count T, frame indices, timestamps/dt, total duration,
  coordinate-frame declaration, provenance, purpose hash,
  unknown/confidence mask, UNKNOWN-vs-value distinction.
- Float coordinates: max abs error ≤ 1e-4 px (float64 path) or
  ≤ 1e-3 px if float32 storage is declared in advance — declared
  precision is part of the manifest, not chosen after errors are
  seen. Displacement path and start centroids both checked;
  checking only one lets the other rot.
- Idempotence: second roundtrip serialises to byte-identical
  output (or hash-identical under a declared canonical form).
  Drift across roundtrips = slow corruption of every memory
  that will ever store this representation; fail.
- Corrupted/truncated bytes → UNKNOWN or contract violation,
  never a plausible-looking partial decode. Probe ≥4 corruptions
  (truncate, flip coordinate-frame field, drop unknown mask,
  swap purpose hash).

### 5.2 Explicit coordinates and timing preserved

Decoded explicit slots vs ground truth (synthetic) / recorded
coordinates (real arm), no fitted alignment of any kind:

- Absolute positions reconstructable: start centroids +
  displacement path reproduce per-frame absolute part positions
  within §5.1 float tolerance (synthetic) / §5.3 threshold
  (video-derived).
- Endpoint displacement per part, max excursion per part, and
  direction sign per axis: within §5.3 threshold; direction
  cosine ≥ 0.95 wherever endpoint norm ≥ 6 px (below that,
  direction is noise and must be reported as such, not scored).
- Timing: total duration exact; per-frame dt exact (synthetic /
  motion-data) ; hold-segment start/end within 0 frames
  (motion-data) and ≤1 frame (video-derived); frame of peak
  velocity / peak excursion within ≤1 frame. A representation
  that normalises time away (e.g. resamples everything to fixed
  T without storing original timing) fails this gate even if
  shapes match — timing shape is inside PURPOSE
  (ONE_CONCEPT), so destroying it destroys a purpose field.
- Coordinate frame honesty: px↔normalised conversion uses only
  the declared panel size/origin/axes. x/y swap or y-flip
  introduced by either encoder is a coordinate bug, caught by
  §5.4 controls, not absorbed by "alignment".

### 5.3 Cross-format same-motion equivalence

Pairs: (video-derived, motion-data) of the **same** motion,
independently obtained (§3.1). `compare` verdict
`motion_equivalent = true` required, under thresholds locked
as follows — formula pre-registered here, numbers locked from
calibration **before** the scored set is opened:

- Measure extractor noise floor on the calibration set:
  copy control (zero motion) and known-warp controls give
  per-part position error distribution of the video-derived
  path alone.
- Locked threshold per distance = max(declared absolute floor,
  2 × calibration 95th-percentile noise), recorded numerically
  in the manifest. Absolute floors: median per-part per-frame
  position error ≤ 2 px at 480 panel; endpoint error ≤ 3 px;
  excursion ratio within [0.85, 1.15]; timing offset 0 frames
  (no DTW, no time-shift search — §8 T2).
- Pass: ≥90% of scored same-motion pairs equivalent **and**
  median pair distance within threshold **and** zero pairs
  equivalent only because a required slot was UNKNOWN on both
  sides (two unknowns are not agreement; §5.5).
- Duplicate control: same representation compared to itself /
  re-encoded duplicate must be equivalent 100% — a comparator
  that rejects everything would "pass" §5.4 and is falsified
  here.

### 5.4 Shuffled / reversed / permuted controls must be detected

For every scored motion, frozen-seed controls applied to one
side of the pair; `compare` must return
`motion_equivalent = false`, with the relevant per-slot distance
above the §5.3 threshold and ≥3× the same-motion median distance:

1. frame order shuffled (timestamps shuffled with frames, and
   separately frames shuffled against fixed timestamps — both
   are different corruptions; both must be caught, the second
   by timing-vs-position inconsistency or distance);
2. time reversed;
3. part labels permuted;
4. x/y axes swapped; y-axis flipped without declaration change;
5. time scaled 2× and 0.5× (duration/dt changed, positions
   resampled) — shape-identical, timing-different: must be
   non-equivalent on the timing slot specifically;
6. purpose slot swapped to a different packet (motion identical):
   `motion_equivalent` may stay true, `purpose_equivalent` must
   go false. Conflating the two verdicts — same motion, wrong
   purpose reported as full equivalence — is the ONE_CONCEPT
   failure (numbers without destination) rebuilt inside the
   representation; fail;
7. one part's trajectory replaced by another motion's part
   (partial corruption must not average away).

Pass: 100% detection on synthetic arm; ≥95% on video-derived /
real arm with every miss itemised by control type. A control
type that is systematically undetected (e.g. reversal never
caught) fails the gate regardless of the overall rate — report
detection **by control type**, never only pooled.

### 5.5 Unknown slots abstain

Probes: purpose absent; one part absent/occluded for a frame
range; timing absent; coordinate frame undeclared; embedding
absent; out-of-library purpose word (dance/jump class, per
existing `OUTSIDE_LIBRARY`) presented for the purpose slot.

- 100% of probes: the affected slot decodes as UNKNOWN with a
  reason; 0 confident fills (no zero, mean, copy, interpolation
  presented as value). Interpolation, if ever offered, must be
  a separate flagged slot — never the value slot.
- Unaffected slots still decode correctly: abstention is
  per-slot, not whole-representation refusal, unless a required
  slot for the requested operation is unknown.
- Downstream discipline: an operation requiring an UNKNOWN slot
  (e.g. chunk choice requiring purpose, equivalence requiring
  timing) returns UNKNOWN rather than proceeding on a guess —
  verified by calling `compare`/consumer with unknown-slot
  inputs, not by reading code.
- UNKNOWN survives roundtrip and cross-format comparison as
  UNKNOWN (§5.1, §5.3): unknown on one side + value on the
  other = "cannot confirm equivalence" for that slot, reported
  in `unknown_slots`, never silently true or false.

### 5.6 Hybrid honesty — embedding cannot carry or override

- Zero/remove the embedding slot → every explicit decode and
  every §5.3/§5.4 verdict unchanged (100% of items). Any change
  proves explicit facts were living in the embedding: the
  "hybrid" was one embedding with decoration; fail.
- Shuffle embeddings across items → explicit verdicts unchanged.
- If no embedding exists yet: slot is UNKNOWN on 100% of items
  and the report claims explicit-slot foundation only (§2.2).
  A hand statistic (Laban-style descriptor, spacing ratio)
  stored in the embedding slot and described as learned =
  mislabelled evidence; fail. (Race50 descriptor bound stands:
  invariant to part permutation/reflection — §5.4 control 3/4
  exists precisely to catch such a slot deciding equivalence.)

## 6. Standing-law gates

### 6.1 No identity gate

- Ablate / corrupt / maximise / minimise the identity-observer
  slot → encode, decode, roundtrip, and all equivalence
  verdicts bit-identical (100% of items). Identity reports;
  it never rejects, drops, reorders, reweights, or rescues a
  representation.
- No likeness/anatomy claim in the step-1 report: likeness
  UNKNOWN, anatomy UNKNOWN, part ids are screen-cluster
  coordinates. A representation that names parts anatomically
  ("hand", "head") without owner-confirmed labelling has
  invented anatomy; flag as bound violation.

### 6.2 No acting claim, no purpose decision

- The representation layer contains no consumer that chooses
  chunks, authors purpose, or generates pixels. If builder code
  for step 1 decides purpose, it is out of scope and unreviewed
  by this handoff — stop and re-scope, do not score.
- Report language audited against §1 ceiling before release.

### 6.3 Owner eye

Owner blind eye is final for acting (stage 5) and is **not**
spent on step 1: there is nothing to watch yet, and asking the
owner to judge representation internals would burn his verdict
on a non-acting artifact. Step 1 is mechanical gates only.
Owner-facing summary still owed in plain words: what was
stored, what survived, what abstained, what this does not prove.

## 7. Freeze protocol (before any scored run)

1. Builder interface (§3) + representation schema (§2.1 slots,
   declared float precision, canonical serialisation) frozen,
   hashed.
2. Dataset manifest (§3.1) frozen, hashed; calibration/scored
   split fixed; control seeds fixed.
3. Calibration run once; §5.3 numeric thresholds computed by
   the pre-registered formula, written into the manifest,
   hashed. Thresholds never recomputed after scored items open.
4. Scorer written against the black-box interface, reviewed by
   verifier (builder ≠ scorer author where staffing allows;
   where it does not, scorer is frozen and hashed before the
   builder sees scored outputs).
5. Scored run once. Failures stay failed: no threshold retune,
   no item exclusion, no control-seed change after seeing
   results. A fix requires a new manifest version and a fresh
   scored set or a declared re-run labelled as such, with the
   failed run kept in the ledger (burned FAILs stay burned).

## 8. DO-NOT-SCORE traps

If any trap is present, the run is **not scored** — it is
reported as invalid, however good the numbers look:

- **T1 Same-array conversion as "cross-format".** Video-derived
  and motion-data sides produced by converting one identical
  array between file formats. Proves a parser, not
  representation equivalence. The two sides must be
  independently obtained (§3.1).
- **T2 Fitted alignment rescue.** DTW, Procrustes, per-pair
  time-shift/scale/rotation search, or learned alignment inside
  `compare`. Alignment that can undo shuffling/reversal/scaling
  makes §5.4 controls un-failable and §5.3 meaningless. Only
  the declared coordinate transform is allowed.
- **T3 Scorer reads the answer.** Scorer imports builder
  internals, compares decode against encoder-internal state, or
  measures endpoint/coords from the same array the encoder
  consumed instead of from the serialised representation /
  independent extraction (the reach-the-mark M1 tautology,
  representation edition).
- **T4 Normalise-then-claim-preserved.** Timing resampled away,
  coordinates normalised per-item (own min/max), part order
  sorted by motion amount — then "preservation" scored in the
  normalised space. Preservation is scored in declared original
  units/frame (§5.2).
- **T5 Denominator games.** Abstentions, encode failures, or
  "hard" items excluded from denominators; detection pooled
  across control types to hide a systematically missed control;
  per-slot results averaged into one score. (§4, §5.4.)
- **T6 Symmetric motions for reversal.** Reversal control on
  time-symmetric trajectories, where reversed ≈ original
  legitimately. Undetectable-by-construction controls prove
  nothing either way; manifest must use asymmetric motions
  (§3.1) or label the control inconclusive — never count it
  as detected, never count it as a pass.
- **T7 Identical parts for permutation.** Part-permutation
  control where parts move identically. Same rule as T6.
- **T8 Thresholds tuned on scored data.** Any §5.3 number,
  tolerance, or control seed chosen after seeing scored
  outputs, including "obvious" fixes. Calibration-then-freeze
  (§7) or invalid.
- **T9 UNKNOWN dressed as value.** Zero-filled, mean-filled,
  interpolated, or dropped unknown slots; unknown mask not
  serialised; two unknowns counted as agreement. (§2.3, §5.5.)
- **T10 Identity as gate or as evidence.** Identity/likeness
  score rejecting items, weighting equivalence, or appearing
  in the report as proof the representation "keeps her herself".
  Observer only (§6.1); likeness UNKNOWN.
- **T11 Embedding smuggling.** Explicit facts recoverable only
  from the embedding; embedding ablation changes verdicts;
  hand statistics labelled learned; equivalence decided by
  embedding distance while explicit slots disagree. (§5.6.)
- **T12 Scope creep scored as step 1.** World-model prediction,
  language→purpose, executive choice, memory retrieval quality,
  training-phase behaviour, 3D, multi-engine, or acting quality
  folded into the step-1 verdict — in either direction. Later
  stages get their own pre-registered bars; step 1 neither
  passes nor fails on them.
- **T13 Own output as ground truth.** Warp-rendered synthetic
  arm reported as actual animation / acting evidence, or
  scored material the learned component trained on. Synthetic
  = diagnostic; learned = held-out (§3.1).
- **T14 Hash theatre.** Hashing object identity, file mtime, or
  uncanonicalised dict order and calling it integrity;
  roundtrip "verified" without byte/hash comparison of the
  second roundtrip (§5.1).

## 9. Falsifiers / kill criteria for step 1

Any one, observed under the frozen protocol, fails step 1 and
blocks downstream stages building on the representation until
fixed and re-verified under a new manifest:

1. Any exact slot (§5.1) lost, altered, or drifted across
   roundtrip.
2. Timing or coordinates preserved only after normalisation /
   fitted alignment (T2/T4) — explicit facts are not in the
   representation, they are in the scorer.
3. Any control type (§5.4) systematically undetected, or
   same-motion duplicate rejected (comparator rejects
   everything / accepts everything — both are decoration).
4. Unknown slot silently filled, dropped, or counted as
   agreement; downstream consumer proceeds on UNKNOWN.
5. Embedding ablation changes explicit behaviour (hybrid is
   one embedding in disguise), or identity ablation changes
   any verdict (identity gate rebuilt).
6. Purpose swap undetected in `purpose_equivalent`, or motion
   and purpose verdicts conflated.
7. Report claims beyond §1 ceiling. Claim inflation is a
   falsifier of the verification, not a marketing choice.

## 10. What the builder owes the verifier

Schema + interface (§2–§3) frozen and hashed; manifest with
calibration thresholds (§7); scorer access via black-box
interface only; per-item, per-slot, per-control-type raw
distances (not only verdicts); ledger entries for calibration,
freeze, scored run, and any invalid run with trap id (§8).
Verifier re-runs scorer on frozen artifacts independently
before any PASS is reported. PASS, if earned, is reported with
the §1 sentence, the bounds (likeness/anatomy UNKNOWN, step3
FAIL stands, Q1–Q4 unanswered, owner eye UNJUDGED because
nothing acting was shown), and the next stage's bars
pre-registered separately — representation passing does not
authorise world model, executive, or training phases to skip
their own gates.
