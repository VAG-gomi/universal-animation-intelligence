# Verifier — Design Sketch (manga/anime model sheet)

Protocol frozen first: `docs/DESIGN_SKETCH_PROTOCOL.md` (B1–B10).
This handoff is the verifier's reading; builder builds to protocol.

## Short card
Reel model failed because design was modelled before defined:
likeness UNKNOWN, invented side/back/legs, ΔE/IoU unmeasured.
Fix only that section (ledger): define Miss Shy Lady on a manga
model sheet from reference A + working-loop B, judge reel vs B
per anchor, owner eye decides likeness. Nothing else rebuilds.

## Comparison the builder must produce (B2)
Per anchor A1–A8 (bangs, waist-long black hair/side locks, brown
eyes, blush, beige V-cardigan buttons/pockets, plaid skirt, face
shape, silhouette hair mass): A (reference
`avatar-1797025422350540551-1.webp`) vs B
(`avatar-1797025422350540551-1-working`, headphones+laptop, ≥5
frames) vs reel sheet — match / drift / prop-pose-lighting /
UNKNOWN. Headphones/laptop are props, not identity. If B drifts
from A on identity, A wins; B drift is recorded, not canonised,
unless owner rules. Reel FAIL carried whole, not erased.

## Sketch must show (protocol §4)
Turnaround front/3-4/side/back on head-unit grid (invented views
labelled on-image), face construction + ≥4 expressions, hair
breakdown, outfit breakdown + plaid tile + hex swatches, hands,
black silhouette row, prop sheet separate, do/don't drift row,
anchor checklist on sheet. Unknowns get UNKNOWN boxes, never
silent invention (below-crop, footwear, back if unseen).

## Bars I will verify independently
B5 cross-view consistency ±2% figure height (remeasured);
B6 palette ΔE00 ≤6 vs sampled A (recomputed from hexes);
B7 front silhouette IoU ≥0.80 vs A mask or FAIL-not-waived;
B8 manga cel style as A — generic/flat-trending/photoreal FAIL;
B1–B4, B9 completeness/labelling/prop separation by inspection
of files, not builder claims. B10: likeness UNKNOWN, eye
UNJUDGED until Shariya judges; no metric substitutes.

## Bounds
Sheet ≠ acting/rig/3D proof. PASS needs B1–B9 + owner likeness.
Any unmeasured bar = FAIL kept. Failure → ledger trace wrong
section only, fresh version, fresh judging; no retune on judged
sheet. No Step 7 / rebuild / publish authorised here.
