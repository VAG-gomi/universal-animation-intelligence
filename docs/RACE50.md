# Race50 — motion graph whole rig path retrieval by Laban
# intention (Exam B): mechanism PASS, owner eye UNJUDGED

Domain sequence step 4 after race47 (rig PASS, phase FAIL),
race48 (goal direction real, DMP forcing decoration) and
race49 (retrieved timing real but tiny, spacing ratio
0.0807 FAIL; biomechanics proved acting is excursion-and-
return, progress timing alone cannot create movement).
Protocol RACE50_PROTOCOL.md pre-registered sha256 e78b5c43
before scoring. No tuning after scoring.

## What was built
Exam B generation, LOCO intention-descriptor proxy: seed
snapshots anchor..anchor+2 + 10-number Laban intention
descriptor only; NO goal keyframe, NO held future panel or
rig trajectory in generation. Descriptor computed from held
whole rig path = director intention proxy (declared; true
Exam B is owner-chosen moment + owner eye, UNJUDGED here).
Library = 16 training segments' whole rig delta paths
(K=12 screen parts, anatomy UNKNOWN, centroids training-
only). Motion graph: each segment split into 4 chunks
(bounds 0/15/30/45), beam search width 300 composes 4 real
chunks by cumulative offset (position-continuous, no
blended/hallucinated frames; whole-segment replay
forbidden), cost = seam velocity mismatch + chunk effort
distance, reranked by intention distance + return +
same-segment adjacency. Arms: graph_laban / graph_shuffled
(farthest-intention query falsifier) / whole_nn (single
nearest whole path) / mean_path (averaging control) / copy
/ oracle_rig. Warp seed own pixels only. Biomechanics
observer only. Test test_race50 1 OK. Video idle anchor0
copy seed | graph_laban | graph_shuffled | whole_nn
60f/24fps verified (1920x480), mid.png identity intact to
builder eye (likeness UNKNOWN owner eyes). Runtime 101.9s.

## Results (mean LOCO, anchors pooled)
- Spacing ratio: graph 0.6754, shuffled 0.8827,
  whole_nn 1.0707, mean_path 0.4560, oracle 0.8614.
  (Race49 grammar 0.0807 — excursion amount restored ~8x.)
- COM path ratio: graph 0.7864, shuffled 1.0933,
  whole_nn 1.2178, mean_path 0.5504, oracle 1.0.
  Biomech COM path graph 24.2314 vs actual 37.8246
  (race49 grammar 4.2308); jerk 0.5702 vs actual 0.8628;
  momentum-change 32.4449 vs actual 46.4549.
- Intention distance to true query: graph 1.0233,
  shuffled 1.9851, whole_nn 0.9356, mean_path 2.0100.
- Seam ratio graph 0.8836 (oracle 1.4543 — composed seams
  smoother than recorded boundary steps by this measure).
- Novelty: distinct source segments 3.35/4 mean, min
  library-path RMSE 0.8856 (whole_nn 0.0 = replay).
- Joint violations 0.0, return ratio 0.7722.
- Spacing corr graph -0.0270 (timing rhythm vs held loop
  still ~none; Exam B amount/quality, not held timing).
- Warp MAE DIAGNOSTIC ONLY (not a bar): graph 25.0271,
  shuffled 25.4723, whole_nn 24.9191, mean_path 24.1776,
  copy 23.2084, oracle 20.1748. Generated acting does not
  reproduce the held future and loses to stillness on MAE,
  exactly the Exam A/B split: amount/quality restored,
  held direction not predicted. Claiming prediction from
  this would be false confidence.
Bars: B1 PASS, B2 PASS, B3 PASS, B4 PASS, B5 PASS,
B6 PASS, B7 PASS. EXAM B MECHANISM PASS = TRUE.
Kill criterion NOT triggered. Step3 free unseen acting
FAIL races31-49 stands unchanged regardless.

## Honest reading (no rescue)
Whole-path composition fixes the race49 wound: real
excursion chunks carry movement amount that no progress
curve on a straight path could (spacing 0.08 -> 0.68, COM
ratio 0.11 -> 0.79), intention retrieval is real (true
query adherence ~2x better than wrong-intention graph and
mean path), seams are not dominant, and paths are novel
compositions (3.35 source segments), not replay. Bounds:
(1) whole_nn beats graph on intention distance (0.9356 vs
1.0233) and amount ratios — graph buys novelty at some
adherence cost; single-segment retrieval is replay.
(2) Shuffled graph amount ratios (0.88/1.09) sit closer to
1 than true graph — amount alone is not intention; only
adherence separates them. (3) Milestone fold weak: spacing
ratio 0.3499, COM ratio 0.4168, intention distance 1.872 —
library without milestone lacks that excursion quality;
waking ratio 0.4618 also below bar individually. Graph
sparsity at 5 loops is real. (4) Descriptor proxy: query
summarises held acting in 10 numbers; an owner intention
in words must still be mapped to descriptor space and
judged by owner eye — not done here, verdict UNJUDGED,
likeness UNKNOWN. (5) Spacing corr ~0 and MAE diagnostic
losing to copy keep step3 FAIL intact: this is plausible-
amount generation under intention, not unseen prediction.
Next per domain sequence: owner-chosen Exam B moment
(e.g. hears her name / startle-shy-settle) mapped to
two-phase Laban intention + graph composition, judged by
owner eye; and/or MPC/grammar composition over graph
primitives. Acting data Q1-Q4 still unanswered, silence is
not yes; milestone/waking weakness is the data bound made
visible. Do not claim final/general UAI.
Files: src/uai/race50/run.py, tests/test_race50.py,
examples/race50/{results.json,run.log,mid.png,
copy_vs_graph_vs_shuffled_vs_whole_nn_idle.mp4}.
