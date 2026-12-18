# Race26 — learned pixels breaking: diagnosis + full-detail fix

Owner: "now you see too at learned pixels full animation starts
breaking". Correct, and measurable.

## Diagnosis (race25 breaking, three stacked limits)
1. 30x30 macroblocks = 16px cells, 2x2 DCT blocks pooled (averaged)
   into one coefficient set → block artifacts, smeared edges.
2. Only DCT frequencies u+v<=4 kept (15 of 64): high-frequency
   detail (hair strands, plaid, blush hatch, line art) has no
   channel to move through → ghosting/breaking when she moves.
3. PCA K=80 truncation on top; spacing magnitude 0.659 vs actual
   2.193 (motion energy lost in the limits).
Breaking metric: boundary-artifact ratio (mean |diff| across 16px
cell boundaries / interior). Actual 1.076, race25 replica **1.706**.

## Fix, no limits in construction
60x60 blocks, no pooling, all 64 DCT frequencies x3 (invertible,
so full-detail coefficient space == pixel space exactly; declared
equivalence). Phase PCA on full-detail deviation panels
(691,200 dims/panel, 600 panels). K smallest in sweep
(80,160,320,480) with var-frac>=0.99; 480 amended in after
var-frac@320=0.9861<0.99 was known, before any K480 result
(owner no-limits). Seed idle panel 2 only, 60 panels, same
identification as race25. No external intelligence, no own-output
training; training panels are race20 representation panels of the
actual loops (budget1 lossy, same as race25).

## Results (seen loop idle, copy-seed MAE 12.921)
| arm | MAE | spacing med (actual 2.193) | boundary16 (actual 1.076) | laplacian ratio |
|---|---:|---:|---:|---:|
| race25 low-freq K80 | 11.936 | 0.659 | 1.706 | 1.177 |
| full-detail K80 | 7.577 | 1.108 | 1.077 | 1.117 |
| full-detail K160 | 5.720 | 1.450 | 1.080 | 1.133 |
| full-detail K320 | 3.106 | 1.792 | 1.079 | 1.146 |
| full-detail K480 (var-frac .9984, main) | 0.448 | 2.241 | 1.074 | 0.998 |
| K=full ceiling | 0.000 | 2.193 | 1.076 | 1.000 |

At the SAME K=80, full detail alone removes the block breaking
(boundary ratio 1.706 → 1.077 = actual) and cuts MAE 11.94 → 7.58:
the breaking was the limits, proven, not the learning idea.
Spacing corr K480 0.9993, PSNR 43.1 dB.

## Honest bounds
- K480 from 600 training panels is a heavily memorized subspace:
  seen-loop phase-trajectory advance, NOT novel acting, NOT
  generalization. K=full is codec memorization ceiling only
  (MAE 0 by construction), not a deliverable.
- LOCO generalization FAIL (race25) stands; full detail does not
  fix cross-loop transfer.
- Laplacian ratio >1 at K<=320: replica detail is slightly
  over-sharp/noisy vs actual even when boundaries are clean.

Files: examples/race26/actual_vs_learned_fulldetail_idle.mp4
(left actual, right learned K480), mid PNG, zoom PNG, results.json,
owner_verdict_form.json UNJUDGED. Tests race26 3 OK.
Next: race27 double network — helper NN learns from rebuild error
data, assists main.
