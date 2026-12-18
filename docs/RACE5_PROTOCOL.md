# Race-5 protocol — Part A pre-registration (2026-12-17)

Part A only: (A1) schema extension for learned verbs, (A2) blended
parallel composition for shared joints. Other race-5 parts, if any,
append their own sections under their own pre-registration; they do
not alter Part A. This file's Part A sections were written and hashed
BEFORE any race-5 Part A implementation, test, or scoring run. The
sha256 of the file as written for Part A is recorded in
`src/uai/race5/schema_blend.py` and in
`examples/race5/schema_blend.json` (a file cannot contain its own
hash); if later parts append sections, the whole-file hash will
differ and that difference is appendage, not a Part A change.
No verb, threshold, seed, instruction, blend rule, metric, or bar in
Part A may be changed after seeing Part A results; failures and
negative results are kept as measured. Prior results (race-4 and
earlier) stand unrescored and untuned; where Part A re-runs a race-4
quantity it is labelled regression, not new evidence.
No general-UAI, pro-animation, likeness, identity,
painted-anatomy, or language-understanding claim is licensed.
Evidence labels per owner rulebook; imported models/data: none.
`src/uai/model.py`, `src/uai/planner.py`, `src/uai/evaluate.py`, and
race-4 code are NOT edited by Part A: the extension is versioned and
opt-in, so old consumers keep old behaviour exactly.

## A1. Schema extension for learned verbs

Problem (race-4 deviation 3): learned verbs dance/jump/clap/spin
pass 7/7 motion checks but fail `scene_schema_valid` because
`validate_scene` enumerates only preset actions
{wave,bow,reach,idle,shy_hide}. Extension design fixed here:

- Scene schema version "1.0" is unchanged: preset action, no
  `learned_verb` block. The old `validate_scene` still rejects every
  learned-verb scene; that is documented backward compatibility, not
  a pass.
- Scene schema version "1.1" is the learned-verb form: `action` is a
  registered learned verb AND a `learned_verb` provenance block is
  present with exactly the fields {kind, verb, prototype_sha256,
  training_seeds, examples_kept, examples_excluded_unverified,
  stored_values}, where kind="learned_prototype", verb equals
  `action`, training_seeds=[2000,2019] (race-4 training seeds),
  stored_values=80 (5 keyframes x 16 joints), and
  prototype_sha256 is the sha256 of the registry prototype vector
  packed as 80 little-endian float64 (`struct.pack("<80d", ...)`).
  Version/action/block mismatches are validation errors: "1.0" with
  a learned verb or block, "1.1" with a preset action or without a
  block, unknown verb (incl. never-trained "swim" and arbitrary
  strings), wrong/other-verb hash, missing/extra provenance fields,
  and non-finite angles are all rejected. Provenance attests origin
  (which prototype the scene was generated from), not immutability:
  an edited keyframe still validates; this bound is stated, not
  hidden.
- Registry: built only from race-4 `learn_verbs()` (same templates,
  same verified-example filter, training seeds 2000..2019, prototype
  = mean keyframe vector; 4 verbs x 80 = 320 stored values, imported
  0). Admission rule fixed here: a verb enters the registry only if
  its template passes the 7 motion checks AND at least 15/20
  training examples were kept by the verified filter. A verb failing
  admission is absent from the registry and its scenes are rejected;
  no substitute verb may be chosen.
- Generation: a learned scene's keyframes are the prototype reshaped
  to 5 keyframes at fractions 0/.25/.5/.75/1 over 2.0 s, all 16
  joints present with exact prototype values (no clamping, no
  sparsification; if a prototype value were outside joint limits the
  evaluator would fail it and that failure would be kept).
- Extended validation/evaluation: `validate_scene_extended(scene,
  registry)` applies every old validation rule except the preset
  action enumeration, replaced by the version/action/provenance
  rules above. `evaluate_extended` is the existing 8-check evaluator
  with only the `scene_schema_valid` finding recomputed by the
  extended validator; the other 7 checks are the old code unchanged.
- Planner surface: `parse_learned_instruction(text, registry)`
  resolves a single action. Learned verb forms fixed here:
  dance/dances/dancing, jump/jumps/jumping, clap/claps/clapping,
  spin/spins/spinning. A preset-only instruction delegates to
  `parse_instruction`. Unknown verb, no verb, or a mixed
  learned+preset instruction without while/then structure raises
  `UnknownVerbError`; silent idle default is forbidden in this path
  (the old keyword planner's idle default is unchanged elsewhere).
- Fixed tests and bars:
  (i) 4/4 learned scenes validate extended and evaluate_extended
      8/8; old `validate_scene` rejects 4/4 (compatibility record).
  (ii) Tamper/unknown battery, every case must be rejected by the
      extended validator: swim scene, arbitrary verb "fly", learned
      verb at version "1.0", learned verb without provenance block,
      wrong hash, another verb's hash, extra provenance field,
      missing provenance field, preset action at "1.1", preset
      scene carrying a learned block, non-finite keyframe angle.
  (iii) Preset regression: all 5 preset scenes validate under both
      old and extended validators and evaluate_extended 8/8.
  (iv) Race-4 regression (deterministic, exact reproduction
      expected; any difference is a recorded deviation, not tuning):
      held-out classification seeds 3000..3019 = 80/80, unseen swim
      seeds 4000..4019 abstention at distance > 120 = 20/20.
  (v) Editable export of each learned scene reloads equal
      (scene dict identical after JSON round-trip).
  (vi) Planner: each learned verb form above resolves to its verb;
      "she swims", "hello", and "dance wave" raise UnknownVerbError;
      "she waves" still resolves to preset wave.
Bound: synthetic authored templates with sigma 8/3 noise (race-4).
This tests schema/registry mechanics for example-learned verbs, not
language understanding and not real dance/jump/clap/spin.

## A2. Blended parallel composition for shared joints

Problem (race-4 section 5): joint ownership (last parallel action
owns joints it moves) destroys the sequential signature on shared
joints ("wave while bow" shoulder_r range 150 -> 10; "bow while
reaching" spine 45 -> 10). Blend design fixed here:

- Parser: segments split on then/after-that, parallel parts on
  while (as stage-3 `parse_compound`), but each part resolves
  through A1 rules (preset or registered learned verb); an unknown
  part raises UnknownVerbError, never idle. Identical action names
  repeated within one segment are deduplicated (first kept,
  duplicates logged in scene metadata) so "wave while wave" is one
  wave under every arm; this is a declared semantic choice.
- Segment construction: 2.0 s per segment, union of keyframe time
  fractions across the segment's actions, each action's angles
  interpolated at union times (existing smoothstep `_angles_at`).
  Moved joints: preset = joints in its sparse keyframes (race-4
  definition); learned = joints whose prototype max |angle| over
  keyframes > 5.0 deg. A joint moved by >= 2 distinct actions in the
  segment is shared; shared joints and per-action moved sets are
  logged in scene metadata for every arm.
- Arms fixed here (same parser, fractions, dedup; only the
  shared-joint combination rule differs). Non-shared joints take
  their sole mover's value (0 if none) under every arm.
  - ownership: race-4 rule (last parallel mover owns the joint).
  - additive_clamped (PRIMARY, declared before scoring): sum of
    all movers' angles, clamped to the joint limit; every clamp
    event (keyframe-joint where |pre-clamp| exceeds the limit) and
    the max exceedance in degrees are logged per segment.
  - mean: arithmetic mean of movers' angles, no clamp.
  - max_abs: mover value with largest absolute angle (ties: first
    mover), no clamp.
  Learned parameters in blending: 0. Imported: 0.
- Fixed instructions (9): the race-4 five — "wave while bow",
  "bow while reaching", "hide while wave then bow",
  "reach while hide", "wave while wave" — plus "wave while hide"
  (clamp stress), "dance while wave", "clap while bow",
  "spin while hide then jump" (learned+preset, multi-segment).
- Metrics per instruction per arm: evaluate_extended passed/total;
  max joint velocity deg/s at 24 fps sampling (race-4 continuity
  metric, descriptive here); clamp events and max exceedance;
  segment-0 signature ranges (shoulder_r, spine, elbow_r,
  shoulder_l, as race-4); per action in segment 0, per shared joint:
  range ratio = blended sampled range / solo sampled range (solo =
  that action alone over the same segment; raw ratio reported,
  including > 1 inflation for small contributors) and Pearson
  correlation between blended and solo sampled angle series (null
  if either series is constant); mean range ratio and mean
  correlation over action/shared-joint pairs; non-shared-joint MAD
  between blended and sole-mover solo series (expected 0 by
  construction; measured, not assumed). Multi-segment instructions
  also: editable export reload equality, and local edit of segment 0
  (existing `local_edit` to idle) leaves keyframes outside segment 0
  bit-identical.
- Registered bars/expectations:
  (i) additive_clamped evaluates 8/8 on all 9 instructions.
  (ii) On the race-4 five instructions, additive_clamped mean
      shared-joint range ratio AND mean shared-joint correlation
      both exceed ownership's. (Mean/max_abs are reported arms, not
      candidates for post-hoc promotion to primary.)
  (iii) Clamp events > 0 are expected on "wave while hide" and
      "dance while wave" and are reported as the cost of additive
      composition; zero clamp events under ownership/mean/max_abs is
      expected by construction and verified from the logs.
  (iv) "wave while wave" under dedup equals solo wave signature
      ranges under every arm.
  Any bar failure is a kept negative result; follow-up needs a new
  protocol. No arm, threshold, or instruction may be altered after
  scoring to rescue a failure.
Bound: 2D authored presets + synthetic learned prototypes; signature
range/correlation measure angle-series preservation, not perceived
motion quality, feeling, or identity. Owner eye remains final.

## Part A bounds
Synthetic/authored assets only; no new data, downloads, or imported
models. Schema extension is opt-in version "1.1"; old validation
behaviour is preserved and its rejection of learned verbs is
reported, not papered over. Blending preserves angle signatures by
construction rules stated above; clamp distortion and small-
contributor range-ratio inflation are measured costs. No tuning
after scoring.
