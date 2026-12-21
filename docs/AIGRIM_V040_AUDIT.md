# Aigrim v0.4.0 fresh run + WeightSpace/trainAdam audit

Owner approved running fresh Aigrim v0.4.0 locally (2026-12-17).
Clone `~/workspace/aigrim-fresh/`, HEAD `ef2e2bd`, unmodified
(git clean after runs). Claims treated as cosmetics; code + local
runs are the evidence.

## What was run

- `npm test` — ALL PASS (xor/moons/circles acc 1.000, spiral
  0.700 train=test, determinism OK, benchmark 175217 samples/s).
  Test still covers only MLP + determinism; no transformer,
  trainAdam, or WeightSpace test exists in the repo.
- Self-contained examples exit 0: datatypes, optimizers
  (Adam SLOWER to 99% than SGD here: moons 84 vs 5 epochs),
  cnn (shapes acc 1, train=test), transformer (analytic
  2.3063 -> 0.00957), sweep (best identical across 1/2/4
  workers; 4.7s -> 4.2s only), slm-retrain (test PPL
  22.22 -> 2.89, 7.7x, 38s; generation still gibberish).
- `examples/gpt2-aigrim-retrain.mjs` and
  `examples/weightspace.mjs` FAIL exit 1 from a fresh clone:
  both read hardcoded `~/workspace/slm/...` weight
  files that are not in the repo. The README's 2414x/4976x
  GPT-2 and WeightSpace PPL claims are therefore NOT
  reproducible from the repository. Reading the example code:
  the "GPT-2" model is TinyTransformer(50257, d=2) — one
  attention layer, no positional embedding, no MLP — baseline
  PPL 50274 is ~random over vocab, trained/tested on
  overlapping handful-of-words sentences. Multiplier is
  memorisation of a tiny word set from a random baseline,
  not evidence about real GPT-2/DistilGPT-2. DistilGPT-2
  medium-model claims have no code or data in the repo at all.

## trainAdam (src/aigrim.js:425) — proven narrow, already integrated

- Code: correct Adam (bias correction, eps 1e-8) over
  analyticGrads, all parameters. Gradcheck by us: 368 params,
  max abs err 6.5e-10 vs central finite differences —
  analytic backprop is genuinely correct.
- Scope bounds in code: ONE token sequence per call, epochs =
  steps on that same sequence, no minibatch/dataset API, no
  LR schedule, no clipping, no weight decay. On our probe
  (same init/tokens) Adam lr0.05/200 steps reached train loss
  0.198 vs analytic SGD lr0.5 0.0022, and held-out tokens got
  far worse (2.41 -> 10.18): single-sequence training
  memorises/overfits; Adam is not automatically faster.
- Verdict: real organ, same as race41/42 already use (full
  Q/K/V analytic backprop + Adam lr 3e-3 in torch). Nothing
  new to integrate; importing the JS version would lose
  batching, x/y/t positional channels, and continuous head.

## WeightSpace (src/aigrim.js:446) — standard math, claims unproven

- interpolate/taskVector/applyVector/merge are plain linear
  weight arithmetic (model soup / task vectors). Identities
  hold up to float error (interp a=0.5 == applyVector 0.5;
  a=1 differs from B by ~4e-17 float noise).
- Hard limits in code: only dicts of 2D matrices. 1D bias
  vectors crash (`row.map is not a function`), scalars crash,
  shape mismatch silently yields NaN, extra keys in B are
  silently dropped. UAI checkpoints (1D biases, LayerNorm,
  conv/nd tensors) cannot be edited by this code as-is.
- prune: per-tensor threshold with `<=` cut — prunes MORE
  than the requested fraction (50% prune zeroed 3/4 of one
  matrix, 2/2 of another); returns dense arrays, no sparse
  storage, so no size saving in code.
- quantize: per-tensor int8 grid then dequantised back to
  dense JS floats — small weights are killed (0.001 -> 0 next
  to max 1.0) and the return value is not compressed at all;
  "4x compression, PPL unchanged" is not realised or tested
  by this function.
- limits/safeApply: hard-coded alpha clamps by parameter
  count (tiny 0.5 / small 0.75 / medium 0.75 / big 0.5),
  negative alpha (task subtraction) clamped to 0. The tiers
  are constants with no derivation, test, or data in repo;
  "measured" DistilGPT-2 dial numbers have no generating
  code/data here. As a safety idea (clamp + report applied
  alpha) it is sane; as measured limits it is cosmetics.
- Verdict: NOT integrated. Linear weight interpolation is
  already trivial in torch; Aigrim's version adds 2D-only
  restrictions and silent-failure modes. Using it on race42
  checkpoints post-hoc (alpha chosen on burned LOCO folds)
  would be tuning after scoring. If weight-soup/task-vector
  is ever tried for UAI it needs a fresh pre-registered
  protocol (e.g. soup of seeds within a fold, alpha fixed
  before scoring) — and it cannot create unseen acting
  knowledge the checkpoints do not contain.

## Bottom line

Fresh v0.4.0 runs; proven help unchanged: analytic attention
backprop + Adam + deterministic seed/sweep patterns, all
already in race41/42. New claims (GPT-2 multipliers,
WeightSpace dials/limits, int8 4x) are not reproducible from
the repo and not integrated. Step3 unseen-acting FAIL stands;
bottleneck remains acting data + direction learning, not
weight editing or optimizer choice.
