# Race15 protocol — pre-registered 2026-12-17 before scoring
Owner law: UAI = eye with brain tool first; learn ONLY from ACTUAL
animation/motion; never own tool/demo output as training. Animation =
animate reality (state), render is not motion proof. No jiggle/puppet
claim. No general/pro/likeness claim; owner eye + phone fps gates.

## A. Upper-body visible-joint semantic JEPA (avatar)
Data: 5 activated-avatar loops x120f (actual_animation, race11 frames).
MediaPipe Pose lite IMAGE mode (imported perception, params not ours).
Visible-joint rule FIXED: keep nose/ears/shoulders/elbows/wrists only;
a joint is used only if in-frame [0,1]^2 in >=95% detected frames of
every clip (report per-joint; drop any failing, named). Hips/knees/
ankles excluded a priori (bust crop invention, race14 diagnosis).
Features: elbow L/R, shoulder L/R, head-tilt angles/pi + joint xy
relative to shoulder-mid / shoulder-width + velocity block.
JEPA-delta reused race13 train_jepa unchanged (masked, EMA, VICReg,
ridge decoder eval-only). LOCO 5 folds, horizons 1/4/8/15 delta MSE
vs persistence/linear/ridge + shuffled-ridge control h8.
Bars: B1 provenance 0 own-output. B2 visible-joint report complete,
0 invented lower-body joints in features. B3 PRIMARY: JEPA mean LOCO
delta MSE < persistence at h8 AND h15. B4 shuffled worse than ordered
ridge h8 every fold. B5 latent rank >=6 min.

## B. Cartoon perception via flow/region tracking (PD, no human pose)
Data: PD Feline1919/KrazyKat1916/Felix1923 local files (race13/14,
gitignored, segments 20-120s @6fps, Feline 75-175s). Method FIXED:
Farneback optical flow (OpenCV, imported), moving mask = flow mag >
median+2*MAD per frame pair, largest connected component = tracked
region (centroid/bbox/area/flow-mean), coverage = frames with region
area in [0.1%,60%] frame. Controls: shuffled frame pairs, blank frames.
Bars: B6 coverage reported per clip, no human-pose model used.
B7 warp-by-flow beats copy-frame (mean abs err) on each PD clip and
shuffled-pair warp worse than true-pair warp. Accuracy of region =
UNKNOWN (no labelled GT); region != character identity claim.

## C. Grammar feature fix (pre-registered definition)
Diagnosis race14: whole-act overshoot/anticipation vs 3s unlabelled
windows = definition mismatch for return-to-start gestures.
FIXED new definitions, applied identically to actual grammar windows
(CMU+avatar, actual only) and simulator acts:
- window-match: acts scored in 3s windows (stride 1s), mean.
- overshoot_local: (peak proj - proj 0.25s after peak)/range, clip[0,1]
  (local settle after apex, not final value).
- anticipation_local: max dip below start in first 0.5s before proj
  first exceeds 20% range, /range, clip[0,1].
Other 5 features unchanged race14. Score robust-z as race14.
Bars: B8 mean true > mean shuffled (20 per act). B9 wave AND bow
true >= shuffled mean (the race14 failures; fail kept if not).

## D. Simulator v4 + painted-art render + integrated demo
Sim v4 extends race14 simulator3 state (world/camera/capacitor/acts)
unchanged physics; render layer NEW: state -> artist painted variant
selection ONLY (existing race10 neutral/wave tex + face sheet crops,
developed style) placed by camera projection (root x/y, depth scale,
facing flip), expression by capacitor/act state. NO mesh warp, NO
part rotation, NO jiggle, NO crossfade. Discrete variant switches
labelled as keys; between-key motion is state, picture is key.
Bars: B10 sim invariants inherited PASS recomputed (slide0, grasp
contact, in-frame). B11 render audit: 0 warp/rotation/crossfade in
demo code (grep), variant switch count reported. B12 integrated demo
eye( A/B data)->brain(JEPA/grammar)->reality(sim+painted stage)
single demo.html, fps meter; phone fps UNKNOWN, likeness UNKNOWN.
