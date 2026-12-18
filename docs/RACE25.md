# Race25 — after learning, replicate what it saw (owner correction)

Owner: raw TRACE overlay shown; needed only after learning could the
model replicate what it saw. So: no raw trace overlay in the replica.
Learned model + ONE seed panel only. No external intelligence, no
own-output training.

## Learned from TRACE actual loops
Training material: race20 `.uai` representations of the 5 actual
avatar loops (sha256 in results.json) + race24 TRACE summaries
(mean confidence gate 0.882).
- Pose-coefficient space: 30x30 macroblocks x 45 low-freq DCT
  channels. Construction adds coefficient deltas to the seed panel
  (expression/area change, no warp, no centroids).
- Per-macroblock/channel oscillator: spectral theta per channel
  (median period 120 panels = loop harmonic), amplitude RMS map
  (40,500 values, TRACE-confidence gated), delta sign-flip rate
  **0.274**, delta lag-1 corr **+0.254** — delta is NOT strongly
  anti-correlated at macroblock scale; loops are acted phase
  progressions, not stationary oscillation.
- Phase manifold: PCA K=80 (declared criterion var-frac >= 0.94;
  achieved 0.945) of pose-deviation trajectories.
- Generation (seed only): seed panel identifies (loop, phase) on
  the learned manifold; model advances phase along the learned
  trajectory; coefficient deltas relative to seed are added to the
  seed panel. Pure oscillator ablation: seed-only, v0=0 (single
  panel cannot determine velocity sign), amplitude-limited.

## Seen-loop replication (train all 5, seed = idle panel 2 only, 60 panels)
Seed correctly identified: loop=idle, phase=2.
- Phase replica MAE **11.936** vs copy-seed **12.921** — beats copy.
  PSNR 19.78 dB, spacing replica median 0.659 vs actual 2.193,
  spacing corr **0.968** (timing shape right, magnitude low:
  low-freq macroblock construction cannot carry high-freq detail).
- Oscillator ablation MAE 16.529, spacing corr -0.340 — FAIL kept.
- Bound: seen-loop = memorized phase-trajectory advance, NOT novel
  acting. It replicates what it saw because it saw it in training.

## LOCO generalization (held loop never trained, seed panel 10, 60 panels)
FAIL kept, all loops: phase MAE 25.0-59.1 vs copy 10.6-48.8.
Seed identification picks the wrong loop every fold (mostly
milestone_level_up): cross-loop phase transfer does not work yet;
applying another loop's acting trajectory to the seed is worse
than copying the seed. No generalization claim earned.

## Files
examples/race25/actual_vs_learned_replica_idle.mp4 (left actual,
right learned replica, no overlay), mid PNG, results.json,
owner_verdict_form.json UNJUDGED. Tests race25 3 OK.
Next honest step: identification doubt gate (abstain/damp when loop
distance margin is small) + high-frequency detail channel, before
any unseen-loop replication claim.
