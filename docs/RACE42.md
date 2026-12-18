# Race42 — resolve race41 audit issues
Owner: "Let resolve them". Protocol RACE42_PROTOCOL.md
pre-registered, sha cc20d859 (incl. pre-scoring compute
amendment: numpy run killed ~18min, zero folds scored, zero
checkpoints, shared 1.5 CPU; switched to PyTorch autograd from
existing trilogy venv, identical architecture/loss/epochs/data/
bars, same seeded init; manual numpy gradcheck retained).
No tuning after scoring. Failures kept.

## Fixes implemented (all audit items)
Cumulative 4-frame increment target (smoothed velocity x4,
residual-anchored, chunkwise generation with interpolation),
anti-shrink spacing loss lambda=0.05 log-RMS ratio, foreground
weighting w=1+4|v|/(|v|+0.25), rollout-aware phase B (own
predicted contexts + corrective targets, 240 samples/fold),
d 16->24 + LayerNorm + head init unshrunk + locality bias
weakened (-dist^2/72) + stride 1 + clip +-24 both train/gen,
dimension probe redesigned (per-cell, loop-blocked CV, equal
budget 16, UNKNOWN if best R2<=0, generating code in run.py).

## Result — FAIL kept, no rescue
LOCO mean: main MAE 26.54 vs copy 22.13 vs shuffled-time 26.34
vs oracle-cum 19.24; spacing ratio 0.203 (race41 0.165),
corr -0.113. Bars: B1 FAIL, B2 FAIL, B3 FAIL, B4 FAIL
(shuffled beats main), B5 dimension synthetic 5/5 PASS,
B6 ratio > race41 PASS narrow. Step3 FAIL stands.
Main MAE is WORSE than race41 (26.54 vs 25.69) despite fixes;
only spacing magnitude improved slightly. Per fold main
MAE/ratio/corr: idle 21.36/0.361/-0.777, making
20.78/0.182/0.583, milestone 30.69/0.017/0.005, waking
45.07/0.034/-0.315, working 14.82/0.421/-0.062. Milestone and
waking still near-frozen in generation despite anti-shrink
loss; train loss fell only ~9-13% (e.g. idle 0.586->0.534).
Implementing the audit fixes did not resolve unseen acting:
direction/phase generalisation across loops remains the root,
now with chunk-constant steps also hurting spacing correlation.

## Dimension probe (redesigned)
Synthetic known-D controls recover 1,2,3,4,5 exactly (5/5).
Real motion loop-blocked per-cell R2: D1 0.0052, D2 0.0012,
D3 0.0013, D4 -0.0016, D5 -0.0319 -> identified 1 by rule,
but best R2 explains only 0.5% of variance: identification is
weak/not meaningful, bound kept. No default-5 fallback.
Probe still cannot identify real motion dimension reliably.

Tests race42 4 OK (full-loss gradcheck float64, fg weights,
dimension synthetic, equal budget). Video actual|main|copy
idle 60f/24fps 1440x480 verified. Runtime 926s.
Owner verdict UNJUDGED, likeness UNKNOWN.
Next honest: acting knowledge/data (clean licensed + own
capture) and far more training, not another loss tweak on
5 loops; any new attempt fresh protocol.
