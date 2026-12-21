# Step 7 Neve — verification / repair (CC0 generic model, NOT her)

Protocol: `docs/STEP7_NEVE_PROTOCOL.md`
(sha256 `a62d362d593295aab229c4ee670444586ccbe3d5b47af3e80d33949eac8d6858`, frozen before builder output).
Report: `docs/STEP7_NEVE.md`. Likeness UNKNOWN, owner eye UNJUDGED, not acting,
solar 1/5 UNKNOWN unchanged. Verdict capped PARTIAL-mechanical (D5: builder/
verifier sessions not distinct; plan is a labelled stand-in, protocol §0.2).

## Layout
- `rig_map.json` — role→Neve bone map, facing +Y, pitch sign, forbidden parts
  (fingers/eyes/clavicles/morphs), axis-probe anchors.
- `construct_neve_blender.py` — Blender: authored motors (hello wave, IK walk
  facing +Y, bow) or pose-track apply; exports role tracks + pose tracks;
  geometry hash pre/post per batch (verts/polys/weights/materials/shape-key
  coords/UVs/bone rest; recomputed vertex normals excluded — source NORMAL
  accessor covered by extended VRM hash).
- `verifier.py` — tracks+plan only (math/statistics): measure, diagnose
  (freeze→shuffled→wrong-word→shallow→foot-skate), plan bars (§5.2).
- `repair.py` — whitelist only (math/copy, no file access): freeze slerp
  boundary interpolation (walk: periodic copy from faulted clip), shallow
  scale deviation-from-neutral by plan/measured, foot-skate drift subtraction;
  wrong-word/shuffled abstain. No clean parameters anywhere in repair path.
- `scorer.py` — v1.0.0, per word/fault, no pooling; fixtures hand-checked in
  `run_step7_neve.scorer_fixtures()` before scoring. Score once; scorer bug burns run.
- `run_step7_neve.py` — orchestrator: plan hash before construction, derived
  abstain registry (`handle_word`), track-level fault injection, ≤3 repair
  rounds, 5 solar cells per (word×fault) cell, ledger/results/event log.
- `make_media.py` — after scoring only: before/after video + verification sheet.

## Run
```
python3 run_step7_neve.py calibration   # seen material, diff params/seeds, out_calibration/
python3 run_step7_neve.py exam          # SCORE ONCE, out/ — do not rescore
python3 make_media.py exam
```
Exam cells: {hello,walk,bow} × {freeze, shallow, foot-skate, wrong-word,
shuffled, clean} + abstain {dance, sit, spin, kneel} = 22 cells.
