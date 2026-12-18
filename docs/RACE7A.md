# Race-7A — JEPA short-horizon residual hybrid (direct + latent)

Protocol: `docs/RACE7_PROTOCOL.md` sha256
`8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85`
(pre-registered 2026-12-17, before scoring; no tuning after scoring).
Code: `src/uai/race7/hybrid.py`. Results: `examples/race7/hybrid.json`
sha256 `5eb73ff53049fa6b9f3bf60b5f8ae638cb38d6565830eb2017277b62646682bb`.
Tests: `tests/test_race7_hybrid.py` (10 tests).
Evidence class: EXPERIMENTAL EVIDENCE (exact assets/settings).
No general/pro/likeness claim. Failures kept.

## Setup (protocol §A, as implemented)

- Same 10 CMU clips, hips-relative 42-dim, chronological 60/40 split,
  horizons {1,4,8,15}, eval origins t ∈ [max(split,4), T−h) as
  race-5/6. JEPA architecture, training budget and seed 7 exactly as
  race-6C, reused unchanged (`race6.jepa.JEPA`, retrained
  deterministically per clip; once on pooled train clips for the
  secondary scope). Retrained `jepa_decoded` reproduces race-6C
  decoded MSE exactly (max abs diff 0.0, within and pooled).
- Arms, all fit on the TRAIN split only:
  1. `ridge_direct_h` — race-4/5/6 per-horizon direct ridge (a, b).
  2. `jepa_decoded` — race-6C ridge decoder on predicted latent.
  3. `hybrid_blend` — direct + w_h·(jepa_decoded − direct), scalar
     w_h per horizon by least squares on train origins, clipped to
     [0,1]. 1 learned parameter per horizon.
  4. `hybrid_residual_ridge` — direct + R_h([z_ctx, z_pred−z_ctx, 1]),
     ridge λ=10.0 fixed by protocol, fit to train residual
     (x_{t+h} − direct) per horizon. 33→42 = 1386 learned parameters
     per horizon.
  5. Controls: persistence, linear; shuffled-latent residual control
     (33-dim feature rows permuted on train fit AND test apply,
     seed 11, one rng stream in fixed documented order).
- Choices where the protocol was silent, fixed before scoring and
  listed in the `hybrid.py` module docstring: hybrid train origins
  t ∈ [3, split−h) per clip (exactly the origins `ridge_direct_fit`
  fits on, target inside train split); z_ctx from the unmasked x_t;
  residual-ridge bias column unpenalised (race-6 decoder convention);
  pooled direct inside the train fit is per train clip, at test time
  per test clip as race-6 (labelled asymmetry). Hybrid fits use
  in-sample train predictions, as the protocol specifies — a bound,
  see below.
- Exact parameter counts: persistence/linear 0; ridge_direct_h 2 per
  horizon (8 all horizons); JEPA shared across horizons — context
  encoder 3,792 trainable, predictor 2,384 trainable, EMA target
  encoder 3,792 non-trainable, ridge decoder 714, standardisation
  42+42 stored, shared total stored 10,766; hybrid_blend +3 per
  horizon (direct 2 + w 1), total stored 10,778;
  hybrid_residual_ridge +1,388 per horizon (direct 2 + residual
  1,386), total stored 16,318; shuffled control identical count;
  imported 0.

## Results — within-clip primary (mean MSE over 10 clips; h=15 over 9)

| method | h=1 | h=4 | h=8 | h=15 |
|---|---|---|---|---|
| persistence | 0.0586 | 0.7842 | 2.1044 | 3.3032 |
| linear | 0.0097 | 0.5015 | 3.4742 | 11.7838 |
| ridge_direct_h | 0.0072 | 0.2729 | 1.2784 | 2.4485 |
| jepa_decoded | 0.9820 | 1.0199 | 1.1233 | 1.5331 |
| hybrid_blend | 0.0116 | 0.2665 | 0.7581 | 1.4907 |
| hybrid_residual_ridge | 0.0078 | 0.2416 | 0.8746 | 1.4336 |
| shuffled_latent_residual (control) | 0.0088 | 0.3485 | 1.8233 | 3.0899 |

Per-clip wins vs ridge_direct_h: hybrid_blend 1/10, 5/10, 8/10, 6/9;
hybrid_residual_ridge 3/10, 6/10, 7/10, 6/9; shuffled control 0/10,
0/10, 0/10, 1/9. Blend weights w_h (clipped): h=1 range 0.027–0.347
(small, as expected); h=4 0.260–1.0; h=8 and h=15 mostly clipped at
1.0 (raw w up to 1.043) — on in-sample train origins JEPA-decoded
MSE is ~0.04 at every horizon, so least squares trusts the latent
almost fully at long horizons.

**Bars (fixed, per hybrid arm, no post-hoc promotion):**
- Short-horizon bar (mean h=1 AND h=4 ≤ ridge_direct_h):
  **FAIL for both arms.** Both pass h=4 (blend 0.2665, residual
  0.2416 ≤ 0.2729) but both fail h=1 (blend 0.0116, residual 0.0078
  > 0.0072). The residual arm misses h=1 narrowly (+8% vs direct);
  the blend misses clearly (+61%).
- Long-horizon retention (mean h=8 AND h=15 ≤ ridge_direct_h):
  **PASS for both arms** (blend 0.7581/1.4907, residual
  0.8746/1.4336, vs direct 1.2784/2.4485). Note this largely
  inherits JEPA's own long-horizon win (1.1233/1.5331) plus, for
  blend, w≈1; it is retention, not new short-horizon evidence.
- Shuffled control within-clip is worse than hybrid_residual_ridge
  at every horizon (0.0088 vs 0.0078; 0.3485 vs 0.2416; 1.8233 vs
  0.8746; 3.0899 vs 1.4336), so the residual correction carries
  real latent signal within-clip — but at h=1 that signal still
  does not beat plain direct.

## Results — pooled cross-clip secondary (train 02/05/08/09/13, test 16/20/25/35/49)

| method | h=1 | h=4 | h=8 | h=15 |
|---|---|---|---|---|
| persistence | 0.0313 | 0.4315 | 1.2935 | 2.5640 |
| linear | 0.0064 | 0.2832 | 1.8306 | 8.5427 |
| ridge_direct_h (per-test-clip fit) | 0.0052 | 0.1597 | 0.7462 | 2.1419 |
| jepa_decoded (pooled) | 1.7042 | 1.7219 | 1.7887 | 1.8560 |
| hybrid_blend (pooled w) | 0.0064 | 0.2792 | 1.2500 | 1.7347 |
| hybrid_residual_ridge (pooled) | 0.0059 | 0.2024 | 0.8476 | 1.7605 |
| shuffled_latent_residual (control) | 0.0057 | 0.1704 | 0.8600 | 2.3123 |

Pooled blend weights: w = 0.034 / 0.349 / 0.805 / 0.952 at
h=1/4/8/15 (532/517/497/462 pooled train origins). Per-clip wins vs
direct: blend 3/5, 3/5, 2/5, 3/5; residual 2/5 at every horizon;
shuffled 0/5 everywhere. Against the same comparisons descriptively,
both pooled hybrid arms fail h=1, h=4 and h=8 means and pass only
h=15 — **neither bar is met pooled**. The shuffled control beats
hybrid_residual_ridge on pooled mean at h=1 (0.0057 vs 0.0059) and
h=4 (0.1704 vs 0.2024) and essentially matches it at h=8 (0.8600 vs
0.8476), so pooled latent contribution is **not established** at
h≤8; only h=15 separates (2.3123 vs 1.7605).

## Honest reading / bounds

- Claim NOT earned: the short-horizon hybrid. Neither arm keeps
  direct's h=1 accuracy within-clip, and pooled both arms lose to
  direct at h=1/4/8. The race-6 failure shape is softened, not
  fixed: residual ridge brings h=1 from JEPA's 0.9820 to 0.0078,
  near direct's 0.0072, but "near" fails the pre-registered bar.
- Claim earned, bounded: within-clip long-horizon retention for
  both arms, and within-clip latent signal in the residual
  correction (shuffled control worse at all horizons). Pooled
  latent contribution not established at h≤8.
- Diagnosis visible in the numbers: hybrid weights are fit on
  in-sample train predictions where JEPA-decoded train MSE is
  ~0.04 at all horizons vs 0.98–1.53 on the test split — the
  chronological-split representation drift already named in
  race-6C. Least squares therefore over-trusts the latent
  (w→1 at h=8/15 within-clip), and the 1,386-parameter residual
  ridge is fit on as few as 4–47 train origins on small clips.
  Means are again dominated by clips 13_01/25_01.
- 10 existing CMU clips, action identity unverified, chronological
  60/40 split, hips-relative file units, 30fps sampled; BVH is
  solved mocap, not perception. Single JEPA seed (7), single
  budget, single shuffle seed (11); no tuning after scoring;
  negative results kept. Any fix (e.g. held-out hybrid-fit origins)
  would be a new pre-registered race, not a rescore of this one.
