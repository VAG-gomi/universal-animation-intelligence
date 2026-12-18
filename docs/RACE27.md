# Race27 — double neural networking (owner: helper learns rebuild, helps main)

Roadmap step 0 finish, checkpoint/resume, no redo. Runtime resume
405s (vs paused exact run >25min before K480 helper training):
race26 cached panels + Gram eig reused, streamed matmuls, helper
training panels subsampled stratified 60/537 declared BEFORE any
K480 helper result (12/loop, idle phases ≥63, test horizon
idle3..62 excluded), all 60×60 blocks full detail, MLP fit
72k/216k block samples. Test unchanged: idle seed panel2, 60 panels.

## Add-up verification (each step)
- var-frac K320 .9861, K480 .9984 — matches race26 exactly.
- Main MAE reproduced exactly: K320 3.1055, K480 0.4477 (= race26
  and paused checkpoint log). Copy-seed 12.9212. B1/B4/B5/B6 PASS
  both K: main beats copy, spacing corr .9956/.9993, boundary16
  1.079/1.074 vs actual 1.076 (no breaking).
- Videos verified ffprobe: 60 frames, 24fps, 2.5s each.
- Tests race26+27: 5 OK.

## Ablation MAE (lower better)
| K | main | main+helper | main+shuffled-helper | copy |
|---|---:|---:|---:|---:|
| 320 exact checkpoint (537 panels) | 3.1055 | 3.1033 | **3.1022** | 12.9212 |
| 320 resume (60 panels) | 3.1055 | 3.1179 | 3.1140 | 12.9212 |
| 480 resume (60 panels) | **0.4477** | 0.5025 | 0.5004 | 12.9212 |

## Verdict: double-network helper FAIL kept, no rescue
B2 (helper beats main) and B3 (helper beats shuffled) FAIL in
resume at both K; exact checkpoint B2 passed by 0.0022 but B3
failed (shuffled gain 0.0033 > helper gain). Diagnosis: main
rebuild error is phase/position-specific missing detail; per-block
DC+detail-gain helper cannot learn it from block-local features,
and shuffled-error helper perturbs equally — gain is not from
error learning. Helper as built does not help main. This does not
refute double networking generally; it refutes this helper
representation. Next helper would need phase-specific residual
channels (e.g. predict residual PC coefficients), not block DC/gain.

Main learned replica itself stands: K480 MAE 0.448, spacing
2.241 vs actual 2.193, corr .9993 — seen-loop memorized subspace
bound, LOCO FAIL stands, not novel acting. Owner eyes judge video;
little gate pass is owner's, not claimed here.

Files: examples/race27/actual_vs_main_vs_helper_idle.mp4
(actual | main K320 | main+helper K320),
actual_vs_learned_helper_K480_idle.mp4 (actual | main+helper K480),
mid PNGs, results.json (checkpoint + resume + bars),
owner_verdict_form.json UNJUDGED. Code src/uai/race27/{learn,run,resume}.py.
