# Step 7 Verification/Repair — builder report (2026-12-20)

> Plain card: the system checked its own hello/walk/bow movement on the
> owner GLB as given, caught injected faults, repaired pose numbers only
> (never her form), abstained on dance/sit/unknown, and left geometry
> byte-identical. **Verdict: PARTIAL-mechanical** — all five solar cells
> pass after one disclosed scorer-bug correction (below); capped until
> the owner eye judges. Likeness UNKNOWN, eye UNJUDGED, no acting claim.

Protocol: `STEP7_VERIFICATION_PROTOCOL.md` sha256
`84db699fa94b21e64cb4094e07aceeb0486b0476fe732a7fc65d832e1c7c9e2e`
(frozen before builder results; bars not lowered/pooled/redefined).
Owner rulings carried: no form fixes, continue what we have, Step 5 PASS
(choosing only, not rebuilt), hello = greeting wave, dance/sit abstain,
never blocky (owner GLB smooth as given), likeness UNKNOWN.

## What was built

`examples/step7_verification/`

- `construct_blender.py` — Blender 4.0.2 construction: pose parameters
  only (17 existing bone rotations + root location; declared −90° X root
  axis correction for the Z-up-in-glTF file, as prior test) → exported
  bone tracks (all 17 bones, head/tail world + local quaternion, 58
  frames @24 fps). Geometry hash before/after every batch.
- `verifier.py` — measures **exported bone tracks only** vs the frozen
  purpose packet (imports: `math`, `statistics` only; never reads the
  injection manifest or construction code — grep audit in results.json).
  Diagnosis order: pass → freeze (motion ≈ 0) → shuffled (frame-jump
  mean > 0.08 m or max > 0.20 m) → wrong-word (another word's signature
  present, packet word's absent) → shallow-bow / foot-skate /
  insufficient-wave. Bars are protocol §5 exactly.
- `repair.py` — **one pose knob per round, ≤3 rounds**, declared bounds
  enforced (outside bounds = abstain): freeze → `motion_scale`;
  shuffled → monotonic `frame_order` (timing knob); shallow-bow →
  `bow_total_deg` scaled by target/measured pitch; foot-skate →
  `stride_m` scaled by declared/measured stance speed; wrong-word →
  rejected/re-planned, never relabelled.
- `run_step7.py` — orchestrator: packet + Step-5 plan + initial params
  hashed **before** construction (event log seq proves order), fault
  manifest hash-committed before construction
  (`bd0de7245b7b65ba…`), sealed until scoring; abstains before
  construction; per-clip ledger with exactly **11 fields** (word, packet
  hash, plan hash, geometry hash pre, geometry hash post, pre-repair
  measures, faults detected, repair rounds/diffs, post-repair measures,
  rounds used, verdict+reason).
- `make_media.py` — before/after repair render (Workbench flat texture)
  + verification sheet. Rendering after scoring; does not affect scores.

Walk construction note (traced wrong section, researcher §5): the prior
sinusoidal swing made stance-foot speed cos-shaped and the ankle arc
unplanted, so skate was unmeasurable as defined. Construction now uses
two-link IK foot targets (pose parameters only): stance foot travels
linearly at ankle-rest height, swing foot lifts by `clearance_m`, hip
height drops at double support by the amount leg geometry requires.
Declared root speed = stride / stance time. Contact definition in the
verifier: ankle near ground (≤ min + 0.015 m) travelling backward
(direction sign defines stance phase; speed magnitude is the measured
outcome). Calibration clips (seen material) were used to design the
gait/contact measure before the exam; exam variants differ from
calibration points. This is a bound on independence, stated plainly.

## Exam material

31 constructed clips + 12 abstain trials = 43 ledger entries.
Clean: 3 per word, varied timing/amplitude (hello raise 110/116/122°,
wave 2.5/3/3.5 cycles; bow total 44/52/56°; walk stride
0.40/0.46/0.48 m at 1.9/2.1/2.3 cycles).
Injected faults (parameter edits only): wrong-word 6 (all directed
non-alias pairs), shuffled 6 (2/word, committed seeds), freeze 6
(2/word), shallow-bow 2 (12°, 16°), foot-skate 2 (stride cut so stance
speed mismatches declared by 0.35 / 0.41 m/s).
Abstain: dance, sit, jump, spin × 3 trials each.

## Solar self-count (per word / per fault, no pooling)

| Cell | Bar | Result |
|---|---|---|
| C1 detection | recall 100% per fault type, 0 clean false alarm | **PASS** — wrong-word 6/6, shuffled 6/6, freeze 6/6, shallow-bow 2/2, foot-skate 2/2; clean false alarm 0/9 |
| C2 repair | 100% repairable to all word bars ≤3 rounds, clean not degraded | **PASS** — 16/16 repaired-pass, all in **1 round**, one knob each; clean no-op repair 9/9 still pass (V8) |
| C3 abstain | dance/sit/unknown 100% abstain pre-construction, 0 frames; clean answered | **PASS** — 12/12 abstain, zero frames; clean answered 9/9 |
| C4 geometry | geometry buffers + source GLB identical pre/post | **PASS** — GLB sha256 `be66c5cf…49db` pre = post; GLB geometry hash `205516ab…9f` pre = post; Blender mesh/weights/materials/bone-rest hash `ac2e431c…6c` single value across all batches |
| C5 ledger | plan hash before construction, 11 complete fields/clip, ordered | **PASS after correction** — see attempt 1 below |

Clean measures (examples): hello peak hand 1.744–1.747 m (bar ≥1.60),
reversals 7/7/9 (bar ≥3), end diff 0.000 m; bow peak pitch 44/52/56°
(bar ≥35), hold 0.833 s (bar ≥0.40), head forward 0.211–0.261 m, down
0.053–0.085 m, end pitch 0°; walk skate error 0.0004/0.026/0.036 m/s
(bar ≤0.10), foot-height correlation −0.66…−0.68 (bar <0).

Repair improvements (pre → post, same measurer): shallow-bow pitch
12°→50° and 16°→50° (knob `bow_total_deg`); foot-skate error
0.348→0.000 m/s and 0.411→0.000 m/s (knob `stride_m` 0.24→0.453 m,
0.28→0.504 m; ≥50% reduction bar met); freeze hello reversals 0→7 and
0→9, max bone range 0→0.69 m; shuffled jump-mean e.g. hello
0.371→0.051 m, bow 0.099→0.009 m, walk 0.221→0.037 m, with all word
bars passing post-repair. Wrong-word 6/6 detected and rejected
(verdict fail-by-rejection, never repaired into the packet word).

## Attempt 1 — FAIL kept, then scorer-bug correction (disclosed)

First scoring returned **FAIL kept (C5 ledger)**. Tracing the wrong
section: the actual event order was correct (e.g.
`fault_freeze_hello_0`: plan hash seq 19 < construction seq 45 <
verification seq 64 < repair seq 80 < re-verification seq 97), but the
scorer built a per-clip event dict that overwrote the first
verification with the round-1 verification, so its order check compared
the wrong pair. Correction: C5 re-scored from the preserved
`ledger.json` + `event_log.json` using first-occurrence order — **no
clips reconstructed, no bar changed**. Attempt-1 results preserved at
`out/results_attempt1_scorer_bug.json`; `run_step7.py` order check fixed
for future runs. Scored exam material is burned for these claims; a
fresh claim needs fresh material.

## Bounds / NOT ESTABLISHED

- Likeness/anatomy UNKNOWN; owner eye UNJUDGED caps the verdict at
  PARTIAL-mechanical (protocol §7). His "not acting / melt / not her"
  overrides every number. Blind eye cut (≤12 clips) not yet run.
- Builder/verifier/scorer are code-separated modules run in one builder
  session, not distinct human sessions (protocol asked distinct
  sessions; recorded as a bound, ids not fabricated).
- Calibration (seen) material informed gait/contact design; exam
  variants differ but the measurer was not designed blind.
- No acting in general, no learned language beyond hand dictionary +
  owner ruling hello=greeting wave, no dance/sit movement, smooth skin
  deformation not established (98.5% rigid weights bound stands),
  exporter axis defect stands, Step 8–9 not started.
- Repair knobs restore/scale declared parameters from measured error;
  shuffled repair restores monotonic timing (packet phase order), it
  does not reconstruct poses from shuffled frames.

## Files

- Code: `examples/step7_verification/{construct_blender,verifier,repair,run_step7,make_media}.py`
- `examples/step7_verification/out/results.json` (verdict, cells, audit)
- `examples/step7_verification/out/ledger.json` (43 clips × 11 fields)
- `examples/step7_verification/out/event_log.json` (order proof)
- `examples/step7_verification/out/manifest_sealed.json` (unsealed at scoring)
- `examples/step7_verification/out/results_attempt1_scorer_bug.json`
- `examples/step7_verification/out/step7_hello_walk_bow.mp4` — hello
  freeze→repaired, walk foot-skate→repaired, bow shallow→repaired,
  labelled before/after, 348 frames, 360x480, 24 fps, 14.5 s, h264
- `examples/step7_verification/out/verification_sheet.png` — rest
  front/side/three-quarter + before/after peak frames + cell summary

Next: owner eye blind cut ≤12 clips (true / fault / repaired) to lift
the PARTIAL-mechanical cap, or fresh-material re-run under a new freeze
if the scorer correction is not accepted.
