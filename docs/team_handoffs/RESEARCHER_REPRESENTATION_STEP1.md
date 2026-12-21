# RESEARCHER — Newborn UAI v2 Step 1: Representation Foundation (HUAR-lite)

Role: RESEARCHER, read-only inspection. No code changed.
Inspected: `docs/RACE11.md` + `src/uai/race11/eye.py`, `docs/RACE47.md` +
`src/uai/race47/run.py`, `docs/NEWBORN_CORE.md` + `src/uai/newborn/{contracts,core,run}.py`,
`docs/DATA_MODEL.md`, `docs/ARCHITECTURE.md`, `docs/NEWBORN_UAI_DESIGN.md`,
`docs/PERCEPTION.md`, `docs/RACE49.md`, `docs/RACE50.md`, `src/uai/model.py`,
`examples/race11/S_t_idle.json`.

**Note on HUAR:** the term HUAR and its seven coordinated spaces
(semantic / visual / spatial / motion / temporal / production / audio,
explicit coordinates preserved, not one embedding) come from the v2 team
brief. HUAR does not exist in the repo yet — grep finds no occurrence.
This handoff maps what exists onto that brief; it does not claim HUAR
is built.

**One-line verdict:** the pieces are better than the pile suggests —
TRACE `S_t`, rig K=12 state, and newborn `Chunk`/`PurposePacket` are
already explicit-coordinate servants. What is missing is not another
organ or encoder; it is **coordination**: one shared key, one declared
coordinate frame, per-field provenance/UNKNOWN, and preservation of
fields currently dropped (rig angle/log-scale). Step 1 should be an
adapter + schema + round-trip/parity tests only. No new learning.

---

## 1. What already exists, reusable as servants

Admission rule inherited from `NEWBORN_UAI_DESIGN.md`: a servant
measures, records, renders, or checks — never decides purpose — reads/
writes one named field, and shuffling its input destroys its output.

### 1.1 TRACE eye / `S_t` (race11) — senses, explicit coordinates
- `src/uai/race11/eye.py`: block-matching flow (16px blocks @240,
  search ±8), 5 colour-region centroids + pixel counts
  (hair/blush/cardigan/skirt/skin), fg bbox/centroid, spacing series,
  holds (`spacing < 0.25*median`), descriptor-curvature keys +
  breakdowns, beats (spacing median-crossings), root/camera motion,
  secondary-lag cross-correlation gated by |r|≥0.3, blush-pixel
  expression series, MediaPipe pose sampling.
- Output `examples/race11/S_t_<clip>.json` per clip: keys
  `clip, provenance, fps, frames[], spacing, median_spacing, holds,
  keys, breakdowns, beats, root_motion, secondary_lag,
  descriptor_velocity, heldout, shuffled_*, description`; each frame
  carries `t, provenance, fg_area, bbox, fg_centroid, regions{centroid,
  pixels}, blush_pixels`. Provenance per frame is already there —
  exactly the HUAR habit.
- Evidence: bars B1–B6, B8 PASS; flow-warp beats copy 5/5 clips;
  shuffled spacing 3.1–8.5× ordered; synthetic translation recovered
  exactly. This is a measured servant, not a claim.
- Bounds already declared: colour centroids are proxies, not semantic
  parts ("skirt" catches cape/plaid/dark-red — class bleed); keys are
  curvature keys, not animator keys; beats are change points, not
  intention; flow ±8px @240 may miss fast cape motion.

### 1.2 Rig K=12 (race47) — chunk coordinates, observability proven
- `src/uai/race47/run.py`: 15×15 cell grid (32px cells, 480 panel),
  cell features (225×5: position + RGB), fg mask (colour norm > 40),
  k-means K=12 on training loops only (LOCO), held cells assigned
  without held motion (`features`, `kmeans`, `assign`).
- Per part per t, similarity transform by Procrustes from race40
  cumulative flow: state `(63, 48)` = 12 × (pivot_disp_x, pivot_disp_y,
  angle, log_scale) (`similarity`, `rig_for_anchor`). Joint-limit
  violations counted (0.0 every fold), unknown parts counted (0–1/fold).
- Evidence: rig flow residual RMSE 3.03 vs global 4.77 vs shuffled-part
  4.34; warp MAE 20.16 vs copy 23.21, 8% above raw-flow oracle.
  Rig state is observable. **Phase as defined FAILED** (shuffled phase
  0.8297 ≈ phase-bin 0.8299) and is under a kill criterion — see traps.
- Anatomy naming UNKNOWN, declared everywhere: parts are screen
  regions, not head/arm/hand.

### 1.3 Newborn contracts + core — the purpose spine HUAR must serve
- `src/uai/newborn/contracts.py`: frozen `PurposePacket` (word,
  lead_part, target_disp (dx,dy) px, timing_steps, stop, wrongness,
  owner_test, confirmed_by_owner, sha256 packet_hash), frozen `Chunk`
  (source_loop, anchor, start_t, `path (T,K,2)` read-only displacement
  vs chunk start, end_label, part_centroids (K,2)), first-class
  `Unknown(reason)`, append-only `Ledger`. requires/ensures raise
  `ContractViolation`, never silently repair.
- `src/uai/newborn/core.py`: `author_purpose` (word → packet | Unknown;
  outside-library words dance/jump/hello/bow abstain), `choose_chunk`
  (cost = end error + 0.10·other-part motion, end tolerance 6px,
  start-state gate 64px, safe-warp eligibility), `warp_servant`
  (own pixels only, `SAFE_WARP_PX = 24`, identity reported never
  gated), `measure_endpoint` (independent Farneback measurer, never
  sees chunk/packet/applied flow).
- `src/uai/newborn/run.py`: chunks are windows (W=16, stride 4) cut
  from rig states; LOCO reach-the-mark PASS bounded (true 0.85 correct,
  shuffled-goal 0.00, median err 5.09px, abstain 12/80), reviewer-
  downgraded to provisional pending owner blind goal-ID.
- This is the consumer HUAR-lite must feed **without changing its
  behaviour** (parity test, §4).

### 1.4 Stage-2 scene model (`DATA_MODEL.md`, `src/uai/model.py`, `curves.py`)
- JSON scene: version, instruction, character{id, identity_anchors[]},
  action, duration_s, fps, keyframes[{t, angles{joint:deg}}],
  constraints{joint_limits}; validation returns error list, never
  silently repairs; identity ≠ pose ≠ appearance; versioning rule.
- Reusable as **schema discipline** (version field, stable string IDs,
  validation-as-errors), not as body truth: its joint skeleton is a
  planner invention, never measured from the avatar, in abstract body
  units with pelvis origin — a different coordinate frame from rig px.

### 1.5 Supporting servants (observer-only, already bounded)
- MediaPipe pose (`docs/PERCEPTION.md`, `src/uai/perception/`):
  33 landmarks, detection 8/8 character images, **anatomy gate
  pass_bounded 0/8**, landmark accuracy UNKNOWN. Observer only.
- Race49 spacing-grammar curves (whole cumulative-movement fraction
  curves, retrieved not averaged) and biomechanics observer
  (COM path, jerk, momentum-change); excursion-and-return law
  (acting path ≈9× straight line) — temporal/production evidence.
- Race50 motion-graph chunk composition (seam velocity cost,
  position-continuous, no blended frames) — production servant
  candidate. Its 10-number Laban descriptor is **not** reusable as
  semantics (invariant to part permutation/reflection; cannot
  represent hello vs bow — `NEWBORN_UAI_DESIGN.md` discard list).
- Identity observer (report only, thin margin, likeness UNKNOWN),
  ledger/pre-registration discipline, controls (copy, shuffled,
  wrong-word, whole_nn replay ceiling).

### 1.6 `ARCHITECTURE.md` module table
Already names visual/structural, motion, temporal, physical,
character/identity, creative/direction, predictive, construction,
evaluation, memory, executive — close cousin of the HUAR spaces, but
mostly "not implemented / HYPOTHESIS". It is a map of intentions,
not evidence. HUAR-lite should supersede it as the representation
contract or explicitly reconcile with it; two competing maps is how
the 157-doc pile happened.

---

## 2. What is missing, per HUAR space

### Cross-cutting (the actual step-1 gap)
1. **No shared key.** TRACE is keyed (clip, t@240); rig is (loop,
   anchor, t in 63) in memory; chunks are (source_loop, anchor,
   start_t); purpose is a word + lead_part index. Nothing joins a
   TRACE frame, a rig state, a chunk, and a packet into one record.
   Newborn `run.py` does not even import race11 — it rebuilds from
   race26 panel cache + race40 flow cache. Provenance therefore
   depends on cache files whose lineage is declared in prose, not
   in the record.
2. **Fragmented coordinate frames, none declared in-band:** TRACE
   @240, rig/chunk/warp @480 (32px cells), DATA_MODEL abstract units
   pelvis-origin, chunk path relative-to-chunk-start, rig state
   relative-to-panel-2. A coordinate without its frame is a future
   silent factor-of-two.
3. **Fields dropped in transit:** `chunks_from` keeps only
   `states[..., :2]` — rig **angle and log-scale are discarded**
   before the chunk exists. Rotation/squash of a part is measured
   by race47 and then thrown away. Likewise chunk `end_label` is a
   crude string (`max_end_…px`), and per-part velocity/acceleration
   exist only implicitly as path differences.
4. **Part identity is unstable:** k-means labels are per-fold
   (training-loop-dependent) with no canonical ordering and no
   cross-fold correspondence record. `lead_part=3` means different
   screen regions in different folds. Any semantic or production
   field attached to a part index silently rots across folds.
5. **No per-field confidence/UNKNOWN:** TRACE gates lag claims and
   newborn has `Unknown`, but rig states, centroids, and region
   pixels carry no confidence, no unknown-part flag in the record
   (counted in race47, not stored per state), and no field-level
   provenance (measured / derived / owner-labelled / UNKNOWN).
6. **No serialization of rig state or chunk library:** both are
   recomputed in memory each run. There is no versioned on-disk
   representation to inspect, diff, or hand to the owner.
7. **No round-trip test:** coords → warp → independent re-measure
   exists for the endpoint (M1) but not for the full state record.

### Per space
- **Semantic:** only 4 reach directions + outside-library abstention.
  Code packet lacks design-doc fields: start state, avoid state,
  toward-whom, serving/forbidden parts, timing *shape* (only
  `timing_steps` int), confidence. `confirmed_by_owner` is
  hardcoded in the runner (reviewer finding) — packets are not
  owner-confirmed. No paraphrase, no object/relation vocabulary.
- **Visual:** colour-region centroids/pixels, cell RGB, blush count,
  fg mask (norm>40). No per-part appearance record (colour/texture
  summary that survives warp), no expression state beyond blush,
  no occlusion/layer order, identity anchors are bare strings.
- **Spatial:** part centroids + fg bbox/centroid exist, but no
  relations (part-to-part distances, left-of/above, containment),
  no root/camera separation in rig space (root motion lives only
  in TRACE), no scale normalization record.
- **Motion:** part displacement paths + flow cache; angle/log-scale
  dropped (above); secondary lag only for 2 region pairs; no
  explicit per-part velocity field in any stored schema.
- **Temporal:** spacing/holds/keys/beats in TRACE, spacing curves in
  race49, `timing_steps` in packet — but no event/segment type
  joining chunk boundaries to keys/holds, and phase is **dead**
  (kill criterion) and must not be re-imported as the temporal
  coordinate.
- **Production:** `SAFE_WARP_PX=24` global constant, race50 seam
  cost, stage-2 SVG render. No per-part/per-direction safe-warp
  body map (newborn stage-0 map is designed, not built), no melt
  bound per part, no layer/compositing record, fps conventions
  differ across records (24fps clips; scene fps field).
- **Audio:** **nothing exists.** No audio track, sync offset,
  phoneme/viseme, or TinyTunes connection in `src/uai`. DATA_MODEL
  lists audio sync under "not yet modelled". HUAR-lite must carry
  an explicit `audio: {status: UNKNOWN/absent}` slot — an honest
  empty coordinate, never invented sync.

---

## 3. Connection map into HUAR-lite

One record family, shared key `(clip, anchor, t)` for frames and
`(source_loop, anchor, start_t, T)` for chunks; purpose packet
references the same part indexing + frame declaration. Each space is
a named sub-record of explicit coordinates; every field carries
`provenance ∈ {measured, derived, owner, UNKNOWN}`. No space is
collapsed into another; no joint embedding.

| HUAR space | Existing servant feeding it | Explicit coordinates kept | Status |
|---|---|---|---|
| Semantic | `PurposePacket`, `author_purpose`, owner labels (future) | word, lead/serving/forbidden part idx, target_disp, stop, wrongness, owner_test | partial; owner-confirmation hardcoded |
| Visual | TRACE regions/blush, rig cell RGB, identity observer | region centroid+px, blush px, fg bbox/area, per-part colour summary (new, derived) | partial |
| Spatial | rig `assign`/`part_centroids`, TRACE fg/root | part_centroids (K,2) @480, bbox, root_motion, part-pair distances (derived) | partial; frame must be declared |
| Motion | rig similarity state, chunk `path`, flow cache | part disp (K,2), **angle, log_scale (restore)**, spacing | partial; angle/scale currently dropped |
| Temporal | TRACE spacing/holds/keys/beats, race49 curves | t, fps, spacing[t], hold/key/beat flags, chunk start_t/T | partial; phase excluded (killed) |
| Production | `warp_servant`, race50 seam cost | safe_warp_px (global now, per-part later), warp-eligible flag, seam cost | thin |
| Audio | — | `status: UNKNOWN` only | absent, declared |

Consumers unchanged: `choose_chunk` reads semantic+motion+spatial;
`warp_servant` reads motion+production; `measure_endpoint` reads
pixels only (independence preserved); owner eye reads rendered
video + plain-words record. HUAR-lite decides nothing — it is the
notebook the servants write in, under PURPOSE.

---

## 4. Smallest executable step-1 scope

**Build an adapter + frozen schema + tests. No new model, no
training, no new organ, no semantic labelling, no audio extraction,
no MediaPipe anatomy.**

Proposed (builder decides exact names): `src/uai/newborn/representation.py`
+ `tests/test_representation.py` + one serialized artifact per clip
under `examples/newborn/representation/` (or team-agreed path).

1. **Schema:** frozen dataclasses (contracts.py style, requires/
   ensures) — `FrameState{key, frame_decl{panel_px:480, cell_px:32,
   fps:24, origin:"top-left, x right, y down"}, semantic, visual,
   spatial, motion, temporal, production, audio}` and
   `ChunkRecord` extending today's `Chunk` fields with start/end
   frame keys, angle/log-scale paths, and provenance. `anatomy:
   "UNKNOWN"` is a validated constant, not a free string.
2. **Adapter:** extract FrameStates for the existing 5 loops from
   existing race47 rig code + race11 `S_t` JSON (rescale TRACE
   @240→@480 explicitly, recorded as derived), reusing race26/40
   caches with their provenance written into the record header.
   Canonical part ordering within a fold (e.g. sort by centroid
   y-then-x at anchor) **recorded as a permutation**, so part
   indices are stable and auditable; cross-fold correspondence
   explicitly UNKNOWN unless measured.
3. **Preservation fix:** chunk record keeps angle + log-scale paths
   alongside displacement. `choose_chunk` behaviour unchanged
   (it may ignore the new fields in step 1).
4. **Audio slot:** `{"status": "UNKNOWN", "reason": "no audio
   source in UAI"}` on every record. Presence of the slot is the
   deliverable; filling it is not step 1.
5. **Tests / bars (pre-register before scoring, house discipline):**
   - Round-trip: serialize → load → coordinates bit-exact (or
     declared rounding), frame_decl present on every record.
   - Parity: reach-the-mark `choose_chunk` selections identical
     before/after adapter on the existing LOCO trials (same chunk
     chosen or same Unknown, same abstain count). Any change =
     representation leaked into decision = FAIL.
   - Preservation: angle/log-scale in ChunkRecord equal rig states
     they came from (regression against today's silent drop).
   - Shuffle controls: shuffled part labels and shuffled time must
     break the record's own checks (spacing ratio, endpoint sign)
     as they do today — representation must not launder shuffles.
   - Reconstruction sanity: warp from recorded motion space beats
     copy, consistent with race47 rig MAE bound (not a new claim;
     a not-worse-than-servant check).
   - UNKNOWN honesty: audio UNKNOWN, anatomy UNKNOWN, semantic
     UNKNOWN where no owner label; a record claiming otherwise
     raises ContractViolation.
6. **Owner-visible artifact:** one plain-words page/video overlay
   showing, for one clip, the seven spaces side by side (parts,
   spacing/holds, blush, target) so Shariya can see what she is
   made of before any new lesson. Owner eye UNJUDGED until he sees it.

Explicitly **out of step 1:** embeddings/JEPA, phase revival,
per-part body-map measurement, semantic vocabulary beyond reach
words, audio/TinyTunes wiring, MediaPipe part naming, cross-fold
part correspondence claims, any change to purpose/chunk choice.

Kill criterion for step 1 itself: if the adapter cannot preserve
coordinates exactly and keep `choose_chunk` parity, stop — a lossy
or decision-changing representation is worse than the current pile,
because it hides the loss behind a schema.

---

## 5. Traps

1. **Organ pile (the named relapse).** Seven HUAR spaces read as a
   shopping list = races51–53 again (each label installed as an
   organ that gains/decides). Defence: spaces are *fields in a
   record*, written by existing servants, read by the two purpose
   consumers. A space that starts deciding purpose, amount, or
   direction is removed, per newborn admission rule. Ablation
   test stands: remove a field; if no consumer/check changes, it
   was decoration.
2. **Embedding loss.** History is unambiguous: JEPA latent
   bottleneck loses short horizons ~100× vs ridge
   (`KNOWN_LIMITATIONS.md`), Laban 10-stat descriptor is invariant
   to part permutation/reflection, TRACE `descriptor_velocity` is
   already an opaque-ish derived series. One joint embedding would
   destroy exactly what HUAR exists to keep: which part, which
   direction, how far, when, in px the owner can point at. If a
   learned index is ever added, it sits *beside* explicit coords
   as a retrieval servant, never instead of them, and shuffling
   coords must break it.
3. **Anatomy UNKNOWN.** Rig parts are screen clusters; colour
   regions bleed (skirt = cape/plaid); MediaPipe anatomy gate
   0/8, hips/knees invented inside the cardigan. Naming part 3
   "arm" in the schema — or letting semantic fields imply it —
   manufactures anatomy the evidence refutes. Schema enforces
   `anatomy: UNKNOWN`; owner-facing words only after owner blind
   identification, never as training labels (circular, banned in
   design doc).
4. **Label permutation rot.** Per-fold k-means indices + no
   recorded permutation = semantic/production fields silently
   pointing at different body regions per fold. Record the
   permutation; treat cross-fold identity as UNKNOWN.
5. **Coordinate-frame mixing.** 240 vs 480 vs abstract units vs
   relative-to-start. Every record declares its frame; every
   rescale is a derived field with provenance, never an in-place
   overwrite.
6. **Silent field drop.** Angle/log-scale today; tomorrow whatever
   the schema author forgets. Round-trip + preservation tests are
   the defence; a field with no test does not exist.
7. **Phase revival.** Race47 phase failed its kill criterion
   (shuffled = main). It must not re-enter as HUAR's temporal
   coordinate under a new name. Temporal space = spacing, holds,
   keys, beats, chunk timing — measured things.
8. **Hardcoded owner confirmation.** `confirmed_by_owner` is set by
   the runner, not the owner (reviewer finding). HUAR semantic
   space must record confirmation provenance honestly
   (`owner` vs `hardcoded-provisional`) or the schema launders a
   known contract violation into a fact.
9. **Whole-body co-motion fiction.** Lead part carries ~16.5% of
   fg; other parts move 8.28px mean. A semantic record saying
   "part X reaches" without the co-motion fields overclaims
   isolated control. Keep other-part motion in the record.
10. **Cache provenance.** Race26 panels + race40 flow are load-
    bearing inputs with prose-only lineage. Step-1 records name
    their source caches + hashes, or the representation is not
    reproducible from the record alone.
11. **Audio invention.** Empty slot now; any future sync claim
    needs a real audio source + shuffled-sync control. TinyTunes
    is a separate project with its own gates — wiring it in
    unasked repeats the disconnected-idea failure.
12. **Schema as spec-pile.** DATA_MODEL + ARCHITECTURE + HUAR as
    three competing maps. Step 1 reconciles or supersedes
    explicitly, in the same change.

---

## 6. Bounds carried forward (unchanged by this handoff)

Step3 unseen-acting FAIL stands; likeness UNKNOWN; anatomy UNKNOWN;
owner eye UNJUDGED on newborn lesson; Q1–Q4 unanswered (silence is
not yes); reach PASS is bounded/provisional (endpoint sign control,
whole-body co-motion, predominantly horizontal). Representation
step 1, if built as scoped, proves only: explicit coordinates from
existing servants can be coordinated losslessly under one key
without changing purpose decisions. It proves nothing about
acting, understanding, or newborn learning.
