# Race32 step3 fix seed-relative delta dynamics — FAIL kept, fix attribution PASS
Protocol RACE32_PROTOCOL.md sha b7563f59 pre-registered before scoring.
Owner continue fix. LOCO unseen each loop, seed context 0-2, gen 3..62.
Identity offset constant separate channel: lives in seed panel pixels,
never projected; motion state d=proj(P_t-P_seed), d_seed=0, velocity
proj(P_2-P_1). Unit test: constant offset added to seed context leaves
velocity unchanged. No external intelligence.

## Mean panel MAE (5 held loops, lower better)
| copy | template | race31-main control | main delta+gain | main nogain | velocity-only | +attention | +helper | +shuffled | +JEPA(id-const) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **22.13** | 29.89 | 37.90 | 24.04 | 27.36 | 22.33 | 24.02 | 31.99 | 32.02 | 27.79 |
Per held main/copy: idle 12.96/12.92, making 15.30/15.25,
milestone 40.02/30.59, waking 43.66/43.64, working 8.26/8.24.
Mean spacing corr main 0.08 (bar >0.5), JEPA 0.23.

## Bars (re-registered before scoring, same B1-B3 as race31)
B1 main<copy FAIL, B2 main<template PASS, B3 spacing FAIL.
B4 attention beats main PASS (24.02<24.04, tiny), helper FAIL
(31.99, beats shuffled 32.02 only), JEPA FAIL vs main.
B5 fix attribution PASS: main 24.04 << race31 control 37.90.
Step3 PASS requires B1+B2+B3: **FAIL, no rescue.** Step4 NOT RUN.

## Diagnosis
Fix worked as representation: identity no longer destroyed — 4/5 loops
main within 0.05 MAE of copy instead of race31 +15..+25 disaster.
But cross-loop delta direction is mostly wrong: inner-LOCO horizon
gains shrink to 0.03-0.07 mean in 4 folds (model honestly learns
near-copy), so motion added is tiny and spacing corr stays ~0.08.
Milestone fold is the exception that kills B1: inner gains (fit without
milestone) reach 0.88 mid-horizon, applied to unseen milestone delta
dynamics explode to 40.02 vs copy 30.59; velocity-only arm there is
31.47 and mean 22.33, near copy — B-term (mean-reversion to seed pose)
is the harmful part cross-loop, velocity channel is safer.
Helper horizon-bias residual is harmful unseen (31.99): inner residual
bias does not transfer. JEPA identity-constant 27.79 better than
race31 JEPA 35.72, still worse than main/copy.
Next honest step (not tuned here): velocity-only delta dynamics as
main candidate + per-fold gain safety cap from inner worst-case, or
phase-conditioned dynamics; re-register bars before scoring. Seen-loop
memorised replica and LOCO generalisation remain separate claims.
Video actual|main|attention idle LOCO 60f/24fps 1440x480 verified.
First run OOM-killed at video stage after all folds scored; rerun with
memory-light checkpointing reproduced identical numbers (deterministic),
runtime 533s. Tests race32 2 OK. Owner verdict UNJUDGED.
