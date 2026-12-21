# RESEARCHER — Step 7 verification/repair adapted to Neve CC0 VRM

Read-only inspection, 2026-12-20. Sources: `docs/OPEN_SOURCE_CHARACTER.md`,
`docs/STEP7_VERIFICATION.md`, `docs/STEP7_VERIFICATION_PROTOCOL.md`,
`docs/team_handoffs/REVIEWER_STEP7.md`,
`examples/open_source_character/{clips.py,out/metrics.json,out/analysis.json,
out/build_metrics.json}`, `examples/step7_verification/{construct_blender,
verifier,repair,run_step7}.py`. No building, no scoring. Neve is a generic
CC0 character — NOT her; likeness UNKNOWN, owner eye UNJUDGED, not acting.
Any Neve Step 7 verdict caps at PARTIAL-mechanical until his eye judges.

## Short card

> Prior Step 7 verifier/repair/orchestrator structure is reusable almost
> whole: packet → hash-before-construction → Blender pose-params → exported
> bone tracks → tracks-only verifier → one-knob repair ≤3 rounds → ledger.
> What does NOT transfer unchanged: bone names, axis signs, facing sign,
> rest-pose meaning (Neve rests in T-pose), bow segment list, walk motor
> (Neve clips.py walk is sinusoidal, unplanted — prior IK gait must be
> ported), geometry hash (VRM morph targets/extensions unhashed by prior
> code), and every absolute bar/threshold (re-derive from Neve proportions,
> freeze in a new protocol before exam material exists).
> The four known pitfalls must be designed out up front, not disclosed
> after: order-blind measurer, parameter-restoration repair, hardcoded
> abstain, thin plan hash.

## 1. What transfers as-is (OBSERVED in prior code)

- **Separation architecture.** `verifier.py` imports `math`/`statistics`
  only, reads exported tracks + packet, never manifest/construction.
  `repair.py` imports `copy` only, reads diagnosis + measures + packet +
  current params, one knob/round, declared bounds, outside-bounds =
  abstain, wrong-word rejected never relabelled, clean clip = no-op (V8).
  Keep this shape exactly; it is the strongest part of prior Step 7.
- **Diagnosis order** in `diagnose()`: pass → freeze (range≈0) → shuffled
  (jump mean/max) → wrong-word (other signature present, packet's absent)
  → shallow-bow / foot-skate / insufficient-wave. Order matters: freeze
  and shuffled are checked before word signatures, which is precisely
  what the open-source measurer lacked (§5.1).
- **Orchestrator order** in `run_step7.py`: manifest hash-committed and
  per-clip plan hash event-logged before construction; abstain before
  construction; batched re-construction per repair round; manifest
  unsealed only at scoring; 11-field per-clip ledger; per-word/per-fault
  cells, no pooling.
- **Exam matrix shape**: clean 3/word varied params; wrong-word all 6
  directed non-alias pairs; shuffled/freeze 2/word committed seeds;
  shallow-bow 2; foot-skate 2; abstain trials. Reuse counts, fresh
  parameter values/seeds (prior exam + Neve clips.py clips are seen =
  calibration only, burned for claims).
- **Walk IK gait design** (`construct_blender.py` walk motor): two-link IK
  foot targets, stance foot linear at ankle-rest height, swing lift by
  `clearance_m`, hip drop from leg geometry, declared root speed =
  stride/stance-time. This is what makes foot-skate measurable at all.
  Port it; do not reuse clips.py walk (§4).

## 2. Neve rig facts the adaptation must respect (OBSERVED)

- VRM 0.x = glTF 2.0 binary, Y-up in file (bbox y −0.0015…1.7272, height
  1.7287 m); Blender glTF import converts to Z-up: upright, **facing +Y**
  in Blender (bow clip head y −0.017 → +0.242). **No −90° X root axis
  correction** — that was for the owner GLB's Z-up-in-glTF defect;
  applying it to Neve lays her down. Rest sanity anchors in Blender
  space: Hips z≈0.952, Head z≈1.434, Foot z≈0.134, hands T-pose
  (±0.612, 0.009, 1.350). Assert these (tolerance) at import; fail loud
  if the importer/convention changes.
- 69 skin joints, Mixamo-style names; 54 humanoid bones incl. clavicles,
  eye bones, toes; fingers 5×2 hands ×4 joints = 40; plus `*Hand_Gun`×2,
  `*Toe_End`×2, `HeadTop_End`. 0 shipped animations.
- **Rest pose is T-pose.** Every clips.py motor carries a constant
  arms-down compensation (LeftArm +72° Z, RightArm −72° Z in walk/bow;
  hello RightArm +150° raise, LeftArm +75° lower). Sign asymmetry is
  mirrored bone axes, not a typo. This compensation is part of the
  motor definition and must live in params/packet, not be re-derived
  per clip.
- Spine chain has **three** segments (`Spine, Spine1, Spine2`) + `Neck`
  + `Head`; clips.py bow rotations are **negative** X
  (−22/−18/−12/−8/−6 = −66° total). Prior verifier sums local-quat X
  pitch over (`spine, chest, neck, head`) expecting positive — both the
  segment list and the sign break on Neve.
- Face: 16 measurable morphs (a/e/i/o/u, Blink, Blink_L/R, Angry,
  Sorrow, Joy, Happy(fun), Look R/L/Down/Up; Neutral empty). Shape-key
  values are not bone tracks; prior track format cannot see them.
- Weights rigid only 38% overall (neck/head zone 71%) — deformation is
  far better than owner GLB, but Step 7 measures bone tracks, not skin;
  do not let better weights inflate the claim. Smooth deformation stays
  NOT ESTABLISHED by Step 7 either way.

## 3. Bone-name mapping needed

Do not rename bones in the rig. Put a frozen `rig_map` (role → Neve bone)
in the packet set, hash it with the plan, and export tracks keyed by
**role**. Verifier v2 reads roles from the packet (pitch-bone list, hand
role, foot roles) instead of hardcoding `hand.R`/`foot.L`/`spine…`.

| Role | Neve bone | Prior Step 7 name |
|---|---|---|
| hips | `Hips` | (root) |
| spine / chest / upper_chest | `Spine` / `Spine1` / `Spine2` | `spine` / `chest` / — (new) |
| neck / head | `Neck` / `Head` | `neck` / `head` |
| clavicle.L/R | `LeftShoulder` / `RightShoulder` | — (new; prior rig had none) |
| upper_arm.L/R | `LeftArm` / `RightArm` | `upper_arm.L/R` |
| forearm.L/R | `LeftForeArm` / `RightForeArm` | `lower_arm.L/R` |
| hand.L/R | `LeftHand` / `RightHand` | `hand.L/R` |
| thigh.L/R | `LeftUpLeg` / `RightUpLeg` | `upper_leg.L/R` |
| shin.L/R | `LeftLeg` / `RightLeg` | `lower_leg.L/R` |
| foot.L/R | `LeftFoot` / `RightFoot` | `foot.L/R` |
| toe.L/R | `LeftToeBase` / `RightToeBase` | — (new) |
| eye.L/R | `LeftEye` / `RightEye` | — (new) |

Mapped core = 24 bones. Audit-only (export, do not measure for word
bars): 40 finger joints, `RightHand_Gun`, `LeftHand_Gun`,
`RightToe_End`, `LeftToe_End`, `HeadTop_End` = 45. 24+45 = 69 ✓.

Why audit-only matters: prior `measure()` computes `jump_max` and
`max_bone_range` over **all** exported bones. With finger/toe/head-top
tips included, clean-clip jump_max grows (tips sit far from their
rotation centres; prior clean hello jump_max 0.180 already sat close to
the 0.20 shuffled threshold — REVIEWER_STEP7 downgrade 6). Freeze the
measurer bone set = mapped core roles in the protocol; audit-only bones
get a forbidden-part check instead: local-quat deviation from identity
≈ 0 unless the packet declares them serving parts. (World position is
the wrong check — fingers/clavicles/eyes move passively with parents;
local rotation is the authored signal. Same for morph values.)

Clavicles: decide in the packet, before construction, whether hello
raise uses `RightShoulder` clavicle lift as a serving part. Either way
it is declared; undeclared clavicle rotation = forbidden-part fault,
declared = measured like any serving part. Do not leave it ambiguous —
that ambiguity is what "no forbidden parts in packet" cost prior Step 7.

## 4. Construction adaptation (clips.py → parameterized constructor)

clips.py is a render script, not a constructor: hardcoded angles, renders
every frame, keyframes all bones, tracks only 6 bone head positions, no
rest pose, no local quats, no geometry hash, walk `root_z` duplicated as
an authored formula in metrics. Write a Neve analogue of
`construct_blender.py`: batch JSON in (clip_id + params), tracks JSON out
(rest + per-frame head/tail/local_quat for mapped roles, morph values,
geometry hash pre/post), **no rendering in the exam path** (media after
scoring, as prior `make_media.py`).

Motor ports, with sign calibration first (§6 step 2):

- **hello**: params `raise_deg` measured from arms-down neutral, not from
  T (clips.py +150° from T ≈ +78° past horizontal-down compensation —
  prior bounds (90,135) are meaningless here; redeclare bounds for the
  new parameterization). Neutral arms-down offset is a named constant in
  params. Wave = forearm Z oscillation around a base bend (clips.py
  25+22·sin) — split into `lower_bend_deg` + `wave_amp_deg` knobs as
  prior code did. Stop condition: hand returns to **neutral**, and the
  packet must say so — prior bar `end_hand_z_diff_rest ≤ 0.10` against
  T-pose rest (z 1.350) would pass a clip ending in T-pose and fail a
  correct arms-down ending (z≈0.92). Reference pose ≠ rig rest on Neve;
  export both, bars reference the packet's neutral.
  Likewise `peak_above_rest ≥ 0.40`: Neve peak 1.80 − T-rest 1.35 = 0.45
  (barely passes, wrong reason) vs peak − neutral 0.92 = 0.88. Derive
  bars from height/proportions in the packet (e.g. peak ≥ 0.92×height),
  frozen pre-exam — never tuned to exam clips.
- **bow**: `bow_total_deg` distributed over 5 segments
  (Spine/Spine1/Spine2/Neck/Head) by frozen fractions (clips.py
  proportions ≈ .33/.27/.18/.12/.09 of 66°). Packet target/bounds
  redeclared (prior target 50°, bounds (35,65) — clips.py total 66°
  already exceeds prior bound; pick Neve numbers in protocol freeze).
  Verifier pitch = signed sum over packet pitch-role list, sign from
  rig descriptor (§5.5), head-forward measured along facing axis.
- **walk**: port prior IK gait wholesale, re-signed for facing +Y:
  stance foot travels front→back = +Y→−Y linearly at ankle-rest height
  (z≈0.134), swing returns lifted; segment lengths/hip height read from
  Neve rest (`LeftUpLeg→LeftLeg→LeftFoot`), never edited. clips.py walk
  must not be reused: sinusoidal legs, foot y-range 0.893 m, foot z min
  0.168 (never plants; ankle rest 0.134), bob authored formula — skate
  is unmeasurable on it, same wrong section prior Step 7 already traced
  and fixed once. Arm swing: clips.py uses Y-axis rotation after Z
  arms-down compensation (rotation composition order matters — `rot()`
  premultiplies; keep one composition convention and document it).
- **face/morphs**: default all morph values 0, exported per frame,
  forbidden-part checked. Only if a packet declares an expression
  (e.g. Joy during hello) does it become a serving part with its own
  bars and a `morph_scale` repair knob — that is a new fault surface
  (frozen face, wrong morph) needing its own exam cells. Recommendation:
  keep morphs out of the first Neve Step 7; declare them forbidden.
  Eye bones likewise identity/forbidden.

Geometry hash for VRM: prior `glb_geometry_hash` parses glTF binary —
VRM file passes the magic check, but the hash misses (a) morph-target
accessors (`primitives[].targets`, not in `attributes`), (b) the VRM
extension JSON (humanoid map, blendshape groups, meta), (c) accessor
metadata. Extend the hashed buffer list and say exactly what is covered;
Blender-side hash must add shape-key block data, UVs, normals (prior
hash: rounded verts, polygon indices, group weights, material *names*,
bone head/tail — REVIEWER_STEP7 downgrade 5). Per-clip geometry hash
must be measured per clip/batch, not one global value copied into every
ledger entry.

## 5. Pitfalls — design out, do not re-disclose

### 5.1 Order-blind measurer
Open-source `analyze.py` measures (hand max, reversals, foot corr/range,
head forward/drop, hold) are permutation-invariant: shuffled clips
passed all three words, hello reversals even rose 9→34. Prior Step 7
verifier already fixes the core via jump_mean/jump_max diagnosis before
word signatures — reuse it. But: (a) thresholds (jump mean >0.08,
max >0.20, freeze range <0.01) were builder-set, calibration-informed,
not protocol-frozen (downgrade 6) — freeze Neve thresholds in the new
protocol, calibrated only on seen material (clips.py tracks: diagnostic
max jump real 0.168/0.130/0.029 vs shuffled 0.891/0.941/0.268 — margins
exist, but those are 6-bone tracks; recompute on the frozen core role
set during calibration, then freeze). (b) Jump thresholds alone are
blind to **smooth wrong order**: reversed playback has identical jumps.
Add a reversed-clip control fault and phase-order measures: hello
peak-time inside wave phase + raise-before-wave-before-lower ordering,
bow down→hold→return monotonic segments, walk stance direction sign vs
declared root speed (reversed walk = walking backward; skate sign
catches it only if declared direction is in the packet). Predeclare all
of it; no retroactive bars (the open-source smoothness diagnostic earned
no charge for exactly this reason).

### 5.2 Parameter-restoration repair critique
12 of 16 prior repairs (freeze `motion_scale` 0→1, shuffled
`frame_order`→identity) restored the exact knob fault injection edited,
then re-constructed from parameters; no output frames were repaired
(downgrade 2). On Neve, choose one, in the protocol, before building:
- **Honest-bound route (minimum):** keep knob restoration, claim wording
  frozen as "restored declared timing/motion parameters and
  re-constructed" for freeze/shuffled; shallow-bow/foot-skate/
  insufficient-wave keep full "repaired from measured error" wording.
- **Stronger route:** inject shuffled/freeze at the **output track
  level** (permute/freeze exported frames after construction) and
  repair from tracks only — shuffled by frame reordering (e.g. greedy
  nearest-neighbour path from neutral frame; walk cyclic ambiguity must
  be bounded in protocol), freeze by re-plan from packet (labelled
  regeneration, since frozen output contains no motion to recover).
  This is a genuinely harder claim; do not promise it in the card
  unless the protocol bars are written for it.
Either way, fault injection and repair must not share a knob silently:
the ledger diff + claim sentence per fault type are protocol text.

### 5.3 Hardcoded abstain
Prior abstain was an orchestrator exam list (dance/sit/jump/spin never
called packet/construction); no runtime entry receives an arbitrary word
(downgrade 3). Neve version: single `handle_word(word)` entry →
packet-registry lookup → no packet = abstain ledger entry, 0 frames, no
construction call, reason recorded. Exam must include unknown words the
builder did not choose (parent/reviewer seals 2+ unseen words, e.g.
clap/kneel-class) plus dance/sit; also test repair-out-of-bounds
abstain (fault whose repair would exit declared bounds) and
>3-rounds abstain, or explicitly bound those paths as untested.
Answerable words go through the same entry — no hardcoded motor list
bypassing the registry.

### 5.4 Plan hash thinness
Prior hashed "executive plan" was a placeholder dict containing the
string "Step5 PASS plan (choosing only), not rebuilt"; packets lacked
forbidden parts; abstain ledger entries carried null packet/plan/measure
fields under an "11 complete fields, none optional" rule; committed C5
scorer checked only plan<verification and 4/11 non-null, and its dict
overwrite produced the attempt-1 scorer-bug FAIL + hand-annotated
results.json (downgrades 4, 8; scorer-bug bound). Neve protocol must
freeze: hash input = actual Step 5 plan artifact bytes (or an explicit
statement that Step 5 plan is a named frozen file + its sha256) +
packet (incl. forbidden parts, rig_map, facing/axis descriptor, bars,
bounds) + initial params + protocol sha256. Event-log order check =
strict first-occurrence plan_hash < construction_start < verification <
repair < re-verification, implemented in the scorer (not only recomputed
by a reviewer). Abstain ledger schema decided in protocol: either all
fields populated with explicit abstain values, or a declared abstain
field set — not nulls under a completeness claim. Scorer output is
never hand-annotated; annotations are scorer-generated fields.
Distinct builder/verifier/scorer sessions with recorded ids, or the
downgrade-1 bound is carried verbatim — decide in protocol.

### 5.5 Axis/facing/sign traps specific to Neve
- Facing +Y (Blender) vs prior rig forward −Y: prior verifier
  `head_forward = rest_y − min_y` and walk contact `ys increasing`
  both invert. Parameterize facing in the rig descriptor
  (`forward = +Y`, `up = +Z` in exported track space) and have verifier
  v2 consume it; add a calibration sanity assert (bow head-forward > 0,
  stance travel opposite facing) that fails loud on sign error.
  Alternative — rotate armature 180° about Z at import to reuse prior
  signs — is hidden magic that flips L/R x-signs and camera logic;
  not recommended.
- Local-quat pitch extraction (`2·atan2(x,w)`) assumes pitch is a pure
  local-X rotation. True for prior construction and clips.py bow, but
  Neve bone local axes are Mixamo's: verify per-bone with a calibration
  probe (small rotation about each axis → observed world displacement
  of child/head) and freeze the resulting sign/axis table in rig_map.
  Never assume; clips.py signs (arm raise Z, arm swing Y, leg pitch X,
  knee X negative, spine X negative) are evidence, not a spec.
- Track space must be named in every packet/ledger: Blender Z-up world
  metres. If anything later measures in VRM/glTF Y-up space, that is a
  different measurer version with its own freeze — do not mix.

### 5.6 Signature collisions on Neve proportions
Prior walk signature requires hello peak hand z < 1.30 — Neve T-pose
hand z is 1.350, so any motor that forgets arms-down compensation
breaks wrong-word detection (walk/bow clips would carry a hello-ish
hand height; bow hand max with compensation is 1.033, walk 0.925 —
fine). Signature thresholds must be re-derived from Neve neutral/rest
geometry and frozen; test wrong-word matrix on calibration clips before
freeze to confirm signatures are mutually exclusive on this rig.

## 6. Concrete recipe

1. **Freeze protocol first** (`STEP7_NEVE_PROTOCOL.md`, sha256 recorded
   before builder results): claim ceiling PARTIAL-mechanical, vetoes
   V1–V8 carried, packets per word (target, serving parts, **forbidden
   parts** incl. fingers/eyes/morphs/clavicle decision, phases, stop
   vs neutral pose, wrongness incl. reversed, bars derived from Neve
   proportions), diagnosis thresholds, repair route per fault type
   (§5.2 choice), abstain entry design, ledger schema, geometry-hash
   coverage list, session-separation requirement, exam matrix counts.
2. **Calibration (seen material only):** axis/sign probe table per mapped
   bone; rest/neutral anchors; signature exclusivity check; jump/freeze
   threshold margins on core role set using clips.py clips + shuffled/
   reversed/frozen derivatives. Calibration output = frozen rig_map +
   thresholds appended to protocol **before** exam params/seeds exist.
   clips.py clips are then burned — exam uses fresh params/seeds.
3. **Build** `examples/step7_neve/`: `rig_map.json`,
   `construct_neve_blender.py` (batch params → role-keyed tracks +
   morph values + geometry hash; IK walk; no render), `verifier.py`
   (tracks+packet only, role/facing-parameterized, phase-order +
   reversed detection, forbidden-part checks), `repair.py` (one knob,
   bounds, abstain paths), `run_step7_neve.py` (registry entry
   `handle_word`, hash-before-construction incl. real Step 5 plan
   artifact, sealed manifest, strict order scorer, no hand annotation),
   `make_media.py` (after scoring only).
4. **Exam:** clean 3/word fresh varied params; wrong-word 6 directed
   pairs; shuffled 2/word + reversed 1–2/word; freeze 2/word;
   shallow-bow 2; foot-skate 2; abstain dance/sit + sealed unseen
   words ×3 via runtime entry; repair-out-of-bounds abstain trial.
   Score once, per word/per fault, no pooling; FAIL kept if any cell
   fails; scorer bug = preserved attempt + disclosed correction only
   on preserved data, material burned either way.
5. **Report:** plain card first, skipped/deviations first, per-cell
   numerator/denominator, claim sentence exactly as protocol froze it
   (restoration vs repair wording per fault), geometry-hash coverage
   bound, session bound if any, likeness UNKNOWN / eye UNJUDGED /
   generic character not her, blind eye cut ≤12 clips as the only route
   past PARTIAL-mechanical.

## Bounds of this handoff

Research only: nothing built, run, or scored; sign/axis statements about
Neve motors are read from clips.py/build.py code and exported tracks,
not re-measured in Blender. Bar/threshold numbers quoted from prior
Step 7 are prior-rig values shown to mark what must be re-derived, not
proposed Neve bars. Whether Neve's form/motion is acceptable at all is
the owner's eye call, still UNJUDGED — this recipe assumes that ruling
or proceeds explicitly under the PARTIAL-mechanical cap.
