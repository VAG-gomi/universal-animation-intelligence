# Full Avatar Model Protocol — FROZEN before build (practise only)

Plain card: owner diagnosis stands — the rig was put on a flat
image; no full avatar model exists yet. Existing rig FAIL is kept:
tear fixed (wave 8.86→4.77 px, bow 8.30→2.42 px), direction
strong, amplitude still diluted at stage C (C/B spacing 0.59 wave,
0.73 bow; B/A = 1.00). This protocol freezes, before any builder
code, what a layered-volume avatar model must be and the bars it
must pass on the same burned sections. Changing a bar after
seeing numbers = new protocol, not a pass. This document builds
nothing.

## 1. Ledger carried forward (never from zero)

- Keep: Step-5 executive PASS (choosing only), owner packets,
  selector direction, recorded sections, frozen adapter
  **48 px per height unit, cap 24 px, no per-chunk scaling**,
  T=30 frames, hello = greeting-wave alias (zero extra credit),
  abstain for dance/sit, tear fix as the paired baseline.
- Wrong section to fix: the flat image itself — no layered
  volumes for hair / cloth / joints, so skinning weights dilute
  serving motion into non-serving cells (stage C).
- Not the wrong section: executive, selector, keyframes
  (B/A = 1.00), measurer calibration (0.985–0.988). Do not
  rebuild them to rescue amplitude.
- All material practise/burned, 0 fresh clusters; bow
  MATERIAL-INSUFFICIENT for any fresh claim.

## 2. Reference and identity law

- Sole identity source: `~/workspace/avatars/avatar-1797025422350540551-1.webp`
  (1600×1600, opaque, white background, sha256
  `f34170ba8d2bff3c362fa86aba55fc6ec19da375fdb7d2231055ac2f14867b49`).
  Long black hair, beige cardigan, plaid skirt fragment;
  waist-up cropped — no legs, feet, or skirt below the visible
  fragment exist in the source. Hands rest near chin / ear;
  this is not the hand-down seed panel of Step 6 / rig runs.
- **Code never paints identity.** Every identity pixel in the
  model and in every rendered frame traces, via a stored source
  map, to a pixel of this reference. No generative fill, no
  inpainting, no mirror/symmetry fill, no clone from another
  image, no painted skin/hair/cloth/face. Interpolation between
  adjacent reference pixels during warp is resampling, not
  painting, and must be declared as such.
- Substituting any other model or image (including a future
  owner-supplied no-identity model) as the identity source is a
  new protocol/amendment ruled before build, never a silent swap.
- Screen-left / screen-right labels only. Anatomical left/right
  is not asserted from a single front image.

## 3. What "full avatar model" means here (naming trap closed)

"Full" = a complete layered-volume model of the **visible**
avatar. It is not a full body. A volume is: front silhouette
mask + ordinal layer position + joint attachment + deformation
rule. It is 2.5D layered structure on the forever-2D screen,
not metric 3D.

- **Side profile: UNKNOWN. Back side: UNKNOWN. Metric depth /
  thickness: UNKNOWN** wherever not visible — which, from one
  front image, is everywhere. These fields are stored as
  `null` + `UNKNOWN`, never 0, never a default, never estimated
  from anatomy priors, golden ratio, or another character.
- Depth exists only as ordinal z-order between layers, and only
  where occlusion is actually visible in the reference.
- Below-crop body, occluded interiors (under hair, inside
  sleeves/cardigan, behind torso), and any surface the reference
  does not show are `UNKNOWN` / absent. When motion reveals
  them, the honest render is a transparent hole labelled
  UNKNOWN — never invented pixels.
- A side/back view request must abstain: 0 side renders.
  Projected foreshortening in recorded motion (e.g. bow) is
  screen displacement, not a depth claim.

## 4. Layer inventory (all required, none mergeable)

Visible-region layers, separated from reference pixels only.
Each must exist as its own mask + source-mapped pixels, or be
declared `UNKNOWN`/absent with a reason a verifier can check:

1. back hair mass (behind torso/shoulders)
2. head / face / neck skin
3. facial identity features (eyes, brows, nose, mouth, blush)
   attached to head layer — pixels only, never redrawn
4. front hair: fringe + screen-left lock + screen-right lock
   (separate where they occlude face/cardigan separately)
5. torso cloth: cardigan body volume
6. cloth detail attached to cardigan: buttons, pocket, ribbed
   hem/placket (sub-layers, move with cardigan, not free)
7. sleeve volume screen-left, sleeve volume screen-right
   (cuffs as attached detail)
8. hand/finger skin screen-left, hand/finger skin screen-right
9. visible plaid skirt fragment (visible pixels only; no
   continuation past the crop)
10. background is **not** an identity layer and earns no credit.

Per layer, the model manifest must carry: mask, bbox, centroid,
area, contour, parent joint, z-rank, occlusion edges (ordered
only where visible; otherwise `UNKNOWN`), visibility status,
`depth: null/UNKNOWN`, `side: UNKNOWN`, source-map hash.
Z-order graph must be acyclic. Visible masks form a partition:
pairwise overlap = 0 px outside a declared antialiased boundary
band; a pixel belongs to its top visible layer only. Occluded
extent is not drawn, not masked, not guessed.

## 5. Front measurements (frozen definitions)

Coordinates: source pixels (1600×1600, origin top-left) and
normalised 0–1, both reported. Render canvas for rig tests is
480×480 as in the rig run, so px bars stay comparable.

- Landmark table, complete before build is judged: crown, chin,
  eye centres (screen L/R), visible ear, neck base, shoulder
  tips, sleeve elbows (outer), cuffs/wrists, hand centroids and
  fingertips, cardigan hem corners, button centres, pocket
  corners, hair extremes/tips, plaid fragment corners.
- Each landmark: x, y, status `VISIBLE` / `OCCLUDED` /
  `OUT_OF_FRAME` / `UNKNOWN`, uncertainty radius in px.
  Occluded/out-of-frame landmarks carry `null` coordinates —
  a guessed coordinate presented as measured is a violation.
- Joint pivots inside cloth (shoulder, elbow, wrist, neck,
  waist/root) are `INFERRED` from sleeve/torso geometry, labelled
  as such with method + uncertainty radius; they are screen
  pivots, not anatomy claims. Each pivot must lie inside its
  parent volume mask (verifier-checked).
- Independent verifier re-annotation: visible-landmark median
  error ≤ 8 px and p95 ≤ 16 px at source scale (0.5% / 1% of
  width), or the measurement set FAILs before any motion test.

## 6. Model bars (must pass before motion bars count)

| bar | threshold |
|---|---|
| required layers present or honestly UNKNOWN | 10/10 rows accounted |
| foreground union IoU vs verifier mask | ≥ 0.98 |
| pairwise visible-mask overlap | 0 px outside declared boundary band |
| identity-pixel provenance (source map) | 100% of non-transparent model pixels |
| invented / painted / inpainted / mirrored pixels | 0 |
| rest-pose recomposite vs reference (fg) | median abs diff ≤ 1/255 per channel |
| numeric side/depth/thickness values anywhere | 0 (null + UNKNOWN only) |
| z-order cycles / unordered-but-claimed edges | 0 |
| whole-image or rectangle layer cheat | FAIL (mask must be the layer's visible region; outside-mask alpha = 0) |

Foreground definition (white-background threshold) is declared
and hashed before segmentation; the boundary uncertainty band
is reported, not hidden inside the IoU.

## 7. Rig test (same burned sections, paired with rig FAIL)

Same sections, no reselection: hello=wave CMU `141_16` @0,
walk 100STYLE `Neutral_FW` @15, bow CMU `113_02` @9; T=30;
adapter 48 px/unit, cap 24 px, no per-word/per-chunk gain.
Serving definition is fixed here to close the walk mismatch
named in the rig run: stage A (recorded), B (bone), and C
(layer warp field) are measured on the **same** declared serving
joints/layers — no duplicate-joint counting, no mean on one
stage against a single joint on another.

Serving layers per word, declared before the run:

- **hello**: screen-right hand + sleeve layers (displacement
  relative to rest; the reference hand is near the ear — no
  raised-hand pose is invented, semantics stay the executive's
  greeting-wave alias, zero extra credit).
- **walk**: root + lower cardigan hem + plaid fragment travel /
  sway only. No legs exist; no leg claim.
- **bow**: head + front hair + torso cloth projected pitch.

Stage chain A→B→C→D as in `RIG_TEMPLATE_PROTOCOL.md` §4,
including frozen measurer calibration (known 2/4/8/16 px shifts,
recovery 0.90–1.10 per serving region, else MEASURER-INVALID;
raw D always reported, no correction factor).

Frozen bars, per word, never pooled — rig bars unchanged,
goalposts do not move:

| bar | threshold |
|---|---|
| B/A excursion and spacing ratio | 0.90–1.10 |
| C/B excursion and spacing ratio | ≥ 0.85 |
| step-cosine (direction) D | ≥ 0.70 |
| excursion ratio D/A | 0.70–1.30 |
| spacing ratio D/A | 0.80–1.25 |
| spacing correlation | ≥ 0.70 |
| freeze fraction | ≤ 0.20 |
| foldover cells | = 0 |
| tear p95 (fg–fg neighbours) | ≤ 8 px, and ≤ rig paired baseline per word (wave 4.77, walk 3.72, bow 2.42 — no regression) |
| tear p99 / max | p99 ≤ 12 px; max reported, never hidden |
| revealed UNKNOWN hole area | reported per frame; filled hole pixels = 0 |
| background flow median | ≤ 0.5 px |
| area distortion p95 | ≤ 0.25 |
| max displacement | ≤ 24 px (cap) |
| weight sum per cell (where weights used) | 1 ± 1e-6 |
| keyframes on serving bones | 30/30, each traced to a recorded frame |
| unreported constraint violations | 0 |

Joint verdict per word: PASS-practise-model only if every model
bar (§6) and every rig bar passes for that word. One failure =
FAIL for that word, culprit stage/layer named. The amplitude↔
tear↔hole trade is measured in the open: rigid layers that fix
C/B by tearing or opening holes fail tear/hole bars; smoothing
that fixes tear by diluting C/B fails amplitude. Hello cannot
offset another word.

## 8. Controls (all must hold)

- Wrong-word, shuffled-time, freeze arms: joint-FAIL every word
  (walk wrong-word cosine caveat stands; joint bar decides).
- Dance/sit: abstain, 0 movement frames. No-plan / wrong-plan:
  abstain (executive causation carried forward).
- Flat-image baseline: previous rig numbers reported paired,
  same sections; the model must beat stage C, not merely exist.
- Shuffled layer order: recomposite/occlusion check must FAIL —
  proves z-order is load-bearing, not decoration.
- Foreign-pixel injection audit: verifier plants non-reference
  pixels in a copy; provenance check must detect 100%.
- Side-view and occluded-fill requests: abstain / UNKNOWN holes,
  0 invented pixels.
- Determinism: rerun gives identical hashes and numbers.
- Grep audit of the build/render path: no paint/generate/
  inpaint/identity-invention engine, as Step 6.

## 9. Anti-gaming (stress-tested before freeze)

- **Call it full-body** → §3: below-crop is UNKNOWN/absent;
  any leg/foot/skirt-continuation pixel = invented = FAIL.
- **Invent depth to look 3D** → numeric depth/side count bar = 0.
- **One layer = whole image** → inventory + partition + outside-
  mask alpha bars; recomposite alone earns nothing.
- **Paint the holes motion reveals** → filled-hole bar = 0;
  holes are labelled UNKNOWN and their area reported.
- **Scale up / per-word gain to fix amplitude** → adapter frozen;
  walk spacing already overshoots on D/A upper side in Step 6.
- **Pick easier sections / pool words / double-count hello** →
  same section ids/hashes, per-word joint bars.
- **Sharpen weights, hide tear in max** → tear p95 + p99 + max
  all reported; paired baseline may not regress.
- **Correct the measurer** → calibration gate, raw numbers.
- **Claim likeness from recomposite** → recomposite proves
  provenance, not likeness. Likeness UNKNOWN, eye UNJUDGED.

## 10. Stop rules and claim bounds

- Max 2 model iterations on this practise material; then stop
  and report the culprit stage/layer with a shrink/stop
  recommendation. No tuning-to-pass loop on burned sections.
  Earlier FAILs stay in the ledger.
- Protocol, reference, model manifest, layer masks, and section
  hashes are recorded before the judged run; hash covers
  untracked/generated files too.
- PASS here = PASS-practise-model only: layered visible-avatar
  model + rig amplitude/tear on burned sections. It does not
  establish full body, side/back/depth, acting, likeness
  (UNKNOWN), fresh/generalised movement, or Step 7.
- **Owner eye UNJUDGED** — final for acting/melt, can cap the
  verdict further, never rescue a failed bar.
- Licences as Step 6: CMU conditional (derived video local/
  gitignored, never redistributed), 100STYLE CC BY 4.0,
  avatar reference owner's own.
