# Race-7 Parts B+C — learned identity metric + hand sample research

Protocol `docs/RACE7_PROTOCOL.md` sha256
`8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85`
pre-registered before scoring; no tuning after scoring; failures
kept. Evidence: EXPERIMENTAL EVIDENCE (these 16 pairs / 8 example
images only). No general/pro/likeness claim; likeness UNKNOWN,
owner eye remains the identity gate; no biometric identification.
Code `src/uai/race7/identity_metric.py`,
`src/uai/race7/hand_research.py`; results
`examples/race7/identity_metric.json`,
`examples/race7/hand_research.json`; tests
`tests/test_race7_bc.py` (11 new, pass). STATUS/README not edited
(parent integrates).

## B. Identity learned metric — helps ON THIS SET by the protocol bar; margin still negative

Same genuine 7 / decoy 9 (4 other-avatar + 5 anchor-breaking) vs
reference `owner_reference` as race-5C/6B. 6-dim pair feature:
race-6 v2 component distances (masked_palette,
spatial_colour_moments, edge_orientation_mask, mask_shape,
pose_proportions) + race-5 whole-image palette distance, recomputed
through the race-5/6 code paths. Cross-check vs published JSONs:
90 values, max abs diff **0.0**, 6 missing-pose agreements — the
features are identical, not re-derived variants.

Logistic regression (genuine=1), L2 lambda=1.0, 7 learned
parameters, features standardised on the train fold, leave-one-out
CV over the 16 pairs. Protocol-silent choices fixed before scoring
and recorded in the JSON: penalty (lambda/2)||w||² on weights only
(intercept unpenalised); population std; missing pose (all 5
anchor-breaking decoys + option_4) imputed to the train-fold mean
(0 standardised) — no missingness indicator, no label-correlated
constant.

| metric | race-7 learned (LOO) | race-5 | race-6 |
|---|---|---|---|
| AUROC vs all decoys | **0.905** | 0.730 | 0.524 |
| AUROC vs other-avatar | 0.786 | 0.500 | 0.321 |
| AUROC vs anchor-breaking | 1.000 | 0.914 | 0.686 |
| margin | **−0.329** (min genuine − max decoy LOO score) | −0.137 | −0.170 |
| accuracy at 0.5 | 0.750 (12/16) | — | — |

Shuffled-label control (seed 3, 200 permutations, full LOO each):
AUROC mean 0.391, 95th percentile **0.698**, max 0.873. (Mean below
chance is a small-n LOO artefact of permuted labels; reported as
measured, not explained away.) Claim bar — LOO AUROC > 0.730 AND
> shuffled 95th pct — is **met**: the learned metric helps ON THIS
SET. That is the whole claim.

What did not happen: separation. Genuine LOO scores 0.317–0.924,
decoy 0.028–0.647, overlap remains (margin −0.329). Errors at 0.5:
genuine frame_idle (0.471) and frame_waking (0.317) scored decoy;
other-avatar option_2 (0.525) and option_3 (0.647) scored genuine.
Anchor-breaking decoys are now all far below every genuine score
(AUROC 1.0) — the learned weighting uses the palette components the
equal-weight race-6 mean diluted. Other-avatar remains the hard
case (0.786, better than chance 0.500/0.321, far from proof).
Full-data fit weights (descriptive only, standardised):
edge_orientation_mask +1.03, mask_shape +0.70, spatial +0.18,
masked_palette −0.03, pose −0.55, whole_palette −0.65 — signs on
collinear components of 16 pairs; do not read causally.

Bounds: 16 pairs sharing one reference are not independent; LOO
uncertainty is wide; weights fit this set's geometry and are not an
identity descriptor for new images until a fresh set is scored
under a new protocol. Likeness UNKNOWN.

## C. Hand photorealistic licensed sample — FreiHAND examples only; 5/8 detected

Primary sources fetched 2026-12-17; per-candidate record in
`examples/race7/hand_research.json`.

| candidate | primary licence/terms | smallest primary size | decision |
|---|---|---|---|
| FreiHAND | research only, commercial prohibited, cite paper | full 3.7GB / eval 724MB; 8 example RGB PNGs 712,821 B total | **download examples only** |
| HaGRIDv2 | "variant of CC BY-SA 4.0", specific licence PDF not verified | smallest archive 493.9MB | reject: >20MB, variant terms unverified |
| InterHand2.6M | no licence section on official page | images 80GB | reject: size + licence unstated |
| HO3D | academic research only, educational/research institutes, no redistribute | full OneDrive dataset, no sample | reject: no small sample, eligibility not established |
| RHD | code GPL-2.0; dataset licence not stated on repo | full dataset | reject: synthetic renders, licence unclear |
| NYU | primary page/licence not located | full RGB-D set | reject: licence not established |
| MediaPipe samples | code Apache-2.0 / page CC BY 4.0; no sample photo licence found | — | reject: image licence not clearly stated |

Downloaded: the 8 example RGB images from the FreiHAND dataset
page (`001/006/010/012/018/020/025/028_rgb.png`, 712,821 bytes
total, HEAD-checked against the 20MB cap before download, no
registration), to `data/external/race7_hands/freihand_examples/`
— covered by `.gitignore` (`data/external/`), hashes recorded in
the JSON, **not redistributed**. Terms honoured: research use
only, no commercial use; citation: Zimmermann, Ceylan, Yang,
Russell, Argus, Brox, "FreiHAND: A Dataset for Markerless Capture
of Hand Pose and Shape from Single RGB Images", ICCV 2019. If the
project's use stops being research, delete the sample.

Detection + gate (imported MediaPipe hand landmarker, Apache-2.0,
0 trainable-by-UAI): **5/8 images with a hand detected** (1 hand
each, all labelled Right, handedness scores 0.90–0.99);
012/018/020 undetected — real hands the landmarker missed on these
composited-background examples, kept as failures, no restyling.
Per-hand race-5 gate (criteria a–g): **5/5 pass_bounded**.
Race-6 gate (+chirality h): 4/5 pass_bounded; 001 fails chirality
only (cross_z +0.0005 vs Right label) — chirality was validated on
synthetic convention only, so this may be palm-vs-back ambiguity,
not an anatomy failure; recorded, not resolved. The race-5
image-level gate expects 2 opposite hands (avatar frames) and
returns not_established on all 8 single-hand examples — protocol
mismatch, reported as such, per-hand gate is the applicable one.

Bounds: example images carry no numeric landmark GT (overlays
only) — landmark accuracy UNKNOWN, no accuracy claim; 8 images are
not a detector benchmark; FreiHAND backgrounds are green-screen
composites, transfer to painted avatar hands NOT ESTABLISHED. The
full FreiHAND archives were not downloaded (cap). A future round
wanting GT would need the owner to approve a >20MB research-only
download under a new protocol.
