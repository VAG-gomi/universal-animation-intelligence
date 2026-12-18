# Race-12 — Learn from ACTUAL animation only + animate-reality simulator (2026-12-17)
Protocol RACE12_PROTOCOL.md pre-registered sha 9d08c13f…, disclosed
amendment 0e8819a6… (delta arm). Training input ONLY race11 S_t of
5 avatar loops, 600 frames, provenance manifest+hashes in
examples/race12/results.json. Own demo output: 0 frames, grep-clean.

## Predictor (leave-one-clip-out, descriptor MSE)
Absolute descriptor: persistence wins every horizon (h1 .0118, h4 .0925,
h8 .2341, h15 .4156); JEPA latent h8 3.019/h15 3.395 (2192 trainable, EMA 1640, decoder
189, imported 0, rank 8) far worse; ridge worse. B2 FAIL kept.
Diagnosis: absolute region centroids encode per-clip framing/pose —
cross-clip position prediction is the wrong target.
Delta arm (supplementary): JEPA-delta h1 .0121/h4 .1109/h8 .3003/
h15 .5823 — beats linear+ridge, approaches but does NOT beat
persistence cross-clip. Within-clip frame holdout: JEPA h1 .00942
beats persistence .00972 (only win); longer horizons persistence wins.
Shuffled control worse at h4 (4.90 vs ridge 2.64): B3 PASS — order
carries real signal. Honest bound: 5 loops, 120f each, region-proxy
descriptors; motion prior is weak, not a learned animator.

## Timing/spacing grammar (actual loops)
Median spacing .23–2.42 px/f by clip; hold frac 0–.21; key interval
~9.5–10.7f; spacing autocorr1 .49–.97; pooled ease start/mid/end
1.016/0.974/1.016 (near-even spacing between keys, slight mid dip —
not strong ease-in/out in these loops).
## Secondary lag
Lagged ridge LOCO R2 ~ -0.007 both hair/skirt: NO cross-clip lag
model learned. Race11 within-clip lag claims stand; general lag
prior NOT established. Simulator spring lag is construction, labelled.
## Beat/intention
Proposal = UNKNOWN for all held-out clips: unseen intention cannot be
named from similarity. Needs labelled intention examples.
## Animate-reality simulator (state, not picture)
src/uai/race12/simulator.py: intention capacitor (desire/fear/charge/
cap/leak/release) -> body COM PD dynamics -> contact/weight (planted
feet, support interval, step event) -> secondary springs (hair/skirt)
-> world (gravity/ground/stimulus). Priors: learned ease+hold grammar.
Invariants PASS: planted slide 0, COM-in-support-or-step, secondary
lag 6f |r|=.421, spacing non-constant, charge>leak before release.
Output examples/race12/simulator_hears_name.json (120 states).
Bound: prototype state simulation; no rendering/likeness/pro claim;
body is COM+feet, not full articulated anatomy yet.
Tests tests/test_race12.py 5 OK.
