# Race33 confidence-gated velocity dynamics — FAIL kept
Protocol RACE33_PROTOCOL.md sha 9c8e9acc pre-registered before scoring.
Owner: give confidence. LOCO unseen each loop, seed 0-2, gen 3..62.
Identity constant in seed pixels (race32), velocity-only dynamics,
confidence gate tau=0.3: per bucket(6x10) x element(30x30x45) inner-
LOCO direction cos>=0.3 MOVE at gain clip[0,1], else UNKNOWN hold 0.
No external intelligence.

Gate behaviour: moved fraction 13.2-15.3% of elements, UNKNOWN hold
84.7-86.8%, mean cos of moved 0.52-0.57, mean gain moved 0.73-0.95
(vs global horizon gain mean 0.010-0.059 — confident elements really
do move near-full, unsure hold). Spacing median ratio conf 0.0060 vs
global-gain 0.0036 (1.7x more movement), shuffled 0.0051.

## Mean MAE (5 held loops)
| copy | velocity ungated | velocity global-gain | confidence-gated | shuffled conf |
|---:|---:|---:|---:|---:|
| **22.13** | 25.65 | 22.22 | 22.57 | 22.66 |
Spacing corr conf -0.029 (global 0.074), spacing ratio conf 0.006.
Per held conf/copy: idle 13.13/12.92, making 15.44/15.25,
milestone 32.27/30.59, waking 43.66/43.64, working 8.35/8.24.

## Bars
B1 conf<copy FAIL, B2 conf<global AND <shuffled FAIL (beats shuffled
22.57<22.66, loses global 22.22), B3 spacing corr>0.5 FAIL,
B4 not-paused ratio>=0.5 FAIL. Step3 FAIL, no rescue, step4 NOT RUN.

## Diagnosis (corrected by RACE31-33_AUDIT.md)
Confidence gate works mechanically. Oracle audit: full coef channel
carries spacing ratio 0.45-0.65 — channel is NOT empty. Paused
motion chain: PC-K48 projection drops oracle ratio to 0.12-0.23,
cross-loop velocity direction cos ~0.33 idle, rollout eigen-decay
(|v| 423->3 by t59) drops ungated ratio to 0.027, gain/gate
shrinkage of cumulative delta to 0.006. Design limits, no scaling
bug; FAIL stands. Inner-LOCO
direction agreement also transfers weakly: confident elements move
more and beat shuffled placement, yet still hurt vs near-copy global
gain unseen (milestone worst). Next honest step: confidence gate on
a channel with real spacing magnitude (phase-trajectory advance /
full-detail residual channels), re-register bars; not tuned here.
Video actual|confidence|global-gain idle LOCO 60f/24fps 1440x480
ffprobe verified. Tests race32+33 3 OK. Runtime 167s.
Owner verdict UNJUDGED.
