# Race40 — AIGRIM tests + analytic-attention motion-token LOCO
Owner approved local run despite check. Original repo unmodified
(git clean after). Protocol RACE40_PROTOCOL.md sha dcccad63,
pre-registered before scoring, no tuning after.

Local Aigrim: npm test ALL TESTS PASS (xor/moons/circles 1.0,
spiral 0.7, determinism OK). Examples cnn/datatypes/optimizers/
sweep/transformer all exit 0. Analytic transformer loss
2.3063 -> 0.00957 (full numerical-grad 0.924).

LOCO mean MAE: aigrim 24.762, copy 22.13, shuffled-token 26.930,
oracle-token ceiling 24.190. Spacing ratio 0.0, corr -0.014,
boundary16 1.064 (observer only). Bars B1/B2/B3 FAIL, B4 PASS.
Step3 FAIL stands, no rescue.

Diagnosis: analytic attention really trains — train loss
4.17 -> ~0.30 vs shuffled control 1.41, and B4 beats shuffled.
But greedy generation collapses to 1 unique token in 3/5 folds
(2 milestone, 7 waking): frozen warped pose, spacing 0. And the
oracle-token ceiling (held future encoded) itself loses to copy
24.19 > 22.13, so PCA8 + kmeans64 flow-token channel is too
lossy to carry acting — channel failure before model failure.
AIGRIM answer partly there: training engine yes, acting
knowledge no. Next honest: richer continuous motion head /
delta tokens + clean licensed data, fresh protocol.
Video actual|aigrim|copy idle 60f/24fps verified.
Owner verdict UNJUDGED, likeness UNKNOWN.
