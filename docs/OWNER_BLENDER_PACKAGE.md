# Owner Blender package — builder report

Protocol frozen first: `OWNER_BLENDER_PACKAGE_PROTOCOL.md`
(sha256 942a8b85...f3). Ledger: Step 5 PASS / hello=greeting wave /
dance-sit abstain / permanent left sketch + ladder carried; only
form-making section tested, never zero. Owner eye UNJUDGED,
likeness UNKNOWN, not acting.

Source zip `anime_cardigan_blender_ready_package_1_rg0f.zip`
515K sha256 b79a92ef...31. Contents: generator 518 lines,
6 textures 1024px, primary settei sheet, secondary sketch
(= 1D illustration legs stage, NOT deleted right scaffold).

## Deviations led first
1. Package run as shipped, no code edits: `blender --background
   --python build_anime_character.py`, Blender 4.0.2, exit 0, 34s.
2. Motion test first attempt wrong (IK location local, bow sign
   backward); test script fixed, package untouched, re-rendered.
   Hello hand z then 0.90→1.55, bow head y 0→-0.209 (forward).
3. Renders Workbench TEXTURE (not Eevee/toon); clay = single-colour
   workbench front only, no wireframe/cross-sections.
4. No shipped animations (0 actions, GLB 0 animations); hello/
   walk/bow authored by posing rig = construction demonstration.
5. Deformation stills front only; no edge-stretch measurement.

## Cell 1 execution/outputs — builder: PASS candidate
- blend 5.2M sha 8f545371..., glb 2.2M sha 678dc3ee...,
  fbx 8.5M sha cea3640e..., build_report all PASS structural.
- Blend reopens; 104 meshes, 31 curves, 1 armature, 59 bones,
  20,344 verts, 20,257 polys, bbox height 1.660 (z 0.025-1.685).
- GLB parses: 135 meshes, 195 nodes, 1 skin 59 joints, 18 mats,
  6 images, 0 animations, Y-up height 1.653, feet y=0.025.
  Prior Z-up defect FIXED.
- FBX reimports fresh: 104 meshes, 59 bones, 18 mats, same bbox.

## Cell 2 rig/deformation — builder: FAIL
- 59 bones: root/pelvis/spine/chest/neck/head, hair back x3 +
  side x2, arms/hands, 30 finger bones, legs/feet/toes, IK x4
  targets. **No clavicle/shoulder bones** (upper_arm→chest).
- Weights: 0 unweighted, but rigid >0.99 = 20,146/20,344 =
  **99.03%**, multi-bone 1.00%, median max 1.0. Worse than prior
  GLB 98.5%; bar <90% FAIL. Modular one-bone objects by design.
- IK works: hello target reached hand z 1.55; walk feet y ±0.211.
  Deformation = rigid capsule rotation, visible gaps at knees/
  ankles/wrists even at rest (disconnected segment meshes).

## Cell 3 textures/identity — builder: FAIL
- 6 textures packed in blend, 6 images in GLB, plaid reads
  blue-grey + thin red, cardigan beige, hair blue-black.
- Anchors present as nouns: bangs, side locks, blush discs,
  buttons (5), pockets, V-neck, pleated plaid skirt.
- Mismatch: eyes mostly covered by bang tubes, blush = pink
  discs at cheeks edge, nose = white dot, hair helmet cap +
  thick lock tubes, back hair sheet with strand lines, pockets
  flat rectangles, pale trainers vs ladder dark loafers,
  skin grey-brown in workbench light.

## Cell 4 form/proportions — builder: FAIL, veto candidate
- Height 1.685, head ~0.293 → **5.75 heads**, reference 6.5
  (11.5% off, bar ±10% FAIL). Skirt hem 0.735 = 43.6% height
  vs ladder ~32%. Cardigan width 0.51 = 30% height, slab torso.
- Form: disconnected capsules (thigh/shin/foot gaps), balloon
  sleeve tubes + cuff donuts, helmet hair, flat pocket slabs.
  Reads blocky/slab + doll, not sketched girl. Veto 1 candidate
  for reviewer/owner eye.

## Cell 5 motion/abstain — builder: construction only
- Hello: hand z 0.90→1.55, x -0.30→-0.55, wave oscillation
  authored, return rest. Walk: 2 cycles, feet y ±0.211 anti-phase,
  z lift to 0.22, arm counter-swing targets. Bow: spine18+
  chest22+neck8+head6, head forward 0.209, drop 0.066, return.
- Dance/sit/unknown: ABSTAIN logged, no motion generated.
- Foot skate/penetration not measured; in-place only.

Builder solar self-count: Cell1 only = **1/5 UNKNOWN**,
blocky veto candidate. Next wrong section: form-making
(connected smooth mesh, proportions 6.5, face/hair) +
clavicles + smooth weights. Executive/packets untouched.
