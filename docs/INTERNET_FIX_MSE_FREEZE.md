# Internet fix search — MSE freeze / regression to mean (2026-12-18)

Situation searched: deterministic 2D-screen video/flow prediction, unseen
acting (LOCO 5 loops), model shrinks movement, copy/still beats model,
spacing ratio ~0.12-0.20, direction corr ~0, shuffled control sometimes
beats main (races 42-43; race44 fork shuffled worse first time).

## Verdict

This is a known, named failure, not a hidden stay-still law.
MSE optimum is conditional mean E[y|x]. Multimodal future -> mean is
between modes: blurry/ghost/shrunk. In flow space, opposite directions
average toward zero = freeze. More capacity/training on same MSE does
not remove it; perfectly trained MSE still averages modes.

Sources:
- https://layernorm.dev/posts/diffusion/12-why-diffusion/index.html
- https://lacuna.tiptreesystems.com/direction/stochastic-future-prediction/rdr_3b09967346dd4416aa74d74cc0bd87af
- https://lacuna.tiptreesystems.com/direction/stochastic-generative-models-for-multi-modal-video-prediction/rdr_007fc21424004b88b1a1a62c9c1d2a42

## Fixes ranked for UAI (testable, cheap first)

### 1. Multiple-choice / winner-takes-all heads (BEST next test)
K=4-8 parallel flow heads, loss = min_k distance(head_k, target),
only winner gets gradient; plus score head for winner probability.
Heads specialize in direction modes instead of averaging them.
Eval must change: best-of-K MAE/spacing + top-scored head separately.
Cheap in fork, no new data. Risk: hypothesis collapse / dead heads;
use relaxed/epsilon WTA + score head (rMCL).
- https://arxiv.org/pdf/2311.01052
- https://distilledpatterns.org/patterns/multi-hypothesis-prediction/
- https://docs.botmanifold.com/docs/tutorial/motion-prediction

### 2. Condition on intention/action (makes future unimodal)
Same seed + "wave/bow/idle" intention input removes mode ambiguity.
UAI already has executive/capacitor intention — connect it as input
channel, not observer. Test: LOCO with true intention label vs shuffled
label; if true-label wins big, ambiguity was main cause.
- https://arxiv.org/pdf/2207.12080

### 3. Separate motion from content (MCnet / DNA-CDNA)
Motion pathway sees frame differences only; content pathway seed frame.
Predict pixel motion/warp, appearance copied. Generalizes to unseen
better than single-stream; copy-last-frame is known lazy baseline.
UAI warp already does half; add explicit difference-only motion encoder.
- https://lacuna.tiptreesystems.com/work/decomposing-motion-and-content-for-natural-video-sequence
- http://arxiv.cnoctave.top/pdf/1605.07157

### 4. Pose/structure intermediate
Predict pose/keypoint sequence first, render/warp second. Pose is
appearance-independent, geometric constraints explicit. For anime:
TRACE region centroids / MediaPipe upper-body as structure channels.
- https://lacuna.tiptreesystems.com/work/pose-guided-human-video-generation
- https://horn-video.github.io/camera_ready.pdf

### 5. Stochastic latent z (SV2P / SVG) or diffusion/flow-matching
Sample one sharp future instead of mean. Correct in principle,
data/compute hungry; with 5 loops likely overfits/memorises.
Only after acting data grows. Eval best-of-many, not single MAE.
- https://lacuna.tiptreesystems.com/direction/stochastic-generative-models-for-multi-modal-video-prediction/rdr_007fc21424004b88b1a1a62c9c1d2a42

### 6. Discrete motion tokens + cross-entropy
Quantize flow/action into codebook, predict token distribution.
Cross-entropy keeps modes separate; sampling picks one direction.
Race40 failed because token channel lossy (oracle lost to copy);
retry only if oracle-token beats copy first.
- https://lacuna.dev.tiptreesystems.com/work/predicting-video-with-vqvae-gc22
- https://openmoss.ai/Awesome-WAM/report/2410.11758/index.en.html

### 7. Rollout training: scheduled sampling / self-forcing
Train on own predictions, not only ground-truth context; fixes
exposure bias compounding freeze in 60-panel rollout. Already partly
in race42 phase-B; make it full scheduled sampling schedule.
- https://www.emergentmind.com/topics/scheduled-sampling
- https://github.com/healenrens/instruction-gs-world/blob/HEAD/notes/research_D_longhorizon_rollout.md

### 8. Augmentation equivariance (free data multiplier)
Horizontal flip (flow x sign flips), small translations/scales,
time reversal where physically valid, speed resampling. Each is a
known label transform, multiplies 4 training loops. Careful: flip
changes handedness/identity details; keep as training-only.
- https://arxiv.org/pdf/1909.09422
- https://arxiv.org/pdf/2103.16565

### Not fixes for direction
GAN/adversarial + gradient-difference loss (Mathieu Beyond MSE):
sharpness/realism, can hallucinate wrong acting confidently.
Anti-shrink/spacing loss alone: forcing magnitude without direction
already failed (race39 ratio fixed, corr 0.02).
Bigger model / more epochs on MSE: averages more precisely.

## Proposed race45 protocol (pre-register)
Arms, same 2D fork, LOCO, identical budget:
A race44 main (control)
B WTA K=6 heads + score head
C B + true intention conditioning (shuffled-label control)
D B + flip/translate/speed augmentation
Bars: best-of-K MAE < copy 22.13; top-head MAE reported separate;
spacing ratio best-of-K in [0.5,1.5]; corr > 0.3; shuffled-screen
worse than main; dead-head count reported.
Kill: if best-of-K still loses to copy, modes are not in data —
acting data (Q1-Q4) is unlock, stop architecture tweaks.

Bound: internet methods proven on large datasets (KTH/UCF/Kinetics/
Argoverse); transfer to 5 anime loops NOT established. Best-of-K
changing evaluation is honest only if declared before scoring.
