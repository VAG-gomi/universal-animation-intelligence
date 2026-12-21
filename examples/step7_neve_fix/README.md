# Step 7 Neve FIX — hello wave regeneration + non-identical freeze repair

Protocol: `docs/STEP7_NEVE_FIX_PROTOCOL.md`
(sha256 `0814a63925b176536222462c7ca83861681571f73236970c1a76019dc8f843bc`,
frozen before builder output). Sealed faults:
`sealed_faults.json` commitment
`9d610a670b71872ab7babe5da8b01f7c74e0826243be366269d4667574d1b6ee`
(builder must not read it manually; orchestrator loads it only in exam
mode after calibration hash verification + commitment check).
Report: `docs/STEP7_NEVE_FIX.md`. Generic Neve CC0, **not her**;
likeness UNKNOWN, owner eye UNJUDGED, not acting, solar 1/5 UNKNOWN
unchanged. Verdict capped PARTIAL-mechanical (stand-in plan +
independence attestation pending reviewer audit, protocol §0.2/§9).

Ledger carried forward: detection 15/15, clean 0 false alarms, derived
abstain, geometry unchanged. Wrong section fixed only: hello freeze
boundary interpolation between near-identical aliased boundaries +
walk periodic exact-copy veto.

## Layout
- `rig_map.json`, `construct_neve_blender.py` — carried forward
  byte-identical from `examples/step7_neve/` (geometry/motors unchanged).
- `verifier.py` — tracks+plan only (math/statistics); freeze bar aligned
  to protocol §5.2 (≥12 frames detects/fails).
- `repair.py` — whitelist only (math/copy, no file access): hello freeze
  wave regeneration from plan period + unfrozen raised-frame fit with
  plan-hash phase/amplitude/period jitter; walk fractional phase-shift
  periodic copy + arm-swing scale; bow slerp base + pitch bump/dip
  profile with observed arm-hang compensation; shallow/foot-skate
  carried forward; wrong-word/shuffled abstain. Detected freeze span
  anchored across rounds.
- `scorer.py` — v2.0.0, per word/fault no pooling; §5.6 hello span bar
  and §5.7 non-identity (RMS_active/coverage/segment hash) scorer-side.
- `run_step7_neve_fix.py` — orchestrator: scorer fixtures (incl.
  interpolation-FAIL + exact-copy-FAIL) → calibration config
  declared+hashed → calibration (sealed never touched) → exam (sealed
  commitment verified, then runtime load; score once; rerun refused).
- `make_media.py` — after scoring: hello/walk/bow freeze before→after
  video `out/step7_neve_fix_hello_walk_bow.mp4` + verification sheet;
  appends hashes to results/ledger (no rescore).

## Run
```
python3 run_step7_neve_fix.py calibration   # seen material, out_calibration/
python3 run_step7_neve_fix.py exam          # SCORE ONCE, out/ — do not rescore
python3 make_media.py exam
```
Exam cells: {hello,walk,bow} × {freeze, shallow, foot-skate,
wrong-word, shuffled, clean} + abstain {dance, sit, novel} = 21 cells.
