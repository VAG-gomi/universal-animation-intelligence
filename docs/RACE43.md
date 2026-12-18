# Race43 — Aigrim-UAI fork + LOCO exam: FAIL kept

Owner tapped "Build Aigrim-UAI fork + LOCO exam". Protocol
RACE43_PROTOCOL.md pre-registered (amendments pre-scoring,
compute only, zero folds scored before each).

## Fork built
`workspace/aigrim-uai-fork/` (0.1.0-uai, MIT attribution):
upstream v0.4.0 ef2e2bd files unchanged (diff vs pristine
aigrim-fresh: only FORK.md + new uai-transformer files; upstream
never edited). New `src/uai-transformer.js`: continuous
per-(x,y,t) cell input (no vocab, no 1D squeeze), learned x/y/t
positional embeddings, learnable relative (dx,dy,dt) bias,
t-causal mask (spatial bidirectional), 2 layers x 4 heads,
pre-LN, FFN, biases, continuous cumulative-flow head,
reverse-mode autodiff, persistent Adam, checkpoint serialize.

Fork tests (`node test/uai-transformer.test.mjs`): ALL PASS
- T1 gradcheck 126 entries, maxErr 4.81e-10
- T2 determinism identical; checkpoint resume identical
- T3 shuffle posX/posY/posT each hurts held-out
  (base ~0.0000 -> x 0.0089 / y 0.0048 / t 0.0037)
- T4 future t cannot influence past (maxPast 0); past influences
- Upstream `npm test` in fork: ALL TESTS PASS

## LOCO exam (Python twin, torch autograd declared)
Axial twin (spatial SDPA layer2 + temporal per cell), d24,
epochs 3+2 (amendment 4, undertraining bound), data/target/
loss = race42. Mean LOCO:
- main MAE 27.11, spacing ratio 0.184, corr -0.111
- shuffled_time MAE 24.96, ratio 0.071, corr -0.085
- oracle_cum MAE 19.24, ratio 0.951, corr 0.775
- copy MAE 22.13
- race42 main was 26.54 / 0.203 / -0.113
Bars: B1-B4 FAIL, B5 fork tests PASS, B6 (beat race42) FAIL.
Step3 FAIL stands, no rescue. Kill criterion triggered again:
shuffled beats main — architecture fork did not create unseen
acting direction; bottleneck remains acting data/target.
Boundary median main 1.113 vs copy 1.099 (observer only).
Runtime 2457s. Video 60f/24fps verified. Likeness UNKNOWN.

Files: examples/race43/{results.json,run.log,mid.png,
actual_vs_main_vs_copy_idle_loco.mp4,ckpt_*.pt},
src/uai/race43/run.py, tests/test_race43.py (1 OK).
Next: acting data (owner Q1-Q4), not another architecture tweak.
