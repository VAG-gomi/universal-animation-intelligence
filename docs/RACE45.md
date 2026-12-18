# Race45 — WTA K=6 + intention + augmentation, FAIL kept, kill triggered
Owner order (2026-12-18): "Then do that" (winner-takes-all
multi-heads, internet MSE-freeze fix). Protocol
RACE45_PROTOCOL.md pre-registered sha 2aee6800 before scoring.
Forever-2D representation (race44) + 4 broadcast intention
channels; race44 fork backbone, K=6 flow heads + score head,
relaxed WTA eps=0.05, spacing lam=0.05 on winner, score CE
w=0.1; epochs 4+2, LOCO seed 0-2 generate 3-62, warp seed
own pixels. 11300 params. Runtime 4812s (shared CPU).

## Result (mean LOCO, best_of_k oracle head / top_head deployable)
- wta: best MAE 24.46 ratio 0.126 corr -0.027; top 27.47/0.296/-0.146; dead 0.2
- wta_intention: best 24.80/0.106/-0.050; top 27.33; dead 0.2
- wta_intention_shuffled: best 24.94/0.069/-0.133; top 28.54; dead 0.2
- wta_aug: best 24.88/0.154/-0.092; top 26.43 (best top-head); dead 0.2
- wta_shuffled_screen: best 26.44/0.470/0.228; top 27.92; dead 0
- race44 control (reused): 25.93/0.117/-0.099
- oracle_cum 19.24/0.951/0.775; copy 22.13
Bars: B1 best<copy FAIL, B2 ratio[0.5,1.5] FAIL, B3 corr>0.3
FAIL, B4 best<race44 control PASS (24.46<25.93), B5 intention
<shuffled PASS narrow (24.80<24.94), B6 aug<wta FAIL,
B7 wta<shuffled_screen PASS. Step3 FAIL stands.
**Kill criterion TRIGGERED** (pre-registered): best_of_k
still loses to copy — modes/direction are not recoverable
from 4 training loops; acting data (owner Q1-Q4) is the
unlock, stop architecture tweaks.

## Honest reading
WTA mechanism works partially: heads specialize (win rates
spread, dead heads only 0.2/6 mean), best-of-6 beats the
MSE-mean control by 1.47 MAE — averaging was part of the
freeze. But best head still shrunk (ratio 0.126) and
direction wrong (corr -0.027); per fold best head beats
copy only on waking (40.98<43.64). Score selector fails:
top_head 27.47 is worse than race44 control — model cannot
tell which of its own futures is right unseen. Intention
conditioning: true beats shuffled-label narrowly (B5) but
both worse than plain WTA best — hand-defined features do
not add direction knowledge. Augmentation: best_of_k worse,
top_head best of all arms (26.43) — selector/generalisation
hint only, bar B6 FAIL kept. Shuffled-screen worse (B7):
2D layout used, again.
Video actual|wta best_of_k|wta top_head|copy idle LOCO
60f/24fps 1920x480 verified. Test race45 1 OK.
Likeness UNKNOWN owner eyes.
Files: examples/race45/{results.json,run.log,mid.png,
actual_vs_wta_best_vs_wta_top_vs_copy_idle_loco.mp4,ckpt_*.pt},
src/uai/race45/run.py, tests/test_race45.py.
Next: acting data under 2D law (owner Q1-Q4), not architecture.
