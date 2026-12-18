# Real-motion extraction — CMU 35_01 (2026-12-17)

Owner permission: "Allow small licensed dataset/model research."
Evidence class: EXPERIMENTAL EVIDENCE (one real clip, chronological split).
**No general UAI / perception / pro-animation claim.**

## Candidate research (primary sources checked 2026-12-17)

| Candidate | Licence (primary) | Size / compute | Decision |
|---|---|---|---|
| **CMU Graphics Lab Mocap, one BVH clip 35_01 walk** | Official site https://mocap.cs.cmu.edu/ : "free for all uses", free for research, may include in commercially-sold products, **may not resell data directly even converted**. BVH conversion READMEFIRST.txt (Bruce Hahne): no additional restrictions. | **270,282 B** single clip; stdlib+numpy FK on CPU | **Chosen: smallest, clearly licensed, no new runtime** |
| MediaPipe Pose Landmarker Lite | Apache-2.0 (framework + BlazePose GHUM model card) | ~5.78 MB `.task` bundle + `mediapipe` PyPI runtime (not installed) | Deferred: runtime dependency larger than model; perception still gated by dependency choice |
| MoveNet SinglePose Lightning int8 | Apache-2.0 (Google/Kaggle model page + model card) | ~2.8 MB TFLite + LiteRT/TF runtime (not installed) | Deferred: same runtime bound |
| COCO keypoints | Annotations CC BY 4.0; images under separate Flickr terms (consortium does not own images) | annotations zip ~241 MB; images GBs | Rejected: not small, image licence separate |

Acknowledgement (requested by CMU): *The data used in this project was
obtained from mocap.cs.cmu.edu. The database was created with funding from
NSF EIA-0196217.*

## Provenance
- Clip: subject 35, trial 01, "walk" (official subject index: 35 = walk, run).
- Downloaded from mirror https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/035/35_01.bvh
  (BVH conversion release; original CMU data is ASF/AMC).
- File: `data/external/cmu/35_01.bvh`, 270,282 B,
  sha256 `91d947f840845d00054dd331cb7e5c6a0195ee56406dc43273dbdc26467bc066`.
- 359 frames @120 fps, 31 joints. Frame 0 is converter-added T-pose: excluded.
- Storage: local research copy only; not resold/redistributed as a product.
- Environment: 4 CPU, 7.8 GiB RAM, Python 3.12, numpy present; no
  torch/cv2/mediapipe/onnxruntime/tensorflow. Experiment runtime ~1.7 s.

## Implementation
`src/uai/real_motion/bvh.py` — BVH parser honouring declared channel order
(Zrotation Yrotation Xrotation) + forward kinematics.
`src/uai/real_motion/run_experiment.py` — fixed protocol, results in
`examples/real_motion/results.json`.
Run: `PYTHONPATH=src python3 -m uai.real_motion.run_experiment`

## Results (OBSERVATION, run 2026-12-17)
- Extraction: 14 selected joints, 90 sampled frames @30 fps, root mean speed
  22.96 file-units/s; bone-length max deviation 4.4e-15 over 20 bone pairs ×
  358 motion frames (FK anatomy constancy holds).
- One-step prediction @30 fps, hips-relative positions, chronological
  train 54 / test 36 sampled frames:
  - ridge learned (window 4): MSE 0.0457, RMSE 0.214 file-units
  - persistence baseline: MSE 0.0501, RMSE 0.224
  - linear extrapolation baseline: **MSE 0.00586, RMSE 0.0765 (best)**
  - **Learned beats persistence only; loses to linear extrapolation.**
    Negative result kept; no tuning after scoring.
- Representation, test segment, 6 keyframes: sparse-keyframe linear MSE
  0.0526 vs persistence-hold 0.7339 (same budget).
- Parameters: ridge trainable/non-trainable/total **7098 / 0 / 7098**
  ((1+4·42)·42, exact from instantiated weights), imported 0. Note:
  7,098 parameters fit from 50 training windows — overparameterised for this
  clip; that is part of why the linear baseline wins. No parameter count is
  claimed for MediaPipe/MoveNet (not downloaded/instantiated).

## Bounds
One clip/subject/action, chronological split: no cross-subject, cross-action,
or style generalisation. BVH is already-solved mocap, **not** image/video
perception. File units unconverted. CMU finger/thumb joints are not captured
motion (official site) and are unused. Painted anatomy/fingers, likeness,
capacitor readability, pro animation: still unproven, owner eye final.

## Next (permission-gated)
Image/video pose perception needs a runtime decision (MediaPipe or LiteRT
package install) — ask owner before installing. More CMU clips under same
terms are feasible without new licence risk if owner wants cross-subject test.
