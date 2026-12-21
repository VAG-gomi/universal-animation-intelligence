# Full Avatar Model — FAIL kept, layered model built, rig trade named

Plain card: full layered-volume model of visible Miss Shy Lady
built from her reference pixels only — back/front hair, face,
facial features, cardigan, cloth detail, sleeves, hands, plaid
fragment, joint pivots, front landmarks. Side/back/metric
depth/below-crop UNKNOWN (null, never invented). Code never
paints identity. Rig test hello/walk/bow: walk + bow amount
fixed (spacing 1.00 / 0.82, was diluted), hello still diluted
0.26, tear regressed walk/bow vs flat rig. FAIL kept, 2
iterations used, stop. Dance/sit abstain. Eye UNJUDGED,
likeness UNKNOWN, not acting, no Step 7.

Video `examples/full_avatar_model/full_avatar_model.mp4`,
layer sheet `layer_sheet.png`, model `model.json`, masks
`layer_masks.npz`, numbers `results.json`, protocol
`docs/FULL_AVATAR_MODEL_PROTOCOL.md` (frozen before build).

## Ledger trace
Carried Step-5 PASS, packets, selector, burned sections,
48px/unit, 24px cap. Wrong section only: flat image → layered
volumes. Iteration 1: partition bug (head layer overwritten),
facial/skin split wrong, serving definition diluted. Fixed
only those. Iteration 2 results below; protocol cap reached.

## Model
11 layers partition foreground exactly (overlap 0, unassigned
0), rest recomposite median diff 0, rest holes 0, invented
pixels 0, numeric depth values 0. Layer areas in results.
Landmarks: visible measured, occluded/out-of-frame null.
Pivots INFERRED with uncertainty. Shuffled-order rest
recomposite diff 0 — partition makes z-order not load-bearing
at rest (only in motion overlap); control as frozen FAILs,
named not hidden.

## Rig (same burned sections)
| word | cos | excursion | spacing | C/B spacing | tear p95 (rig base) | holes mean px | verdict |
|---|---|---|---|---|---|---|---|
| hello | 0.913 | 0.278 | 0.256 | 0.419 (flat 0.593) | 4.22 (4.77) | 4394 | FAIL amplitude |
| walk | 1.000 | 1.000 | 1.002 | 0.970 | 5.01 (3.72) | 9809 | FAIL tear regression |
| bow | 0.997 | 0.805 | 0.820 | 0.809 (flat 0.732) | 7.05 (2.42) | 14424 | FAIL tear regression |

Controls wrong/shuffled/freeze joint-FAIL all words.
Diagnosis: rigid layers fix amount where serving layer is
large (walk plaid, bow head) but boundary tear/holes grow;
small hand layer still overwritten/diluted by neighbouring
hair/sleeve field. Amplitude↔tear↔hole trade measured open.

## Next honest section (new protocol, fresh material)
Boundary-band deformation only: serving interior rigid,
declared narrow band blends to neighbour, holes stay UNKNOWN;
hand layer occlusion order vs front hair fixed in definition.
Do not rebuild executive/selector/model inventory.

## Reviewer downgrade (kept whole)
FAIL confirmed wider: 11 colour-class masks partitioning fg,
rigidly translated — not yet layered-volume model in protocol
sense; facial_features mostly fringe, pivots unused by render,
no joint rotation/deformation, serving definitions narrower
than protocol, D/A UNKNOWN, provenance asserted not measured,
holes white not labelled UNKNOWN. Numbers recompute exactly.
Full: docs/team_handoffs/REVIEWER_FULL_AVATAR_MODEL.md
