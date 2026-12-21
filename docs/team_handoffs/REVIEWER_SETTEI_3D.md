# Reviewer — Settei → 3D Template (independent)

Plain card:
> FAIL vs frozen protocol — agree with builder's bottom line,
> disagree with several builder numbers. Real progress over reel
> (8 components, 2.0% rigid, clips in GLB, hello wave genuine),
> but face squeezed, hello sleeve-wing tear, bow/walk deformation
> stretch, silhouette/depth/hem bars fail or unmeasured, plaid
> true only in texture (render reads chevron), playback is
> builder's own loader not independent. Cap 2 iterations reached.
> Likeness owner-eye UNJUDGED; sketch approved ≠ model approved.
> Not acting, no Step 7. Legs/shoes INVENTED.

Method: own GLB parser + LBS sampler written for this review
(not builder `playback.py`/`metrics.py`); renders inspected
visually (model_sheet, turntable 8, clip_strips, weights);
embedded textures extracted from GLB. GLB sha256
`3c6ae62f…f96e3b` matches metrics/build_meta; settei sha256
`b7243fcd…8bb3` matches protocol freeze + manifest.

## Recomputed from GLB (builder claim → reviewer)

| Item | Builder | Reviewer | Bar | Verdict |
|---|---|---|---|---|
| Triangles / verts | 46,448 / 23,234 | 46,448 / 23,234 exact | 3k–60k M4 | PASS |
| Components | 8 | 8 exact; sizes 13,164/12,992/7,588/4,460/3,856/3,856/268/264 tris; top-6 = 98.9% | ≤14, ≥90% M1 | PASS count; naming FAIL (below) |
| Rigid verts | 2.0% | 2.006% exact | ≤45% S2 | PASS |
| Multi-bone ≥0.05 | 92.9% | 92.89% exact (≥0.10: 85.3%) | ≥35% S2 | PASS |
| Weight step p95 / max | 0.222 / 2.0 | 0.2220 / 2.000 exact; p99 0.623; 1.16% edges >0.60, 3.71% >0.30 | p95≤0.30, max≤0.60 outside seams ≤2% S3 | p95 PASS, max/seam FAIL (807 edges >0.6, seam edges never identified in GLB) |
| Weight sums/influences | — | sums 1.000000, no neg/NaN, ≤4 infl. | S1 | PASS |
| Bones / clips | 29; hello/walk/bow | 29 joints, hierarchy pelvis→…→head, arms/legs, 3 hair chains ×3, 3 skirt; 3 clips × 2.0 s, 58 channels each (all bones, incl. zero rotations) | ≥21, names, 0.8–4 s R1/R2 | PASS |
| Height / H | 1.681 m, 6.47 H (H=0.260) | 1.6809 m exact; 6.47 H *if* builder H accepted. H derivation unstated; skin crown 1.650, jaw narrows y≈1.34–1.38 ⇒ H≈0.25–0.27, height 6.2–6.7 H | 6.0–7.0 V1 | PASS, H provenance weak |
| Head width | 0.902 H | 0.902 H in y1.42–1.55 skin band exact | 0.70–0.95 V1 | PASS |
| Shoulder / hip width | unreported | joint sep. shoulder 1.31 H, hip 0.69 H; silhouette cardigan at shoulder band 2.41 H, skin hip band 1.17 H | 1.1–1.6 / 0.9–1.4 V1 | UNMEASURED = FAIL; definition (joint vs silhouette) never declared |
| Hair lowest / width / depth | y0.601, w1.426 H, depth 1.091 H (metrics) but **0.92 H in report text** | y0.601 exact (4.16 H below crown); shoulder band w1.478 H, depth 1.111 H | ≥waist, w1.0–1.5, depth≥0.45 V2 | PASS; report-text 0.92 H is wrong vs own metrics |
| Cardigan width | 2.993 H | 2.993 H exact — but that is sleeves+torso total, not torso width | torso ≥1.25× body or ≥1.35 H V5 | Metric does not measure the bar |
| Cardigan hem / cuff | unreported | hem y0.721 vs hip joint 0.90 ⇒ 0.69 H below hip; hand y0.631–0.770, exposed below cuff ≈65% of hand | hem hip±0.3 H; exposed ≤60% V5 | FAIL / marginal FAIL, unreported |
| Skirt hem/waist | 1.426 | band widths 2.412 H hem / 1.776 H top ≈1.36; hem depth/width 0.64 | ≥1.3; depth≥0.55 V7 | PASS approx |
| Side depth/height | unreported | total depth 0.400 m / height = **0.238**; side/front width 0.51 | 0.10–0.22; ≥0.45 V10 | depth FAIL, unreported |
| Silhouette IoU | 0.556 | not recomputed (mask/alignment method undisclosed, "approx") | ≥0.75 V10 | FAIL as reported; method unverifiable |
| Degenerate / manifold | 0 degenerate | 0 exact; boundary edges 0; non-manifold 2/69,670 (0.003%) | M2 | PASS those; **no NORMAL attribute on any primitive** — outward-normal ≥98% unmeasurable, standard-viewer shading unproven |
| Edge stretch p99 | hello 11.7 / walk 3.5 / bow 6.0 | **hello 2.73 / walk 2.32 / bow 2.71** max-over-time (61 samples/clip, own LBS); max single edge 32.9×/16.1×/12.9×; 1.8–3.2% edges >1.45× | p99≤1.45, none >2.0 S5 | FAIL either way; builder p99s **not reproducible** (inflated 1.5–4.3×) |
| Hello | hand 1.76 m, 6 reversals, other 0.833 | wrist_r max y1.762, wrist_l 0.833, 6 x-reversals exact; shoulder y1.28 | R3 hello | PASS semantics; sleeve-wing tear in strip (cardigan side stretches to a fin) = S3/S5 visual corroboration |
| Walk | bob 0.10 H (report) / 0.122 H (metrics) | bob 0.122 H exact; knee flexion 46° both legs; ankle z-swing 0.77 m treadmill | R3 walk | PASS knee/bob; arm counter-swing, phase, foot-skate unmeasured (skate large, declared treadmill) |
| Bow | head drop 0.15 m, foot drift 0.018 | head y1.40→1.25 exact; ankle drift 0.018 exact; **pelvis→chest pitch max 15.4°** (spine/chest local rots 28.6°/27.2° at differing phases) | torso+head pitch ≥25°, hold, overshoot R3 | Pitch as torso-vector FAIL/unproven; hold/overshoot unmeasured. Strip t=1.3 reads deep but sideways-collapsed |
| Plaid | autocorr ~1.0 both axes, red 7.9% | embedded skirt texture *is* true plaid (extracted, viewed); red in texture 9.6% (>8% P2 cap); **render skirt reads chevron/houndstooth** — UV wrap (u −2.97…3.0) + pleats distort plaid to zigzag | P1/P2 in render and/or texture | Texture PASS-ish, D6 appearance FAIL; autocorr≈1.0 is trivial tile-period self-match, not render evidence |
| Face | "small/squeezed", anchors unmeasured | face texture itself has brown eyes/blush/small mouth, but one texture spans whole skin shell (head+torso+hands+legs) ⇒ face squeezed into small band, blush a pink stripe, eyes round not half-lidded, no bangs gaps visible, V-neck a large heart-shaped skin opening | V4/V6/V8/V9 measured in render | FAIL/unmeasured; root cause = UV/texture allocation, not just sculpt |
| Intersections | unmeasured | not recomputed (BVH out of review scope); shells overlap by design, allowlist declared | ≤50 outside allowlist M3 | UNMEASURED = FAIL |
| Controls | freeze/flatten/diagonal + argmax p95=1.0 | argmax control recomputed: rigid 100% (S2 FAIL ✓) but step **p95 = 0.000**, 4.55% edges >0.6 — builder's 1.0 is wrong. C2 shuffle, C4 shuffled weights, C6 generic, C8 fragmented, C9 calibration not run; flatten/diagonal are assertions, not measured FAILs | §10 all behave | FAIL — bars partly uncalibrated |
| Playback | "independent GLB playback z-buffer" | `playback.py` is builder-authored loader + own C rasterizer in `out/`; separate file ≠ independent loader (G1 requires non-builder/standard loader). My LBS corroborates poses/wrist/head/bob exactly, so clips are genuinely in GLB; video 180 frames/6 s/30 fps exists | G1/G2 | GLB-embedded motion PASS; independence claim REFUTED |

## Refutations / overclaims

1. **"Template works as mechanism"** — overstated. Mechanism
   parts that work: topology count, smooth-ish weights (p95),
   rig, clip semantics hello. Parts that do not: deformation
   (stretch max 13–33×, sleeve fin, bow collapse), face/plaid
   appearance, several V-bars. Correct label: PARTIAL mechanism,
   FAIL template.
2. **Builder numbers not all trustworthy**: edge-stretch p99s
   inflated, argmax control p95 wrong (1.0 vs 0.0), hair depth
   0.92 H in text vs 1.09 metrics vs 1.11 reviewer, walk bob
   0.10 vs 0.122. Core counts (tris/components/rigid/weights/
   wrist/head) reproduce exactly — errors are in derived/
   control metrics, exactly where §10 calibration matters.
3. **M1 naming**: manifest names 4 shells; GLB has 8 components
   (skin splits into torso/head, leg L, leg R, hand L, hand R).
   Hands/legs are unnamed components — M1 "every component
   named" FAIL, and D8 INVENTED labelling is on sheet/manifest
   but not per-component.
4. **Manifest-before-build** is self-asserted
   (`declared_before_build: true`, no hash/timestamp in report);
   palette hexes have no sampling evidence from sketch. §3
   provenance unproven (not proven false).
5. **Renders**: turntable/model-sheet/clip-strips/weights exist
   and are labelled; no wireframe/flat topology view, no
   head-unit grid on sheet (manifest promised grid), weight viz
   in hello pose not rest. G3 incomplete. Back view correctly
   hair-covered, no mirrored face; side locks have thickness
   (not planes) but read as straight thick columns to skirt,
   longer than D3 chin–chest.
6. **Hime/bangs/buttons/pockets/rib**: buttons (3) and pockets
   visible, rib cuff band visible — present but unmeasured
   (V6); bangs gaps absent visually (V4 FAIL); locks unmeasured
   (V3). Unmeasured = FAIL per §11, builder correctly kept FAIL.

## Verdict

**FAIL-practise-settei-3d-template (kept).** Culprit sections,
ledger order: (1) face/UV allocation + hair sculpt fidelity,
(2) weight discontinuities at seams (807 edges >0.6, stretch
max ≫2×) despite good p95/rigid, (3) unmeasured anchors/
intersections/controls. Reel defects genuinely improved:
48→8 components, 76.8%→2.0% rigid, p95 0.667→0.222, GLB clips
real. That improvement does not rescue the FAIL.

Ceiling held: likeness UNJUDGED (owner eye on front/3-4/side/
hello-peak/bow-peak still required, can only cap further),
not acting, no Step 7, internal-3D/2D-render only, legs/shoes
INVENTED. Next only if owner rules: new protocol version
targeting face UV/sculpt + seam smoothing + render-measured
anchors; do not retune this protocol's bars.
