# Reviewer — UAI Step 7 Neve Fix (independent, refutation pass)

**Verdict: CONFIRM the builder's downgrade — at most PARTIAL-mechanical
demonstration, fresh-material claim burned; one additional downgrade
found (wrong-word calibration match, §4 below). No upgrade, no rescore.**
Generic downloaded Neve CC0 model, **not her**; likeness **UNKNOWN**;
owner eye **UNJUDGED**; not acting; solar **1/5 UNKNOWN unchanged**;
Step 8 not earned, needs owner ruling. As scored once: 20/21 cells PASS,
`bow_freeze` UNKNOWN — but the 9 freeze/shallow/foot-skate cells ran on
prior-exam fault defaults, not the sealed fresh instances, so that table
is a demonstration on as-run material, never a fresh-material verdict.

Reviewed: protocol `docs/STEP7_NEVE_FIX_PROTOCOL.md`, builder report
`docs/STEP7_NEVE_FIX.md`, prior report `docs/STEP7_NEVE.md`,
`examples/step7_neve_fix/out/{results.json,ledger.json,event_log.json,
media_state.json,tracks/}`, calibration out, code
`examples/step7_neve_fix/*.py`, and — as reviewer only —
`sealed_faults.json`. Material is burned; nothing was rebuilt, rescored,
or rerun. All recomputation below is from the stored results/ledger/tracks.

## 1. Hashes and artifacts (recomputed)

- Protocol sha256 `0814a639…43bc` — matches freeze anchor. Sealed file
  sha256 `9d610a67…b6ee` — matches commitment; file untouched since freeze
  (mtime 07:15Z, before builder code 07:18–07:22Z).
- Code hashes match ledger/results: verifier `bf743bf2…`, repair
  `59c8ecb5…`, scorer v2.0.0 `cad4185b…`, orchestrator `34a1fe1d…`,
  construct `4e5b267c…`, rig_map `60daf0df…`. Only `make_media.py`
  differs (`c92ff326…` now vs `cbd183bd…` at scoring) — disclosed
  post-scoring presentation fix, no score path.
- Plan hashes recomputed from ledger `plan_canonical` (canonical JSON,
  sort_keys): hello `fcce836f…`, walk `173e30d2…`, bow `37343b51…` —
  all match, real not placeholder. Plan is a labelled stand-in (no Step 5
  artifact bytes) — PARTIAL cap stands (§0.2).
- Geometry: Blender hash `3db5ae35…4100` identical pre/post in every
  track batch (clean/faulted/repair/render), 5915 verts / 9101 faces;
  morph max |value| = 0 and audit-bone deviation = 0 in all faulted and
  repaired clips. Neve VRM sha256 recomputed `e63696d8…f306` = ledger
  pre=post; extended geometry hash `2136aa6e…7c` pre=post in ledger.
  Left sketch `examples/design_sketch/settei_sketch.webp` recomputed
  `b7243fcd…bb3` = ledger pre=post. No geometry/form change found;
  never blocky; sketch untouched as far as hashes show (permanent-left
  file identity itself remains as named there, not independently proven).
- Video exists: `step7_neve_fix_hello_walk_bow.mp4` sha256
  `bda8bcb3…ca6` = ledger; ffprobe: h264, 360×480, 24 fps, 342 frames,
  14.25 s (= 6 × 57). Sheet png sha256 `c603c1b3…ad7` = ledger; visually
  labelled "Neve CC0 generic (NOT her)", likeness UNKNOWN, owner eye
  UNJUDGED, solar 1/5, bow freeze UNKNOWN shown. Minor: sheet header
  says "mode exam / PARTIAL 20/21" without the burned qualifier — the
  builder report carries it; the sheet alone overstates freshness.
- Video is from scored tracks: `media_state.json` before-poses equal the
  faulted pose_frames exactly; after-poses equal `batch_repair1.json`
  exactly and hash to the ledger `repaired_pose_sha256` for all three
  words; exported repair tracks differ only by ≤5.1e-7 quat rounding.
  Render frames: 57 per before/after clip, 342 sequence frames.

## 2. Parser bug — confirmed against the sealed schema (reviewer read)

Sealed keys are `freeze_span_inclusive` (hello [21,39], walk [16,35],
bow [22,42]), `shallow_scale_toward_neutral` (0.46/0.38/0.44), and
`foot_skate_root_y_ramp_m` (0.115/0.155/0.065). The orchestrator alias
sets (`freeze_span/freeze_range/freeze_frames/freeze`;
`shallow_scale/shallow_factor/shallow`;
`skate_ramp/foot_skate_ramp/skate/foot_skate/root_y_ramp_m/skate_ramp_m`)
contain none of those three spellings, so `_per_word` returned nothing
and the hardcoded fallbacks fired: freeze [20,37], shallow 0.40, skate
0.09/0.09/0.14 — exactly the prior exam, as the builder reported.
`results.json` deviations and event seq 4 log all 9 defaults at scoring
time; the defect was disclosed, not hidden. Wrong section confirmed:
fallback-to-defaults instead of hard-abort, no published schema contract.
Also missed: `plan_wave_period_frames_approx` (9.8) — derived
28/2.85 = 9.8 instead, coincidentally identical; no effect.
Construction params, plan targets, wrong-word mapping, shuffle seeds
(918273645/564738291/1029384756) and novel word `crouch` **were** parsed
from sealed and match the sealed values in the ledger. Sealed values do
differ from prior exam and prior calibration on every span/magnitude/
seed/mapping/novel word (freshness attestation holds; retained constants
57f/24fps/walk cycles 2.0 disclosed). The sealed material is burned:
loaded in exam mode (event seq 3–4, commitment verified before parse).

Consequence kept whole: freeze/shallow/foot-skate evidence (9 cells) is
against prior-exam instances with fresh construction parameters. It
demonstrates the repair mechanisms; it does not test them on fresh fault
instances. §8 applies: at most PARTIAL-mechanical, new protocol hash +
new sealed file + fresh instances for any re-attempt.

## 3. Recomputation of scored claims (as-run material)

- Per-cell verdicts: 21 cells, 20 PASS + `bow_freeze` UNKNOWN; scorer
  `cells_fail=1` counts the UNKNOWN as non-pass — honest, no pooling.
  Detection 15/15 fault cells correct class; clean false alarms 0/3
  (detected None, 0 rounds each); derived abstain 3/3 (dance/sit/crouch,
  0 frames, "ABSTAIN — no clip", same `handle_word` registry entry, no
  literal dance/sit list in repair/verifier); wrong-word abstain 3/3;
  shuffled detect+abstain 3/3; max rounds 1 (≤3).
- Post-repair plan bars from ledger measures: amp ratios in [0.80,1.20]
  and freeze runs ≤11 for all 12 repairable+clean cells (hello freeze
  18→3, walk 18→0, bow 18→6; bow clean plateau 9f kept visible).
- §5.6 hello freeze, recomputed independently from repaired
  `hand.R` head track over as-run span [20,37]: reversals **3** (bar ≥2),
  excursion **0.1408 m** (bar ≥0.08), raised fraction **1.0** (bar ≥0.80);
  faulted span excursion 0.0. Method `wave-regeneration-from-plan`,
  phase anchors [17,18,19,38…44] outside span, transform logged
  (phase −0.5869 rad, amplitude scale 0.9169, period scale 1.0381).
  Prior FAIL mode (18→24f interpolation freeze) did not recur — as a
  mechanism demonstration on the aliased prior span.
- §5.7 non-identity, recomputed from clean vs repaired pose tracks with
  the protocol's exact definitions: hello active {RightForeArm},
  RMS_active **17.0341°**, coverage 1.0, segment hash differs — PASS;
  walk active 8 bones, RMS_active **1.2996°**, coverage 1.0, hash
  differs, transform +0.40f phase shift + arm-swing scale 0.9347 — PASS,
  no exact restoration; bow active set **empty** (max clean movement
  from span start 4.185° < 5°), RMS/coverage UNKNOWN, hash differs —
  UNKNOWN kept, never upgraded. Diagnostic only (not a rescore): on the
  sealed bow span [22,42] the clean active set would be non-empty, so
  the UNKNOWN is partly an artifact of the default span sitting on the
  plateau; whether the sealed instance would have passed is unmeasured
  and must not be claimed.
- Solar per cell recomputed: C1 21/21 charged, C2 21/21, C3 20 charged +
  1 unknown (bow_freeze), C4 21/21, C5 21/21 — matches builder. Caveat
  kept: C1/C2/C3/C5 charges for the 9 default-instance cells are
  demonstration-only. Solar stays 1/5 UNKNOWN; no promotion.
- Calibration: config hash `fcc73ee9…68f` declared/hashed before sealed
  load (exam event seq 1–2: fixtures → calibration hash → calibration
  verified 21/21 → commitment → sealed load); exam code refuses to load
  sealed unless calibration passed with matching hash; calibration mode
  never loads sealed (`sealed_file_loaded: false`, code-path audit).
  Calibration 21/21 and fixtures 11/11 as recorded, including hello
  interpolation fixture FAIL (reversals 0, excursion 0) and exact-copy
  fixture FAIL (RMS 0, identical hash). Calibration freeze numbers in
  the report match calibration results (hello rev 3 / 0.1566 m /
  RMS 17.73°; walk RMS 1.38°; bow RMS 3.08°). Bound: calibration ran
  twice (walk shift 0.45f→0.40f after a thin skate margin) on seen
  material — allowed by §8, but only the final run's artifacts survive;
  the first run is report-only evidence.
- Sessions: builder `ba04565e…` ≠ verifier `4d054e93…` in ledger,
  results, protocol, and sealed file. This reviewer is a distinct
  session. **Independence attestation still absent**: I audited code
  paths, not the builder session record, so non-reading of the sealed
  file by the builder agent is not attested. §9 honesty cap stands
  regardless of bars. Parser-default behaviour is consistent with
  non-reading (a reader would have used the real keys), but consistency
  is not attestation.

## 4. Additional downgrade found by reviewer

**Calibration reproduced the sealed wrong-word mapping exactly.**
Calibration `wrong_source` = {hello←walk, walk←bow, bow←hello} =
sealed `wrong_word_source`, identical. Protocol §8: "an exact
calibration match to a sealed fault instance fails that cell
(independence), however it arose." The builder could not check this
without reading sealed values; now checked: the 3 wrong-word cells pass
mechanically as run, but their independence fails §8 literally (only two
rotations exist, so coincidence is plausible — the protocol explicitly
does not excuse it). All other calibration fault instances differ from
sealed (spans, shallow 0.437 vs 0.46/0.38/0.44, skate, seeds, novel
`somersault` vs `crouch`); partial construction matches (wave_amp 21°,
stride/target 0.42 m) are single parameters, not whole instances.
Net fresh-and-independent cells are therefore fewer than the as-run
20/21 suggests; the PARTIAL-mechanical cap already covers this, and no
cell verdict is upgraded or rescored.

Smaller bounds, kept: scorer trusts orchestrator-asserted inputs
(`whitelist_ok: True` hardcoded, `localisation_ok` asserted 1.0 for
non-freeze cells, geometry as one global bool) — the boundary holds by
code audit (repair imports math/copy, opens no files, receives
plan+diagnosis+faulted poses+neutral only; verifier math/statistics,
tracks+plan only; no sealed/clean/injection/seed path found), not by
scorer verification. Shuffled repair abstains (reorder untested);
walk skate is the recorded in-place residual interpretation; geometry
hash is per Blender batch, not per cell.

## 5. What survives, what does not

Survives recomputation, as mechanism demonstration on as-run material:
hello wave regeneration beats the aliased span (reversals/excursion/
raised/freeze-run/RMS all pass with margin); walk fractional-phase copy
is non-identical by the predeclared bar (RMS 1.30° ≥ 1.0°, coverage 1.0);
detection/clean/abstain controls behave; geometry/VRM/sketch unchanged;
ledger/hashes/video honest and complete, downgrades disclosed at
scoring time. Repair and scorer code carry forward from the best ledger.

Does not survive as claimed evidence: any fresh-material fix verdict
(9 cells on prior defaults), wrong-word independence (§8 match),
bow freeze non-identity (UNKNOWN), independence attestation (absent),
Step 5 plan provenance (stand-in). Likeness UNKNOWN, eye UNJUDGED,
solar 1/5 UNKNOWN, Step 8 not earned — all kept whole.

## 6. Next honest step

Owner ruling first; nothing here authorises Step 8, acting, likeness,
form fixes, rescore, or reuse of revealed/default instances. A future
attempt, in order: (1) new protocol hash publishing the **sealed schema
key contract** and requiring parser **hard-abort on any missing sealed
field** (no defaults anywhere); (2) new sealed file + fresh fault
instances from a distinct verifier session, with calibration checked
against sealed by the reviewer including wrong-word mapping; (3) Step 5
plan artifact or explicit stand-in ruling; (4) bow freeze span chosen so
§5.7 is measurable or UNKNOWN accepted in advance. Only the fresh proof
resets; the repair mechanisms above are the carried-forward ledger.
