# Step 7 Neve BUG-FIX — fresh run under frozen protocol

Protocol: `docs/STEP7_NEVE_BUGS_PROTOCOL.md`
(sha256 `cbebd7695f6ebb8d2100bdd0738fe42fa04274ac48cee3e0ad9317ddbefcae16`,
frozen before builder output). Sealed faults: `sealed_faults.json`
commitment `60d096450f798a422e420bfbcd2d33d5a244aaf5f255968c71ffffc382ecf3a4`
(builder must not read it; orchestrator loads it only in exam mode
after freeze-manifest + calibration + commitment verification).
Report: `docs/STEP7_NEVE_BUGS.md`. Generic Neve CC0, **not her**;
likeness UNKNOWN, owner eye UNJUDGED, not acting, solar 1/5 UNKNOWN
unchanged, Step 8 not earned. Verdict capped PARTIAL-mechanical
(stand-in plan + independence attestation pending reviewer audit).

Wrong sections fixed (ledger trace, never zero): strict exact-schema
parser with hard abort and no defaults/aliases (20 negative tests);
scorer recomputing all bars from numeric track evidence (exact 21
cells, computed localisation, whitelist/geometry per cell, clean
abstention rejected, abstain verified from trace+listing,
hash_differs required+verified, 29 fixtures); bow serving-bone
active set; shuffled reorder repair actually tested; calibration
differing by construction (permutation-derangement wrong-word,
burned novel word); freeze manifest incl. media code before
calibration; score-once sealed exam.

## Layout
- `schema_parser.py` — exact §2 schema, hard abort, sealed/calibration modes.
- `calibration_config.json` — seen material, same shape as sealed (§2.2/§8).
- `verifier.py` — tracks+plan only (math/statistics), detector thresholds declared.
- `repair.py` — whitelist only (math/copy, no file access); hello wave
  regeneration, walk fractional-phase copy, bow pitch profile, shallow,
  skate, shuffled reorder+scale/warp.
- `scorer.py` — v3.0.0, recomputes everything from tracks/evidence.
- `fixtures.py` — 29 scorer fixtures (§6.6).
- `construct_neve_blender.py`, `rig_map.json` — carried forward from
  `examples/step7_neve_fix/` (geometry/motors unchanged).
- `run_step7_neve_bugs.py` — orchestrator: prepare → calibration → exam.
- `make_media.py` — freeze before→after video + verification sheet;
  hashed in freeze manifest before calibration.

## Run
```
python3 run_step7_neve_bugs.py prepare      # neg tests, fixtures, manifest
python3 run_step7_neve_bugs.py calibration  # seen material, out_calibration/
python3 run_step7_neve_bugs.py exam         # SCORE ONCE, out/
python3 make_media.py exam
```
Exam cells: {hello,walk,bow} × {freeze, shallow, foot-skate,
wrong-word, shuffled, clean} + abstain {dance, sit, novel} = 21 cells.
