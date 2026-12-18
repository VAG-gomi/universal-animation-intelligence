# Race-6C — JEPA proper (masked latent, EMA target, anti-collapse)

Protocol: `docs/RACE6_PROTOCOL.md` sha256
`56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c`
(pre-registered 2026-12-17, before scoring; no tuning after scoring).
Code: `src/uai/race6/jepa.py`. Results: `examples/race6/jepa.json`
sha256 `41892bd812bda116e33dd068261d3b2c294f06291085214b2f72d9484ac74fd7`.
Tests: `tests/test_race6_jepa.py` (8 tests).
Evidence class: EXPERIMENTAL EVIDENCE (exact assets/settings).
No general/pro/likeness claim.

## Setup (protocol §C, as implemented)

- Context encoder E: 42→64 tanh→16. Predictor P: [z_ctx, horizon
  one-hot] 20→64 tanh→16. Target encoder E_ema: EMA of E, decay
  0.996, stop-grad, updated after every optimiser step.
- Data: same 10 CMU clips / hips-relative 42-dim (14 joints × 3) /
  chronological 60/40 split as race-5 (`race5.latent.load_series`).
  Input standardised with train-split mean/std.
- Context = x_t with joint-group masking (each of 14 groups masked
  independently with p=0.30 per example, masked dims = 0 in
  standardised space); target = x_{t+h}, h ∈ {1,4,8,15} sampled per
  origin per epoch, target always inside the train split.
- Loss = latent MSE(P(E(masked x_t),h), sg(E_ema(x_{t+h})))
  + 1.0 × VICReg variance hinge (mean over dims of relu(1−std_d))
  + 0.04 × covariance penalty ((1/D)·Σ off-diagonal cov²), both on
  the z_ctx batch. Adam lr 0.003, epochs 800, batch 64, seed 7.
  No decoder in training.
- Evaluation: decoded MSE via ridge decoder ([z,1]→x, λ=1.0, bias
  unpenalised) fit on train-split frames only with the frozen
  encoder (target-encoder latents → raw x); eval origins as race-5
  (t ∈ [max(split,4), T−h)), context unmasked. Latent MSE vs
  E_ema(x_{t+h}) plus shuffled-target control. Anti-collapse bar
  fixed in protocol: effective rank > 2 AND mean per-dim std > 0.1,
  applied to context z over test frames.
- Exact parameter counts: context encoder 3,792 trainable;
  predictor 2,384 trainable; trainable total 6,176; EMA target
  encoder 3,792 non-trainable; ridge decoder 714 separate;
  standardisation 42+42 stored; imported 0.
- Ablations, same budget/sampling draws: no-EMA (target = context
  encoder, stop-grad), no variance/covariance penalty, no masking.
- Implementation choices where the protocol was silent are listed in
  the `jepa.py` module docstring; they were fixed before scoring.
  One aggregation bug (ablation summary KeyError) crashed the first
  run after all training/evaluation printed; the fix touched only
  aggregation and the deterministic rerun reproduced identical
  per-clip numbers.

## Results — within-clip (mean decoded MSE over 10 clips; h=15 over 9)

| method | h=1 | h=4 | h=8 | h=15 |
|---|---|---|---|---|
| persistence | 0.0586 | 0.7842 | 2.1044 | 3.3032 |
| linear | 0.0097 | 0.5015 | 3.4742 | 11.7838 |
| ridge_direct_h | 0.0072 | 0.2729 | 1.2784 | 2.4485 |
| race-5 nonlinear latent | 1.0003 | 1.1079 | 1.2982 | 1.9839 |
| **JEPA** | **0.9820** | **1.0199** | **1.1233** | **1.5331** |

JEPA per-clip wins: vs persistence 0/10, 6/10, 7/10, 6/9; vs linear
0/10, 6/10, 8/10, 8/9; vs ridge_direct_h 0/10, 4/10, 8/10, 6/9;
vs race-5 latent 6/10, 6/10, 7/10, 7/9. Best method per clip:
JEPA 0 (h=1), 4 (h=4), 5 (h=8), 5 (h=15) of 10/10/10/9.
Latent MSE 1.161/1.315/1.442/1.793 vs shuffled control
2.595/2.487/2.379/2.525 — latent prediction is real, not collapsed
noise. Anti-collapse: **10/10 clips pass** (mean effective rank
4.38, mean std 1.077; worst clip rank 2.24).

## Results — pooled cross-clip (train 02/05/08/09/13, test 16/20/25/35/49)

| method | h=1 | h=4 | h=8 | h=15 |
|---|---|---|---|---|
| persistence | 0.0313 | 0.4315 | 1.2935 | 2.5640 |
| linear | 0.0064 | 0.2832 | 1.8306 | 8.5427 |
| ridge_direct_h (per-test-clip fit) | 0.0052 | 0.1597 | 0.7462 | 2.1419 |
| race-5 nonlinear latent (pooled) | 1.5800 | 1.7027 | 2.1722 | 2.8588 |
| **JEPA (pooled)** | **1.7042** | **1.7219** | **1.7887** | **1.8560** |

JEPA per-clip wins: vs persistence 0/5, 2/5, 2/5, 2/5; vs linear
0/5, 0/5, 3/5, 5/5; vs ridge_direct_h 0/5, 0/5, 2/5, 2/5; vs
race-5 latent 3/5, 4/5, 4/5, 5/5. Latent MSE 0.692/0.878/1.096/1.335
vs shuffled 1.492/1.485/1.568/1.671. Anti-collapse: **4/5 pass**;
16_01 fails (rank 1.67, mean std 0.239) — on that unseen clip the
context latent is near-collapsed by the pre-registered bar, so no
non-collapsed claim for pooled 16_01.

## Ablations (mean decoded MSE h=1/4/8/15; anti-collapse pass)

Within-clip:
- JEPA full: 0.982/1.020/1.123/1.533, rank 4.38, std 1.077, 10/10.
- no-EMA: 1.060/1.114/1.153/1.411, rank 4.49, std 1.044, 10/10 —
  EMA helps h≤8, hurts h=15 within-clip.
- no-var/cov: 1.043/1.078/1.117/1.241, rank 2.50, std 1.318, 10/10 —
  decoded MSE equal/better without VICReg terms, but effective rank
  nearly halves (4.38→2.50); the penalty buys rank, not decoded MSE,
  on this budget. Negative for the penalty as a performance term,
  kept as-is.
- no-masking: 1.084/1.130/1.329/1.666, rank 4.18, std 1.035, 9/10 —
  masking helps at every horizon within-clip.

Pooled:
- JEPA full: 1.704/1.722/1.789/1.856, rank 2.47, std 0.657, 4/5.
- no-EMA: 1.838/1.959/2.126/2.230, 4/5 — EMA helps pooled at all h.
- no-var/cov: 1.669/1.801/2.027/1.923, rank 2.38, 3/5 — mixed
  decoded, worse collapse count.
- no-masking: 1.785/1.886/2.306/2.021, 4/5 — masking helps pooled
  decoded MSE at all h.
(Latent MSE magnitudes are not comparable across variants — latent
scale differs; decoded MSE and rank/std are the comparable readouts.)

## Honest reading / bounds

- Claim earned: within-clip, JEPA beats the race-5 nonlinear latent
  on mean decoded MSE at all four horizons and beats
  persistence/linear/ridge_direct_h on mean at h=8 and h=15 (best
  method on 5/10 and 5/9 clips there); latent prediction beats the
  shuffled control everywhere; non-collapsed by the fixed bar on
  10/10 within-clip and 4/5 pooled test clips.
- Claim NOT earned: short horizons. At h=1 JEPA decoded MSE (0.982
  within, 1.704 pooled) is ~100× worse than ridge_direct_h — the
  latent bottleneck + ridge decoder cannot express near-identity
  short-step motion, same failure shape as race-5. Pooled JEPA also
  loses mean decoded MSE to persistence at h=4/h=8 and to
  ridge_direct_h at h≤8.
- Means are dominated by large-scale clips 13_01/25_01, where even
  the oracle (decoder on true target latent) decoded MSE is
  4.76–5.00 / 2.84–3.10 while decoder train MSE is 0.078/0.041:
  the frozen latent+decoder does not carry across the chronological
  split on those clips, so decoded MSE there measures representation
  drift more than prediction error.
- 10 existing CMU clips, action identity unverified, chronological
  60/40 split, hips-relative file units, 30fps sampled; BVH is
  solved mocap, not perception. Single seed (7), single budget;
  no tuning after scoring; negative results kept.
