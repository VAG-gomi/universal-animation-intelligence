# Race46 — snapshot-trace (TinyTunes methods): FAIL kept

Owner idea (2026-12-18): model may be reading in 1D space
with no time; light-novel motions very fast; call frames
snapshots so many shots trace everything; introduce TinyTunes
work/methods. Protocol RACE46_PROTOCOL.md pre-registered
sha256 2f0ae099 before scoring. No tuning after scoring.

## What was built
Dense snapshots: window of last 8 snapshot screens (15x15
cells, forever-2D), one prediction per panel (no K=4 chunk,
no linear interpolation, no smoothed delta), raw displacement
trace dl[t]=F[t]-F[t-1], rollout 60 steps feeding own
snapshots. TinyTunes displacement methods transferred as
method (not code): ministries with jurisdiction (displacement,
acceleration, holding, hitting, peakiness, bed/bed_dev),
missing=UNKNOWN valid mask (snapshot0/padding), appearance
ministry declared absent/UNKNOWN, story broadcast (spacing,
hold/hit fractions, bed, coherence), reconstruction-gate
auxiliary head predicting next snapshot story (NPC
consistency), bed reported not subtracted.
Arms: B snapshot_trace 27ch, C snapshot_raw 11ch (dense
snapshots, no ministries/story), D snapshot_shuffled_time
falsifier. Same temporal-conv + fork spatial model, epochs
4+2, LOCO seed panels 0-2 generate 3-62, warp seed pixels.
Refs reused declared: race44 25.93, race45 WTA best 24.46,
copy 22.13, oracle 19.24. Test test_race46 1 OK. Video
actual|trace|raw|copy idle 60f/24fps verified. Runtime
762s incl. checkpoint resume after a service restart killed
the first run at 4/15 arm-folds (compute only, bars unchanged).

## Results (mean LOCO)
- B snapshot_trace: MAE 26.8423, spacing ratio 0.2521,
  spacing corr 0.2164, boundary16 1.0359, story gate err 0.361
- C snapshot_raw: MAE 26.0867, ratio 0.3657, corr -0.1782,
  gate err 0.2922
- D shuffled_time: MAE 26.2940, ratio 0.3892, corr -0.1034,
  gate err 0.3616
- oracle 19.2446 / copy 22.13
Bars B1-B7 ALL FAIL. Step3 FAIL stands. Kill criterion
triggered as pre-registered: B and C both >= race44 control
25.93, so dense snapshots are not the unlock at this budget;
acting data (owner Q1-Q4) remains the bottleneck.

## Honest reading (no rescue)
Owner diagnosis partly visible in one channel only: spacing
correlation turns positive for trace (+0.2164 vs race44
-0.099, race45 -0.027, raw -0.178, shuffled -0.103) — snapshot
order + ministries carry timing/spacing rhythm better than
the collapsed chunk did, and shuffling time destroys that
correlation. But MAE is worse than race44/45, movement still
shrunk (ratio 0.25), ministries/story hurt MAE vs raw
(B5 FAIL), shuffled-time beats trace on MAE (B6 FAIL, order
not proven by MAE), and per-panel rollout compounds error
over 60 steps vs 15 chunk steps. Timing rhythm without
acting direction is not unseen acting; direction remains
hallucinated/not recoverable from 4 training loops.
Per-fold MAE trace/raw/shuffled/copy: idle 21.82/19.06/
20.94/12.92, making 17.84/22.04/17.21/15.25, milestone
31.58/31.21/33.48/30.59, waking 47.55/45.12/45.45/43.64,
working 15.43/13.00/14.39/8.24. No fold beats copy.
Likeness UNKNOWN owner eyes. Next: acting data under
forever-2D (Q1-Q4), not another architecture tweak; if
snapshots return, they need acting data + a direction-
preserving target, and spacing-corr is the channel to watch.
Files: src/uai/race46/run.py, tests/test_race46.py,
examples/race46/{results.json,run.log,mid.png,
actual_vs_trace_vs_raw_vs_copy_idle_loco.mp4,ckpt_*.pt}.
