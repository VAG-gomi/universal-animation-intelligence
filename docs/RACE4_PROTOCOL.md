# Race-4 protocol — pre-registered before scoring (2026-12-17)

Written and hashed BEFORE any race-4 download, scoring run, or result
inspection. No clip, threshold, seed, verb, method, or selection rule may
be changed after seeing results; failures/negative results are kept.
Prior results stand unrescored/untuned. No general-UAI, pro-animation,
likeness, identity, painted-anatomy, or language-understanding claim is
licensed by this round. Evidence labels per owner rulebook; imported
models/data are not UAI models/data. CMU terms as recorded in
docs/REAL_MOTION.md (free research/commercial-product use, no direct
resale; acknowledgement mocap.cs.cmu.edu, NSF EIA-0196217); BVH files
are local research copies, gitignored, not redistributed.

## 1. More CMU clips/actions, direct-horizon prediction

Existing clips: 02_01, 08_01, 16_01, 35_01. New candidate clips fixed
here, downloaded from the same BVH-conversion mirror pattern
https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/0SS/SS_TT.bvh
(subject SS, trial TT), each only if < 2,000,000 bytes:
05_01, 09_01, 13_01, 14_01, 15_01, 20_01, 25_01, 49_01.
A failed/oversize download is recorded and that clip excluded; NO
substitute clip may be chosen after seeing failures/results. Action
labels are NOT asserted from clip IDs (unverified from mirror alone);
clips are identified by subject/trial only.
Series identical to race-2/3: hips-relative 14 joints x 3 coordinates,
every 4th BVH frame (30 fps), T-pose frame 0 excluded, chronological
60/40 split. Horizons h in {1, 4, 8, 15, 30} sampled frames
(~33/133/267/500/1000 ms). Origins t: split <= t, t+h < T, >=4 history.
Metric MSE over all coordinates per clip and mean over clips; win =
strictly lower MSE than linear at that horizon/clip.
Methods fixed here (direct where stated):
- persistence: x_t.
- linear: x_t + h*v_t.
- ridge_direct_h: race-3 pooled direct form, 2 params/horizon/clip.
- ridge_small_recursive: race-3, 2 params/clip.
- ridge_large_recursive: race-3 window-4 full ridge, params exact.
- accel_damped_recursive: race-3 rule.
Report per-clip table, mean table, wins vs linear per horizon,
best-method counts, degradation MSE(h30)/MSE(h1). Keep losses,
including catastrophic clips. No pooling across clips in this section
(cross-clip pooling is section 6 only).

## 2. fps-normalised continuity (new protocol; old evaluator unchanged)

Old rule (evaluate.py, unchanged, prior results stand): max joint
delta between consecutive frames <= 30 deg regardless of fps.
New rule defined here: max joint angular velocity
|delta_deg| / dt_seconds <= 720 deg/s, where 720 = 30 deg/frame at the
24 fps reference the old rule was authored at; dt from actual frame
times (not nominal fps). Also report max angular acceleration
|v_i - v_{i-1}| / dt_mid in deg/s^2 descriptively (no threshold).
Test A (authored actions): actions {wave,bow,reach,idle,shy_hide} x
fps {6,12,24,48,60} x duration {preset, 1.5 s}: old pass/fail vs new
pass/fail, max delta, max velocity. Prediction registered: new rule
is fps-invariant for the same underlying motion (velocity approx.
constant across fps), old rule fails low fps / passes high fps.
Test B (planted snap): wave scene at fps {6,12,24,48,60}, one frame
mid-sequence shoulder_r += 40 deg (single-frame teleport and back):
old vs new detection. Registered expectation: new rule flags at all
fps (40 deg in one frame interval = 240..2400 deg/s; at 6 fps
240 deg/s is BELOW 720, so a 40-deg one-frame jump at 6 fps is
registered in advance as legitimately indistinguishable from fast
authored motion by velocity alone — if new rule passes it at 6 fps
that is the stated bound, not a tuning opportunity).
Test C (smooth known velocity): synthetic shoulder_r = 60*sin(2*pi*0.5*t)
deg (max true velocity 60*pi = 188.5 deg/s) sampled fps {6,12,24,48,60}
for 2 s: new rule must pass all fps; measured max velocity reported
vs analytic. Negative control: 60*sin(2*pi*3*t) (max velocity
1131 deg/s) must fail new rule at fps >= 24 (at 6/12 fps aliasing may
hide it; reported, not tuned).

## 3. Stricter generative acceptance

Same candidates as race-3 section 4 (actions wave/bow/reach/idle/
shy_hide, N=200, seeds 1000..1199, generated perturbation and uniform
control, identical generation code). Old acceptance: 8-check evaluator
8/8. New stricter acceptance = old 8/8 AND all of:
(a) fps-normalised continuity (section 2 new rule) passes;
(b) action signature: mean absolute deviation from the authored preset
    keyframe angles, over joints the preset moves and all keyframes,
    <= 20 deg;
(c) motion energy: for at least one preset-moved joint, keyframe angle
    range >= 50% of that joint's preset keyframe range (idle preset
    range is small; rule applies as written);
(d) non-moved restraint: every joint the preset does not move has
    keyframe angle range <= 40 deg;
(e) return-to-rest: mean absolute deviation from preset at first and
    last keyframe (all joints) <= 15 deg.
Thresholds fixed here from the generation sigmas (12/4 deg) and preset
geometry, before scoring. Report old vs new acceptance per action for
generated and control, and per-criterion failure counts. Registered
expectation: control acceptance falls sharply for sparse actions
(reach/idle were 1.00 under old rule); generated acceptance stays
high but may fall below 1.00 — both kept as measured.

## 4. Novel-verb learning from verified examples

Novel verbs fixed here: dance, jump, clap, spin. Authored ground-truth
keyframe templates (2D skeleton angles, duration 2.0 s, keyframes at
fractions 0/.25/.5/.75/1, rest at both ends) are defined in code as
the experiment's verified-example source; a template counts as
"verified" only if its scene passes the 8-check evaluator AND the
section-3 stricter criteria (b)-(e) against itself (deviation 0).
Verified examples: per verb, 20 training examples seeds 2000..2019 and
20 held-out examples seeds 3000..3019, each = template keyframe angles
+ Gaussian noise sigma=8 deg on template-moved joints, sigma=3 deg
elsewhere, first/last sigma halved, clamped to joint limits. Examples
failing 8-check evaluator are excluded from training AND counted
(verified-example filter); held-out examples are never filtered.
Learning: per-verb prototype = mean keyframe-angle vector over kept
training examples. Stored parameters exact: 4 verbs x 5 keyframes x
16 joints = 320 stored values (plus known-action prototypes from
presets for classification context, not learned).
Tests fixed here:
- Classification: each held-out example assigned to nearest prototype
  (Euclidean over keyframe-angle vector) among {dance,jump,clap,spin}
  plus known {wave,bow,reach,idle,shy_hide} preset vectors resampled
  to 5 keyframes by the same fraction grid; accuracy per verb + overall.
- Generation: scene built from learned prototype keyframes; 8-check
  evaluation; mean distance from prototype to held-out examples of
  that verb vs distance from idle preset vector to same examples
  (learned must be closer to count as verb-specific).
- Abstention: unseen verb "swim" template (defined in code, never
  trained), 20 examples seeds 4000..4019; system must abstain
  (unknown) when nearest-prototype distance > 120 deg (threshold fixed
  here, Euclidean over 80-dim vector); report abstention rate and
  nearest-prototype distances. Silent idle default is a failure mode
  being tested against, not used.
Bound: synthetic authored templates; this tests example-based verb
acquisition mechanics, not language understanding or real dance/jump.

## 5. Parallel segment keyframes

Implementation: build_parallel_scene(text): compound parse as stage-3;
within a segment, sequential action + parallel actions are merged at
keyframe level over the segment duration (2.0 s): union of keyframe
times (fractions), angles interpolated per action at union times;
joint ownership: a joint moved by a parallel action (nonzero angle in
any of its keyframes) is owned by the LAST parallel action moving it;
sequential action owns all other joints; every ownership conflict
(joint moved by >1 action in segment) is logged in scene metadata.
Sequential segments concatenate as before (boundary merge).
Fixed instructions:
1. "wave while bow"            (parallel: shoulder_r wave + spine bow)
2. "bow while reaching"        (spine bow + shoulder_r reach: conflict
                                on spine/neck/shoulder_r expected, logged)
3. "hide while wave then bow"  (parallel segment then sequential)
4. "reach while hide"          (conflict-heavy)
5. "wave while wave"           (identical parallel: degenerate control)
Metrics per instruction: segments/parallel parsed, conflicts logged,
sampled 24 fps, 8-check evaluation, signature ranges in segment 0
(max-min sampled angle for shoulder_r, spine, elbow_r, shoulder_l),
comparison vs old build_compound_scene (parallel ignored) same
signature ranges, editable export reload equality, local edit of
segment 0 outside-segment keyframes bit-identical where >1 segment.
Registered expectation: parallel signatures present in new build,
absent in old; conflict cases follow ownership rule exactly.

## 6. JEPA-style latent predictor (small, linear) vs baselines

Architecture fixed here (JEPA-style, not JEPA): context encoder and
target encoder are the same linear PCA encoder (latent dim 8) fitted
on training data only; target latent = encoder(x_{t+h}) with stop-
gradient by construction (closed-form fit, no backprop through
target); predictor per horizon h in {1,4,8,15,30}: ridge lambda=1.0
mapping [1, z_t, z_t - z_{t-1}] (17 inputs) -> z_{t+h} (8 outputs);
decoder = PCA inverse (linear) used ONLY to report decoded MSE
comparable to baselines. Collapse checks: latent per-dim variance on
test, effective rank (participation ratio of latent covariance
eigenvalues), latent MSE vs shuffled-target negative control
(target latents permuted with seed 7).
Parameters exact: encoder mean 42 + components 8x42=336; predictor
per horizon 17x8=136; total stated per fitted model; imported 0.
Two regimes fixed here:
(a) Within-clip: per clip (all clips from section 1), PCA+predictor
    fit on chronological train 60% origins, test origins as section 1.
(b) Cross-clip pooled: train clips = first half of the sorted clip
    list from section 1, test clips = second half; PCA+predictor fit
    on pooled train-clip train-split origins; baselines
    (persistence/linear/ridge_direct_h) computed per test clip with
    their own train split as in section 1 (ridge_direct is per-clip
    fitted, JEPA-style is pooled — asymmetry stated in report).
Metric: decoded MSE per horizon (mean over test clips), wins vs
linear and vs ridge_direct_h per clip/horizon, latent MSE, collapse
checks. Registered expectation: none — linear latent bottleneck may
lose to direct ridge; result kept either way. No claim that this is
JEPA, a neural network, or representation learning beyond linear PCA.

## Bounds
Synthetic/authored-template results measure these exact assets.
CMU action identity unverified. No tuning after scoring; follow-up
needs a new protocol. Owner eye remains final for identity/feeling.
