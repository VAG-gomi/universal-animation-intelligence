# Race-13 — Widen ACTUAL eye data + delta JEPA + animate-reality v2 (2026-12-17)
Protocol RACE13_PROTOCOL.md pre-registered sha256 34730b78… before
scoring. Owner law: eye-with-brain tool first, learn from ACTUAL
animation/motion only, never own tool output. No tuning after scoring
(optimizer/epochs/context-size reduced pre-scoring for CPU; bars
unchanged; one disclosed simulator lag-corr init bug fix post-run,
predictor untouched).

## Data widened lawfully (5153 frames, new download 6,874,478 B < 20MB cap)
- CMU Mocap 10 BVH clips already local, 3953 frames used (stride to
  <=500/clip, 19 common joints FK). Terms: free research + commercial
  products, may not resell data directly even converted; acknowledge
  mocap.cs.cmu.edu, NSF EIA-0196217. Local copies gitignored.
- Avatar loops 5 x 120f actual_animation (race11 frames).
- NEW public-domain actual animation: Feline Follies (1919),
  Wikimedia Commons 240p transcode 6.87MB, segment 75-175s @6fps =
  600 frames, gitignored/not redistributed.
- REJECTED: Gertie the Dinosaur (1914) — full 240p exceeds cap,
  6MB partial was prologue/titles, animation segment unverified;
  partial deleted. Recorded in results.json.
Provenance manifest+hashes in examples/race13/results.json; B1 PASS,
own-demo grep clean (0 frames race8/9/10).

## Delta-motion JEPA, framing-invariant, cross-clip LOCO
Features: joint positions minus per-frame centroid, divided by mean
joint radius (translation/scale invariant by construction, tested);
state = relative pose + velocity. JEPA: context encoder -> latent12,
predictor, EMA target stop-grad, VICReg var/cov, ridge decoder
eval-only. CMU params: 6512 trainable, 5900 EMA, decoder 741,
imported 0, latent rank 12.
CMU LOCO delta MSE h1/h4/h8/h15:
 persistence .00335/.04811/.16981/.45495
 linear      .00066/.01473/.10725/.59109
 ridge       .00229/.05341/.29689/1.04848
 JEPA        .00334/.04687/.16499/.45455
B2 PRIMARY PASS (narrow): JEPA beats persistence h8 and h15 mean
LOCO — first cross-clip persistence win in this programme, margin
small (h15 by .0004), per-clip wins 7/10 h8, 7/10 h15; linear still
best h1-h8. B3 shuffled ridge h4 2.17 >> ordered .053 PASS.
B4 rank 12 PASS.
Avatar+PD transfer (15d shape-relative descriptor, LOCO 6 clips):
JEPA h8 .510/h15 1.265 vs persistence .444/.802 — B5 FAIL kept.
Diagnosis: descriptor is shape proxy, Feline fold dominates error
(train avatar-only cannot predict 1919 cartoon shape dynamics);
cross-family transfer NOT established. No rescue.

## Animate-reality simulator v2 (state, not picture)
src/uai/race13/simulator.py: 15 articulated joints, intention
capacitor (desire/fear/charge/cap/leak/release f84), COM PD dynamics,
planted feet slide 0, support interval + step rule, occlusion layers
back-to-front flipping with facing sign, hair/skirt springs lag
14f r=-.961, joint limits, spacing non-constant with hold grammar.
Priors from actual data: vel_scale/hold_frac in results.json;
capacitor/spring = construction, labelled.
Render examples/race13/state_diagnostic.svg = silhouette/state
diagnostic ONLY, explicitly not her picture. B6 PASS.
Bound: 2D state plane, no true 3D turn, no likeness/pro/general claim.
Tests tests/test_race13.py.
