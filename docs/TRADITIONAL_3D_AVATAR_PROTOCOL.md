# Traditional 3D Avatar Protocol — FROZEN before build (practise only)

Plain card: owner diagnosis — the previous "full avatar model"
was not a traditional 3D perspective model, so movement could
not move correctly. That FAIL stands: layered 2D colour-class
masks, rigidly translated (hello spacing 0.256, walk 1.002,
bow 0.820, tear regressed walk/bow; reviewer: pivots unused,
no joint rotation/deformation). Rig template before it: tear
fixed, amount diluted at skinning stage C. This protocol
freezes, before any builder code, a small Blender-in-Rust
traditional 3D avatar + rig + movement test, with bars a 2D
mask / billboard / layered-image cheat cannot pass. Changing
a bar after seeing numbers = new protocol, not a pass.
This document builds nothing.

## 0. Two conflicts flagged — owner ruling recorded before build

1. **Forever-2D law vs 3D model.** Standing law was forever-2D
   (dimension law 1D–5D, layered model explicitly "not metric
   3D", side/back/depth UNKNOWN). Owner now asks for a
   traditional 3D perspective model. This protocol reads that
   as a scoped lift: **internal representation may be true 3D;
   render output is still a 2D screen image** (pixels + depth
   buffer). It does not lift likeness, acting, or Step 7.
   If owner does not confirm this reading, build does not start.
2. **Identity law vs invented geometry.** A traditional 3D
   avatar necessarily has side, back, thickness, and occluded
   surfaces that one front reference image does not contain.
   Code-never-paints-identity + depth-UNKNOWN cannot both hold
   for an identity 3D model. Therefore, frozen default:
   - **Track A (this protocol, judged): generic no-identity
     humanoid avatar**, geometry authored in code/data, no
     claim it is Miss Shy Lady, likeness not applicable/UNKNOWN.
     This matches owner's "model with no identity" direction.
   - **Track B (not authorized here): identity-textured 3D.**
     Needs separate owner ruling lifting no-invented-depth for
     geometry, with every invented surface labelled INVENTED,
     provenance < 100% stated, likeness UNKNOWN, eye UNJUDGED.
     Silent swap of Track B in as Track A = FAIL.

## 1. Ledger carried forward (never from zero)

- Keep: Step-5 executive PASS 240/240 (choosing only, not
  acting), purpose packets, selector, hello = greeting-wave
  alias (zero extra credit), abstain dance/sit, same burned
  sections (hello CMU `141_16` @0, walk 100STYLE `Neutral_FW`
  @15, bow CMU `113_02` @9), T=30, adapter **48 px per height
  unit, cap 24 px, no per-word/per-chunk gain**, render
  480×480 for paired px bars, measurer calibration gate.
- Wrong section only: representation + deformation — flat
  image / 2D masks / region weights → mesh + armature +
  skin weights + perspective camera (below). Executive,
  selector, keyframe source are not rebuilt to rescue amount.
- Earlier FAILs stay: Step-6 construction (direction right,
  amount/tear wrong), rig template (tear fixed, C/B dilution
  0.59 wave / 0.73 bow), full-avatar masks (above).
- All material practise/burned, 0 fresh clusters; bow fresh
  supply MATERIAL-INSUFFICIENT. No fresh/generalised claim.

## 2. Connection map (where it sits, what replaces what)

```
Step-5 executive (PASS, choosing) ── word + plan packet
        │  (no plan / wrong plan / dance / sit → abstain)
        ▼
selector / recorded sections ── keyframe poses (joint angles,
        │                        traced to recorded frames)
        ▼
ARMATURE (bone hierarchy, FK) ── pose = bone rotations per frame
        ▼
SKINNING (linear blend, weights) ── mesh vertices follow bones
        ▼
MESH (vertices/faces in XYZ) ── deformed traditional 3D model
        ▼
PERSPECTIVE CAMERA + z-buffer rasterizer (Rust, headless)
        ▼
2D screen render + part-id buffer + depth buffer
        ▼
same measurer (spacing/direction/tear) + independent
analytic verifier (projection / FK / skinning recomputed)
```

Replaced: flat reference image, layer masks, 2D warp field.
Kept untouched: executive, packets, selector, sections,
adapter, measurer definitions. New code reads the plan; it
never writes back into executive/selector to make bars pass.

### Blender-in-Rust, small for agents (scope frozen)

One small Rust crate, headless, deterministic, no GPU, no
external assets required. Blender concepts, minimal subset:

| Blender concept | Rust module (agent-readable) |
|---|---|
| Object / Mesh | `mesh` — vertices, faces, normals, part ids |
| Armature / Pose | `armature` — bone tree, rest pose, FK matrices |
| Vertex Groups / Weights | `skin` — per-vertex bone weights, LBS |
| Action / Keyframes | `action` — keyframed bone rotations, interpolation |
| Camera | `camera` — perspective projection, orbit/dolly |
| Render | `render` — software rasterizer, z-buffer, part-id + depth buffers, PNG/PPM out |
| Scene file | plain JSON (mesh/armature/action/camera) an agent can read/diff |

Out of scope, no claim: `.blend` compatibility, glTF import/
export, sculpting, cloth/hair physics, IK, constraints beyond
joint limits, materials/lighting beyond flat part colour +
simple normal shading, GUI. Calling it "Blender" without
those bounds = overclaim = FAIL of reporting, not of code.

## 3. Definition: traditional 3D (all required, none optional)

1. **Mesh**: vertices `V ∈ R³` (x right, y up, z toward
   camera at rest, units = avatar height), triangular faces
   with consistent winding, per-face/part id, computed normals.
   Closed volume per body part (torso, head, upper/lower arms,
   hands, upper/lower legs, feet for generic Track A), or any
   open boundary explicitly listed. A plane/billboard/extruded
   silhouette with no part volumes is not a model.
2. **Armature**: named bone hierarchy (root/hips → spine →
   chest → neck → head; chest → shoulder → upper arm →
   forearm → hand, both sides; hips → thigh → shin → foot,
   both sides; ≥ 15 bones), each with parent, head/tail rest
   positions in XYZ, rest orientation. Pose = per-bone
   rotation (quaternion or axis-angle, declared) + root
   translation. FK composes parent→child matrices.
3. **Skin weights**: per-vertex weights over bones, sum = 1,
   sparse (≤ 4 influences/vertex declared), stored in scene
   JSON. Deformation = linear blend skinning of rest vertices
   by posed bone matrices. No 2D warp field, no mask
   translation, no per-pixel flow in the judged path.
4. **Keyframe poses**: action = keyframes at declared frames
   with bone rotations, interpolated (slerp/lerp declared)
   to T=30 frames; each serving keyframe traced to its
   recorded section frame (id + offset), as before.
5. **Perspective camera**: position, look-at, up, vertical
   FOV, near/far; projection `u = cx + f·x/z`, `v = cy − f·y/z`
   in camera space. Orthographic-only render = FAIL.
   Rasterizer: triangle fill with z-buffer depth test,
   back-face handling declared, part-id + depth buffers
   emitted alongside colour for measurement.

## 4. Model bars — cannot be passed by 2D masks / billboard

Measured on the scene JSON + renders by an independent
verifier (not builder code paths). All must pass before any
movement bar counts.

| # | bar | threshold |
|---|---|---|
| M1 | depth extent | bbox z-size ≥ 0.18 × height and ≥ 0.35 × bbox x-size at rest |
| M2 | enclosed volume | divergence-theorem volume per major part > 0; total ≥ 0.02 height³; billboard/plane volume ≈ 0 FAILs |
| M3 | mesh sanity | 0 degenerate faces (area < 1e-9), 0 NaN vertices, normals unit ±1e-3, winding consistent per part |
| M4 | yaw silhouette change | renders at yaw 0°/45°/90°/180° (camera orbit, same distance/FOV): side/front silhouette width ratio 0.35–0.85; front-vs-side silhouette IoU (aligned, same scale) ≤ 0.85; front-vs-back IoU ≤ 0.90 |
| M5 | occlusion by viewpoint | face/part markers visible front (part-id px > 0) are 0 px in back view; screen-left arm part occludes/is occluded per depth buffer at 90° (near-side part px > far-side part px) |
| M6 | perspective, not ortho | two declared marker vertices at different z: projected separation ratio at camera distance d vs d/2 matches analytic `f/z` prediction within 5%; near marker scales more than far marker (differential parallax > 3%) |
| M7 | analytic projection | ≥ 20 sampled vertices: verifier-projected (u,v) vs rasterizer/part-id landmark position ≤ 1.5 px at 480×480 |
| M8 | depth ordering flip | arm posed in front of torso vs behind torso: overlap-region part-id winner flips (≥ 90% of overlap px each way); same test left arm vs right arm crossing |
| M9 | weights | every vertex weight sum 1 ± 1e-6; ≥ 90% vertices have a dominant bone ≥ 0.5; serving-limb vertices exist with weight ≥ 0.9 on serving bone (anti-dilution, the stage-C culprit) |
| M10 | no identity cheat | Track A: 0 reference-image pixels/textures in scene or render; grep audit: no paint/generate/inpaint path |

A layered-mask model fails M1/M2/M4/M5/M6 by construction
(no z, no volume, side view = nothing or same mask, no
parallax). Passing M-bars proves traditional 3D structure
only — not likeness, not acting.

## 5. Rig / deformation bars (bone rotation moves skinned vertices)

Analytic tests on declared probe vertices, verifier-recomputed
FK + LBS from scene JSON, tolerance 1e-4 height units unless
stated:

| # | bar | threshold |
|---|---|---|
| R1 | single-bone rotation | rotate one upper-arm bone 90° about declared axis: vertices weight ≥ 0.99 on it (or descendants) move on arc, distance to joint preserved ±1%; vertices weight 0 on it and its descendants move exactly 0 |
| R2 | hierarchy | rotating chest moves head + both arms' probe vertices; their local pose unchanged; rotating forearm does not move upper-arm/torso probes (0 displacement) |
| R3 | blend honesty | vertex with weights (0.5, 0.5) on two bones lands at LBS midpoint prediction ±1e-4 — no rigid-layer snap, no extra smoothing |
| R4 | bone length | posed bone head→tail length = rest length ±0.1% in 3D (projected shortening is foreshortening, allowed and expected; the old 2D ≤2% projected bar does not apply) |
| R5 | mesh integrity in pose | edge-stretch p95 ≤ 1.35× rest, max reported; 0 NaN/inverted-volume parts in hello/walk/bow poses; tear analogue: neighbour-vertex displacement step p95 reported in px at 480², ≤ 8 px |
| R6 | joint limits | declared per-bone angle limits; 0 unreported violations in judged actions |

## 6. Movement bars — hello / walk / bow (per word, never pooled)

Same burned sections, T=30, adapter 48 px/unit, cap 24 px
max projected serving-joint displacement per frame step as
before, camera frozen front three-quarter declared before run
(yaw/pitch/distance/FOV hashed; no per-word camera moves).
Serving joints declared: hello = screen-right wrist/hand
bone head; walk = root + both ankles; bow = head + chest.
Measured on projected serving-joint trajectories from the 3D
rig (stage B/C now one FK+LBS chain; D = rendered part-id
centroid of serving part) with the same measurer + calibration
gate (known-shift recovery 0.90–1.10 or MEASURER-INVALID).

| bar | threshold |
|---|---|
| direction step-cosine D vs recorded | ≥ 0.70 |
| excursion ratio D/A | 0.70–1.30 |
| spacing ratio D/A | 0.80–1.25 |
| spacing correlation | ≥ 0.70 |
| freeze fraction | ≤ 0.20 |
| keyframes traced | 30/30 serving frames to recorded frames |
| background/part-id leakage | non-serving part centroids move ≤ 2 px median (hello/bow; walk root travel excluded, declared) |

Plus 3D-semantics bars a 2D translation cannot fake (joint
angles read from posed armature, not pixels):

- **hello/wave**: serving upper arm raises ≥ 40° from rest
  during action; forearm oscillation ≥ 3 direction reversals
  (wave), amplitude ≥ 15° peak-to-peak; head/torso pitch
  change ≤ 10° (not a bow in disguise).
- **walk**: thigh swing both legs, opposite phase (phase
  difference 0.35–0.65 cycle), each ≥ 20° peak-to-peak;
  arm counter-swing opposite to same-side leg; root
  translation monotonic forward in z or declared treadmill
  (root bob ≥ 0.01 height, reported); feet alternate
  front/back in z (depth ordering flips, cf. M8).
- **bow**: spine+chest pitch ≥ 25° peak, head pitch follows
  (same sign); projected head height drops then recovers
  (excursion shape), knees/hips translation reported;
  arm raise ≤ 20° (not a wave in disguise).

Joint verdict per word: PASS-practise-3D only if M + R +
movement + 3D-semantics bars all pass for that word. One
failure = FAIL for that word, culprit named (mesh / armature
/ weights / action / camera / measurer). Hello cannot offset
another word. Amplitude bought by breaking volume, limits,
or stretch bars still FAILs.

## 7. Controls (all must hold)

- **Freeze**: rest pose all frames → joint-FAIL every word.
- **Shuffled time**: keyframes permuted (seed declared) →
  joint-FAIL every word (spacing correlation / semantics).
- **Wrong word**: hello action scored as bow etc. → joint-FAIL
  (walk cosine caveat stands; joint + semantics decide).
- **Dance/sit**: abstain, 0 movement frames; no-plan /
  wrong-plan abstain (executive causation carried).
- **Flattened-mesh control**: z := 0 copy of the mesh must
  FAIL M1/M2/M4/M6 — proves bars detect 2D-ness.
- **Shuffled weights**: vertex weights permuted → R1/R5 or
  movement FAIL; **bone-disabled** (serving bone rotation
  zeroed) → that word FAILs. Proves skinning is load-bearing.
- **Camera control**: orthographic render of same pose must
  FAIL M6; orbit render must differ from front per M4.
- **Determinism**: rerun → identical scene/render hashes.
- Verifier independence: analytic FK/projection/LBS recomputed
  from scene JSON by non-builder code; builder-written checker
  alone = construction demo, downgraded as in Step 6.

## 8. Anti-gaming (stress-tested before freeze)

- **Billboard with thickness** (extruded silhouette) → M2
  part volumes + M4 side ratio + M5 occlusion + R1 arc tests.
- **Pre-rendered sprites per view** → M7 analytic projection,
  R1–R3 probe vertices, scene JSON is the judged object.
- **Move whole model, call it walk/hello** → semantics bars
  (leg phase, arm raise/oscillation), non-serving leakage bar.
- **Per-word camera/gain to fix spacing** → camera + adapter
  frozen and hashed; cap 24 px stands.
- **Pick easier sections / pool / double-count hello** →
  same section ids, per-word joint bars, alias zero credit.
- **Dilute again via soft weights** → M9 dominant-weight bar;
  **rigid-snap to fix amount** → R3 blend + R5 stretch/tear.
- **Claim Blender / likeness / acting from a render** → §2
  scope bounds, §9 claim bounds; eye can cap, never rescue.

## 9. Caps, stop rules, honest bounds

- Max **2 build iterations** on this practise material, then
  stop, culprit section named, shrink/stop recommendation.
  No tuning-to-pass loop on burned sections; no reseeding.
- Protocol, scene JSON, action, camera, and section hashes
  recorded before the judged run (untracked files included).
- PASS = PASS-practise-3D only: traditional 3D mesh+armature+
  skinning+perspective render exists and hello/walk/bow move
  within bars on burned sections. It does **not** establish:
  likeness (UNKNOWN; Track A has no identity), acting,
  fresh/generalised movement, dance/sit, Step 7, Blender
  compatibility, or that internal 3D satisfies forever-2D
  beyond owner's §0 ruling.
- **Owner eye UNJUDGED** — final for acting/melt/look, can
  cap verdict further, never rescue a failed bar. Show him
  the actual video (front + orbit turntable) labelled
  generic/no-identity, numbers second.
- Licences as Step 6: CMU conditional (derived video local/
  gitignored, never redistributed), 100STYLE CC BY 4.0.
  Generic geometry authored here: no third-party model
  downloaded without licence recorded in scene manifest.
- Known honest limits of the small renderer: LBS candy-wrapper
  twist collapse, no cloth/hair, flat shading, triangle count
  caps smoothness — reported, not hidden; they bound look,
  they do not excuse failed M/R/movement bars.
