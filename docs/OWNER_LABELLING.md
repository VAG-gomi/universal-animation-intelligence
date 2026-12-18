# Owner-labelled landmark protocol — preparation only (2026-12-17)

Purpose: measure MediaPipe landmark accuracy on the actual character
images. Currently UNKNOWN: detection is 8/8 but there is no ground
truth, and flat synthetic GT (race-2) does not estimate painted-anime
accuracy. No small, clearly licensed photorealistic GT sample was
available without registration/large download (BEDLAM, SURREAL,
COCO checked in `RACE3.md`), so owner labels are the honest path.

## What exists now (CONSTRUCTION, no labels yet)
- Template: `examples/race3/owner_label_template.json` — 8 existing
  images (owner reference, model sheet v1, activated avatar, 5 static
  frames) x 13 joints, every entry null. Nothing was labelled or
  guessed by Muse.
- Validator + scorer: `src/uai/race3/core.py`
  (`validate_labels`, `score_labels`, `inter_rater`), self-tested on
  synthetic GT only.
- Joints: nose, shoulders, elbows, wrists, hips, knees, ankles
  (left/right). Coordinates normalized x,y in [0,1], origin top-left.
- Visibility: 2 = visible (scored), 1 = occluded but estimable
  (reported separately, not scored), 0 = absent/out-of-frame
  (x/y must be null, excluded). Never guess an absent joint.

## Burden tiers (owner chooses; nothing requested yet)
- Tier 1 upper-body: 7 joints (nose, shoulders, elbows, wrists)
  x 8 images = 56 points. Matches the upper-body perception mode
  that passed bounded 5/8; waist-up crops make legs hallucinated,
  so upper-body is the meaningful tier first.
- Tier 2 full: 13 joints x 8 images = 104 points.

## Procedure when/if owner approves
1. Owner (or a second labeller for inter-rater) fills the template,
   one image at a time, large view, no model overlay shown first
   (labels must not be anchored on MediaPipe output).
2. Validator runs: incomplete joints are listed, not scored;
   out-of-range/absent-with-coordinates are failures to fix.
3. Scorer reports per image: MPJPE (normalized), MPJPE/torso,
   PCK@0.2/0.5 torso over visibility=2 joints only; occluded
   joints listed separately. Torso = shoulder-mid to hip-mid from
   labels, only when all four are visible.
4. If two labellers: inter-rater mean joint distance reported;
   disagreements > 0.05 normalized adjudicated by owner before
   scoring, adjudication recorded.
5. Results labelled human-rated ground truth for these 8 images
   only; no generalisation to other images/styles claimed.

## Bounds
Labels measure landmark placement, not identity/likeness/feeling.
Model-sheet insets may make single-pose labels ambiguous — mark
visibility 0/1 honestly rather than forcing points.
