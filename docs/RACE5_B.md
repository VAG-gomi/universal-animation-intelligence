# Race-5 part B — nonlinear latent predictor vs baselines (2026-12-17)

Protocol `RACE5_PROTOCOL_B.md` sha256
`974300b654168cdff9614ebd18cc513e31eaa27bf1699adb22f631b064715ab1`,
written/hashed before any part-B scoring or CMU training; no tuning
after. Code `src/uai/race5/latent.py`, tests
`tests/test_race5_latent.py` (7 synthetic tests; full suite 130 OK at
report time incl. parallel parts), results `examples/race5/latent.json`
sha256 `a708390a6be348a2f13dc12c66268904dd401774da849f7ff6b7e22fab97b2c3`.
No general/pro/likeness claim. No deviations from protocol.

Model (exact params, imported 0): standardisation mean/std 84 stored
non-trainable; MLP autoencoder 42->32(tanh)->8->32(tanh)->42,
encoder 1640 + decoder 1674 = 3314 trainable; per-horizon latent MLP
[z, dz] 16->32(tanh)->8 delta predictor 808. Trainable 4122/one
horizon, 7354/all five horizons; stored values 4206 / 7438.
Baselines: persistence 0, linear 0, ridge_direct_h 2/horizon/clip.
Training: NumPy float64 CPU, full-batch Adam 500+500 epochs, lr 0.003,
wd 1e-4, clip 5.0, seeds 17 / 1000+h, no validation/early stopping.
Whole scoring run 77 s wall on this CPU (per-clip fit 1.7-13.3 s,
pooled fit 16.0 s). Baseline MSEs reproduce race-4 exactly
(max abs diff 0.0 over 141 clip/method/horizon values), confirming
identical series/split/origins. Short-clip nulls as registered
(denominators h1/h4/h8=10, h15=9, h30=8).

## Within-clip (mean decoded MSE over clips)

| h | persistence | linear | ridge_direct_h | nonlinear_latent | wins vs ridge |
|---|---|---|---|---|---|
| 1 | 0.0586 | 0.0097 | 0.0072 | 1.0003 | 0/10 |
| 4 | 0.7842 | 0.5015 | 0.2729 | 1.1079 | 2/10 |
| 8 | 2.1044 | 3.4742 | 1.2784 | 1.2982 | 7/10 |
| 15 | 3.3032 | 11.7838 | 2.4485 | 1.9839 | 6/9 |
| 30 | 2.2089 | 30.0543 | 1.7283 | 1.8111 | 5/8 |

Verdict: nonlinearity does NOT beat ridge_direct_h overall. It loses
mean MSE at h1/h4 decisively (bottleneck, as race-4), loses h8 mean
narrowly (1.298 vs 1.278) despite winning 7/10 clips, wins h15 mean
(1.984 vs 2.449, 6/9 clips, best method on 6/9), loses h30 mean
narrowly (1.811 vs 1.728) despite 5/8 clip wins and best on 5/8.
Mean-vs-wins disagreement at h8/h30 = a few large-loss clips dominate
the mean. Vs race-4 linear latent (descriptive, not rescored:
0.405/0.493/0.823/1.953/2.832), the nonlinear model is worse at
h1/h4/h8, ~tied at h15, better at h30. Best-method counts: nonlinear
best on 0/2/7/6/5 clips at h1/4/8/15/30; ridge_direct_h 9/7/2/2/3.

Diagnosis (from registered diagnostics, not post-hoc tuning):
reconstruction MSE at test origins is large where decoded MSE is
large (13_01 4.49, 25_01 2.91, 09_01 0.78) while final AE train loss
is small (0.005-0.027 standardised MSE) — the autoencoder fits the
train segment and generalises poorly across the chronological split;
the bottleneck/generalisation cost, not latent prediction alone,
caps short horizons. No total collapse: predicted-latent effective
rank at h15 is 1.25-4.56; latent MSE beats the shuffled control on
8/9 clips at h15, exception 16_01 (4.009 vs 3.973, no signal — same
clip race-4 flagged).

## Cross-clip pooled (train 02/05/08/09/13, test 16/20/25/35/49)

Mean decoded MSE on test clips: nonlinear 1.580/1.703/2.172/2.859/
4.463 at h1/4/8/15/30 vs ridge_direct_h 0.0052/0.1597/0.7462/2.1419/
2.2143 (per-test-clip fitted; asymmetry as registered). Wins vs ridge
0/5, 0/5, 1/5, 2/5, 0/5; wins vs linear reach 5/5 only at h30 where
linear diverges. Pooled nonlinear is worse than race-4 pooled linear
latent at every horizon (descriptive: 0.918/1.025/1.456/2.108/3.801)
and worse than its own within-clip regime — pooling across subjects/
actions hurts this AE more than the extra data helps. Negative kept.

## Bound / next

10 clips, action identity unverified, chronological split,
hips-relative file units; BVH is solved mocap, not perception.
4122 trainable params/horizon still lose to a 2-param direct ridge
except h15 mean within-clip. Any follow-up (larger latent, residual/
skip decoder, sequence encoder, more clips, validation-based
stopping) needs a new pre-registered protocol; nothing here was
tuned after scoring. STATUS/README integration left to the parent
(parallel race-5 parts landing in the same tree).
