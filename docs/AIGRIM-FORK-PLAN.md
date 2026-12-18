# Aigrim fork plan for UAI — claims first, modify if it fails

Date: 2026-12-17. Upstream pinned: `VAG-gomi/aigrim` v0.4.0 `ef2e2bd`
(downloaded fresh to `workspace/aigrim-fresh/`, pristine, MIT).
Owner ruling behind this plan: read with claims, download, and **modify
after downloading if it fails** — upstream original is never edited;
all changes live in a separate fork (`workspace/aigrim-uai-fork/`,
later its own repo/branch if owner rules), upstream kept as reference.

## 1. How the repo can help UAI — with claims, honestly graded

| Claim (README/CHANGELOG v0.4.0) | If true, UAI help | Evidence in files | Verdict |
|---|---|---|---|
| Deterministic seeded training, same seed same result | Reproducible LOCO exams, pre-registered bars, no seed luck | xorshift `rng` src/aigrim.js:3; test asserts identical MLP loss | Proven, narrow (JS MLP path; sweep timing / GPU floats / Python RNG differ) |
| Analytic attention backprop + `trainAdam` | Full learned Q/K/V training (race22 diagonal attention was ignored by machine); attacks undertraining | `analyticGrads` derivation reads correct; `trainAdam` present; no gradcheck test in repo | Half-proven: formula real, "gradchecked/~100x" unverifiable from files |
| SLM retrain 2414x–4976x held-out PPL | Proof pattern: download → load weights → retrain → held-out measure, never train on test | Example files exist; numbers are README claims, not artifacts in repo | Claim only; method pattern is the help, multiplier is not transferable to acting |
| WeightSpace edit without retraining + safety limits | Style/acting task-vectors, checkpoint interpolation, int8 phone compression, alpha dial with clamp | Algebra (interpolate/taskVector/merge/prune/quantize) is simple correct math; limits are GPT-2-measured numbers | Algebra proven; limits unproven for UAI, must recalibrate; cannot create acting knowledge |
| WASM 2.2–2.9x identical accuracy | Faster training / phone inference | Rust core is moons-MLP only, not auto-loaded (README admits) | Cosmetic as engine; speed demo only |
| Parallel sweep, deterministic merge | Honest config exams in parallel | Merge-by-index real; worker hardcodes MLP + toy datasets | Pattern proven, scope cosmetic |
| WebGPU matmul + CPU fallback | GPU training/inference in browser/phone | Correct WGSL kernel, connected to no model, device recreated per call | Exists, disconnected |
| CNN 100% shapes | Eye features | Fixed hand kernels, maps summed to 2 numbers, spatial location destroyed, train=test | Cosmetic; opposite of UAI need |
| Python bindings | Bridge into UAI Python pipeline | 44-line 2-input MLP subset, different RNG | Overstated |
| Fastest small/medium/browser-edge | Compute | No comparator/benchmark artifact | Cosmetic |

**Bottom line with claims:** even if every claim were true, Aigrim helps
as *training/inference infrastructure* — deterministic, analytic-attention,
sweep, WeightSpace, edge speed. It does **not** supply acting knowledge,
x/y/t positional encoding, continuous motion output, or target formulation.
Race42 already showed the bottleneck: cumulative-target fixes still FAIL
(MAE 26.54 vs copy 22.13, shuffled 26.34, oracle 19.24) — channel carries
acting, model/data/target do not yet. Faster training on a noise target
only reaches frozen shrinkage faster.

## 2. Fork rule: verify claim → keep / modify / drop

Every upstream claim gets a test in the fork before it is used in UAI
reporting. Pass = keep as-is. Fail = modify in fork (never upstream),
re-test. Cosmetic = drop from claims, keep code only if useful.
No train=test evaluation anywhere in the fork; held-out is the habit.

## 3. Keep proven (do not rewrite)

- Seeded xorshift `rng` + deterministic init/order discipline.
- `analyticGrads` derivation structure (softmax Jacobian, residual split,
  Q/K/V projection gradients) as reference implementation.
- `trainAdam` update pattern (bias-corrected Adam over analytic grads).
- Sweep merge-by-index pattern (results placed by config index).
- WeightSpace algebra: interpolate / taskVector / applyVector / merge /
  prune / quantize (pure weight math, correct as written).
- Numerically stable softmax; naive `conv2d` as correctness reference.
- MIT licence + attribution; upstream pinned, fork versioned separately
  (e.g. `0.1.0-uai`), fork claims never attributed to upstream.

## 4. Modify in fork (the actual work)

New code in new files (`src/uai-*.js` or Python twin) so upstream diff
stays readable and mergeable. In priority order:

### 4.1 Continuous input, no discrete vocab (kills 1D squeeze)
- Replace token embedding lookup with learned linear projection of a
  continuous per-cell feature vector: delta-flow, cumulative flow,
  anchor RGB, TRACE confidence/unknown, S_t channels.
- One token per (x, y, t) cell — never flatten body motion into a 1D
  token sequence (owner 1D-limitation diagnosis, race40/41).

### 4.2 Positional identity x/y/t/phase/channel
- Fourier + learned embeddings for x, y, t, phase, channel (owner
  1D–5D dimension law: identify dimension, never squeeze below it).
- Relative-position bias in attention scores from (dx, dy, dt);
  locality bias learnable/weakened, not fixed hard pre-blocking
  (race41 audit: fixed bias cut effective keys to ~165/675).
- Attention mask causal in **t only**; spatial attention bidirectional
  within same/past t. Current causal-by-sequence-order imposes an
  arbitrary raster order on space — that is a bug for 2D, fix it.

### 4.3 Architecture completion
- Multi-head attention, ≥2 layers, feed-forward block, pre-LayerNorm,
  biases in Q/K/V/output, residual scaling. (Upstream: single head,
  single layer, no FFN/norm/biases.)
- MLP family generalised from hardwired 2 inputs to arbitrary
  in/out dimensions, or dropped in favour of the transformer path.

### 4.4 Continuous output + right target
- Regression head outputting cumulative flow (K-frame) / smoothed
  velocity / phase — **not** raw next-delta (race41 audit: next-delta
  ≈ noise, persistence ~1.9x worse than predicting zero, shrinkage
  to frozen is MSE-rational).
- Loss: foreground-weighted MSE + anti-shrink spacing term
  (race42 form), rollout-aware phase-B training on own predictions.
- Generation clip matched to training target range (race41 mismatch).

### 4.5 Real batching / training loop
- Dataset + minibatch API, gradient accumulation, persistent Adam
  state across batches (upstream `trainAdam` resets m/v every call
  and takes one sequence), LR schedule, gradient clipping,
  checkpoint save/load including RNG + optimizer state, early
  stopping on validation (never test), resume-identical test.
- Backprop: extend analytic grads to new architecture **and** ship
  the missing gradcheck test (finite-difference vs analytic) in-repo;
  autograd (PyTorch) allowed as reference/compute path with identical
  architecture/loss/bars declared pre-scoring (race42 amendment form).

### 4.6 Data pipeline with held-out discipline
- Loop-blocked splits (LOCO), no overlapping-window leakage,
  provenance per record (actual animation only, 0 own-output),
  identity/anatomy as step1+2 observers only (never gate/shrink),
  dimension probe redesigned form (per-cell, loop-blocked,
  equal feature budget, UNKNOWN allowed — race42).
- Acting data is the real unlock: clean licensed subsets + own
  consented capture (owner Q1–Q4 still open; fork plan does not
  assume those permissions).

### 4.7 Speed layer — only after correctness
- Typed arrays (Float32Array) instead of nested JS arrays/allocations.
- Connect WebGPU matmul to the model (persistent device/pipeline),
  generalise WASM core beyond moons-MLP, or drop both claims.
- Benchmark artifact in repo: same workload vs numpy/PyTorch,
  hardware named, tolerance stated (GPU f32 ≠ bit-identical CPU).
- Sweep worker generalised to fork configs (not hardcoded MLP/toys).

### 4.8 WeightSpace recalibrated for UAI
- Task vectors per acting style/checkpoint, interpolation dial,
  int8 quantize for phone — with alpha limits **measured on UAI
  held-out loops**, not GPT-2 numbers. `safeApply` clamp kept.
- Bound kept: weight edits cannot create knowledge (upstream's own
  tiny-tier note); dial only after a checkpoint that already acts.

### 4.9 Eye/CNN and surface honesty
- Learned conv channels preserving spatial maps, or keep TRACE eye;
  delete sum-collapse feature path from UAI use.
- Update `aigrim.d.ts` / API docs to declare transformer, analytic
  grads, WeightSpace, fork modules; README claims = measured only.

## 5. Tests — held-out first (fork acceptance)

Unit/mechanics:
1. Gradcheck analytic vs finite-difference, every parameter block.
2. Determinism: same seed → identical loss/weights; checkpoint
   save/resume → identical continuation.
3. Positional ablation: shuffle x, shuffle y, shuffle t separately —
   each must hurt; if not, position is not being used (1D relapse).
4. Continuous overfit: tiny set memorised (sanity), then held-out.
5. Mask test: future t cannot influence past; spatial order
   permutation within t does not change result (no raster causality).
6. Sweep determinism: parallel results identical to serial by index.
7. WeightSpace: alpha=0 identity, alpha sweep on held-out,
   quantize error bounded and measured.

UAI exam (pre-registered bars, fixed before scoring):
8. LOCO unseen acting vs copy / shuffled-time / oracle ceiling:
   MAE, spacing ratio, spacing correlation — same bars family as
   race41/42 so results are comparable, failures kept.
9. Rollout 60 panels: no freeze (spacing ratio), no ghost
   (boundary observer), identity observer report only.
10. Speed benchmark artifact before any speed claim is repeated.

## 6. Sequence and kill criteria

- Phase 0 — verify fresh v0.4.0 claims locally (tests/examples,
  gradcheck written by us). Owner approved running fresh locally
  2026-12-17; that run is separate from this plan.
- Phase 1 — minimal fork: continuous input + positional + mask fix +
  continuous head + batching, small scale, LOCO exam.
  Kill criterion: if shuffled-time still ≥ main (race42 pattern),
  stop architecture tweaks — bottleneck is data/target, not engine.
- Phase 2 — training scale (more steps, sweep configs, checkpointing).
- Phase 3 — acting data (only with owner Q1–Q4 rulings).
- Phase 4 — speed/WeightSpace/phone, claims only with artifacts.

## 7. What this fork will not claim

- No acting knowledge from Aigrim; no generalisation from train=test;
  no speed/identity numbers without benchmark artifacts; no upstream
  SLM multipliers transferred to animation; likeness UNKNOWN until
  owner eyes; step3 FAIL stands until a held-out exam passes.
