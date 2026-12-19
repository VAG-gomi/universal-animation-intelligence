# Race47 — rig + phase observability: rig PASS, phase FAIL kept

Domain sequence step 1 after race46 (owner: do domain
approaches after letting work run end). Protocol
RACE47_PROTOCOL.md pre-registered sha256 e94c9bef before
scoring. Observability exam only: rig state fitted from each
panel's own snapshot flow (oracle-state reconstruction,
declared), so this cannot and does not claim unseen acting.
Step3 FAIL races31-46 stands unchanged.

## What was built
Unsupervised screen-cluster rig: K=12 parts, k-means on
position+seed-colour of foreground cells, centroids fitted on
training loops only (LOCO), held cells assigned without held
motion. Anatomy naming UNKNOWN — parts are screen regions,
not head/arm/hand claims. Per snapshot per part similarity
transform (pivot displacement, angle, log-scale; 48 numbers
vs 450 cell-flow numbers) by Procrustes from race40
cumulative flow cache (declared reuse). Phase = timing state
atan2(spacing-change, centred log-spacing), training
statistics only; 8 phase bins predict next rig-state delta.
Controls: global K=1, shuffled part assignment, copy, oracle
raw-flow warp, persistence, shuffled phase bins. Warp =
seed own pixels only (cv2 remap, race35 construction).
Test test_race47 1 OK. Video actual|rig reconstruction|rig
overlay (parts/pivots/phase bar)|copy idle 60f/24fps verified.
Runtime 35.9s.

## Results (mean LOCO, anchors 0/15/30/45 pooled)
- Flow residual RMSE px: rig 3.0277, global 4.7715,
  shuffled-part 4.3398. Rig/global = 0.635.
- Warp MAE (all anchors; NOT comparable to race44 copy 22.13,
  different panel set): rig 20.1572, oracle 18.6444,
  copy 23.2084. Rig/oracle = 1.081.
- Phase prediction RMSE: phase-bin 0.8299, persistence
  1.1393, shuffled-phase 0.8297.
- Joint violations 0.0 every fold; unknown parts 0-1/fold.
- Idle video rig metrics: MAE 11.561, spacing ratio 0.9078,
  spacing corr 0.8806 (reconstruction, oracle state).
Bars: B1 PASS, B2 PASS, B3 PASS, B4 PASS, B5 PASS,
B6 FAIL, B7 PASS. Observability PASS (B1+B2+B3+B5+B6)
= FALSE because B6 fails. Kill criterion triggered for phase
as defined.

## Honest reading (no rescue)
Rig state IS observable: 12 screen parts compress cell motion
better than global and shuffled assignment in every fold,
reconstruction warp beats copy and sits 8% above raw-flow
oracle, transforms stay in sane limits. Overlay parts are
coherent screen regions (hair/face/torso/skirt-like zones
visually, naming still UNKNOWN). This earns rig state as a
candidate state variable for DMP goal conditioning.
Phase as defined is decoration: phase-bin prediction beats
persistence only by shrinking toward mean delta — shuffled
phase bins do equally well (0.8297 vs 0.8299), so phase
carries no proven timing knowledge in this form. Per protocol
kill criterion: redefine phase (e.g. spacing-chart progress,
anticipation/hold/hit grammar labels, PFNN-style learned
phase on rig trajectories) or drop it before DMP; do not
build on this phase. Rig pass does not fix direction
hallucination: predicting rig trajectories unseen is still
the open problem, now in 48-dim joint space instead of
225-cell flow space. Likeness UNKNOWN owner eyes.
Next per domain sequence: DMP goal-conditioning on rig parts
(Exam A goal=held keyframe / Exam B owner target), with phase
redefined first or omitted and declared. Acting data Q1-Q4
still unanswered, silence is not yes.
Files: src/uai/race47/run.py, tests/test_race47.py,
examples/race47/{results.json,run.log,mid.png,
actual_vs_rig_vs_overlay_vs_copy_idle.mp4}.
