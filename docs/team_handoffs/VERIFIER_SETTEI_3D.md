# Verifier handoff — Settei → 3D Template (protocol frozen, no build/score)

**Frozen:** `docs/SETTEI_3D_PROTOCOL.md` (2026-12-20), before builder.
This handoff builds nothing and scores nothing. Protocol text governs;
this is the verifier's reading of it.

## Short card
Owner approved the settei sketch design and wants the sketch turned
into a working 3D model template. Only the design→model section is
fixed. I will recompute every bar independently from the shipped GLB
+ z-buffer renders; builder checker alone = demo, capped PARTIAL.
Owner eye on the model stays UNJUDGED; no metric substitutes.

## Ledger (trace wrong section, never zero)
Kept: Step-5 executive PASS 240/240 (choosing only), packets,
hello = greeting wave, abstain dance/sit/no-plan, rig/skinning
knowledge, approved settei (`examples/design_sketch/settei_sketch.webp`,
sha256 `b7243fcdf6030b709af011dad9326f84887f1cdd000cb578ef2d076c4e608bb3`
at freeze; builder re-hashes in manifest).
Prior reel FAIL carried whole, independent numbers govern over the
builder summary: 48 components, 76.8% rigid verts, weight-step
p95 0.667, 3,228 intersecting tri pairs, likeness anchors unmeasured,
painter render not z-buffer, GLB playback not proven to be the reel,
side hair as plane. A PASS here does not erase that FAIL.

## Approved canon I will measure against (protocol §2)
Waist+ black hair, blue sheen, bangs with gaps, hime locks with
thickness; brown half-lidded eyes, blush cheeks+nose; oversized
beige V-cardigan, ribbed bands, dark buttons, patch pockets, sleeves
covering part of hands; true blue-grey plaid + thin red lines;
≈6–7 head-units. Legs/shoes UNKNOWN → INVENTED, labelled, no
likeness credit. Headphones/laptop are props, absent from template.

## Bars frozen (summary — protocol governs)
- **Volumes V1–V10:** proportions in head-units; hair depth/length,
  hime-lock thickness ≥0.10H (plane = FAIL), ≥3 bangs gaps, cardigan
  bulk/sleeve/hand coverage, buttons/pockets/V-neck/ribbing measured
  in render, skirt flare+depth, face anchors + palette ΔE00 ≤12
  (sheen ≤16) **measured, unmeasured = FAIL**, front silhouette
  IoU ≥0.75 vs settei mask, side/back anti-front-shell bars.
- **Topology M1–M5:** ≤14 named components (reel 48), ≥90% tris in
  top 6, no unnamed/debris shells; degenerate tris 0, non-manifold
  ≤1%; intersections outside pre-declared named-shell allowlist
  ≤50 pairs and ≤0.5% tris (reel 3,228), allowlisted penetration
  ≤0.05H and never through-and-out; 3k–60k tris; GLB self-contained.
- **Weights S1–S5:** normalised ≤4 influences; rigid verts ≤45%
  (reel 76.8%), multi-bone ≥35%; edge weight-step p95 ≤0.30
  (reel 0.667), seams pre-declared ≤2% edges; joint bands ≥50%
  blended with dominant core; stretch p99 ≤1.45×, no detachment,
  analytic LBS matches playback ≤1e-3H.
- **Plaid P1–P3:** periodicity both axes (diagonal stripes FAIL),
  blue-grey/light/red present in measured proportions.
- **Rig/clips R1–R4:** ≥21 bones, full chains + ≥2 hair chains;
  GLB clips named `hello`/`walk`/`bow`, semantics per word never
  pooled (wave ≥3 reversals; walk knees/counter-swing/bob; bow
  ≥25° + hold + planted feet); easing, no pops, loop/settle,
  hair follow-through lag. Keyframe provenance declared; no
  recorded-section credit for hand/procedural clips.
- **Playback/render G1–G4:** independent (non-builder) glTF loader
  plays the GLB; any reel must frame-match that playback or FAIL;
  perspective **z-buffer** renders with occlusion probes (painter
  = zero proof credit); 8-azimuth turntable, model sheet, clip
  strips, topology + weight views; determinism/hashes.
- **Controls C1–C9 must FAIL:** freeze, wrong-word, rigid-snap,
  shuffled weights, flattened, generic-character swap, diagonal
  skirt, fragmented shells, plus measurer calibration 0.95–1.05×.
  A control passing caps verdict at PARTIAL with the bar named.

## Builder obligations before starting
Manifest declared + hashed before modelling: settei hash, palette
hexes sampled from sketch, camera, clip durations/fps, named-shell
list, intersection allowlist, weight-seam edges, invented surfaces,
tool chain/licences. Declared after seeing numbers = new protocol.
Max 2 build iterations, then stop with culprit section named.

## Ceiling
Best verdict: **PASS-practise-settei-3d-template** — sketch works as
a 3D template (volumes/topology/weights/rig/playback). Not likeness
(owner eye UNJUDGED, can cap/fail, never rescue), not acting, no
Step 7, no publish/finished-character claim without owner ruling.
Report: plain card, per-bar verdicts, raw JSON, GLB/render paths +
hashes, controls, invented list, small capped eye-judging set
(front/3-4/side/hello-peak/bow-peak), stop final.
