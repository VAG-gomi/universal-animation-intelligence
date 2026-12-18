# Race42 + Aigrim fresh download — proven parts only, no cosmetics

Owner: "Then use it by downloading".

## Fresh download (done)
- Cloned https://github.com/VAG-gomi/aigrim.git to
  `~/workspace/aigrim-fresh/` on 2026-12-17.
- HEAD is NEW: `ef2e2bd` "AIGRIM v0.4.0: medium-model WeightSpace
  dial + safety limits documented" — not the audited `804cb49`.
  `src/aigrim.js` is now 511 lines (was 422), sha256
  `efa7cea3...` vs audited `1af3501e...`.
- New claimed parts (CHANGELOG 0.3.0/0.4.0, claims = cosmetics
  until proven): WeightSpace weight editing
  (interpolate/taskVector/applyVector/merge/prune/quantize,
  limits/safeApply), `trainAdam` for TinyTransformer, GPT-2/SLM
  retrain examples with large multiplier claims. None believed.
- Text-only read confirms proven organ still present:
  `analyticGrads` at src/aigrim.js:364, seeded `rng` at :3,
  TinyTransformer :232, new `trainAdam` :425 (analytic grads +
  Adam, single sequence — same scope bound as before),
  WeightSpace :446 (unproven).
- EXECUTION BLOCKED: the fresh clone failed a system
  execution-risk check. Its code was NOT run, imported, tested,
  or copied into UAI. Running v0.4.0 needs explicit owner
  go-ahead for this new version (earlier approval covered the
  audited 804cb49 copy only).

## Proven parts already integrated into race42 resolve
1. Analytic full Q/K/V attention backprop (Aigrim's one proven
   organ) -> race41 manual backprop gradchecked; race42 same
   architecture (d24, LayerNorm) trained with torch autograd
   per pre-scoring compute amendment, manual gradcheck kept in
   tests as reference.
2. Adam training (Aigrim Adam template; fresh trainAdam is the
   same idea) -> race42 Adam lr 3e-3, bs32.
3. Deterministic seeded init -> race42 weights initialised from
   seeded numpy init; protocol sha256 cc20d859... pre-registered.
4. Sweep merge-by-index pattern -> LOCO folds scored under fixed
   bars, shuffled-time control arm identical phases.
Not integrated (cosmetics/unproven): CNN sum-collapse, WebGPU
disconnected matmul, WASM/Python shells, WeightSpace claims,
train=test evaluation, speed multipliers.

## Race42 resolve result (scored, FAIL kept, no rescue)
All audit fixes implemented: cumulative K4 target, anti-shrink
spacing loss lambda=0.05, foreground weighting, rollout-aware
phase B, d24+LayerNorm+unshrunk head+weakened locality bias,
dimension probe redesign (per-cell, loop-blocked, equal budget).
Mean LOCO: main MAE 26.54 vs copy 22.13 vs shuffled 26.34 vs
oracle_cum 19.24; spacing ratio 0.203 (race41 0.165, B6 PASS),
corr -0.113. Bars B1/B2/B3/B4 FAIL, B5 dimension synthetic
5/5 PASS, B6 PASS. Step3 FAIL stands.
Reading: anti-shrink moved spacing ratio up but MAE got worse
than race41 (25.69) and shuffled-time beats main — cumulative
target + rollout training did not create unseen acting
direction. Oracle ceiling still beats copy (19.24<22.13,
ratio 0.95, corr 0.77): channel carries acting, model/data
still bottleneck. Real-motion dimension ID (redesigned probe):
1D, R2 0.0052 — probe explains ~nothing; reported as-is, no
default-5. Likeness UNKNOWN, owner eyes.
Video: examples/race42/actual_vs_main_vs_copy_idle_loco.mp4
(60f/24fps/1440x480 verified), mid.png, results.json.

## Next honest step
Owner go-ahead to run fresh Aigrim v0.4.0 tests/examples, then
prove or kill WeightSpace/trainAdam claims on files+tests
before any integration. Unseen acting still needs acting data
+ target/direction learning; Aigrim speed/editing claims do
not supply it.
