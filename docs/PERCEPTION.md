# Perception — MediaPipe pose landmarks (2026-12-17, owner-permitted)

Evidence class: EXPERIMENTAL EVIDENCE for extraction on the exact images
below only. **No general perception / identity / pro claim.**

## Install + provenance (OBSERVATION)
- Owner allowed install. Workspace venv `~/workspace/venvs/uai`
  (Python 3.12.3, 623 MB on disk — opencv-contrib is most of it):
  `mediapipe==1.4.0` (Apache-2.0), numpy 2.5.5, pillow 13.0.0,
  opencv-contrib-python 5.1.0.95. System libs `libegl1 libgles2` were
  also installed (mediapipe native lib needs `libEGL.so.1`); system
  packages are ephemeral on VM replacement — reinstall is a setup step.
- Model downloaded (only this): Pose Landmarker Lite
  `data/external/mediapipe/pose_landmarker_lite.task`, 5,777,746 B,
  sha256 `59929e1d…690d574a` (matches published hash), from
  https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task
  Google BlazePose GHUM 3D Lite, Apache-2.0 per framework licence +
  upstream model card. Local copy under `data/external/` (gitignored).
- Parameters: trainable by UAI **0**; imported weights are Google's,
  **parameter count not claimed** (not calculated from checkpoint).
  This is an imported pretrained model, not a UAI-trained model.
- Scope limit (model card): pose landmarks only; identity recognition /
  surveillance are out-of-scope uses and are not done here.

## Implementation
- `src/uai/perception/runner.py` — PoseLandmarker IMAGE mode, CPU,
  num_poses=1, PIL decode first (mediapipe cannot load .webp directly).
- `src/uai/perception/landmarks.py` — pure-stdlib bounded evaluation:
  33-landmark count, core visibility, in-frame count, exactly-two-wrists,
  segment-ratio bounds, L/R symmetry bound, joint-angle degeneracy.
  Findings are structured; nothing is silently fixed.
- Contract: `perception` registered in `stages5_8/contracts.py`
  (11th module contract; update permission none — frozen imported model).
- `src/uai/perception/run_experiment.py` — reproducible run, results
  `examples/perception/results.json`, skeleton overlays beside it.
  Run: `cd ~/workspace/uai && PYTHONPATH=src ~/workspace/venvs/uai/bin/python -m uai.perception.run_experiment`

## Results (run on this CPU, ~0.5–1.0 s/image after first load)
8 owner character images (owner reference, model sheet v1, activated
avatar, 5 static avatar frames) + 2 negative controls (blank, noise):

- **Poses detected 8/8 character images; controls 0/2** (blank/noise
  correctly no-detection). Detection works on anime-style art.
- **Anatomy gate pass_bounded 0/8** — every image fails ≥1 bound:
  4× landmarks out of frame (waist-up crops; model hallucinates legs
  below the crop), 2× degenerate elbow angle (<5°, fist-at-chin /
  hair-tuck arms collapse), model sheet shoulder/hip ratio 3.94
  (insets + main figure confuse single-pose reading; torso/shoulder
  descriptor 10.83 is nonsense), working frame 14/18 (forearm/shin
  ratio + symmetry fails, laptop occlusion).
- Core visibility mean 0.51–0.85 across images (milestone lowest,
  star-pillow occlusion; model sheet highest).
- Overlay inspection (frame_idle): face/ear/wrist points roughly land,
  but shoulders are misplaced into hair/sleeve and hips/knees/ankles
  are invented inside the cardigan — cropped waist-up images force
  full-body hallucination. **Detection ≠ correct anatomy.**
- Proportion descriptor spread across the 8 images is wide
  (shoulder/hip 1.33–3.94) — extraction variance + crop/pose variance
  dominate; no identity consistency can be read from this.

## Identity bound
`identity_gate = not_established_by_pose` for every image, by design.
Pose proportions are a descriptor only; same-girl likeness remains
owner-eye (6/6 bar still unmet). Fingers/costume/hair/blush are not
verified by pose landmarks; the hand/anatomy gate and owner eye stand.

## Bounds / next
- No ground-truth landmarks for these images: accuracy UNKNOWN;
  plausibility + controls only. Anime domain shift vs human training
  data unmeasured.
- Single pose per image; multi-figure sheets need num_poses>1 or crops.
- Waist-up assets need an upper-body-only evaluation mode (ignore
  hallucinated legs) before anatomy readings mean anything — proposed,
  not silently applied to rescue this result; bounds were not tuned
  after scoring.
- Video/tracking mode, hand landmarker (finger gate), and face
  landmarker are feasible next under the same licence/runtime;
  each needs its own experiment + negative controls.
