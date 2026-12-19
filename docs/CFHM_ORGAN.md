# CFHM as UAI organ — third trilogy model, similar/opposite diagnosis

Owner correction 2026-12-19: three models, not two. Read installed
cfhm 0.1.0 code only (trilogy venv), no downloads. Evidence labels:
OBSERVED = code read; INFERRED = fit to UAI; UNKNOWN.

## What it really is (OBSERVED)
- Contagion-Fragility Hazard Model, shipped as a **negative-result
  artifact**: its own docstring says under the bound regime the learned
  transmission channel stays near initialization.
- 200 nodes, typed directed edges (major/minor/advisory), 104 train +
  26 test weeks, binary events. Hazard logit per node =
  fragility MLP(9 features) + transmission messages from neighbours'
  decaying event history (taps 0.5/0.8/0.95) − c·own recent-event
  history (decay 0.7). Transmission amplitudes bounded, row sum ≤0.95
  (spectral/stability bound), L1-penalized.
- Do-mask: `interventional_hazard_mass()` forecasts with transmission
  channel removed — same interventional move as maf.
- Worlds: planted truth (fragility, typed transmission, maintainers
  forcing children in arm A2, visible graph thinned to 85% in A2);
  metrics precision@k / AUROC on future-event labels.
- Hard bounds: N=200 and shapes enforced, binary scalar events,
  weekly clock, no body/space/direction/psychology. Never exercised
  in our first-contact run (maf/lhe were; cfhm was not).

## Cosmetic vs real
Real: typed-edge contagion with multi-timescale decay taps, per-node
fragility baseline, self-history suppression term, stability bound,
do-masked forecast, honest negative-result shipping.
Bound/cosmetic for UAI: binary events on a weekly clock cannot carry
acting direction; transmission channel itself was the failed learner
in its own regime — importing it as a proven learner would repeat
the cosmetic-claim error. Its value is structure + discipline.

## Similar / opposite vs UAI and living being
Similar: body parts are nodes; acting spreads — gaze escape triggers
shoulder rise triggers hand protection triggers breath hold. That is
contagion across a typed body graph, exactly cfhm's shape. Fragility
= per-part shyness baseline (some parts break first). Self-history
suppression = refractory/habituation: a part that just moved resists
moving again. Decay taps = multi-clock body (fast startle, slow
blush, slowest hair) — the camera-clock observation in equation form.
Opposite: living contagion is felt from inside and changes the
feeler; cfhm nodes feel nothing, events are binary, clock is uniform
weeks. UAI today has parts with no contagion law between them
(fear exists, body-part response wrong — owner observation);
cfhm has contagion law with no body. Each holds the other's missing
half. Also opposite in honesty direction: cfhm ships its failure as
the artifact; UAI must keep doing the same (FAIL kept).

## Connection map — fit inside UAI, not beside
1. cfhm → **contagion/fragility organ** (body-graph hazard):
   nodes = race47 rig parts (K=12) + face channels (gaze, blush,
   mouth) + breath; typed edges = anatomical/psychological coupling
   (major: gaze→head, minor: shoulder→hand, advisory: hair/cloth
   follow); event = part crosses movement threshold (snap/hold
   transition from camera clock); fragility = per-part shy baseline;
   taps = part clocks; c term = refractory after movement.
   Output hazard mass per part = which parts are about to move,
   when — timing/which, not direction. Direction still from
   maf-mechanism / graph chunks; warp own pixels unchanged.
2. Do-mask use: forecast with contagion masked vs unmasked measures
   how much of her movement is body-spread vs externally driven —
   a falsifiable decomposition, same discipline as maf psi-mask.
3. Chain with siblings: lhe picks discriminating moment → maf
   separates acting law from loop artifact → cfhm predicts part
   contagion timing → warp → ledger scores → Aigrim consolidation.
   Three organs, three questions: what law (maf), where to look
   (lhe), how it spreads through the body (cfhm).

## Smallest falsifiable test (existing 5 loops, no downloads)
- Build part-event series from race47 rig deltas (threshold =
  pre-registered quantile), typed edges from spatial adjacency +
  owner body law; fit cfhm-shaped hazard (scaled N, not literal
  200-node package) LOCO.
- Arms: full contagion vs do-masked (no transmission) vs
  shuffled-edge graph vs fragility-only. Bars: full beats masked
  and shuffled on held-loop event AUROC/precision@k, and learned
  transmission amplitudes move off initialization (cfhm's own
  negative result is the kill criterion: if b stays at init,
  contagion is not learnable at n=4 loops — say so, keep FAIL).
- Bound: 4 train loops, ~15 nodes, binary events lose direction
  and magnitude; expect weak. Timing claim only, never acting claim.

## Verdict
Yes — third organ, and arguably the closest to the owner's
fear→body observation: fear is the fragility baseline, body-part
response is the contagion channel that UAI lacks and cfhm formalizes.
But its own transmission learner failed in its home regime, so it
enters as structure + test discipline, not proven mechanism.
Q1–Q4 unchanged, step3 FAIL unchanged, likeness UNKNOWN,
owner eye final.
