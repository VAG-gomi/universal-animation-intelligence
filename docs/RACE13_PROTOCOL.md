# Race-13 protocol (pre-registered before scoring, 2026-12-17)
Owner law: UAI first as eye-with-brain TOOL; learning from watching
ACTUAL animation/motion only, never own tool output (race8/9/10
forbidden as training data). Animation = animate reality: state
(intention/body/contact/weight/occlusion layers), picture is only
diagnostic rendering of state, never her picture claim.

## Data widening (lawful, capped)
Caps: total new download <= 20 MB, <= 3 new clips, local research
copies gitignored/not redistributed, terms recorded before use.
Sources allowed:
 A CMU Mocap BVH already local (10 clips): terms free research +
   commercial products, may not resell data directly even converted;
   acknowledge mocap.cs.cmu.edu, NSF EIA-0196217.
 B Avatar loops via race11 S_t (5 clips, actual_animation).
 C Public-domain actual animation from Wikimedia Commons if PD
   status clear on file page (e.g. Gertie the Dinosaur 1914,
   Feline Follies 1919), smallest transcode, segment capped frames.
Rejected if licence/size/registration unclear; rejection recorded.

## Features (framing-invariant delta-motion)
Per clip series of joint/region positions -> features invariant to
framing: subtract per-frame centroid (root), divide by per-frame
scale (mean joint radius / bbox diag), use velocities + relative
geometry only. No absolute screen position in model input/target.
CMU: FK joint positions (subset common joints), downsample to
<=600 frames/clip. Avatar/Gertie/Felix: region/fg descriptors
converted to relative-to-centroid, scale-normalised deltas.
Cross-clip evaluation grouped by source family; also pooled LOCO
within CMU (same skeleton) as primary, avatar+PD as transfer check.

## Models / bars
Horizons h=1,4,8,15 (in sampled frames). Baselines: persistence
(delta=0), linear (h*last velocity), ridge-direct window4.
JEPA delta: masked-context MLP encoder -> latent, predictor,
EMA target stop-grad, VICReg var/cov, ridge decoder eval-only;
params counted exactly, imported 0.
 B1 provenance: manifest hashes, every training frame labelled
    actual_motion/actual_animation, zero own-demo paths in code/data.
 B2 PRIMARY: JEPA-delta beats persistence mean LOCO MSE at h>=8
    (CMU pooled). If not, FAIL kept, no rescue/tuning after scoring.
 B3 shuffled-time control worse than ordered ridge at h4.
 B4 anti-collapse latent rank >=3; params exact.
 B5 transfer: avatar+PD delta descriptors reported vs persistence,
    claim only if beats persistence h>=8.
 B6 simulator invariants (below) all pass.
No tuning after scoring. Failures kept.

## Animate-reality simulator v2
Articulated body state: pelvis/torso/head/upper+fore arms/thighs+
shins/feet joints, COM, contact feet planted (slide=0), weight
shift/support polygon, step event when COM exits support, occlusion
layers (depth order per limb from facing), secondary hair/skirt
springs, intention capacitor (desire/fear/charge/cap/leak/release).
Driven by learned priors: spacing/hold grammar + delta-motion
velocity prior scale from actual data (labelled construction where
prior not established). Render ONLY state/silhouette diagnostic
(SVG stick+support+layers), explicitly not her picture.
Invariants: planted slide 0; COM in support or step; joint limits;
occlusion order consistent with facing sign; secondary lag >0;
spacing non-constant; charge>leak before release.
