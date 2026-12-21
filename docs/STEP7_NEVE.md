# UAI Step 7 — Verification / Repair on Neve CC0 (builder report)

**Verdict: PARTIAL — 21/22 cells PASS, 1 FAIL kept (`hello_freeze`).**
Generic downloaded Neve CC0 model, **not her**; likeness **UNKNOWN**;
owner eye **UNJUDGED**; not acting; solar **1/5 UNKNOWN unchanged**.
Even a clean sweep would have capped at PARTIAL-mechanical (protocol §0.4):
builder/verifier sessions are not distinct (D5) and the plan is a labelled
stand-in, not a Step 5 executive artifact (§0.2). No Step 8, acting,
likeness, or form-fix claim is authorised by this run.

Protocol: `docs/STEP7_NEVE_PROTOCOL.md`, sha256
`a62d362d593295aab229c4ee670444586ccbe3d5b47af3e80d33949eac8d6858`
(verified at exam start). Builder code: `examples/step7_neve/`
(verifier `eb7c0d45…`, repair `ff6732e9…`, scorer v1.0.0 `adf3d414…`,
construct `4e5b267c…`, orchestrator `b6b3e7b4…`, rig_map `60daf0df…`).
Scored **once**; no rescore. Calibration (seen material, different
params/seeds/spans, `out_calibration/`) ran 21/21 before the exam and is
not exam evidence.

## Deviations / downgrades first

1. **D5 independence not shown.** Builder session
   `7840e72d-21cb-4db0-beab-e204ddd69e9b`; verifier session id was not in
   the builder handoff (recorded UNKNOWN). Fault parameters/seeds and
   novel abstain words were builder-chosen, not verifier-withheld/sealed.
2. **Plan stand-in.** No Step 5 plan artifact bytes were supplied; each
   word's plan is an authored packet (targets, tolerances, rig_map,
   protocol sha, forbidden parts) with a real canonical sha256 computed
   before construction and recomputed after (hello `8cb6eb4d…`,
   walk `8be2fd2e…`, bow `f2522fe3…`; full hashes in ledger). D4
   placeholder-hash defect is designed out; §0.2 cap still applies.
3. **Walk foot-skate interpretation.** Plan is in-place, root stationary,
   stance foot travels backward at declared speed (0.7543 m/s); skate =
   residual vs declared stance travel per contact (bar < 0.02 m), not
   absolute planted translation. Hello/bow skate = planted-foot centroid
   drift range (bar < 0.02 m). Recorded in plan.
4. **Shuffled repair abstains** (protocol §4.2): order withheld, poses
   symmetric/cyclic, no reorder attempted. Detection+abstain scored PASS;
   repair bar N/A-abstain. Reorder-repair is untested.
5. **Freeze detector threshold 13 frames** (injected span 18f = 31.6%),
   calibrated because bow's planned hold plateau + slow edges measured
   11f constant at eps 0.5 mm in calibration; eps tightened to 0.2 mm
   (plateau then 9f). A 12-frame freeze would be missed — bound kept.
   Jump thresholds calibration-frozen: clean max jump_mean 0.052,
   shuffled min 0.118 → threshold 0.080 (exam clean hello 0.0596,
   shuffled min 0.1741).
6. **Geometry hash per Blender batch** (clean/faulted/repair/render),
   not re-measured per cell; track-level repair has no geometry access
   (repair.py imports math/copy only, opens no files). Blender hash
   excludes recomputed vertex normals (parallel rounding flips observed
   in calibration run 2, geometry falsely flagged); source NORMAL
   accessor is covered by the extended VRM hash (attributes + indices +
   morph targets + images + materials + nodes + skins + accessors +
   VRM extension).
7. **Left-sketch attestation** uses
   `examples/design_sketch/settei_sketch.webp` sha256
   `b7243fcd…` pre=post, never opened for writing; the protocol does not
   name the permanent-left file, so identity of that file is not
   established here.
8. One instance per (word × fault) cell (protocol minimum), not the
   researcher's larger matrix. Reversed-clip control not run.

## Exam results (per word × fault, no pooling)

57 frames/clip, 24 fps. Faults: freeze span frames 20–37 (18f);
shallow scale 0.40 toward neutral; foot-skate root-Y ramp
hello/bow 0.09 m, walk 0.14 m; wrong-word rotated source
(hello←bow, bow←walk, walk←hello); shuffled seed 20261221+len(word),
withheld from repair; clean control.

| word | fault | detected | rounds | amp ratio pre→post | key event pre→post | verdict |
|---|---|---|---|---|---|---|
| hello | freeze | freeze | 3 | 1.0155→1.0045 | 0.5268→0.5268 | **FAIL** post-repair bars |
| hello | shallow | shallow | 1 | 0.416→1.0084 | 0.5125→0.5268 | PASS |
| hello | foot-skate | foot-skate | 1 | 1.0156→1.0156 | 0.5268→0.5268 | PASS (drift 0.09→0.0 m) |
| hello | wrong-word | wrong-word | 0 abstain | — | — | PASS |
| hello | shuffled | shuffled | 0 abstain | — | — | PASS (jump_mean 0.3575) |
| hello | clean | none | 0 | 1.0156 | 0.5268 | PASS |
| walk | freeze | freeze | 1 | 0.9882→0.9882 | 0.5→0.5 | PASS (periodic copy) |
| walk | shallow | shallow | 1 | 0.4048→0.977 | 0.5→0.5 | PASS |
| walk | foot-skate | foot-skate | 1 | 1.2268→1.02 | 0.5→0.5 | PASS (residual 0.0281→0.0002 m) |
| walk | wrong-word | wrong-word | 0 abstain | — | — | PASS |
| walk | shuffled | shuffled | 0 abstain | — | — | PASS (jump_mean 0.1958) |
| walk | clean | none | 0 | 0.9882 | 0.5 | PASS (residual 0.0031 m) |
| bow | freeze | freeze | 1 | 0.8995→0.8413 | 0.5089→0.4911 | PASS |
| bow | shallow | shallow | 1 | 0.40→0.9998 | 0.5089→0.5089 | PASS (pitch 22→55°) |
| bow | foot-skate | foot-skate | 1 | 1.0→1.0 | 0.5089→0.5089 | PASS (drift 0.09→0.0 m) |
| bow | wrong-word | wrong-word | 0 abstain | — | — | PASS |
| bow | shuffled | shuffled | 0 abstain | — | — | PASS (jump_mean 0.1741) |
| bow | clean | none | 0 | 1.0 | 0.5089 | PASS |
| dance | abstain-word | — | 0 | — | — | PASS derived abstain, 0 frames |
| sit | abstain-word | — | 0 | — | — | PASS derived abstain, 0 frames |
| spin | abstain-word (novel) | — | 0 | — | — | PASS derived abstain, 0 frames |
| kneel | abstain-word (novel, extra) | — | 0 | — | — | PASS derived abstain, 0 frames |

Clean false alarms: **0/3**. Detection: **15/15** fault cells correct
class (freeze localisation overlap 18/18). Repairable repairs passing
plan bars: **8/9**. Wrong-word abstain 3/3, shuffled detect+abstain 3/3,
derived abstain 4/4 through the same `handle_word` registry entry
(packet/material/motor availability trace in ledger; no literal
dance/sit list).

### The FAIL, traced (ledger_trace_fix: wrong section, not from zero)

`hello_freeze`: detection correct (run 18f, span 20–37), amplitude/key/
reversals/signature all in tolerance post-repair, but freeze_run
**grew 18→24 frames** over 3 repair rounds (spans [20,37]→[19,38]→
[18,39]) and rounds exhausted. Wrong section: freeze repair slerp-
interpolates between boundary poses, but hello's wave period is
≈9.3 frames and the 18-frame span is ≈2 wave periods, so the two
boundary poses are near-identical and interpolation is near-constant —
it manufactures a longer freeze. Calibration span 15–32 had differing
boundaries and passed, masking this. Fix for a future fresh run (not
applied/rescored here): oscillatory words need plan-derived wave
regeneration inside the frozen span (as walk already uses periodic
copy from the faulted clip), or interpolation plus plan wave
oscillation. Exam material is burned for that claim; a re-run needs
fresh fault instances under a new protocol hash (protocol §8).

## Solar 5 cells (per cell, discipline only — solar stays 1/5 UNKNOWN)

C1 detection charged 22/22; C2 diagnosis charged 22/22; C3 repair
charged 21/22 (drained on hello_freeze); C4 non-damage charged 22/22;
C5 ledger charged 22/22 (complete fields, real hashes; D5 noted).
No pooled solar total is claimed; stop-at-5/freeze honoured per cell
(repair stopped at bars-met, abstain, or 3 rounds).

## Geometry unchanged

Blender geometry hash identical across all batches:
`3db5ae35b23bb1fd7aca189e45fc860d1970e273603b66c8a9b249e9b1534100`
(5915 verts, 9101 faces, shape-key coords, UVs, weights, materials,
bone rest). Neve VRM sha256 pre=post
`e63696d83a75d02d977f1687ac635d7a4a7ed6e00a6caa6ceb66bb4aec27f306`;
extended VRM geometry hash pre=post (ledger). Blend at start:
`examples/open_source_character/out/open_source_character.blend`
sha256 `07541ad8…`. Morph max |value| = 0 and audit-bone (fingers/
eyes/clavicles/gun/toe-end) local-rotation deviation = 0 in every
faulted clip. No form fix, no blocky substitute, sketch file untouched.

## Repair whitelist (D2)

Repair inputs only: word, plan+hash, diagnosis, measures, faulted pose
track, neutral pose from plan. No clean clip/parameters, injection
record, or shuffle seed reaches repair (module imports math/copy,
opens no files). Freeze repair interpolates/copies from the faulted
clip itself; shallow scales by plan_target/measured_amplitude
(hello ×2.40, walk ×2.47, bow ×2.50 — derived, bounds [1,3]);
foot-skate subtracts measured drift. Repaired segments are not
bit-identical restorations (e.g. bow freeze peak pitch 49.5° faulted
→ 46.3° repaired vs 55° clean, ratio 0.8413 within ±20%).

## Files

- Code: `examples/step7_neve/{rig_map.json, construct_neve_blender.py,
  verifier.py, repair.py, scorer.py, run_step7_neve.py, make_media.py,
  README.md}`
- Exam out: `examples/step7_neve/out/{results.json, ledger.json,
  event_log.json, media_state.json, tracks/, render_frames/,
  step7_neve_hello_walk_bow.mp4, verification_sheet.png}`
  (video: hello freeze / walk foot-skate / bow shallow, before→after;
  hello after still shows the failed freeze repair — kept honest)
- Calibration out: `examples/step7_neve/out_calibration/` (seen
  material, not exam evidence)

## Not authorised next

No Step 8, no acting/likeness/her claim, no form fixes, no rescore or
retune on this exam material, no owner-eye ask without the owner's
word in chat (protocol §10.3). A future attempt needs: distinct
verifier session sealing fault params/novel words, Step 5 plan
artifact or explicit stand-in ruling, hello freeze wave-regeneration
fix, fresh fault instances, new protocol hash.
