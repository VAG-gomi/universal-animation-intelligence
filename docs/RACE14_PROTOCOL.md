# Race14 Protocol (pre-registered before scoring, 2026-12-17)
Owner law: UAI = eye-with-brain TOOL first; learn ONLY from ACTUAL
animation/motion; never own tool/demo output (race8/9/10 forbidden as
training). Animation = animate reality (state/world), not picture jiggle.

A. Cross-family transfer fix: semantic pose features from ACTUAL
MediaPipe Pose landmarks on avatar loops + PD animation (not shape
descriptor). Features: named joint angles (elbow/knee/shoulder/hip/
torso/head), relative joint positions torso-normalized, velocities.
More PD actual animation segments allowed: each download <=12MB,
total new <=24MB, PD/CC verified from source page, gitignored.
JEPA-delta (race13 architecture) LOCO + cross-family (train avatar,
test PD and reverse where detection permits).
Bars: B1 provenance 0 own-output. B2 detection rate reported per clip;
clips <50% detection excluded from pose scoring, named.
B3 PRIMARY transfer: JEPA beats persistence h8 AND h15 in at least
one cross-family direction (mean). Fail kept if not.
B4 shuffled control worse. B5 latent rank>=6.
B6 semantic-vs-shape: same protocol shape descriptor comparison
reported (race13 numbers may be cited, not rescored as new).

B. Simulator v3 world: objects (door/table/cup with position/state),
ground plane+contact, camera (pos/fov, project state->screen,
occlusion by depth), intention acts hears/wave/bow/walk as state
reality (capacitor, COM, planted feet, step, reach/grasp cup,
bow torso pitch, walk root translation). Invariants: planted slide 0,
COM support-or-step, joint limits, object state changes only on
contact/grasp event, camera projection finite/in-frame fraction
reported, occlusion order consistent with depth.
Bar B7 all invariants pass. Render = state diagnostic SVG only.

C. Evaluator vs actual motion grammar: grammar statistics learned
from actual data only (spacing/hold/anticipation/overshoot/secondary
lag distributions from avatar+CMU+PD features); evaluator scores
simulator v3 acts AND shuffled/perturbed negative controls.
Bar B8 evaluator ranks true acts above shuffled controls (mean).
No likeness/pro/general claim. Phone fps UNKNOWN.
