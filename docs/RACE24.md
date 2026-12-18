# Race24 — TRACE limits removed (owner: again limitations)

Machine-only, no external intelligence. Eye traceability only
(what moved where when, confidence+provenance); no reconstruction.

## Limits removed vs race23
| Limit | Race23 | Race24 |
|---|---|---|
| Grid | 12×12, 20px cells | multi-scale 12/24/48 (20/10/5px) + neighbour-context signature fusion |
| Search | 3×3 radius1 | radius 1/3/6 cells (20/30/30px reach) |
| Signature | colour+fg+region | + colour-std texture, edge magnitude, orientation histogram, Laplacian |
| Threshold | fixed cost>1.2 | adaptive per panel-pair `clip(median+5·1.4826·MAD, 0.25, 1.35)`; absolute ceiling kept so shuffled panels cannot adapt to TRACED |
| Displacement | cell-level | sub-cell fg-centroid refined token positions |
| Occlusion | lumped UNKNOWN | OCCLUDED (forward-backward mutual-best fail, small margin, fg collapse, target claim conflict) + TRACED_AMBIGUOUS + BIRTH/DEATH counts |

## Results (5 actual loops ×120 panels; `examples/race24/results.json`)
| Config | Confidence | UNKNOWN+OCCLUDED | Mean threshold | Mean disp px | Trace runtime/clip | Shuffled ratio | Reversed corr | Splice spike |
|---|---|---|---|---|---|---|---|---|
| coarse12 | .863–.986 | 0.02–5.7% | .25–.81 | .017–.329 | 0.4–1.3s | 3.12–8.81× | .716–.999 | 8.48–62.42× |
| medium24 | .773–.969 | 0.7–10.8% | .25–1.08 | .010–1.119 | 1.2–3.4s | 2.31–7.42× | .913–.971 | 5.74–33.12× |
| fine48 | .771–.959 | 3.0–16.2% | .27–1.15 | .007–1.765 | 9.4–13.8s | 2.03–4.92× | .924–.995 | 4.81–19.57× |

Prepare (tokenize all scales): 6.6–8.6s/clip. Falsifier runtime
(3 traces): coarse 0.8–2.7s, medium 4.2–9.4s, fine 34.7–62.8s per clip
(machine under shared load; trace-only times above are the cleaner read).

## Bars
- medium24: shuffled/reversed/splice/unknown-reported **all PASS 5/5**
- fine48: **all PASS 5/5**
- coarse12: reversed **FAIL kept** (waking corr .716 < .8) — the coarse
  limit was real; finer scales fix it (.913 medium, .924 fine on waking).

## Honest tradeoffs / bounds
- Finer ≠ free: fine48 UNKNOWN+OCCLUDED rises to 3.0–16.2% (5px cells
  are noisier; adaptive threshold honestly refuses more), confidence
  lower on high-motion loops (milestone .771), runtime ~10× coarse.
  Shuffled/splice ratios shrink at fine scale (more tokens find
  accidental matches) but stay well above bars.
- Mean displacement grows with resolution on real-motion loops
  (milestone .33→1.12→1.76px; waking .24→.59→.83px): coarse cells were
  hiding sub-cell motion. Near-still working stays ~0 at all scales.
- Region masks remain colour proxies; traceability ≠ identity/acting/
  intention/generation. No semantic claim earned.
- Viz: `trace_<loop>_unlimited.png` rows coarse/medium/fine, panels
  0/60/119, red arrows = traced displacement ×4, yellow = OCCLUDED,
  blue = UNKNOWN. Fine trace graphs `trace_<loop>_fine48.json` (~135MB
  total — large, bound kept).
- Tests race24 4 OK (sub-cell, adaptive bounds, falsifiers, vanish occlusion).
