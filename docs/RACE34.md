# Race34 connected drive fix — FAIL kept, no rescue
Protocol RACE34_PROTOCOL.md sha 42bd44f1 pre-registered before scoring.
Owner fix implemented: identity anchor (seed panel pixels) + evaluator
(race30 descriptor, threshold 0.20, never in dynamics state); drive =
TRACE phase retrieval (motion signature coef cos + S_t signature) +
S_t spacing envelope + capacitor leak/release envelope + physical
secondary spring (hair/skirt bands), full delta-coef channel, no PC.
LOCO 5 loops, seed 0-2, gen 3..62, no external intelligence.

## Mean results (5 held loops)
| arm | MAE | spacing ratio | spacing corr | identity dist |
|---|---:|---:|---:|---:|
| copy | **22.13** | 0.000 | — | 0.000 |
| full | 26.80 | 0.242 | 0.112 | 0.030 |
| no_trace | 25.66 | 0.402 | 0.033 | 0.033 |
| no_st | 29.07 | 0.566 | -0.176 | 0.045 |
| no_capacitor | 27.80 | 0.317 | 0.067 | 0.035 |
| no_physical | 26.82 | 0.293 | 0.113 | 0.031 |
| no_identity_eval | 26.80 | 0.242 | 0.112 | 0.030 |
| shuffled_drive | 28.78 | 0.248 | 0.114 | 0.036 |

Bars: B1 full<copy FAIL, B2 ratio>=0.5 FAIL (0.242), B3 corr>0.5
FAIL (0.112), B4 identity bounded PASS (0.030<=0.20, =no_eval),
B5 attribution FAIL (beats shuffled 26.80<28.78, ratio < no_trace).
Step3 FAIL, step4 not run.

## What connection changed (honest)
- Not frozen like race33: spacing ratio 0.006 -> 0.242 (~40x);
  idle fold ratio 0.381, spacing corr 0.837. Drive organs move her.
- Identity preserved: descriptor dist mean 0.030 max fold 0.080,
  evaluator never intervened (max panel 0.112 < 0.20) so
  no_identity_eval identical — evaluator connected, threshold
  untriggered, not proven useful.
- S_t helps MAE (29.07->26.80) and corr (-0.18->0.11) but its
  envelope shrinks ratio (0.57->0.24). Capacitor helps MAE/corr,
  shrinks ratio. Physical ~neutral MAE, shrinks ratio.
- TRACE retrieval hurts MAE vs mean drive (26.80 vs 25.66) but
  improves corr (0.11 vs 0.03): retrieved segment is wrong acting
  (seed velocity cos only 0.01-0.23 per fold; milestone retrieved
  waking, MAE 45.38 vs copy 30.59 — worst fold).
Diagnosis: organs connected and identity safe, but drive direction/
acting unseen is wrong and envelopes shrink spacing below bar.
Connection was necessary, not sufficient. Next honest step: drive
selection/generation that matches unseen acting (not retrieval of
another loop's acting), spacing budget protected from envelope
shrink; re-register bars, not tuned here.
Video actual|full|no_trace idle LOCO 60f/24fps 1440x480 ffprobe
verified. Tests race34 3 OK. Runtime 97s. Owner verdict UNJUDGED,
likeness UNKNOWN.
