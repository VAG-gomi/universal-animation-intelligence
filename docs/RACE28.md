# Race28 — fix the helper: phase-specific residual channels

Owner: "Ok so we can fix the problem can't we". Race27 helper
(block DC+gain) FAIL kept. This race replaces it.

## Diagnosis (probes, coeff space, before NN)
- Residual (actual − main recon) is orthogonal to main subspace;
  local main features (laplacian, centre−blur) correlate ~0.002
  with residual. Sharpening/gain cannot recover missing detail.
- Residual PC channels sign-flip lag-1 (alpha −0.26 K320 /
  −0.45 K480). Phase-GP interpolation and main-velocity ridge
  probes: both worse than predicting zero residual (K320 MSE
  23.7–64 / 23.5 vs zero 23.0; K480 3.084+ / 3.137 vs 3.082).
  Future residual beyond ~1 panel is near-unpredictable.
- Exact identity: main generation error = resid_future −
  resid_seed. Seed-anchored construction carries seed residual
  into every panel. Helper correction = pred_resid_future −
  resid_seed; pred=0 arm (unanchored recon) included so gain
  decomposition is honest, not hidden inside "learning".

## Helper NN v2
Shared per-channel MLP over residual PC channels (280 @K320,
120 @K480): input [resid coeff now, phase Fourier 1..8, channel
index/log-eigenvalue] → next resid coeff, learned AR skip a
(−0.247 K320 / −0.154 K480; shuffled a≈0). Trained on rebuild-
error transitions, all 5 loops, excluding any transition touching
idle test horizon 3..62. Rollout 60 steps from seed resid.
Amendment v2 (after v1, declared in learn.py): per-horizon
shrinkage gate learned on validation rollouts of other 4 loops,
same procedure for shuffled control. v1 no-gate preserved in
results_v1_nogate.json. Cached: race26 panels/eig + float16 main
gen cache; runtime 305s. No external intelligence.

## Ablation MAE (lower better)
| K | main | main+helper | main+shuffled | unanchored recon | copy |
|---|---:|---:|---:|---:|---:|
| 320 | 3.1054 | 1.8228 | 1.8208 | 1.8204 | 12.9212 |
| 480 | 0.4463 | **0.4020** | 0.4029 | 0.4024 | 12.9212 |
v1 no-gate: K320 helper 1.8329, K480 0.4035.

## Add-up verification
- B1 main MAE matches race27 within .01 both K (3.1054/0.4463
  vs 3.1055/0.4477, float16 cache). B2 helper beats main both K
  (−41% K320, −10% K480). B5 spacing corr .9958/.9993.
  B6 boundary16 1.066/1.074 vs actual 1.076, no breaking.
  Videos ffprobe 60 frames 24fps 1440×480. Tests 26+27+28: 7 OK.
- B3/B4 PASS at K480 (helper beats shuffled and recon),
  FAIL at K320 (1.8228 vs shuffled 1.8208, recon 1.8204).

## Verdict: helper fixed as correction, learning not established
The double-network correction now genuinely helps main at both K
— race27 helper hurt (3.1179/0.5025), race28 helper helps
(1.8228/0.4020). But gain decomposition is honest: almost all
gain is removing seed residual (unanchoring), which the shuffled
control also gets; learned residual dynamics adds a small real
gain only at K480 and does not beat shuffled/recon at K320.
Per pre-fixed bars (B2+B3+B4 both K): NOT established. No rescue.
Seen-loop memorised main bound and LOCO FAIL stand; owner eyes
judge video, verdict UNJUDGED.

Files: examples/race28/actual_vs_main_vs_fixed_helper_K480_idle.mp4
(actual | main | main+helper), K320 same, mid PNGs, results.json,
results_v1_nogate.json, owner_verdict_form.json.
Code src/uai/race28/{learn,run}.py, tests/test_race28.py.
