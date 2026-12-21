# Reviewer — Sculpt-from-Settei vs SCULPT_SETTEI_PROTOCOL.md

**Verdict: FAIL kept (not PASS, not acting, no Step 7).** Owner eye
UNJUDGED — no metric here substitutes for it, and the eye can only
cap/fail further, never rescue this FAIL. Cap of 2 build iterations
reached per builder summary; stop, culprit named below. A retry is a
new protocol version / owner ruling, bars not retuned to fit.

Short plain card:
> Proportions moved toward the sketch (skirt/cardigan narrower,
> bangs in clumps, tapered locks, plaid in texture, 4 buttons).
> But the mesh is still formula ring-lofts, not a sculpt cage;
> 29 components, no normals, weights soupier than settei_3d,
> stretch max 17–20×, bow pitch only 15°, face smeared small
> under bangs in render, plaid red invisible in render, and the
> builder checker crashes. Not the sketched girl yet. FAIL kept,
> owner eye UNJUDGED.

## Method (refutable)

Independent reviewer parser (own GLB/FK/LBS code, not builder
`playback.py`/`metrics.py`; no pygltflib/trimesh on this machine)
over shipped `examples/sculpt_settei/out/sculpt_template.glb`
sha256 `9206db04…4789` (matches `build_meta.json`), plus builder
renders viewed directly (`model_sheet.png`, `clip_strips.png`),
`sculpt.py`, `manifest.json` (sha256 `4f617ca6…e8`), researcher
handoff `RESEARCHER_SCULPT.md`. H recomputed from head primitive:
crown y1.670 − chin y1.395 = **H = 0.275** (no landmark vertices
declared in manifest — §5 provenance defect, value itself sane).
Stretch sampled 41 frames/clip; semantics 201 samples/clip.

## Per-bar recomputation

### §2–§3 Same character / declarations — FAIL
Manifest is 8 anchors + 6 numbers. Missing, all required §3:
palette hexes/sample points, camera, clip fps/durations, named
component list with invented flags, intersection allowlist, seam
bands, loop sets, landmark vertices, sculpt provenance/licences,
idle-frame hashes (only settei + working_01–05 hashed; those 6
hashes verified correct), manifest-before-build evidence.
SC1 source map present in miniature; D9 props correctly absent;
legs/shoes/skirt-length labelled INVENTED in sheet + meta. That
part is honest. Everything undeclared is measured strict.

### §4 Sculpt method — FAIL by construction
`sculpt.py` final topology is `loft()` elliptical ring sections
(densified by linear interpolation), `tube()` rings, `ribbon()`
4-vertex strands — formula-generated lathe/ring mesh, the exact
topology §4 forbids as final, however authored the section radii
are. No cage source file, no named loops (eye/mouth/joints), no
quad-cage evidence. It also `exec`s slices of the old SDF
`build.py`, and the GLB generator string still reads
`settei_3d build.py (SDF surface nets)`. Honest label in manifest
("code-authored sculpt cage lofts") is contradicted by the code:
these are lofts, not a cage. SCULPT3: dedicated 512² face texture
exists, but face spans u 0.02–0.98 of head width ≈491 px effective
(<512 bar) and builder playback samples texture **per-vertex only**,
so the island is smeared away in every render (see F4).

### §5 Face — FAIL
- F1: total height 6.07 H ✓ (6.0–6.9); cheek width 0.79 H ✓;
  jaw 0.70 H ✗ (>0.62), chin band 0.54 H ✗ (≤0.30) — blunt loft
  chin, no taper to a small chin.
- F2/F8: 6 bang clumps with real gaps ✓ geometrically, but tips
  0.455–0.564 H below crown (median ≈0.51, bar ≤0.50), tip range
  0.109 H ✗ (>0.10), and tips overlap the eye top (≈0.50 H):
  bangs-to-eye gap ≈0/negative, bar 0.04–0.16. In render the
  fringe sits on the eyes. (Researcher-vs-protocol conflict: see
  Refutations — protocol governs, FAIL stands.)
- F3/F4: eye centres 0.545 H ✓ low; mapped visible eye ≈0.150 H
  wide (bar floor) × 0.139 H high ✗ (>0.13), ratio ≈1.08 ✗
  (1.4–2.4) — round, not half-lidded, in texture geometry; iris
  only 0.098 H wide. In render, per-vertex sampling reduces eyes
  to smudges under bangs; no ≥1024 px head close-up exists to
  judge ≥40 px eyes. Unmeasured-in-render = FAIL.
- F5: nose/blush-bridge ≈0.68 H, mouth ≈0.79 H — inside bands in
  texture mapping, not legible in render.
- F6: blush painted as two cheeks + bridge in texture ✓ structure,
  but render shows a pink band across a tiny face; ΔE/area/ratio
  unmeasured by builder = FAIL.
- F7: head is an elliptical loft — no nose protrusion geometry,
  flat profile in side sheet. FAIL.
- F9: palette ΔE unmeasured; render hair median ≈(33,31,37)
  near-black ✓ direction, sheen fraction unmeasured.

### §5 Hair — FAIL (with genuine progress)
HA1 length 3.78 H ✓, shoulder width 1.19 H ✓ band, depth ✓;
front outer width at cheek 1.15 H — inside protocol band but
still +22% vs researcher-measured 0.94 H (helmet read persists,
flat rectangular crown in front sheet). HA2 locks genuinely
tapered (root 0.19 H → tip 0.04 H, ratio 0.22 ✓, thickness
0.18 H ✓) but tip ends 1.85 H below crown ✗ (protocol chin–chest
1.0–1.55; researcher measured 1.98 — conflict below). HA3: 5 back
tips exist but all end at identical y0.63, tip range 0.00 H ✗
(≥0.15); back mass tip/shoulder width ≈0.89 ✗ (≤0.65) — curtain
slab with notches, visible in back sheet. HA4 crown thickness
0.055 H ✓, silhouette kink unmeasured.

### §5 Body — FAIL
B1 cardigan torso 1.35 H ✓, hem 0.22 H from hip joint ✓, 4 buttons
✓ count (researcher lock), but V-neck invisible in front render
(texture triangle ≈0.58 H deep exists; UV + per-vertex sampling
kill it — buttons run to the neck), pockets/rib indistinct in
render, hand exposed ≈83% of hand length below cuff ✗ (≤60%).
B2 skirt hem/waist 1.26 ✗ (≥1.3), width 1.54 H (vs settei_3d
2.38, researcher 1.37 — real progress). B3 plaid: texture red
3.75% and true plaid ✓, **render red 0.0%** in front skirt region
✗ (0.5–8%) — thin red lines destroyed by per-vertex sampling;
autocorrelation/angle in render unmeasured. Texture evidence
again ≠ render evidence, the settei_3d defect repeated.
B4 silhouette IoU / per-region IoU unmeasured = FAIL;
depth/height 0.189 ✓ (settei_3d 0.238).

### §6 Topology — FAIL, regressed
**29 connected components** (bar ≤14; settei_3d had 8), largest 6
hold only 58% of triangles (bar ≥90%), manifest names none of
them. 24,900 tris ✓ range, degenerate 0 ✓, non-manifold 0 ✓,
boundary edges 1.40% on undeclared open shells. **NORMAL absent
on every primitive** — settei_3d defect repeated verbatim.
29 duplicate materials/images embedded (same hair/cardigan/skin
textures re-embedded per part). Intersections unmeasured, no
allowlist (76/406 primitive AABB pairs overlap — indicator only,
not a triangle count). Edge p95/p5 = 5.75 ✓, micro-edges 0 ✓,
but max edge 0.77 H ✗ (>0.6 curved-region bar).

### §7 Weights/deformation — FAIL, regressed
Rigid 0.0%, multi-bone 100% — overshot into soup: median max
weight 0.43 (S4 core ≥0.6 ✗), weight-step p95 **0.381** ✗
(≤0.30; settei_3d 0.222), max 1.76, **535 edges >0.60** with no
identified seam bands. Stretch worst p99 / max edge: hello
2.75 / 17.4×, walk 1.83 / 5.1×, bow **3.87 / 19.8×** (bars
1.45 / 2.0) — bow worse than settei_3d p99 2.71. Visible
consequences in clip strips: hello skirt/sleeve fin, bow torso
collapse/twist. Volume/probe/fin-area bars unmeasured.

### §8 Rig/clips — PARTIAL mechanics, bow FAIL
29 bones, clips exactly hello/walk/bow, 2.0 s each ✓.
Hello: wrist y1.76 above shoulder, other arm low, 6 wave
reversals ✓. Walk: knee flexion 45.9° both legs, arm/leg
counter-swing correlation −0.99, bob 0.116 H ✓ semantics
(stretch still fails §7). **Bow: pelvis→chest pitch max 15.4°**
✗ (≥25° frozen definition), foot drift 0.065 H ✗ (≤0.03) —
it looks like a bow in strips because spine/head fold, which
the protocol explicitly does not count. Ease/pops/hair-lag/
loop-closure unmeasured.

### §9 Playback/renders — FAIL
Playback is builder's own `playback.py` (zero proof credit, G1);
no independent-loader evidence. Z-buffer rasterizer is real ✓,
turntable 8 ✓, clip strips ✓, weight views ✓, but: no head
close-ups ≥1024 px, model sheet has no head-unit grid, no
wireframe/topology view, per-vertex texture sampling invalidates
face/plaid/V-neck render evidence, determinism/rebuild hash
unproven (iteration-1 artifact/hash not shipped, so "iteration 2
improved" is unverifiable from outputs).

### §10 Controls — not run by builder = FAIL for their bars
Builder `metrics.py` is a stale settei_3d copy and **crashes**
(prim indices wrong: prim1=neck read as hair, prim3=hand read as
skirt; hashes nonexistent `settei_template.glb`; no metrics.json
shipped). It hardcodes `control_rigid_argmax_step_p95 = 1.0` —
the exact measurer error §10/C3 froze against. Reviewer-ran:
C3 argmax rigid 100%, step p95 = 2.000 (8.3% edges cross bones);
C4 shuffled step p95 = 2.000 — both FAIL as required, bars
calibrated. C10 is the model itself (29 > 14). C1/C2/C5–C9/C11
not run by anyone = unmeasured = cap stands.

## Refutations

1. **Builder summary** (`SCULPT_SETTEI.md`): "sculpt cage",
   "plaid readable", "proportions/cardigan/skirt/back hair
   closer" — closer is true for skirt/cardigan widths; "cage"
   and render-plaid are refuted above (ring lofts; render red
   0.0%, chevron gone but red/rib/V gone too). Its own FAIL
   admission ("face still small, bangs cover eyes") is correct
   and, per §11, caps the verdict regardless of mechanics.
2. **Researcher handoff vs protocol conflict (owner ruling
   needed, not builder's to resolve):** researcher measured
   bangs depth 0.51–0.62 H and hime tips ≈1.98 H, cardigan
   total 2.02 H incl. sleeves, hair cheek 0.94 H. Protocol bars
   demand bangs ≤0.50 H, lock tips 1.0–1.55 H, hair cheek
   0.95–1.30 H. Builder followed researcher on bangs/locks and
   therefore fails protocol; following protocol would fail the
   measured sketch. One of the two documents mis-measures the
   canon — this must be ruled before any rebuild, else the next
   build fails by construction on F2/HA2 either way.
3. **"Not reel procedural"**: refuted — same parametric-ring
   family, new section radii. The wrong section was renamed,
   not replaced.
4. Progress that must not regress next time: skirt 2.38→1.54 H,
   cardigan hem at hip, depth/height 0.238→0.189, tapered locks,
   bang clumps/gaps, 4 buttons, plaid texture, hello/walk
   semantics, INVENTED labelling, props absent. Regressions to
   restore: components 8→29, step p95 0.222→0.381, bow stretch.

## Ledger / culprit

Kept: Step-5 executive PASS 240/240 (choosing only), hello =
greeting wave, abstain, approved settei, researcher anchor table
(subject to conflict #2). Wrong section, traced: **sculpt
representation + render sampling** — ring-loft sections cannot
carry chin taper/nose/strand form, per-vertex texture sampling
destroys the face island/plaid/V-neck the texture work earned,
and distance-field weights over 29 disconnected shells soup the
deformation. Not executive, not design, not clip semantics
(hello/walk pass; bow pitch is a rig-definition miss inside the
same section).

## Next (owner ruling required; nothing here authorizes a build)

1. Rule researcher-vs-protocol canon conflict (bangs depth,
   lock length) from the sketch.
2. If rebuild ruled: true authored cage/retopo (or honestly
   re-scoped method in a new protocol), ≤14 named components,
   NORMALs, per-fragment texture sampling in playback, head
   close-ups, seam bands declared, controls run — then owner
   eye on head front / 3-4 / side / full front / hello peak /
   bow peak, small capped set, stop final. Eye UNJUDGED until
   then; likeness, acting, Step 7 not claimed.
