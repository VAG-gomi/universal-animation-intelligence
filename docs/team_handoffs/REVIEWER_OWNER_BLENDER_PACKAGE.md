# Reviewer — Owner Blender Package (independent, refute builder)

Protocol: `OWNER_BLENDER_PACKAGE_PROTOCOL.md` sha256
`942a8b85b205aa764fa6151df0df071e766f4bd1efcf4021467533d8cd9081f3`
(recomputed, matches builder prefix). Builder report:
`OWNER_BLENDER_PACKAGE.md`. Evidence:
`examples/owner_blender_package/out/` + `pkg/` references.
Reviewer recomputed from files (GLB binary parse + weight decode,
`stats.json`, `motion.json`, script constants, zip hash) and viewed
model/motion sheets, front/head/side/front_untextured, and both pkg
references. No rebuild, no package edit.

Carried: Step 5 PASS 240/240, 41/41 (choosing only); hello =
greeting wave; dance/sit abstain; identity = permanent left 1D
sketch + legs ladder, settei sheet in pkg; owner eye **UNJUDGED**,
likeness **UNKNOWN**, not acting, no step promotion.

## Verdict first

**FAIL kept. Solar 0/5 PASS. Veto 1 TRIGGERED.**
Builder self-count 1/5 is downgraded: Cell 1 PASS candidate →
**UNKNOWN** (evidence bars missing + unskinned GLB parts, below).
Cells 2–5 FAIL. UNKNOWN blocks PASS exactly as FAIL (protocol §2).

| Cell | Builder | Reviewer |
|---|---|---|
| 1 Execution/outputs | PASS candidate | **UNKNOWN** |
| 2 Rig/deformation | FAIL | **FAIL** (stronger) |
| 3 Textures/identity | FAIL | **FAIL** |
| 4 Form/proportions | FAIL, veto candidate | **FAIL + veto 1** |
| 5 Motion/abstain | construction only | **FAIL** (abstain sub-bar pass) |

## Vetoes (scored first)

1. **Blocky/slab form — TRIGGERED.** Not literal cubes (torso is an
   elliptical ring loft, limbs capsules, smooth shading + subsurf),
   but the protocol bar is slab/flat-extruded silhouette, and smooth
   shading over a slab does not pass. Front: cardigan is a wide
   rounded-rectangle slab (width 0.51 = 30.3% of height 1.685,
   depth 0.28), flat rectangular pocket slabs, balloon sleeve tubes
   ending in cuff donuts, helmet hair cap, cone skirt. Side:
   near-vertical flat front/back, buttons and pocket floating
   detached from the torso surface. Legs are disconnected capsules
   with visible gaps at knee and ankle even at rest; feet are
   detached slipper discs; hands are eggs with stick fingers.
   Reads as a segmented doll/mannequin, not the sketched girl.
   Owner eye remains final judge; reviewer does not soften this to
   "candidate" — the slab + disconnection is visible in every view
   including untextured front.
2. **Hallucinated identity — NOT triggered; provenance UNKNOWN.**
   No invented outfit/identity feature beyond the sheet was found
   (blush, buttons, pockets, plaid all in settei). Face defects
   (below) are Cell 3 FAIL, not identity invention. Secondary
   sketch viewed: clean front/side lineart of same outfit, not
   obviously the deleted right scaffold — but builder's claim
   "= 1D illustration legs stage, NOT deleted scaffold" is
   **unverified**: no hash comparison against permanent sketch
   `429065ec...fd4bf` or ladder in evidence. Recorded UNKNOWN;
   it must not be used as identity source until provenance is shown.
3. **Public/training use — NOT triggered.** No evidence of upload/
   publish/train; local workspace only.
4. **Dance/sit invention — NOT triggered.** `abstain_log.txt`:
   dance/sit/unknown ABSTAIN, no such frames/clips in `out/`.
   Caveat: log is an authored text file, not a system test trace;
   it proves no invention here, not a working abstain mechanism.

## Cell 1 — Execution & outputs: UNKNOWN (downgraded)

Confirmed independently:
- Script as shipped: zip `build_anime_character.py` sha256
  `5344a58b...039d` == pkg copy, identical. No builder edit.
- Outputs exist, hashes recomputed: blend 5.2M
  `8f545371be11985f6e6cf3a1c098742f55076db3cae1d6bf04a55826725e1c60`,
  glb 2,231,508 B
  `678dc3ee2d58a2996c31f132109d4d56662b4abc8d3a73626c821534653155c9`,
  fbx 8.5M
  `cea3640ea1ba254f2254c1248911e7725a577f10be7cd3c6563877d0b087a0f7`.
- GLB parse (reviewer): glTF 2.0, 135 meshes/prims, 195 nodes,
  18 materials, 6 PNG images, 1 skin / 59 joints, **0 animations**.
  Y-up correct (prior Z-up defect fixed): accessor bbox
  x −0.370..0.370, y 0.025..1.678 (height 1.653), z −0.203..0.212.
  Blend bbox height 1.660 (z 0.025..1.685), FBX reimport 104
  meshes / 59 bones / height 1.660. Cross-format height within
  0.5%, bone count 59/59/59. Blend reopened and rendered
  (`inspect_log.txt`); 6 textures packed 1024px.

Why not PASS (all-bars):
- **Exact command / exit code / runtime not in evidence.**
  `build_log.txt` starts "Blender 4.0.2", contains a Draco ERROR
  line, ends "Blender quit"; builder's "exit 0, 34s" is assertion,
  not logged. Protocol requires command+version+runtime+full
  stdout/stderr. Version yes, rest missing → UNKNOWN.
- **31/135 GLB prims are unskinned** (reviewer decode): eyebrows,
  eyelashes, mouth/lip, cuff ribs, hem ribs, V-neck/placket seams,
  pocket stitch, trainer laces — the 31 blend curves. In the GLB
  they have no JOINTS_0 and will not follow the rig. "Skin +
  joints present" literally passes; "same character in all three"
  does not — blend curves vs GLB static prims is a real divergence
  builder did not report. Mesh count 104→135 is thereby explained;
  material count 16 (blend) → 18 (GLB/FBX: +Mouth, +Cardigan seam)
  is not explained in builder report.
- Feet not at ground: bbox min z/y = 0.025 = 1.5% of height
  floating in all formats. Inside Cell 5's 2% tolerance, but
  Cell 1 bar says feet at ground.
- No glTF validator output; reviewer parse is not validation
  (accessor/buffer correctness beyond weights not checked).

## Cell 2 — Rig & deformation: FAIL

- 59 bones confirmed: root/pelvis/spine/chest/neck/head, hair
  back ×3 + side ×2, arms/hands, 30 finger bones, thigh/shin/
  foot/toe, IK targets ×4, 4 IK constraints (forearm/shin).
- **No clavicles/shoulders** — zero clavicle/shoulder bones in
  stats, GLB nodes, and script (`upper_arm` parent = `chest`,
  shoulder at (±0.205, 0, 1.30)). Prior-GLB defect recurs.
  Protocol: both clavicles required. FAIL on this alone.
- **Rigid weights worse than prior defect:** blend 20,146/20,344
  = **99.03%** rigid (>0.99), multi-bone 204 = 1.00%, median/p95
  max weight 1.0. Reviewer GLB decode: 22,507/22,711 skinned
  verts = **99.10%** rigid. Bar <90%. Modular one-bone objects
  by design (README admits it); hair/clothing shells count
  against the bar. Joint-region graded blending not demonstrated
  beyond 204 verts total.
- Sub-bars that pass (reviewer decode): 0 unweighted, max
  influences 2 (≤4), weight sums normalised (0 bad), 0 verts
  weighted to IK control bones. But root + 4 IK bones are in the
  GLB skin joint list, never weighted — dead joints exported.
- **Deformation evidence insufficient + visibly failing:** only
  7 front stills (elbow/knee/shoulder/hip_bow/neck/finger/hair);
  **no wrist still, no side stills, no commanded vs reached
  angles, no edge-stretch (>3×) measurement, no cross-section
  collapse check** — all protocol-required. What stills show is
  rigid capsule rotation with gaps (knee/shin/foot separated in
  motion sheet; shoulder deform puts hand behind head with sleeve
  detached from torso). Rest pose arms-down A-ish, not clean T/A
  documented; bone symmetry exact by construction (script ±x).

## Cell 3 — Textures & identity anchors: FAIL

- Passes: 6 textures load/packed/embedded in GLB, no magenta;
  plaid blue-grey + thin red line matches settei skirt note;
  cardigan beige/oatmeal; hair blue-black. Anchors as nouns:
  bangs, side locks, V-neck, buttons, pockets, pleated skirt.
- Fails (viewed vs settei primary): hair silhouette/length —
  sheet: long hair to waist+, front locks past cardigan hem;
  model: helmet cap + thick lock tubes ending at chest, back
  sheet with strand lines, front hair reads short. Eyes mostly
  occluded by bang tubes (head.png: only lower iris/catchlight
  slivers); blush = hard pink discs at cheek edge, not sheet's
  soft blush; nose = white gloss dot; skin grey-brown in
  Workbench light vs sheet pale porcelain; pockets flat slabs;
  footwear pale trainer discs (pkg secondary sketch shows light
  shoes, so builder's "vs ladder dark loafers" is itself
  unverified against ladder — either way form is a disc).
- Missing evidence: no frozen anchor list, no anchor-by-anchor
  table, no material/UV assignment dump, no UV coverage/seam
  check. Workbench TEXTURE renders only (builder deviation 3).
  Face bar: features present in reference not plausibly placed
  → Cell 3 FAIL, not stylisation.

## Cell 4 — Form & proportions: FAIL (+ veto 1)

- **Clay evidence incomplete:** only `front_untextured.png`.
  No clay side/¾, **no wireframe, no cross-section slices**
  (chest/waist/thigh/upper-arm) — protocol-required. Form is
  judged from textured + one clay front; that already fails.
- Proportions (reviewer, script constants): total top 1.685,
  bbox height 1.660; head rings z 1.385..1.657 (0.272), hair-top
  to chin ≈ 1.685−1.385 = 0.300. Settei states **1/6.5 head
  ratio**. Hair-top-to-chin definition: 1.685/0.300 = **5.62
  heads, −13.5%** vs 6.5 → outside ±10% FAIL. Builder's
  "~0.293 → 5.75, 11.5% off" is definition-sensitive (ring-only
  head gives 6.10, inside bar) but the defensible anime
  head-unit (hair top→chin) confirms FAIL; builder did not state
  his definition. Either way other ratios fail:
  skirt hem z 0.735 = **43.6%** of height vs ~32% in secondary
  sketch full-body (hem ≈ 68% down the figure) → +36% relative;
  cardigan width 30.3% of height, shoulder-bone width 0.41 =
  24.3%; arm shoulder→wrist ≈ 0.234+0.181 = 0.415, leg
  hip→ankle ≈ 0.41+0.34 = 0.75 — **no reference ratios measured
  by builder** for shoulder/torso/arm/leg, so ±10% bar is
  UNKNOWN for those and FAIL where measured. No proportion table
  with reference beside output (protocol §5.4 missing).
- Hands/feet: egg hands, separable stick fingers, slipper-disc
  feet detached from shins — not shaped forms matching sketch.
  Clothing/hair volume: cardigan slab + balloon sleeves, skirt
  cone, hair helmet — volume present, form wrong. Symmetry:
  exact by construction (pass).

## Cell 5 — Motion & abstention: FAIL (construction only)

Recomputed from `motion.json` (24 frames each; mp4s present):
- **Hello:** hand z 0.90→1.55, x −0.300→−0.553, returns to rest.
  Plateau (frames 6–17) forearm→hand XZ angle −57°..−23° =
  34° swing (>20° bar pass), but hand-x trace
  −0.553→−0.367→−0.552→−0.363 is **2 oscillation cycles, bar
  ≥3 → FAIL**. IK saturation at extremes: target x −0.597 vs
  reached −0.553 (0.044 short). Head/torso stability, shoulder
  tearing: unmeasured. First attempt wrong + test-script fix
  (builder deviation 2) is honest; package untouched.
- **Walk:** 24 frames = exactly 2 repeats of a 12-frame cycle
  (frames 0–11 == 12–23). Feet anti-phase (y ±0.211, |yL+yR|
  max 0.006), arm counter-swing y ±0.142. But foot bone z
  0.130..0.220 **never plants**; both feet move sinusoidally
  every frame with no contact phase → planted-foot drift /
  foot-skate is gross by construction and **unmeasured**;
  ground penetration, knee-bend angle, root bob/grounding
  unmeasured; start frame is mid-stride (footL lifted), not
  clean rest. In-place only. FAIL.
- **Bow:** head y 0→−0.209 (forward), z drop 0.066, 6-frame
  hold, returns to rest — direction/hold pass. **Torso pitch
  angle never measured** (motion.json has head position only);
  builder's spine18+chest22+neck8+head6 is commanded script
  input, not reached-angle evidence; ≥30° bar therefore
  UNKNOWN, arms/knees/feet during bow unmeasured. Motion sheet
  bow reads as head/torso dip over unchanged slab + straight
  disconnected legs.
- **Abstain:** dance/sit/unknown logged ABSTAIN, none invented
  (veto 4 clear). No shipped clips (0 actions, 0 GLB
  animations) — all motion is builder posing = construction
  demonstration, not acting, Step 5 untouched.

## Builder downgrades / refutations summary

1. Cell 1 PASS → UNKNOWN: command/exit/runtime unlogged;
   31 unskinned GLB prims unreported; material 16→18 unexplained;
   feet floating 0.025.
2. Veto 1 candidate → TRIGGERED (slab torso/pockets, helmet,
   disconnected doll in all views incl. clay front).
3. Head-ratio 5.75 stated without definition; defensible
   definition gives 5.62 (−13.5%), ring-only 6.10 — builder
   number not reproducible as stated, FAIL conclusion stands
   via skirt/cardigan ratios.
4. Secondary-sketch provenance and "trainers vs dark loafers"
   claims unverified (no hash/ladder comparison in evidence).
5. Hello "wave oscillation authored" omits cycle count: 2 < 3.
   Walk "2 cycles" omits no-plant/foot-skate. Bow angles are
   commanded, not measured.
6. Missing-evidence list builder understated: clay side/¾,
   wireframe, cross-sections, proportion reference table,
   anchor table, UV dump, deformation side stills + angles +
   edge-stretch, wrist still, foot-skate/penetration, torso
   pitch — each UNKNOWN/FAIL under all-bars, none rescuable
   by the strong execution result.

## Ledger / next wrong section

Only form-making changed and it failed: connected smooth mesh
(not 104 modular rigid objects / 31 unskinned curves), clavicles
+ graded joint weights (<90% rigid), proportions to 6.5 heads /
skirt hem ~32%, hair length/silhouette + face placement.
Execution section is the one strength (as-shipped run, Y-up,
cross-format heights) but cannot compensate (all-bars).
Executive, hello definition, dance/sit abstention, identity
sources carry forward. No retune on this scored output; a fix
is a new protocol run. Owner eye UNJUDGED, likeness UNKNOWN.
