# Race15 — visible-joint JEPA + cartoon flow eye + grammar fix + sim v4
Protocol RACE15_PROTOCOL.md sha256 12e3caad pre-registered before scoring.
Owner law: eye-with-brain tool first, ACTUAL animation/motion only,
0 own-demo training frames. No jiggle/puppet/general/pro/likeness claim.
Code src/uai/race15/run.py, results examples/race15/results.json,
demo examples/race15/demo.html, tests test_race15 5 OK.
Mechanical fix disclosed: first run angles leaked dropped elbow/wrist
joints; fixed to kept-joints-only and fully rerun (not score tuning).

A. Upper-body visible-joint semantic JEPA (avatar 5x120 actual).
Visible rule >=95% in-frame every clip kept nose/ears/shoulders only;
elbows/wrists dropped (waking crop: l_elbow .633, l_wrist .667 in-frame),
lower body excluded a priori. Features 26d. Params 3536 trainable/
2924 EMA/338 decoder/imported0, rank12.
LOCO delta MSE h1/h4/h8/h15: persistence 2.382/2.407/2.532/2.486,
ridge 1.335/1.769/2.062/2.513, JEPA 2.464/2.667/2.770/2.915.
B3 PRIMARY FAIL kept (JEPA beats persistence neither h8 nor h15;
ridge best short). B4 FAIL (shuffled ridge beats ordered some folds).
Diagnosis: removing invented lower body did not rescue JEPA; kept
signal is mostly head/shoulder sway, persistence near-optimal, waking
fold dominates. Semantic JEPA on avatar NOT established.

B. Cartoon perception flow/region (PD, NO human pose): Farneback flow
+ largest moving component, 600f/clip. Coverage Feline .997 /
KrazyKat .980 / Felix .993 (vs MediaPipe pose 6-13% race14).
Warp MAE beats copy each clip (6.70<10.03, 6.08<7.51, 4.85<6.68),
shuffled warp worse each clip. B6/B7 PASS. Bound: region centroid
step median 36-99px = region identity jumps between movers; region
!= character, accuracy UNKNOWN no GT. Eye sees motion, not yet who.

C. Grammar fix (local overshoot/anticipation + 3s window-match,
actual CMU+avatar 21 windows): B8 mean PASS. Wave fixed
(-0.786 > shuffled -1.444, was below in race14); bow still FAIL
(-1.881 < -1.762) B9 FAIL kept. Hears/walk/reach above shuffled.

D. Simulator v4: race14 world state 870f invariants all_pass,
render = artist painted variant (race10 neutral/wave) selected by
act/capacitor state, placed by root, 2 variant switches, audit
globalAlpha/rotate/setTransform = 0. No warp/puppet/crossfade/jiggle.
Bound: picture is discrete keys, between-key motion is state only;
only 2 variants so most acts share neutral key — owner eye gate,
likeness/phone fps UNKNOWN. Integrated demo eye->brain->reality.
Next: labelled cartoon keypoints or region identity tracking;
more artist variants per act state; JEPA needs richer actual data.
