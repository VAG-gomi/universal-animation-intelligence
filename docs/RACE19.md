# Race19 — video-panel gate (machine-only thought inside)

## Owner ruling recorded
Owner 2026-12-17: "I will passed but your Reading will help more",
then tapped **"Pass all fields, next video panels"**.
Single-panel verdict recorded PASS on all fields —
identity / composition / colour / line / detail / no-loss —
in `examples/race18/verdict.json` and
`examples/race19/owner_panel_verdict.json`.
**Learning unlocked for that panel only.** Video learning stays
LOCKED until owner actual eyes PASS identity / motion / timing /
acting / secondary / world / no-loss. A panel PASS does not unlock
video learning (unit-tested).

## Built (`src/uai/race19/video.py`, protocol sha bb676b91)
- Intake: video file → panels (ffmpeg decode only, aspect/resolution
  preserved, edge-pad to multiple of 8). Rejects dir/non-video/empty.
- Eye per panel: region centroids/fractions, mean colour, edge frac.
  Displacement between panels: spacing per transition, holds,
  motion-centroid displacement, block motion energy.
- Representation `.uai` v1: panel0 coarse DCT (QDIV=2) + coarse
  panel-to-panel delta DCT (step 8) + declared residual bank
  (step 2, int8) + eye measurements (quad means, block std,
  displacement targets, doubt energy). Original frames NOT stored;
  audit clean.
- Thought inside machine (race18 organs, now panel+temporal):
  doubt ranks panel-blocks by residual energy × (panel + temporal
  mismatch); direction worst 10% panel-blocks/iter; mathematics adds
  residual coefficients; verifier re-measures replica panels AND
  replica displacement vs stored measurements only. Original never
  touched after intake; no Muse, no image model, no external
  intelligence.
- Replica `.uai` v2 reconstructs alone; NPC refuses original access;
  isolated-directory reconstruction verified.

## Placeholder run — NOT owner gate
Avatar idle (activated avatar, darkmode idle), 120 panels, 480×480,
24 fps. Owner gate NOT RUN; awaiting owner video + actual eyes.

| | Before thought | After thought |
|---|---|---|
| Verifier score | 1.605 | 0.090 (stop <0.10, 7 iters, 70% panel-blocks) |
| MAE | 5.7605 | **0.2924** |
| PSNR | 27.811 dB | **55.038 dB** |
| Exact pixels | 29.67% | 29.74% (residual step 2) |
| Diff ≤1 | 33.78% | 88.39% |
| Max diff | 154 | 6 |
| Spacing median orig/replica | 3.9531 / 3.8777 | 3.9531 / 4.0693 |
| Spacing corr | 0.9998 | 1.0 |

Baselines: copy-first-panel MAE 16.7082; shuffled panel order
18.8348. NPC match/isolated/refusal/audit all PASS.
Representation v1 41,021,938 B, v2 39,623,081 B — large.
Eye displacement: median spacing 3.9531, hold frac 0.0 (darkmode
idle carries per-frame noise; spacing is measurement, not acting).

Files: `examples/race19/` — side_by_side_placeholder.mp4,
original/replica mp4, side_by_side_mid.png, diff_heatmap_x10_mid.png,
results.json, verdict.json (UNJUDGED), demo.html.

## Honest bound
Declared DCT measurement + block displacement: codec-like
reconstruction, not semantic understanding, drawing, or acting.
Thought allocates only intake-measured detail, invents nothing.
Representation is large; compression/budget is next optimisation,
not a pass. Numbers do not pass the gate; owner actual eyes do.
No general/pro/likeness claim. Tests race19 3 OK (17+18+19: 9 OK).

## Next
Owner sends video → intake panels → machine thought replica →
side-by-side → owner eyes judge every field → only all-PASS
unlocks video learning.
