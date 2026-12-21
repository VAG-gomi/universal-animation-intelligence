# RESEARCHER — UAI rig template connection map (no scoring)

> Plain card: there is no rig template in the newborn chain today.
> There are three disconnected pieces that each hold part of one:
> (1) the old prototype skeleton (`planner.py`: 16 joints, 15
> bones, joint limits, keyframe presets, FK) — never imported by
> newborn; (2) the race47 screen-cluster rig (K=12 unlabelled
> parts, per-part similarity = translation+angle+log-scale) —
> construction keeps only its labels/mask and throws the
> angle/scale away; (3) `construction.py`'s hardcoded
> joint→part list, which duplicates two joints, omits seven
> (both elbows, both knees, neck, hips, left shoulder), and has
> no bones, no limits, no keyframes. The Step-6 amplitude loss
> (0.58–0.79×) and boundary tear (8.3–8.9px vs 8px bar) trace
> to that missing middle layer — independent per-part
> translation on a coarse 15×15 grid, bilinearly diluted against
> zero-flow background — not to the executive, the selector
> direction, or the packets. A template inserts between
> `adapt_section` and `warp_servant`, as a declared, hash-frozen
> contract; it must not be tuned on the burned Step-6 material.
> **No scoring was run for this handoff.** All numbers below are
> read from the existing `examples/construction_step6/results.json`
> and `docs/CONSTRUCTION_STEP6.md` / reviewer handoff. Owner eye
> UNJUDGED and final; likeness/anatomy UNKNOWN; Step-6 FAIL kept
> stands; nothing here earns Step 7 or a fresh claim.

## 1. Inventory (OBSERVED, by file)

### 1.1 `src/uai/newborn/world.py` (378 lines, Step 2)

- Servant scene-state tracker: `observe(prefix Record) -> SceneState`
  (frozen, hash-bound), `consistency(prefix)`, `predict(...)`
  labelled `PREDICTION_NOT_FACT`. Causal prefix only; visual/
  identity slot never read; anatomy/likeness `"UNKNOWN"`;
  camera = declared fixed 480×480 panel assumption.
- Rig-relevant fields: `poses[k] = {position_px, disp_px,
  angle_scale}` where `angle_scale` is present **iff** the record
  carries it, else `Unknown("angle/scale not in record")`;
  `constraints[k] = {safe_warp_ok (≤24px), panel_bounds_ok,
  goal_distance_px}`; events incl. `constraint_violation` when
  ‖disp‖ > `SAFE_WARP_PX=24`. No bones, no parent hierarchy, no
  joint limits — "constraints" here are panel/cap/goal checks
  per screen cluster, not anatomical constraints.
- **Not in the construction path**: neither `construction.py`
  nor `examples/construction_step6/run.py` imports `world`
  (grep-verified). The executive's `newborn_route` uses
  `observe`+`consistency`; construction's `build_plan` does not.

### 1.2 Executive (`src/uai/newborn/executive.py`, 488 lines, Step 5)

- `route_task(Task) -> Plan`: deterministic capability routing,
  constraint-conflict resolution by priority
  (user>project>validity>physics_artistic>preference),
  forbidden caps (`paint_pixels`, `generate_pixels`, `3d`,
  `direction_invent`, `identity_gate`), abstain on packet-less
  dance/sit, budget/tier/retry ledger, `edit_plan` local recompute.
  Its `Constraint` is a routing constraint (key/value/priority),
  **not** a rig/joint constraint — same word, different type.
- `newborn_route(...)`: packet+record+library → plan status;
  uses world tracker, `choose_chunk`; practise request returns
  an offline schedule only. Also **not called by construction**.
- Construction uses only `route_task` via `build_plan`: five
  goals `purpose_packet → select_section → adapt_joint_rig →
  warp_own_pixels → measure_screen`, engines constructed to
  match, packet+chunk hash carried. Reviewer downgrade stands:
  ledger connection, not executive control — the plan is built
  after selection and never authorises/blocks the warp.
  **Template consequence:** a rig template must enter as a
  capability the plan can actually gate (fail → abstain), or it
  inherits the same bookkeeping-only status. Do not rebuild the
  executive to rescue amplitude; it is not the wrong section.

### 1.3 `src/uai/newborn/construction.py` (373 lines, Step 6 v0)

- Packets: bow/wave/walk/hello(=wave alias) owner-confirmed
  (hardcoded `confirmed_by_owner: True` — labelling bound per
  reviewer); dance/sit → `Unknown`, zero frames.
- Selector: labelled practise/burned clips only (7 clips:
  CMU 141_16/113_27/111_37/111_02/113_02, 100STYLE
  Waving_FW/Neutral_FW), T=30 frames @15fps, stride 3,
  packet-predicate score; eligible iff max mapped displacement
  ≤24px at fixed `PX_PER_HEIGHT=48`, **no per-chunk scaling**.
- Adapter `adapt_section(pos (30,17,3), root, word) -> path
  (30,12,2)`: project mocap displacement onto declared plane
  (wave/hello lateral, bow/walk forward from median shoulder
  line; sign oriented per section), y flipped, ×48; walk adds
  root travel to every part. Output is pure per-part
  **translation** — no rotation, no scale, no bone structure.
- `JOINTS` = 17 mocap joints. `RIG_JOINT` (part→joint) =
  `[r_wrist, l_hip, spine, r_hip, head, r_shoulder, l_wrist,
  l_ankle, chest, r_ankle, r_shoulder, l_ankle]`:
  10 unique joints; **duplicated** `r_shoulder` (parts 5,10)
  and `l_ankle` (parts 7,11) move identically; **absent**:
  hips, neck, l_shoulder, l_elbow, r_elbow, l_knee, r_knee.
  `NOMINAL` anchor table is defined but **never used in code**
  (grep: definition only) — the comment "by nearest declared
  nominal screen anchor" describes an intention, not a
  computation that ran; the list is hand-frozen.
- Serving parts: wave/hello part 0 (`r_wrist`), bow part 4
  (`head`), walk parts 7/9/11 (`l_ankle/r_ankle/l_ankle` —
  left weighted 2/3 in the intended mean).
- `measure(...)`: Farneback flow on rendered frames, median
  over serving-part cells; melt (foldover/area/tear) computed
  from the **intended warp-path grid**, fg–fg neighbour pairs
  only — tear is a property of the part-displacement field,
  measured before any pixel exists (see §4).

### 1.4 Warp (`core.py:warp_servant`, race47 rig)

- `warp_servant(seed 480×480×3, lab, fg, chunk)`: requires
  `chunk.max_disp ≤ 24`; per frame, flow on 15×15 grid
  (32px cells) = `chunk.path[t][lab[fg]]`, **background flow
  exactly 0**, bilinear `cv2.resize` 15→480, backward
  `cv2.remap` of the seed's own pixels, border replicate.
  Own pixels only; identity reported, never gated; no
  occlusion fill. Caps: G=15, K=12, ≤24px, exact T.
- Rig extraction (`race47/run.py`, reused by newborn runs):
  features = position+colour per cell, fg = colour norm >40,
  kmeans K=12 (seed 47). `rig_for_anchor` fits a per-part
  **similarity transform** (pivot displacement, angle,
  log-scale) per frame — i.e. the rig already measures
  rotation/scale — and `representation.py` preserves it as
  motion-slot `angle_scale`, `world.py` surfaces it in poses.
  Construction's `Chunk.path (T,K,2)` has no slot for it:
  **angle/scale are dropped at the Chunk boundary**, so a
  rotating forearm becomes a translating colour cluster.
- `contracts.Chunk`: `(T,K,2)` displacement vs chunk start,
  `path[0]=0`, frozen, hashable via caller. `PurposePacket`:
  lead part + target disp + timing (reach words in `core.py`;
  construction packets are dicts, a different type — noted in
  the Step-6 researcher handoff, still true).

### 1.5 Practise sections (three different things, one word)

- `practise.py` (Step 3): `SectionModel` linear map,
  features (start disp K×2 + 8-way sector + magnitude) →
  section path `(T=15,K=12,2)`; arms single/repeated/
  curriculum/full(dream+review)/shuffled_label. Training-
  mechanism evidence only; FAIL kept for unseen acting.
- `small_practise.py`: 3-scalar substrate, path `(15,12,2)`
  in, 11 frames out. Same `(T,K,2)` translation-only type.
- Mocap practise sections (construction): `(30,17,3)`
  height-normalised joint positions + root, from
  `examples/hello_bow_wave/sections_material.npz` and
  `examples/clean_data/practise_material.npz`; labelled,
  burned, 0 fresh clusters, bow MATERIAL-INSUFFICIENT-fresh.
- All three speak translation-of-parts or joint positions;
  none speaks bones/angles/keyframes. A template must declare
  which section type it consumes; silently pouring one into
  another is the coord-frame error `CLEAN_DATA.md` already
  warns against.

### 1.6 Avatar seed

- `examples/race26/cache_panels_{idle,making_something,
  milestone_level_up,waking,working}.npy` (owner's own panels).
  Step-6 seed: **idle anchor 0 frame 2**, 480×480, waist-up —
  no legs visible, hand not raised. Part centroids on that
  seed (results.json): part 0 (432,320) labelled `r_wrist`,
  part 4 (250,51) `head`, parts 7/9/11 at y≈416–425 labelled
  ankles but sitting on the panel's bottom edge, part 6
  (121,263) `l_wrist`. Kmeans centroids were trained on the
  **non-idle** loops' anchors and applied to idle
  (`run.py:rig_and_seed` skips idle in training) — part
  identity on the seed is inherited, not fitted to the seed.
- `NOMINAL` assumes a full body in 480px (ankles y=425,
  wrists y=290, head y=70). On a waist-up seed that assumption
  is false by construction: "ankle" parts are bottom-edge
  clothing/waist clusters. Any template fitted to nominal
  anchors instead of measured seed centroids repeats this.

### 1.7 The disconnected skeleton (old prototype)

- `planner.py`: `JOINTS` 16 (pelvis, spine, neck, head,
  shoulder/elbow/wrist ×2, hip/knee/ankle ×2 — no chest,
  pelvis≠hips), `BONES` 15 tuples (parent, child, length,
  rest direction; lengths 0.12–0.40 arbitrary units, y-up,
  pelvis at origin, **no root translation**), `JOINT_LIMITS`
  per joint in degrees, `_PRESETS` keyframes for
  idle/wave/bow/reach/shy_hide (sparse angles, time fractions;
  no walk/hello/dance/sit), `forward_kinematics` (cumulative
  relative angles; terminal-joint angles stored/limit-checked
  but move nothing).
- `curves.py`: smoothstep interpolation between keyframes →
  sampled frames with FK positions. `model.py`: scene dict
  `{keyframes[{t,angles}], constraints{joint_limits}}` +
  validation. `evaluate.py`: joint-limit, bone-length-
  constancy (tol 1e-6), continuity (≤30°/frame), keyframe-
  coverage checks. `render.py`: SVG stick figure.
- **Zero imports from newborn/construction** (grep-verified).
  This is a donor of vocabulary and checkers, not a component:
  its units (arbitrary, y-up), joint set (16, no chest),
  and preset angles (hand-authored, e.g. wave shoulder_r
  150°) cannot be poured into the 480px y-down screen rig
  without a declared adapter, and its presets are invented
  motion — using them as movement source would break the
  recorded-chunk law (purpose selects, recorded chunk supplies
  direction). Lawful use: template *structure* (bones, limits,
  keyframe container, evaluators), never preset *content*.

## 2. Connection map (where a template inserts)

```
word ──► packet (construction.PACKETS / core.PurposePacket)
           │  hash-frozen; dance/sit → Unknown/abstain
           ▼
     executive plan (route_task) ── must GATE template node,
           │                        not just hash it (§1.2)
           ▼
     selector (labelled sections only, ≤24px @48px/unit)
           │  chunk hash
           ▼
     adapt_section: mocap (30,17,3) ──► joint disp (30,17,2)px
           │
           ▼
  ┌─ RIG TEMPLATE (missing layer, this handoff) ─────────────┐
  │ bones (parent→child, rest length on THIS seed)           │
  │ constraints (joint limits, bone-length, cap, panel)      │
  │ keyframes (sparse, readable, editable; sampled to T)     │
  │ part binding (K=12 clusters → bones, weights declared)   │
  │ output: per-cell flow field (not just per-part disp)     │
  └──────────────────────────────────────────────────────────┘
           │
           ▼
     warp_servant(seed own pixels, lab, fg, flow) ──► frames
           │
           ▼
     measure (Farneback pixels + warp-field melt) ──► bars
     world.observe/consistency: sidecar tracker over Record;
     template state should be encodable as Record slots
     (spatial=centroids, motion=path+angle_scale,
      production=keyframes) so world/executive can see it.
```

Insertion contract (proposal, for builder/protocol to freeze —
not built, not scored here):

1. **Bones**: declared parent→child list over the 17 mocap
   joints (or a declared subset), rest lengths measured from
   the seed panel's part centroids / nominal anchors — state
   which, per bone, with provenance. Bone-length constancy
   becomes a checkable constraint (donor: `evaluate.py`),
   replacing today's free independent translation where
   neighbouring parts can stretch apart without limit
   (only the global 24px cap binds).
2. **Constraints**: three kinds, kept separate by type —
   (a) joint limits in degrees (donor table is a starting
   vocabulary; values must be re-declared for screen plane,
   not copied silently); (b) warp constraints already enforced
   (≤24px, panel bounds, bg=0 — world.py already checks
   these); (c) executive routing constraints (unchanged).
   A template violation must produce `Unknown`/abstain or a
   named ledger entry, never silent clamping-to-fit (same law
   as no-per-chunk-scaling).
3. **Keyframes**: sparse `{t, angles-or-joint-disp}` container
   (donor: `model.Keyframe`, `curves.sample_keyframes`
   smoothstep) so a section is readable/editable and the
   production slot of `representation.Record` stops being
   the placeholder `[0, T-1]`. Keyframes are *derived from*
   the recorded section (e.g. extrema/zero-crossings declared
   in protocol), never hand-authored presets. Sampling must
   reproduce T=30 @15fps or declare the new timing in packet.
4. **Part binding**: every K=12 part bound to ≥1 bone/joint
   with declared weights; duplicates (parts 5/10, 7/11) and
   absences (elbows/knees/neck) resolved explicitly — either
   re-cluster, re-bind, or declare the part unbound→Unknown
   for words needing it. Binding fitted on the seed actually
   warped, or the cross-loop centroid inheritance declared
   as a bound. Anatomy stays UNKNOWN: binding is screen-
   region bookkeeping, not a likeness/anatomy claim.
5. **Flow output**: per-cell flow (15×15×2 or finer, declared)
   computed from bone transforms (translation+rotation about
   joint pivots, similarity per part as race47 already fits),
   so `angle_scale` survives the Chunk boundary. This changes
   `warp_servant`'s input type — a contract change needing
   its own protocol line, not a silent widening. Chunk hash
   must cover template version + binding + keyframes, so the
   executive plan hash actually binds the movement.
6. **Freeze discipline**: template constants (anchors, limits,
   weights, grid) hash-frozen before generation, like packets.
   The Step-6 constants (48px, NOMINAL, RIG_JOINT, score
   weights) are hand constants with no pre-build anchor —
   reviewer bound. A template tuned until burned material
   passes is tuning-to-pass; practise PASS (protocol P2) must
   be earned on practise material under the frozen template,
   then fresh clusters for any fresh claim.

## 3. Wrong sections: amplitude + tear causation

Existing evidence (results.json, true arm, n=1 practise/word):
wave/hello cosine 0.955, excursion ratio 0.596, spacing ratio
0.580, spacing corr 0.966, tear p95 8.86px; bow cosine 1.000,
excursion 0.787, spacing 0.792, corr 0.998, tear 8.30px;
walk cosine 0.951, excursion 1.274, spacing 1.276, corr
0.991, tear 7.53px. Direction and spacing *shape* pass;
amplitude and tear fail. Causes below are labelled
OBSERVED (in code/results) vs INFERRED (mechanism, not
separated by an experiment — separating them needs a new
protocol, and must not be done by tuning on this material).

### 3.1 Amplitude attenuation (wave/bow) — INFERRED mechanism, OBSERVED ingredients

1. **Bilinear dilution against zero background (OBSERVED
   code)**: flow is piecewise-constant per part on 32px
   cells, background exactly 0, then bilinearly resized
   15→480. Every pixel near a part boundary gets a weighted
   average of serving-part flow, neighbour-part flow, and 0.
   Peak displacement survives only in the interior of a
   large contiguous serving region. Wave's serving part 0
   centroid (432,320) is at the panel's right edge — much of
   its neighbourhood is background — so dilution is maximal
   exactly where the measure is taken.
2. **Median-over-cells measure (OBSERVED code)**: Farneback
   flow is medianed over all serving-part cells, boundary
   cells included; boundary cells move less (cause 1), so
   the median sits below the intended part displacement even
   if interior pixels move fully. Intended trajectory is the
   part path itself — the comparison is interior-intended vs
   boundary-inclusive-measured.
3. **Small-signal regime (OBSERVED numbers)**: wave intended
   lateral excursion is 7.24px (the ~20px raise is on the
   other axis, ungated); measured 4.32px. Bow intended
   19.44px → measured 15.3px (ratio 0.787). Ratio improves
   with excursion size, consistent with a roughly fixed
   boundary/Farneback smoothing loss (winsize 21) rather
   than a proportional scale error — which is why raising
   `PX_PER_HEIGHT` would be the wrong fix: it scales the
   intended path, breaks the 24px cap eligibility, and does
   not remove boundary dilution. (INFERRED; not separated.)
4. **Translation-only warp (OBSERVED code)**: rotation of a
   limb about elbow/shoulder is rendered as cluster
   translation; pixels far from the cluster centroid should
   move more/less than the centroid, but all get the same
   vector, then bilinear smoothing averages the error down.
   `angle_scale` exists upstream and is dropped (§1.4).
5. **Seed-pose mismatch (OBSERVED)**: hand-down waist-up seed
   receiving a raised-hand displacement; the moving cluster
   is not a raised hand region, so optical flow tracks
   clothing/background-edge texture, not a hand. "Hand up on
   screen" was never established; amplitude here is region
   amplitude, not hand amplitude.

### 3.2 Tear (wave 8.86, bow 8.30 vs ≤8px bar) — OBSERVED definition

- Tear p95 is computed on the **intended** part-displacement
  grid: ‖flow difference‖ between adjacent fg cells, p95.
  It is therefore exactly "adjacent parts assigned
  displacements differing by >8px", before warp smoothing.
  Bilinear resize spreads that step over ~32px in pixels —
  visible as stretch/smear — but the metric neither rewards
  nor penalises the spreading; it gates the assignment.
- Assignment guarantees large steps: elbows/knees/neck have
  no part, so wrist/head displacement sits directly beside
  shoulder/chest displacement with no intermediate joint to
  grade the transition; duplicated joints (5/10, 7/11) create
  rigid pairs beside independently-moving neighbours; no
  bone-length or joint-limit constraint bounds how far
  adjacent part displacements may diverge (only each part's
  own ≤24px cap). A template with bones + graded binding
  (§2) is the named fix in the engineering order ("finer
  local flow"); finer grid alone, without bones, would
  localise the same step, not remove it. (Mechanism INFERRED
  from code; the step sizes themselves are OBSERVED.)
- Melt metric bound (reviewer): fg–fg pairs only; the fg–bg
  boundary where smear is most visible is excluded, so tear
  as measured **understates** visible boundary damage while
  still failing. Do not relax the bar to pass; widen the
  metric in a future protocol if anything.

### 3.3 Walk over-amplitude (1.274/1.276) — aggregation mismatch

- Intended walk trajectory = mean of parts 7/9/11 =
  (2·l_ankle + r_ankle)/3: alternation partly cancels,
  leaving mostly root travel (10.03px recorded). Measured =
  median Farneback flow over those parts' cells, different
  weighting, no equivalent cancellation. Ratio >1 is
  therefore at least partly a **measurer/intended aggregation
  mismatch** (reviewer-noted), not proof the warp amplifies.
  Template consequence: serving-part aggregation must be
  declared identically on intended and measured sides, and
  duplicate-joint parts must not double-weight one leg.
- Walk eligibility 3/91 windows: full-speed travel exceeds
  24px at 48px/unit, so the pick is an early slow start.
  Template does not fix material/cap form; sequencing
  packets or a declared root-travel handling would be a
  packet/protocol decision, not a rig decision.

### 3.4 What is NOT the wrong section

- Executive routing (Step-5 PASS, choosing only), selector
  direction (cosine 0.95–1.00, controls fail as required),
  packet meanings, abstain behaviour, own-pixels law.
  Rebuilding any of these to chase amplitude/tear repeats
  the disconnected-implementation failure. Carry them forward.
- `world.py` predict: never used in construction, must stay
  out of the movement path (prediction is not recorded
  movement). Its tracker/constraints are reusable as checks.

## 4. Builder-facing summary (no scoring, no build authorised here)

- Smallest honest next unit: a declared rig-template contract
  (§2 items 1–6) + protocol freeze, consuming the existing
  selector output and feeding a flow-typed warp, with
  template hash inside chunk/plan hash and a gating executive
  node. Practise material only until P2 (jointly-passing
  practise trial per word) is earned under the frozen
  template; burned Step-6 sections must not be tuned against.
- Open decisions for protocol/owner, not for silent builder
  choice: joint set (17 mocap vs 16 planner vs declared
  subset), rest-length source (seed centroids vs nominal),
  grid resolution, keyframe derivation rule, serving
  aggregation symmetry, fg–bg tear inclusion, walk root-
  travel handling, whether `warp_servant` input type changes
  or a sibling servant is added.
- Claim ceiling unchanged: connection/plumbing on labelled
  practise material; NOT acting, NOT likeness/anatomy
  (UNKNOWN), NOT fresh/generalised movement, dance/sit
  abstain, owner eye UNJUDGED and final, Step 7 not earned.
  Step-3 unseen-acting FAIL and Step-6 FAIL kept both stand.

## 5. Sources read

`src/uai/newborn/{world,executive,construction,core,contracts,
representation,practise,small_practise}.py`,
`src/uai/{planner,curves,model,evaluate}.py`,
`src/uai/race47/run.py`, `examples/construction_step6/run.py`,
`examples/construction_step6/results.json` (adapter + true-arm
numbers), `docs/CONSTRUCTION_STEP6.md`,
`docs/team_handoffs/REVIEWER_CONSTRUCTION_STEP6.md`,
`docs/AI_ENGINEERING_ORDER.md` (Step 6 lines). No code was
run, no material scored, no file other than this handoff
written.
