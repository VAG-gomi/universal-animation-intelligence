# Race23 — Eye traceability algorithm (owner: eye is only about traceability; single-frame work got mixed)

## Organ separation (the correction)
- **Organ A — codec/measurement (race17–20):** single-frame/panel
  reconstruction. Stored measurements rebuild pixels. This is NOT eye
  understanding, NOT identity, NOT acting. Owner 100% pass belongs to
  this organ only.
- **Organ B — eye traceability (race23):** answers only *what moved,
  where, when, how far, with what confidence and provenance* —
  pointable in time. No reconstruction, no generation, no semantic
  claim beyond measured continuity. UNKNOWN is first-class.

## Algorithm TRACE (machine-only, numpy/PIL, no external intelligence)
1. Tokenize panel → 12×12 grid cells; signature = mean colour,
   foreground fraction, region-proxy fractions (hair/blush/cardigan/
   skirt/skin colour masks — proxies, not semantics).
2. Link token t→t+1 min-cost in 3×3 neighbourhood:
   cost = colour_dist/60 + 0.45·cell_distance + region_dist;
   confidence = exp(−cost); cost > 1.2 or empty ⇒ UNKNOWN
   (birth/death/occlusion), never forced identity.
3. Chains follow links = trace identities; every panel carries
   sha256 provenance hash; every edge carries t, dx, dy, cost,
   confidence, status.
4. Region tracks: centroid/area/bbox/displacement/speed per panel;
   expression = blush-pixel series; secondary lag claimed only
   |r| ≥ 0.3, else UNKNOWN. Region reliability flagged
   UNKNOWN_PROXY when mean centroid speed > 3 px/panel (proxy bleed,
   e.g. skirt/plaid) — speed then not trusted as body motion.
5. Query: top movers in any panel interval [t0,t1] by chain path.

## Falsifiers (must break, else trace claim falsified)
Shuffled panels ⇒ link cost rises; reversed time ⇒ displacement
sign flips (corr vs negated reversed ≈ 1); splicing another loop
at panel 60 ⇒ cost spike at splice. Results in
`examples/race23/results.json`; trace graphs `trace_<loop>.json`,
visualizations `trace_<loop>.png` (region centroid trails, last
24 panels) + `timeline_<loop>.png`.

## Bounds
Token grid is coarse (20 px cells at 240²): token displacement is
cell-level; sub-cell motion lives in region centroid tracks.
Region masks are colour proxies — skirt especially bleeds into
plaid/cape (UNKNOWN_PROXY where flagged). Traceability ≠ identity
understanding, ≠ acting/intention, ≠ generation. Learning claims
from race21/22 remain FAIL-kept; this organ only traces.
