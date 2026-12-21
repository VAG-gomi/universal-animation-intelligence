# RESEARCHER — World Model Step 2: connection map

Role: researcher/connection mapper only. No implementation.
Evidence labels: OBSERVED = read in code/files below;
CONSTRUCTION = proposal for builder/verifier; UNKNOWN = not
established. Standing laws kept: forever-2D screen, PURPOSE is
the one core, purpose selects/checks and real recorded chunks
supply direction, abstain over invention, likeness/anatomy
UNKNOWN, step3 unseen-acting FAIL stands, owner eye final.

Sources read: `docs/AI_ENGINEERING_ORDER.md` (step 2),
`src/uai/newborn/{representation,contracts,core,run,
run_representation}.py`, `src/uai/race47/run.py`,
`src/uai/race50/run.py`, `src/uai/race21/learn.py` (LOOPS).

## 1. What real material exists locally (OBSERVED)

- 5 avatar loops (`race21/learn.py:LOOPS`): `idle`,
  `making_something`, `milestone_level_up`, `waking`, `working`.
- Panels: `examples/race26/cache_panels_<loop>.npy`, each
  `(120, 480, 480, 3)` uint8 (~80 MB). Screen is 480x480.
- Flow: `examples/race40/flow_cache.npz`, 20 keys
  `<loop>_<anchor>`, anchors `[0, 15, 30, 45]`, each
  `(63, 15, 15, 2)` cumulative flow on a 15x15 cell grid
  (32 px cells). Race47/newborn use `disp = F - F[2]`, seed
  panel `anchor + 2`, scored from `t >= 3`. So one rig segment
  covers 63 frames from an anchor, not the full 120 panels.
- Rig (race47 `rig_for_anchor`): K=12 unsupervised parts.
  Foreground = cell colour norm > 40; parts = k-means
  (seed 47) over position+colour features of the seed panel;
  per part per frame a similarity transform fitted from flow,
  state `(63, 48)` = 12 x `(pivot_dx, pivot_dy, angle,
  log_scale)`. Parts with < 3 cells fall back to the global
  similarity and count as unknown parts.
- NO persisted rig-path dataset exists. Rig states are
  recomputed every run from panels + flow, and k-means centres
  are refit per LOCO fold on the 4 train loops (same centres
  then applied to all loops/anchors within that fold). Part
  identity is therefore fold-relative, not a fixed anatomy.
- Newborn chunks (`newborn/run.py:chunks_from`): window W=16,
  stride 4, starts 3..47 (12 chunks per segment; 192 per fold
  library). Chunk path `(16, 12, 2)` is pivot displacement
  relative to chunk start ONLY — angle/log-scale are dropped
  (`states[:, :K*4].reshape(63,K,4)[:, :, :2]`). Part centroids
  `(12, 2)` at the seed panel are attached.
- Race50 chunks keep the full 48-dim delta (incl. angle/scale),
  16-frame shapes at bounds 0/15/30/45, composed x4. That code
  is a falsifier/mechanism result, not the newborn library.
- Step 1 status bound: representation PASS is on a frozen
  SYNTHETIC set (n=16); independent video extraction is NOT
  established. Step 2 on real Records is the first real-data
  use of the notebook; claim ceiling must say so.

## 2. How S_t is built FROM the notebook (not beside it)

OBSERVED Record shape (`representation.py`): frozen, hashed,
key `(clip, anchor, t_start)`, `coord_frame =
"screen_px_480_y_down"`, `anatomy = "UNKNOWN"`, 7 slots +
per-slot provenance. A Record is a WINDOW (path `(T,K,2)`),
not one instant. CONSTRUCTION: S_t is a derived, read-only
view `S(Record, i)` for offset `i` inside the window. It
carries `record_hash`, key, and provenance; it never mutates
the Record and never writes predictions back into slots.

| S_t field | Source slot | Derivation / bound |
|---|---|---|
| objects | spatial + motion | ONE foreground figure split into K=12 screen-cluster parts. No background/props/other objects are segmented. Call them parts, never body parts (anatomy UNKNOWN). |
| geometry | spatial | Part centroids `(K,2)` at window start only. No extent/shape/depth/occlusion in Record (lab/fg masks are NOT stored). If spatial is Unknown, absolute geometry is Unknown; only relative motion survives. |
| poses | spatial + motion | `pose_i = centroids + path[i]` (px, y-down). Angle/log-scale only if `motion["angle_scale"]` was supplied — the newborn loader never supplies it, so pose rotation/scale is UNKNOWN in current Records unless the builder deliberately re-derives it from race47 states and records that provenance. |
| motion | motion + temporal | Velocity `= (path[i] - path[i-1]) / dt`; spacing/step size likewise. `dt` defaults to 1/12 s in the encoders and is DECLARED, not measured from the panels — provenance must say "assumed dt" until verified. |
| camera | — | UNKNOWN. No camera parameters exist anywhere. Forever-2D fixed screen is a declared CONSTRAINT/assumption, not a measured camera. Race47's global similarity confounds figure motion with camera motion; do not relabel it "camera". |
| events | semantic (partial) | UNKNOWN. No event labels exist. Loop name is only the clip key; semantic slot holds a PurposePacket (word, packet_hash, lead_part) or Unknown. Chunk `end_label` is dropped by `encode_chunk`. Any change-point/"event" detector output is a labelled proposal, never an observed event. |
| constraints | contracts/core | Declared, not learned: screen bounds 0..480, chunk `path[0] = 0`, `dt > 0`, safe warp 24 px, end tolerance 6 px (core). Race47 angle > 30 deg / scale outside 0.7–1.4 are diagnostic violation flags, not physics. Joint limits/contact/physics: UNKNOWN (no anatomy). |
| uncertainty | provenance + derivation | No numeric uncertainty exists in Record today; provenance is strings only. S_t must add per-part uncertainty with named sources (see §4), or mark it Unknown — never a silent zero. |
| visual / audio | visual / audio | Visual is observer data, never a gate (identity UNKNOWN). Audio is Unknown by construction. Neither may rescue a state claim. |

Continuity bound: overlapping windows/anchors and different
folds have different centroids and fold-relative part labels.
Stitching S_t across Records is UNKNOWN unless same fold
centres + same anchor are proven; S_t from one Record at one
offset is the honest unit.

## 3. What is UNKNOWN (must stay labelled)

Camera (above); anatomy/part meaning; likeness; events;
occlusion/depth; part shape/extent; rotation/scale in current
newborn Records; true frame dt; flow-estimation error per
cell; k-means assignment stability across folds/anchors;
whether <3-cell fallback parts carry any real signal;
cross-window/cross-anchor state continuity; any purpose for
words outside the recorded library (core abstains: dance,
jump, hello, bow). Q1–Q4 acting-data ruling still
owner-pending; silence is not yes. No downloads needed or
authorised for step 2 — the 5 loops above are the material.

## 4. Smallest honest prediction (CONSTRUCTION)

Prediction is a separate labelled object, never fact:
`{record_hash, offset i, horizon h, method, predicted poses,
per-part uncertainty radius, abstain flag}`. It is not a
Record and not a motion slot.

Three arms, pre-registered, LOCO by loop (held loop never in
library/calibration), short horizons (e.g. h = 4, 8, 15 steps
from an observed prefix inside the 63-frame segment):

1. Copy/freeze (zero velocity) — the floor every arm must
   beat; races history shows freeze is a strong MSE optimum.
2. Constant velocity, optionally damped — smallest falsifiable
   extrapolator. Expected bound: acting here is
   excursion-and-return (race49), so CV should overshoot at
   reversals; that failure is informative, not a bug to hide.
3. Chunk-conditioned continuation ensemble — match the
   observed prefix (pose + velocity of parts) against recorded
   library segments from train loops, take their REAL recorded
   continuations as an ensemble. Direction comes from recorded
   material, per standing law. Bounds: library is tiny
   (4 loops x 4 anchors per fold), matching metric is a choice
   that must be declared, and retrieval can memorise — LOCO +
   shuffled-prefix control are what keep it honest.

Report per horizon: endpoint/pose error vs copy, direction
cosine, spacing ratio (freeze/melt guards), abstain rate.
No arm claims acting or understanding; ceiling is
"short-horizon state prediction on 5 known loops".

Uncertainty calibration: derive radius per part/horizon from
train-fold residuals (CV) or ensemble spread (chunk arm),
e.g. the radius covering 80% of train errors; then report
held-loop coverage AND mean width together (coverage without
width is gameable). With only 5 loops, calibration is coarse:
report per fold, never a pooled precision claim. Abstain when
spread/radius exceeds a pre-registered px bound, when no
library neighbour is within a declared match radius, or when
a part is fallback/Unknown. Shuffled-prefix and shuffled-part
controls must degrade error/coverage, else the uncertainty is
decoration.

## 5. State-swap gate (from engineering order, made concrete)

- Swap ONE part's pose/velocity in S_t: only that part's
  predicted state changes; other parts bit-identical
  (deterministic method) — locality, as in step 5's law.
- Swap semantic/purpose (reach_up <-> reach_down packet):
  S_t geometry/motion unchanged; only purpose-conditioned
  selection may change. Purpose must not rewrite observed state.
- Shuffled part labels / reversed time / shuffled state:
  detected as different (Record hash / `compare()` already
  separates these in step 1) and prediction measurably worse.
- Swap whole state from another loop/anchor: provenance and
  record_hash change with it; no silent mixing of slots from
  two Records into one S_t.

## 6. Builder/verifier notes

- Builder decision to surface, not bury: persist derived
  Records (hash + provenance, incl. fold centres identity) or
  recompute deterministically each run. Either is fine;
  unrecorded recomputation is not.
- If angle/scale are wanted in S_t, that is a loader change
  (pass `angle_scale` through `encode_chunk`) with its own
  provenance — not a world-model invention.
- Bars must be fixed before scoring; burned/held material is
  never retuned; honest FAIL kept. Owner eye remains final
  for anything visual; numbers alone are not delivery.
