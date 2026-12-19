# Reviewer — feedback loop (independent recomputation)

Verdict: **FAIL kept, pass=false correct.** No acting/unseen/likeness claim
supported. Owner UNJUDGED, likeness UNKNOWN, step3 unseen FAIL stands.

## Recomputation
Summary = exact mean over 5 folds for every arm/metric; iter scores/spacing,
judge AUROC, shuffled p95 (mean of per-fold p95s), shuffled score all
recompute exactly. Protocol sha256 in results
(`fa59bb66…`) matches current `docs/FEEDBACK_LOOP_PROTOCOL.md`
(run.py docstring sha `f89c6c0f…` is stale — provenance nit only).
Bars recomputed from summary: B1 F, B2 T, B3 F, B4 F, B5 F, B6 T, B7 T
=> pass=false. Logic in run.py matches protocol text.

- B1 judge AUROC 0.780 < 0.80 (though > shuffled-p95-mean 0.772). Per fold
  only waking passes (0.841 > 0.765); making_something 0.816 < shuffled
  p95 0.827, milestone 0.689 < 0.729. Judge sense NOT established.
- B2 aggregate pass is misleading: mean spacing ratio 1.351 in [0.5,1.5]
  averages fold ratios 3.99 / 0.197 / 0.106 / 0.583 / 1.881 — only waking
  in band. Log-spacing err improves in all 5 folds (2.181 -> 1.754) but
  1.754 still means ~5.8x typical amount error. Amount moved, not fixed.
- B3 cos 0.0023 > initial 0.0010 but < shuffled 0.0055; all ~chance.
  Feedback cos below shuffled p95 in every fold.
- B4 warp 30.90 worse than initial 24.49 and copy 23.21; worse than
  initial in all 5 folds. B5 spacing corr 0.025 < initial 0.050.
- B6 judge score -0.224 -> -0.070, beats shuffled -0.258, all folds.
  But score peaks at iter1 (+0.051) then declines; spacing overshoots
  0.126 -> 2.816 -> 4.233 -> 1.351. Loop unstable, final = arbitrary cap
  stop, and B6 scores with the same proxy judge that drove correction
  (circular/Goodhart), while warp/cos/corr fail. Not quality evidence.
- B7 transfer log-spacing err 1.421 < initial 2.181, improves all folds,
  no held feedback — real amount-calibration transfer. Bound: transfer
  spacing ratios 0.83/0.17/0.17/0.11/1.84 (mean 0.625 masks extremes),
  warp 26.43 worse than initial/copy, cos 0.0077 ~chance. Transfer of
  amount only, not direction/acting. Kill criterion (shuffled beats
  B3+B6) not literally triggered — shuffled wins B3 only — but with
  B1/B3/B4/B5 failing this is the race51 pattern: amount without
  direction. Do not claim acting.

## Leakage / control audit
- No held-future leakage found in correction path: judge + pipeline fit
  on training loops only (LOCO), correction sees generated deltas + seed
  state only, fear is seed t=0..2, rig centroids train-only, transfer
  theta from training-loop feedback only. Future-perturbation bitwise
  true all folds (but tested on 1 segment/fold, final states only).
- Shuffled control is NOT a pure null: (a) seed change retrains judge on
  different synthetic bad transforms, not just permuted weights;
  (b) correction uses `-dev * |w_norm|` toward good-section mean, so
  permuting weights preserves direction-to-good, good_mu/sd, signed
  knob mapping M, and per-section spacing gain. Shuffled arm is a
  reweighted distance-to-good controller — strong control, but beating/
  losing to it does not isolate learned judge weights as the sense.
  Main correction signal is distance-to-good-mean, not judge weights.
- Judge AUROC task is actual vs synthetic transforms (freeze/shrink/
  overmove trivially separable by spacing features), 1:7 class ratio;
  even a pass would not show owner-quality sense. It failed anyway.
- Inward (fear-body) knob is 0.0 in every final and transfer theta:
  inert/untested in this run. Overlapping 60-step anchors within loops
  and 5 burned loops => folds/segments not independent; no CIs.
- All 5 loops burned, Exam-B validation only; nothing here is unseen
  evidence.

## Allowed claim
Feedback/transfer moved movement amount toward actual amount on
validation loops (log-spacing err down, incl. transfer), at cost of
warp; direction, spacing correlation, judge discrimination all fail.
FAIL kept.
