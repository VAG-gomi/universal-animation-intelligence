# Reviewer (independent, refutation-first) — Reel-Character Avatar

**Verdict: FAIL kept** vs frozen `REEL_CHARACTER_PROTOCOL.md`.
Not PARTIAL-as-pass: protocol §6 is joint (L+S+animator, per
word), §1.3 says no declared reference → likeness NOT
ESTABLISHED and joint verdict cannot pass, §2 painter render =
render-proof FAIL. Builder's own FAIL admission in
`REEL_CHARACTER.md` stands; several builder claims downgrade
further below. Likeness **UNKNOWN**, owner eye **UNJUDGED**,
not acting, no Step 7. No building/retune done.

Method: parsed `out/avatar_skinned.glb` directly (sha256
`788e92e4…540bd`), recomputed FK+LBS at 61 samples/clip
(30 fps), weights/components/edges from accessors, viewed
model/pose/silhouette sheets + reel frames f0000/f0030/f0059/
f0075/f0150. Builder code read only to explain metric/render
provenance, never as proof.

## What survives refutation (credit, bounded)

- 1 skin, JOINTS_0+WEIGHTS_0 on all 4,925 verts, 8,880 tris,
  21-joint hierarchy pelvis→…→head/arms/legs + hair/skirt
  chains (≥15, §2 shape met). IBMs exactly match rest joint
  positions. Weights sum 1.000000, ≤2 influences, no
  negative/NaN (S1/S2 pass).
- Bbox 0.733×1.680×0.383 m; depth/H 0.228 ≥0.18, side/front
  0.523 in 0.35–0.85 (L10 geometry part only).
- Clips hello/walk/bow present, 42 channels each, 2.0 s each;
  walk = 2 cycles. Hello: anticipation −7.7° shoulder before
  raise to 128°, arc deviation/chord 0.377, elbow wave 3
  direction reversals, amplitude varied. Walk: hips opposite
  phase (corr −1.0, 75.6° p-p), knees ≤45°, arm counter-swing
  47.7° p-p anti-phase to same-side leg, root bob 0.035 m
  (0.021 H). Bow: spine+chest pitch 35.7° (54.6° incl.
  neck/head), anticipation ≈−6° total, hold at peak keys
  15–21. Front face non-blank; back shows no face (L9
  direction only, unmeasured in px).
- Path magnitudes roughly reproduce: reviewer dominant-centroid
  hello wrist 3.31 m, walk ankle 3.63 m, bow head 0.71 m vs
  builder 3.27/3.61/0.71 m. Paths are excursion, not animator
  proof.

## Refutations / downgrades

### Likeness — NOT ESTABLISHED, attribute checklist ≠ anchors
- No manifest, no declared/hashed reference set, no camera/
  allowlist/invented-surface list in the artifact directory.
  L1–L8 (proportions, ΔE00, plaid periodicity, silhouette
  IoU ≥0.80, palette) are therefore **unmeasured**, not
  passed. "Her anchors" downgrades to: generic attributes
  present (bangs, long black hair to y≈0.72, brown-eye
  geometry, blush, beige cardigan, striped skirt).
- Visual counterexamples: side view hair-back is a ~0.01 m
  thick plane (z −0.12…−0.11) reading as a thin line; bangs/
  hair-cap are boxy slabs; eye/iris/pupil/blush are separate
  protruding ellipsoid components visible sticking out in
  profile; cardigan is a boxy tube, V-neck not readable in
  front render, pockets render as jagged triangles; skirt
  pattern reads diagonal stripes, not measured plaid;
  silhouette hands are visibly detached from sleeves.
  Side/back/legs/shoes invented (builder admits) with no
  provenance fraction. Any "recognisable as her" claim FAILs;
  silhouette is generic long-hair + skirt.

### Skin/deformation — S4/S5/S6 FAIL, "smooth, no rigid parts" false
- Mesh is **48 connected components** (face features, ears,
  buttons, pockets, hair panels, hands, 8 separate fingers,
  shoes…), 882 boundary edges, 608 zero-length edges,
  duplicate-position pole verts. No declared parts/gap probe
  → S5 FAIL as written. One GLB mesh ≠ one connected mesh.
- 76.8% of verts have max weight >0.99 (builder's own
  `max_weight_frac_rigid`); only 22.1% multi-bone >0.05.
  Neighbour weight-vector L1 step **p95 0.667 > 0.35 bar**
  (p99 1.10, max 2.0) → S4 FAIL. Chest bone has **zero**
  dominant verts (max weight 0.442, 28 verts >0.05); elbow
  max 0.75, knee max 0.55, skirt max 0.65 — core/dilution
  picture is mixed, bands were never pre-declared so S3 is
  NOT ESTABLISHED (reviewer spatial bands: hip/waist ≈0%
  blended at r≤0.08 m, against the claim).
- Interpenetration: reviewer triangle test at rest found
  **3,228 cross-component intersecting triangle pairs**
  (head×hair-cap 174, torso×skirt 128, hair×sleeve 86+84,
  eye×iris 82+82, …), no pre-declared allowlist, no depth
  report → S6 FAIL. Some layering is intentional design, but
  protocol required declaring it before build; undeclared =
  fail, and hair/cardigan/skirt jagged poke-through is
  visible in every sheet.
- No NORMAL attribute, no material — standard-viewer/Blender
  appearance NOT ESTABLISHED (vertex colour only).

### Animator — formula tracks, several bars fail
- GLB clips are 31 keys over 2.0 s (15 fps sampling, LINEAR
  interpolation), while the reel video is builder-side
  smoothstep deform at 30 fps, **not GLB playback**. Reel
  therefore does not prove the artifact's animation renders
  as shown. Renderer is orthographic painter's algorithm
  (z-buffer variable allocated, unused), yaw differs sheet
  (0/90/180) vs pose (−18°) vs video (−14°), hello hand
  crops out of frame top — §2 render proof FAIL (builder
  admits painter; orthographic + unfrozen camera add to it).
- **Hello T3 FAIL**: ends at shoulder 10°, wrist joint drift
  start→end **0.089 m** (centroid 0.097 m) vs ≤0.01 H =
  0.017 m; end key step 14.9° = 39% of peak speed vs ≤25%.
  The old 0.040 m drift ledger is worse here, not fixed.
  Hair/skirt "lag" is ≤4.9°/1.5° starting mid-wave.
- **Walk foot-plant FAIL**: root travel 0 (treadmill) while
  low-foot horizontal speed averages 2.6 m/s — skating by
  the protocol's relative bound; stride z ±0.48 m, hip
  75.6° p-p is exaggerated. Head pitch range 6° vs chest
  pitch 0° (chest only yaws) → head-stabilisation bar fails
  literally. Motion is exact sine formulas (hip/shoulder/
  hair/skirt phase-shifted sines), no anticipation onset.
- **Bow F2 weak/twinned**: spine/chest/neck/head/shoulders
  are one scaled curve peaking same key (no head lag);
  skirt synchronous; hair is exactly 0 until after the peak,
  then swings — delayed start, not overlap follow-through
  during the bow. Bow face renders squashed, hair-cap boxy.
- Controls §7: none run. `freeze_hello_path_m: 0.0` is a
  hardcoded constant, not a control. No shuffle/wrong-word/
  linear-ablation/rigid-snap/reference-swap/flattened/
  determinism/measurer-calibration evidence → verdict would
  be void even if bars passed.

### metrics.json — partly irreproducible / mislabelled
- `hair_lowest_y: 0.0` is false for hair: it selects red<0.2
  verts, i.e. shoes/buttons; dark-hair minimum y = 0.717 m.
- Edge stretch is **one pose per clip, edges from every 3rd
  face, 2 of 3 edges** — not every frame. Reviewer all-edge
  61-sample: p99 hello 1.007 / walk 1.018 / bow 1.022
  (builder 1.009/1.020/1.038), max hello **1.235** vs builder
  1.051 (underreported), walk 1.230, bow 1.328. p95 ≤1.35
  still holds; the max/hello claim does not.
- Multi-bone 0.2207 and rigid 0.7679 reproduce exactly —
  and refute "smooth weights, no rigid parts" as phrased.

## Ledger / next

Carried: executive PASS (choosing only), hello=greeting-wave,
abstain, traditional-3D volume. This round genuinely adds a
skinned GLB with hierarchy + clips and directional
hello/walk/bow timing formulas — construction progress, not
protocol proof. Culprits: reference/manifest (absent),
mesh components + interpenetration, weight-gradient
smoothness, hello settle, walk foot-plant, render proof,
controls (absent). Iteration count vs §8 cap (max 2) is for
the owner/parent to rule; reviewer recommends no tuning to
these numbers — any continuation needs reference+manifest
declared first and a z-buffer GLB-playback render, or shrink
the claim to "skinned procedural mannequin with her attribute
colours, likeness UNKNOWN, eye UNJUDGED."
