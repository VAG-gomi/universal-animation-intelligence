# Race31 roadmap step3 learned construction generalisation LOCO — FAIL kept
Protocol RACE31_PROTOCOL.md sha f53e5298 pre-registered. Owner continue.
LOCO unseen each loop, seed context panels 0-2, generate 3..62, macroblock
pose coef 30x30x45, cached race26 panels. No external intelligence.

## Mean panel MAE (5 held loops, lower better)
| copy | template-ID | main PC-dynamics | +attention | +helper | +shuffled helper | unanchored | +JEPA |
|---:|---:|---:|---:|---:|---:|---:|---:|
| **22.13** | 29.89 | 37.90 | 37.32 | 48.03 | 50.41 | 50.49 | 35.72 |
Per held main/copy: idle 35.91/12.92, making 34.38/15.25,
milestone 37.79/30.59, waking 48.60/43.64, working 32.81/8.24.
Mean spacing corr main -0.06, JEPA 0.04, template 0.08 (bar >0.5).

## Bars
B1 main<copy FAIL, B2 main<template FAIL, B3 spacing FAIL.
B4 attention beats main PASS (37.32<37.90), JEPA beats main PASS
(35.72<37.90), helper FAIL (48.03, worse than main; beats shuffled
50.41 only). Step3 PASS requires B1+B2+B3: **FAIL, no rescue**.
Step4 animate-reality integration NOT RUN per protocol.

## Diagnosis
Seed deviation vs train global mean contains unseen loop identity/
framing offset; dynamics trained on own-mean deviations rotate that
offset as if it were motion -> construction destroys identity.
Helper/unanchoring removes seed residual = removes identity here
(unanchored 50.49 worst), opposite of race28 seen-loop where seed
residual was memorisation error. Attention/JEPA genuinely improve
main but cannot rescue wrong state representation.
Next honest step (not tuned here): seed-relative delta-state dynamics
with identity offset held constant as separate channel, velocity from
seed context; identity/motion separation before construction (design
Engine E), then re-register LOCO bars.
Video actual|main|JEPA idle LOCO 60f/24fps 1440x480 verified.
Tests race31 2 OK. Runtime 572s. Owner verdict UNJUDGED.
