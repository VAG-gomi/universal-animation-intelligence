# Race-5 protocol, part B — nonlinear latent predictor (pre-registered)

Written and hashed BEFORE any race-5 part-B scoring run, CMU training
run, or result inspection. No clip, architecture, hyperparameter, seed,
horizon, threshold, or selection rule may be changed after seeing
results; failures and negative results are kept. Prior results
(race-2/3/4) stand unrescored and untuned. Follow-up needs a new
protocol. No general-UAI, pro-animation, likeness, identity,
painted-anatomy, or language-understanding claim is licensed by this
round. Evidence labels per owner rulebook; imported models/data are not
UAI models/data. CMU terms as recorded in docs/REAL_MOTION.md (free
research/commercial-product use, no direct resale; acknowledgement
mocap.cs.cmu.edu, NSF EIA-0196217); BVH files are local research
copies, not redistributed. No new download in this part.

Question (from docs/RACE4.md "next feasible"): can a small nonlinear
latent predictor, trained on CPU, beat `ridge_direct_h` on the existing
CMU clips, where the race-4 linear PCA latent predictor (514
params/horizon) lost to it on mean decoded MSE at every horizon except
h15? This part isolates nonlinearity: same clips, series, split,
horizons, origins, latent dimension (8), predictor inputs, regimes,
and metrics as race-4 sections 1 and 6, with the linear encoder/
decoder/predictor replaced by small MLPs. It is JEPA-style only in the
race-4 sense (shared context/target encoder, target latent from the
frozen encoder, prediction in latent space, decoder used only to
report decoded MSE comparable to baselines). It is not JEPA, not a
foundation model, and not evidence of representation learning beyond
this exact asset.

## 1. Data (existing clips only, identical series to race-4)

Clips (already on disk, no substitutes, no exclusions):
02_01, 05_01, 08_01, 09_01, 13_01, 16_01, 20_01, 25_01, 35_01, 49_01.
Action labels are NOT asserted from clip IDs (unverified); clips are
identified by subject/trial only. Series: hips-relative 14 joints x 3
coordinates = 42 dims (race-4 joint list/order), every 4th BVH frame
(30 fps), T-pose frame 0 excluded, chronological 60/40 split
(split = int(0.6 * T)). Horizons h in {1, 4, 8, 15, 30} sampled frames
(~33/133/267/500/1000 ms). Test origins t: max(split, 4) <= t < T - h.
Short clips with no test origins at a horizon (known from race-4:
09_01 at h15/h30, 08_01 at h30) are recorded null with per-horizon
denominators, never substituted. Metric: MSE over all 42 coordinates
per clip (hips-relative file units squared), mean over clips with
non-null values; win = strictly lower MSE than the named baseline at
that horizon/clip.

## 2. Methods compared (fixed here)

- persistence: x_t. 0 params.
- linear: x_t + h * v_t, v_t = x_t - x_{t-1}. 0 params.
- ridge_direct_h: race-3 pooled direct form, 2 params/horizon/clip,
  ridge lambda = 1.0, fitted per clip on train origins
  (3 <= t < split - h): (x_{t+h} - x_t) = a * (h * v_t) + b * a_prev.
- nonlinear_latent: section 3. Exact parameter counts in section 3.

No other method is scored in this part. Race-4 linear-latent numbers
may be cited descriptively from examples/race4/results.json; they are
not recomputed or rescored here.

## 3. Nonlinear latent predictor (architecture and training fixed here)

Standardisation: per-coordinate mean/std fitted on the autoencoder
training frames only; std floored at 1.0 where train std < 1e-8 (the
3 hips coordinates are identically 0 after relativisation). Mean and
std are stored non-trainable values: 42 + 42 = 84. The autoencoder
operates in standardised space; decoded predictions are
de-standardised before MSE.

Autoencoder (trainable):
- encoder: 42 -> 32 (tanh) -> 8 (linear latent z).
  Weights/biases: 42*32+32 = 1376; 32*8+8 = 264. Encoder total 1640.
- decoder: 8 -> 32 (tanh) -> 42 (linear).
  Weights/biases: 8*32+32 = 288; 32*42+42 = 1386. Decoder total 1674.
- autoencoder trainable total: 3314.

Latent predictor, one per horizon h (trainable):
- input [z_t, z_t - z_{t-1}] (16 dims, same information as race-4),
  16 -> 32 (tanh) -> 8 (linear), output = predicted delta
  z_{t+h} - z_t (residual form, fixed here); predicted latent is
  z_t + delta.
  Weights/biases: 16*32+32 = 544; 32*8+8 = 264. Total 808/horizon.

Exact parameter accounting (imported 0 throughout):
- trainable, one horizon (AE + one predictor): 3314 + 808 = 4122.
- trainable, all five horizons (AE + 5 predictors): 3314 + 4040 = 7354.
- stored values incl. standardisation: 4206 (one horizon),
  7438 (all horizons). Non-trainable stored: 84. Imported: 0.

Training (all fixed here; NumPy float64, CPU, manual backprop):
- Stage 1: autoencoder on training frames (within-clip: series[:split];
  pooled: section 4), loss = MSE in standardised space over all
  coordinates/frames. Full-batch Adam, 500 epochs, lr = 0.003,
  betas (0.9, 0.999), eps = 1e-8, L2 weight decay 1e-4 applied to
  weight matrices only (gradient += 1e-4 * W; biases exempt),
  global gradient-norm clip 5.0. No validation set, no early stopping,
  no checkpoint selection: the epoch-500 weights are the model.
- Stage 2: encoder/decoder frozen. Per horizon, predictor trained on
  train origins 1 <= t < split - h (per training clip; pooled origins
  concatenated across training clips), target delta z_{t+h} - z_t from
  the frozen encoder (stop-gradient by construction), loss = MSE over
  latent dims/origins. Full-batch Adam, 500 epochs, same lr/betas/eps/
  weight-decay/clip as stage 1. Epoch-500 weights are the model.
  If a horizon has zero train origins the predictor is null and its
  test metrics are null (recorded, never substituted).
- Initialisation: Xavier-uniform weights (limit sqrt(6/(fan_in+fan_out))),
  zero biases. Seeds fixed: autoencoder seed 17 for every fit;
  predictor seed 1000 + h for every fit. Full-batch training uses no
  shuffling, so each fit is deterministic given data and seed.
- Final training losses (stage 1 and per horizon stage 2) and fit
  wall-times are reported descriptively; they select nothing.

## 4. Regimes (both fixed here, mirroring race-4 section 6)

(a) Within-clip: per clip, autoencoder + predictors fitted on that
    clip's train split; tested on that clip's test origins. Baselines
    per clip as in section 2.
(b) Cross-clip pooled: train clips = first half of the sorted clip
    list (02_01, 05_01, 08_01, 09_01, 13_01), test clips = second
    half (16_01, 20_01, 25_01, 35_01, 49_01). Autoencoder fitted on
    pooled train-clip train-split frames (standardisation on the same
    frames); predictors on pooled train-clip train origins. Baselines
    on each test clip are fitted per test clip (ridge_direct_h uses
    the test clip's own train split) — asymmetry stated in the report,
    as in race-4.

## 5. Metrics and collapse checks (fixed here)

Per clip/horizon/regime for nonlinear_latent: decoded MSE, latent MSE
(predicted vs frozen-encoder target latent), latent MSE vs
shuffled-target negative control (target latents permuted with
numpy default_rng(7), one rng per evaluation call, permuted per
horizon in horizon order, as race-4), predicted-latent variance per
dim, predicted-latent effective rank (participation ratio of latent
covariance eigenvalues), reconstruction MSE at test origins
(decode(encode(x_t)) vs x_t, diagnosing the bottleneck separately from
prediction), n_origins. Per horizon: mean decoded MSE over non-null
clips, wins vs persistence / linear / ridge_direct_h with denominators,
best-method counts among the four methods (within-clip regime; pooled
regime reported on its test clips with the same summaries).
Registered expectation: none that licenses tuning — the nonlinear
model may still lose to the 2-param ridge_direct_h (race-4 bottleneck
cost at short horizons, small per-clip train sets, e.g. 09_01 split
22 frames, vs 4122 trainable params/horizon); pooled training may do
relatively better than within-clip. Result kept either way.

## 6. Outputs and bounds

Code src/uai/race5/latent.py (model, baselines, evaluation, runner;
runner asserts this protocol's sha256 before scoring), tests
tests/test_race5_latent.py (synthetic only; tests may use fewer epochs
via constructor arguments — experiment defaults are the protocol
values), results examples/race5/latent.json. Report docs/RACE5_B.md
written after scoring from the results file only.
Bounds: 10 clips, action identity unverified, chronological split,
hips-relative file units; BVH is solved mocap, not perception. No
tuning after scoring; any bug fix after a scoring run must make the
code match this protocol (not change it) and be recorded as a
deviation in the report. Owner eye remains final for identity/feeling.
