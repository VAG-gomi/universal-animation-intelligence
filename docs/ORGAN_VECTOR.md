# Organ-vector feedback — FAIL kept, saturation fixed, direction not established

Untried fix: unsaturated per-section (6) x per-part (K=12) v1 organ
VECTOR field correcting direction, replacing scalar gain that
saturated to uniform x1.278. Protocol
`docs/ORGAN_VECTOR_PROTOCOL.md` sha256 6b38e4c148e2... (amendment 1
from verifier handoff incorporated before scoring). Team verifier +
independent reviewer. Runtime 214.1s, tests 4 OK. No downloads,
Q1-Q4 unanswered, loops burned (LOCO = validation), owner UNJUDGED,
likeness UNKNOWN, step3 unseen FAIL stands.

## What connected
TRACE speed-error vector (norm share 0.55-0.68), S_t coherence perp
vector (0.22-0.27), JEPA-trust-weighted ridge section-predictor error
(0.09-0.19; raw trusts 0.26-1.24 by horizon, mean-normalised),
CORA per-section multiplier, efficiency per-section multiplier,
identity applied ZERO (never-gate). Executive vector EXACTLY ZERO
in all folds: rig pivots start at (0,0) cumulative-delta state, so
inward direction from seed pivots is zero — executive inert, owned
bug, not rescored (burned loops, no retune). Fix for any future run:
inward from part centres (lab/fg), not seed state.

Saturation audit B0 PASS: clip-binding fraction 0.0 all folds,
signal CV trace 1.07-1.19 / jepa 1.22-1.53, shuffled field differs.
Saturation collapse genuinely fixed; signals vary per part/section.

## Results (mean 5 validation folds)
| Arm | warp MAE | spacing | corr | direction cos |
|---|---|---|---|---|
| initial | 24.490 | 0.126 | 0.050 | 0.0010 |
| vector | 28.649 | 0.400 | 0.040 | -0.0010 |
| amount-matched | 29.576 | 0.519 | 0.126 | 0.0028 |
| transfer | 27.862 | 0.357 | 0.076 | 0.0029 |
| sign-flip | 24.166 | 0.172 | 0.023 | -0.0057 |
| copy | 23.208 | 0.000 | 0.000 | 0.0000 |
Shuffled organ vectors (20 draws): cos p95 0.0374, corr p95 0.2226.
Iteration spacing 0.126 -> 0.360 -> 0.400 (no melt overshoot;
boundary excess -0.0099 vs initial 0.0038).

Bars: B0 PASS, B1 FAIL, B2 FAIL, B3 FAIL, B4 FAIL (cos -0.001 <
initial, << shuffled p95+0.005, < amount+0.005), B5 FAIL,
B6 PASS, B7 PASS (transfer log-err 1.221 < 2.181, amount only),
B8 leakage bitwise PASS. Overall pass=false, kill criterion
triggered: per-section organ direction sense NOT established.

## Diagnosis
Amount moved (spacing 0.126->0.400), direction did not (cos ~0,
shuffled vectors score higher cos by chance allocation). Same
pattern as race51/feedback/organ-feedback: organs judge amount and
coherence, not acting direction. Warp worsened vs initial in 5/5
folds at spacing cost. Allowed claim only: unsaturated organ-vector
feedback runs, does not saturate or melt, raises spacing amount;
direction/acting/unseen/likeness NOT established. Next honest step:
owner per-section labels or acting data Q1-Q4, or Exam B; fix
executive inward source before any future organ run. Do not retune
weights on burned loops.

Files: `src/uai/organ_vector/`, `tests/test_organ_vector.py`,
`examples/organ_vector/results.json`,
`examples/organ_vector/actual_vs_initial_vs_vector_vs_copy_idle.mp4`
(actual | initial | vector | copy; owner judges).

## Reviewer bounds (independent recomputation)
Summary/bars exact match, protocol sha matches, pass=false, kill
triggered (B4). Amount-matched beats vector on spacing/cos/corr:
direction allocation hurt, not merely neutral. B0 narrower than it
sounds: executive+identity both exactly zero, signal stats raw
iteration-0, applied TRACE share ~0.60-0.74 (gain along generated
direction, cannot rotate). Executive zero cause confirmed: rig
pivots are displacement relative to anchor, seed pivots all (0,0).
Claim ceiling: non-uniform, permutation-sensitive, clip-non-binding
field pushing spacing amount only.
