# Reviewer — Full Avatar Model: FAIL confirmed, model claim downgraded

Independent review of `docs/FULL_AVATAR_MODEL_PROTOCOL.md` (frozen),
`docs/FULL_AVATAR_MODEL.md`, `examples/full_avatar_model/{run.py,
results.json,model.json,layer_masks.npz,layer_sheet.png}`,
`src/uai/newborn/avatar_model.py`. Recomputed from the stored masks,
the reference, and a fresh rebuild of the three rigs/render/measure
path (true arms). No retuning; diagnostic recomputations are labelled
and earn no new verdict. Owner eye UNJUDGED, likeness UNKNOWN.

## Verdict

**FAIL kept for hello, walk, bow — confirmed and wider than reported.**
The builder's headline numbers recompute exactly (below), and the
honest bounds (side/back/depth/below-crop UNKNOWN, dance/sit abstain,
not acting, no Step 7) stand. But the central noun is downgraded:

- What exists is **11 colour-class masks that arithmetically partition
  the foreground, rigidly translated by bone displacements** — not
  yet a layered-volume model of hair/cloth/face in the protocol §3/§4
  sense. Several layers are scattered colour residue across the whole
  canvas (see partition audit), `facial_features` is mostly fringe
  hair, pivots are never used by the render, and there is no rotation
  or deformation around any joint.
- The protocol's own serving definitions (§7) were **not implemented**
  (narrower serving sets in code), stage A and B/A were never computed,
  D ratios are D/B not D/A, and the C stage as measured is a composite
  occupancy field sampled at rest coordinates, not the layer warp
  field. "Walk + bow amount fixed" therefore downgrades to:
  walk D/B spacing 1.002 with tear regression; bow D/B spacing 0.820
  with C/B 0.809 still below the 0.85 bar and tear regression;
  D/A UNKNOWN for all words in this run.
- Model bars (§6) cannot pass as written: shuffled-order control
  FAILs (builder reported this honestly), which alone makes
  `model_ok=False` for every word in the runner's own verdict logic —
  so even a word passing every rig bar would still FAIL. The doc's
  per-word culprits (hello amplitude, walk/bow tear) are real but
  incomplete: the model-bar failure applies to all three.
- Identity law holds in the bounded sense "no generative/painted/
  mirrored/cloned identity found; layer pixels come from the resized
  reference only", but the protocol's 100% provenance / 0 invented
  pixels bar is **asserted (hardcoded literals), not measured**, and
  white-filled holes plus undeclared resampling mean it is not proven
  as written.

2 iterations used, protocol cap reached: stop stands. No PASS-practise
-model for any word.

## Recomputed exactly (builder numbers stand)

- Reference: sha256 `f34170ba…b49` matches protocol, 1600×1600.
  Protocol file hash in results matches the file on disk; protocol
  mtime (13:23 UTC) precedes builder code (13:27) — frozen-before-build
  is consistent with the timestamps.
- Masks: fg = 139,916 px; sum of 11 layer areas = union = fg;
  pairwise overlap = 0 for every pair; unassigned = 0; outside-fg = 0.
  Every layer's area/bbox/centroid/mask_sha256 in `model.json`
  recomputes from `layer_masks.npz`; `model_hash` recomputes.
  Re-running `segment()` on the reference reproduces fg and all 11
  masks bit-exactly (determinism of segmentation: PASS).
- Rig true arms, rebuilt from the same burned sections
  (hello `141_16`@0, walk `Neutral_FW`@15, bow `113_02`@9):
  step-cosine, excursion, spacing, spacing-corr, freeze, foldover,
  area p95, tear p95/p99/max, max_disp, background flow all reproduce
  `results.json` to the printed digit, as do C/B ratios and hole means:

  | word | cos | D/B exc | D/B spc | C/B exc/spc | tear p95 (rig base) | p99 / max | holes mean (max) |
  |---|---|---|---|---|---|---|---|
  | hello | 0.913 | 0.278 | 0.256 | 0.534 / 0.419 | 4.22 (4.77) ✓ | 7.79 / 14.13 | 4,394 (7,590) |
  | walk | 1.000 | 1.000 | 1.002 | 0.959 / 0.970 | 5.01 (3.72) ✗ | 8.61 / 15.11 | 9,809 (15,686) |
  | bow | 0.997 | 0.805 | 0.820 | 0.802 / 0.809 | 7.05 (2.42) ✗ | 11.51 / 16.55 | 14,424 (20,156) |

  Rig tear baselines match `docs/RIG_TEMPLATE.md`. Controls
  wrong/shuffled-time/freeze joint-FAIL every word in the stored bars
  (verified from results; wrong arm reuses another word's rig, as
  designed). Dance/sit abstain, 0 movement frames.
- Holes are 3.1% / 7.0% / 10.3% of foreground on average
  (max 5.4% / 11.2% / 14.4%) — the amplitude↔tear↔hole trade in the
  doc is real and, if anything, understated without the percentages.

## Identity pixels only — bounded PASS, provenance bar not proven

Code audit (`avatar_model.py`, `run.py`): no generative fill,
inpainting, mirror/symmetry fill, clone source, or painted
skin/hair/cloth/face anywhere in the build/render path. Every layer
tile is `img[mask]` from the single reference; the only drawn pixels
are text labels, pivot circles, and the UNKNOWN diagram tile in the
sheet/video — not identity. That part of the claim stands.

Downgrades, against protocol §2/§6 as written:

1. `invented_pixels: 0`, `numeric_depth_values: 0`, and per-arm
   `filled_hole_pixels: 0` are **hardcoded literals** in `run.py`,
   not outputs of any audit. The foreign-pixel injection control
   (§8) was not run, so no provenance check exists that could detect
   anything.
2. Provenance is to a **resized derivative**, not to reference pixels:
   `load_reference` LANCZOS-resizes 1600→480 (every model pixel is an
   interpolation), and the manifest source-map says only
   "pixel (x,y) <- reference resized 480 (x,y)" — a string, not the
   stored per-pixel source map + source-map hash §4 requires.
   The resize is not declared in `model.json`.
3. Render warp is bilinear (`cv2.warpAffine` default) over a layer
   image whose outside-mask value is white 255, composited on a white
   canvas. Diagnostic palette audit: in the max-hole frame,
   23,435 / 23,300 / 21,266 covered pixels (hello/walk/bow, ~18% of
   covered foreground) have colours absent from the resized
   reference palette. Most is legitimate declared resampling, but
   white-edge blending at layer boundaries is mixed in and never
   separated or counted, so "0 invented" is unproven at the edges.
4. Holes are **rendered pure white** — reviewer-verified: every hole
   pixel in every true-arm frame is (255,255,255), indistinguishable
   from background in frames and video. Protocol §3 requires a
   transparent hole labelled UNKNOWN; the hole mask is computed
   internally but never saved or shown. `filled_hole_pixels: 0` is
   false in the visual sense the protocol cares about.

## Side / depth UNKNOWN — PASS as stored

Full scan of `model.json`: `side: UNKNOWN`, `back: UNKNOWN`,
`metric_depth: null`, `below_crop: UNKNOWN/absent`; every layer
carries `depth: null`, `depth_status: UNKNOWN`, `side: UNKNOWN`.
No numeric depth/thickness/side value anywhere (z_rank is ordinal,
allowed). No side/back render exists; the sheet's diagram tile is
text, correctly labelled. Screen-left/right only; no anatomical
claim. This is the cleanest part of the build. Bound: the §8
side-view/occluded-fill abstention control was never exercised —
there is no request path to test — so this is UNKNOWN-by-construction,
not UNKNOWN-by-tested-refusal.

## Layer partition — arithmetic PASS, semantics FAIL (main downgrade)

The partition is guaranteed by construction: `take()` assigns each
foreground pixel to the first matching rule and leftovers are dumped
into `head_face_neck` (skinish), `back_hair` (dark), then
`cardigan_torso` (everything else). Any rule set partitions; the
exact partition and the rest-recomposite median diff 0 therefore
prove bookkeeping, not layer correctness — and the shuffled-order
diff of exactly 0.0 (control FAIL, honestly reported) is the same
tautology: disjoint masks recomposite identically in any order, so
z-order is untested at rest and only matters where motion overlaps.

What the masks actually are (reviewer connected-component audit +
layer sheet):

| layer | area | bbox | components | largest comp. |
|---|---|---|---|---|
| back_hair | 22,674 | x11–453, y0–478 | 95 | 76.7% |
| plaid_fragment | 11,772 | x0–253, y409–479 | 2 | ~100% |
| cardigan_torso | 32,452 | x11–457, y0–479 | 474 | 55.4% |
| cloth_detail | 15,059 | x81–349, y285–479 | 84 | 62.8% |
| sleeve_screen_left | 12,278 | x97–267, y206–382 | 37 | 92.8% |
| sleeve_screen_right | 14,409 | x330–456, y153–340 | 22 | 92.8% |
| head_face_neck | 8,258 | x233–456, y0–479 | 340 | 80.8% |
| facial_features | 8,162 | x228–362, y34–176 | 41 | 89.4% |
| hand_screen_left | 4,531 | x230–312, y158–248 | 5 | 97.3% |
| hand_screen_right | 2,228 | x352–408, y82–158 | 6 | 87.3% |
| front_hair | 8,093 | x150–375, y16–328 | 31 | 48.7% |

- `facial_features` (8,162 px, nearly the size of the whole
  head/face/neck layer) is taken **first**, as dark-or-blush pixels
  inside a face ellipse — i.e. mostly fringe hair plus eyes. The
  sheet confirms: fringe + eyes in `facial_features`, while
  `front_hair` holds only sparse locks (largest component 48.7%).
  Protocol inventory rows 3 and 4 are thus materially swapped in
  content, and front hair is one merged layer, not the separate
  fringe/screen-left/screen-right locks §4 requires.
- `cardigan_torso` and `head_face_neck` span essentially the full
  canvas height with 474 / 340 components (181 / 159 single pixels):
  leftover colour residue (hair highlights, skinish plaid/cloth
  pixels), not volumes. `back_hair` likewise includes dark cloth
  shadow. Sleeves are partial lower-sleeve blobs; upper sleeve sits
  in `cardigan_torso`. Cuffs have no attached sub-layer; buttons/
  pocket/hem are one merged `cloth_detail`.
- Manifest incompleteness vs §4: no contour, no occlusion edges
  (ordered or UNKNOWN), no source-map hash per layer.
  `layers_accounted_10of10` in code is just `len(layers) >= 10`.
- Foreground: threshold rule is in code but was not declared/hashed
  before segmentation as §6 requires; morphological closing adds
  1,243 px to raw fg, and 3,641 fg pixels have min-channel ≥235
  (near-white boundary band, unreported). No verifier fg mask exists,
  so the IoU ≥ 0.98 bar was never measured. (Reviewer sensitivity:
  threshold 235/248/252 gives IoU 0.975/0.992/0.992 vs stored fg —
  the boundary is genuinely uncertain at the 0.98 level.)

## Landmarks and pivots — FAIL protocol §5 as written

- Occluded/out-of-frame landmarks carry coordinates, which §5 calls
  a violation: `neck_base` OCCLUDED (305,190),
  `shoulder_tip_screen_left` OCCLUDED (198,200),
  `plaid_corner_br` OUT_OF_FRAME (250,479) all emit xy in source,
  480, and normalised forms. Only knee/ankle are correctly null.
- Several VISIBLE landmarks do not land on their named structure
  (reviewer mask-membership check): `hair_tip_screen_left/right` are
  not in the foreground at all; `hair_extreme_screen_left` lands in
  `cardigan_torso`; `hand_centroid_screen_left` lands in `back_hair`;
  `eye_screen_right` in `head_face_neck` (not facial), `ear_visible`
  in `hand_screen_right`, both cuffs in hand layers,
  `fingertip_screen_left` is the identical coordinate as `chin`.
- Builder's own uncertainty radii are 16.7–40 px at source scale —
  already above the §5 verifier acceptance (median ≤8, p95 ≤16 px) —
  and no independent re-annotation was done. Landmark set is also
  thinner than §5 (single pocket diagonal, no hair extreme right,
  two plaid corners).
- Pivots are INFERRED with uncertainty (good) but several lie outside
  their parent volume, against §5: root/waist pivot in
  `cardigan_torso` (plaid's parent is root), torso pivot in
  `sleeve_screen_left`, neck pivot in `hand_screen_left`, shoulder
  pivots in cardigan/sleeve. Decisively, **no pivot is used anywhere
  in the render** — layers translate rigidly by bone displacement;
  there is no rotation about shoulder/elbow/wrist/neck and no
  deformation rule beyond translation. Joint attachment is nominal.

## Rig numbers — real, but stage/serving definitions deviated

1. **Serving sets narrowed vs protocol §7.** Protocol: hello =
   hand + sleeve, walk = root + lower hem + plaid, bow = head +
   front hair + torso cloth. Code: hello = hand only, walk = plaid
   only, bow = head + front hair + facial (no torso). Diagnostic
   (not a re-verdict): with protocol-approx serving sets the
   field-sampled C/B spacing would be hello 0.404, walk 0.996,
   bow 0.540 — bow's reported 0.809 depends on excluding the torso.
   The §7 fix for the walk serving mismatch was not implemented;
   it was bypassed by choosing single-bone serving layers.
2. **Stage A / B/A never computed; D bars are D/B.** The intended
   path fed to the measurer is the serving bone trajectory. Rig-run
   B/A was 1.00 hello/bow but 0.792 walk, so walk D/A is plausibly
   ≈0.79, not 1.00 — UNKNOWN in this run, and the doc's "spacing
   1.00" must not be read as D/A. Measurer calibration (§7, per
   serving region) was not rerun; the rig run's global-shift
   calibration is carried silently.
3. **C is not the layer field.** Code samples the final composite
   field at rest-mask coordinates; locations the serving layer has
   vacated hold a neighbour's displacement or 0 (hole). For the
   code's single-bone serving layers the true layer displacement
   ratio is exactly 1.000 by construction (reviewer-verified), so
   C/B 0.419/0.970/0.809 measures overwrite+vacancy at rest
   coordinates, not warp dilution. The doc's diagnosis ("hand layer
   overwritten/diluted by neighbouring field") is half right: the
   render does overwrite (front_hair z10 sits above both hands),
   but the C number itself is a measurer-construction artifact.
   Rigid translation cannot dilute; it can only tear, hole, and
   overwrite — which is what D, tear, and holes then show.
4. **D measurer dilution is built in for hello.** Serving cells are
   32×32 cells with >8% serving pixels; hello has 6 such cells with
   mean serving fraction 0.363 (walk 15 cells/0.748, bow 45/0.516),
   and cell flow is averaged over the whole cell before the median.
   Hello D spacing 0.256 therefore mixes model failure with
   measurer geometry; it cannot be read as pure hand amplitude.
   Direction (cos 0.913) and spacing-corr 0.693 (bar 0.70) fail/pass
   on the same diluted signal.
5. **Tear/area/foldover are cell-field quantities** (32 px cell-mean
   field, neighbour differences), paired-method comparable to the
   rig baseline, so walk/bow tear regression stands within the
   method — but tear p95 ≤8 px passing while max is 14–17 px and
   holes reach 10–14% of fg shows the cell statistic understates
   boundary damage. Reported `max_disp_px` is the cell-mean max
   (hello 14.5); actual max layer displacement is 20.53 / 21.91 /
   19.22 px — reviewer-verified still ≤24 px cap for all words, so
   the cap bar passes in fact, not as measured. Foldover 0 is
   trivially true for rigid translation of a partition. Weight-sum
   bar is vacuous (no weights; hard overwrite instead). Keyframe
   tracing (30/30) is inherited from the rig but not recorded in
   this run's results.
6. Bow additionally fails both C/B stage bars (0.802/0.809 < 0.85);
   the doc table's verdict column names only tear regression.
   Hello C/B spacing 0.419 is **worse** than the flat rig's 0.593 —
   on the protocol's "must beat stage C, not merely exist" control,
   hello regresses, walk improves on a narrowed definition, bow
   improves (0.732→0.809) but stays below bar.

## Controls (§8) — partial

Done and holding: wrong/shuffled/freeze joint-FAIL, dance/sit
abstain, flat baseline paired, determinism of segmentation/render
(reviewer rerun). Failed honestly: shuffled layer order.
Not run: foreign-pixel injection, side-view abstention,
occluded-fill abstention, full-run determinism rerun, grep audit
(reviewer performed the grep; clean for identity invention).
Plan hash is identical across words (carried known downgrade from
the rig review; plan causation not re-established here).

## Claim bounds after review

- **Established:** exact arithmetic partition of the visible
  foreground into 11 named masks from reference pixels only;
  side/back/metric-depth/below-crop stored UNKNOWN/null with no
  numeric leakage; rigid layer translation reproduces walk/bow
  direction and D/B spacing on burned sections at the cost of tear
  regression and 7–10% mean hole area; hello amplitude fails by
  every stage measure; controls wrong/shuffled/freeze fail;
  dance/sit abstain.
- **Downgraded:** "full layered-volume model" → colour-class mask
  partition with nominal joints; "walk+bow amount fixed" → D/B only,
  bow still below C/B bar, D/A UNKNOWN; "invented pixels 0 /
  filled holes 0" → asserted, with white-rendered holes and
  uncounted edge resampling; landmarks/pivots → unverified,
  partly misplaced, pivots unused; identity provenance → resized-
  derivative provenance, no per-pixel source map.
- **Not established:** layer semantic correctness, fg IoU, landmark
  accuracy, z-order load-bearingness, provenance detection, side/
  occluded abstention behaviour, likeness (UNKNOWN), acting,
  fresh/generalised movement, Step 7. Eye UNJUDGED caps everything
  above; it cannot rescue any failed bar.

## Next honest section (recommendation, new protocol only)

The builder's proposed boundary-band deformation addresses tear/holes
but not the sections this review found wrong, and building it on
these masks would blend colour residue, not volumes. Before any new
motion work, a new protocol should fix, in order: (1) layer semantics
— fringe out of facial_features, leftover-dump abolished (unassigned
must be reportable, not forced into cardigan/head), component/bbox
sanity bars per layer; (2) serving/stage definitions implemented as
frozen, with A and B/A actually computed and C defined as the layer
field or honestly renamed; (3) holes rendered transparent/labelled
and provenance measured (injection control) rather than asserted;
(4) landmarks null-when-occluded and independently re-annotated, or
dropped from the claim. Fresh material and owner eye remain required
for anything beyond practise. Do not rebuild executive/selector;
do not retune on these burned sections.
