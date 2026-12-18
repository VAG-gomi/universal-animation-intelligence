# Race18 self-thought correction loop (machine only, no external intelligence)

Owner: "now we can fix them and we just need to use same skills and
methods we uses when we need help of thoughts" — inside the machine.
Earlier law stands: Muse/external-image-model help = cheating, FAIL.

## Thought organs inside the tool (`src/uai/race18/thought.py`)
- **Eye/research**: intake measures panel once (622x981 preserved),
  writes representation v1: coarse base DCT QDIV=2 (the blurry start),
  declared residual coefficient bank qstep=1, eye measurements
  (4x4 quadrant means + block std per 8x8 block), per-block
  residual-energy doubt map. Original NOT stored; audit clean.
- **Doubt**: ranks unselected blocks by stored residual energy
  amplified by current replica-vs-measurement mismatch — where diff
  is largest.
- **Direction**: worst 10% of blocks per iteration get correction.
- **Mathematics**: adds residual coefficients for directed blocks.
- **Verifier**: re-measures replica vs stored measurements only
  (quadrant/std mismatch), re-checks every iteration. Loop never
  touches the original after intake; `thought_loop(original_path=...)`
  raises. Stop: verifier score <0.10, or <1% improvement twice, or
  all blocks, or 12 iters (protocol pre-registered in run.py,
  sha256 in results.json).

## Owner photo result (examples/race18/)
9 thought iterations, 90% of 9,594 blocks corrected doubt-first
(first tranche mean doubt energy 67.1, falling to 1.33 by iter 9 —
doubt correctly spent itself on the worst detail first).
Stop: verifier score 0.907 -> 0.083 (< 0.10 threshold).

Deep numbers (scored vs original only after loop, outside it):
- Before thought: MAE 2.4554, PSNR 36.183 dB, exact pixels 5.13%,
  diff>5 in 11.87%, max diff 64.
- After thought: MAE 0.1395, PSNR 55.898 dB, exact pixels 73.53%,
  diff<=1 in 98.85%, diff>5 ~0%, max diff 6.
- Heatmap x10 after: near-black faint noise, no shape missing.
- NPC reconstruct from v2 alone matches loop replica; NPC refuses
  original; no-original audit pass v1+v2. Tests race18 3 OK
  (race17+18: 6 OK).

## Honest bound
Correction only used detail the eye measured and stored at intake
(declared residual bank + measurements). Thought allocated it
doubt-first; it invented nothing. Representation is large
(v1 1,448,395 B, v2 1,364,665 B) — bigger than uniform fine QDIV=16
(696,571 B, MAE ~0.32-0.57): thought fixed deeper than eye-identical,
but not cheaper. Next optimisation is budget/compression of the
bank, not a claim. Codec-like measurement reconstruction, not
semantic understanding/drawing. Learning LOCKED until owner actual
eyes PASS identity/composition/colour/line/detail/no-loss.
