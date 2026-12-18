# Race41 protocol — AIGRIM attention over true 2D spatial-temporal tokens
Pre-registered before scoring. Owner: "Is it because you put an 1D
limitation" — yes, race40 squeezed each panel to ONE token (PCA8 +
kmeans64, 1D sequence). This race removes that squeeze.

Question: does full learned Q/K/V attention (AIGRIM analytic-attention
form, reimplemented in numpy with manual backprop, gradchecked) over
TRUE 2D tokens learn unseen acting better than copy?

Tokens: one token per (x, y, t) cell. Grid 15x15 (32px blocks),
context t-3,t-2,t-1 => 675 tokens/sample. NO panel token, NO PCA,
NO kmeans. Token channels (10): delta-flow dx,dy (/4), cumulative
flow dx,dy (/8), anchor-panel cell RGB (norm), x, y in [-1,1],
dt_rel. Queries = 225 latest-time cells; keys/values = all 675
(x,y,t) tokens. Attention bias fixed 2D locality:
-((dx^2+dy^2)/(2*3^2)) - 0.5*dt_cells. d_model=16, full Wq/Wk/Wv/Wo,
residual, continuous head 16->2 predicting next delta-flow (/4),
clip generated delta to [-6,6]px. Adam lr 3e-3, batch 32, 40 epochs,
seed 42, deterministic order. Manual backprop gradchecked vs finite
differences on a small config before scoring (unit test).

Data: race40 flow_cache (block32 smoothed flow anchor->panel),
anchors {0,15,30,45}, delta_t = F_t - F_{t-1}. LOCO: held loop never
in training. Train windows t=3..62 per anchor/loop (960 samples/fold).
Generation: seed context panels 0,1,2 only (deltas t=1,2, zero-pad
t=0), iterate 60 steps panels 3..62, cumulative flow warps seed panel
own pixels (no additive ghost). Same exam as races31-40.
No external intelligence in loop. Identity/anatomy step1+2 observer
report only (boundary16), never brake/feedback. Original aigrim repo
unmodified; attention form adapted, not imported code claimed as ours
beyond this adaptation.

Controls: copy seed; shuffled-time training (context time order
permuted deterministically, same model/hparams); oracle-delta ceiling
(true held deltas cumulative-warped, channel ceiling only); race40
1D result quoted for comparison (MAE 24.76, ratio 0.0).
Bars mean LOCO: B1 MAE<copy; B2 spacing ratio in [0.3,1.5];
B3 spacing corr>0.3; B4 MAE<shuffled-time. Step3 pass=B1&B2&B3.
No tuning after scoring. Video idle actual|2d-attn|copy 60f/24fps.
Owner verdict UNJUDGED, likeness UNKNOWN.

AMENDMENT (before any scoring, no fold observed): full 675-key
attention measured ~19ms/sample-pass CPU => ~12min/arm, 10 arms
infeasible here. Keys per query restricted to local 7x7 spatial
window x 3 times = 147 (x,y,t) tokens, radius 3 cells — still true
2D spatial-temporal attention, no 1D squeeze, locality bias kept.
Epochs 40 -> 25. Implementation float32. Bars, data, generation,
controls unchanged.
AMENDMENT 2 (still before any scoring): window gather/scatter was
slower than full attention on CPU, so full 675-key attention restored
(original design). Epochs 25 -> 15 for compute; 10 trainings run in
4 parallel processes (implementation only). Bars unchanged.

ADDENDUM dimension identification (owner law: future limitation 1D
to 5D enough, model need identify dimensions): axes 1D=t, 2D=x,y,
3D=x,y,t, 4D=+channel, 5D=+phase/identity. Identifier
(src/uai/race41/dimension.py): ridge probe with channel x axis
interaction features, smallest D within 95% of 5D R2; never squeeze
below identified D. Synthetic known-D controls must recover 1..5.
Real-motion identified D reported per LOCO fold (train loops only).
This addendum does not change exam bars/generation above.
AMENDMENT 3 (still before any scoring; prior run timed out at
1500s with zero folds scored): compute budget measured 17.6ms/
sample-pass. Train windows stride 2 (480/fold), epochs 15 -> 8.
Bars/data/generation/controls unchanged. Per-arm checkpoint saved.
