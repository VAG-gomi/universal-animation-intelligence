# Golden-ratio spacing test — pre-registered protocol
Date: 2026-12-19. Data: race11 S_t spacing/holds/keys/breakdowns/beats, 5 avatar loops, 120 frames each, actual_animation. No new data, no phi forcing.

## Question
Does phi=1.618034 govern animation spacing/timing in these loops better than other ratios/constants, beyond shuffled order?

## Operationalizations (all reported, primary first)
P1 PRIMARY successive spacing ratio: r_t=max(s_t,s_{t+1})/min(s_t,s_{t+1}) >=1, s>0. Score for constant c = median |log(r_t)-log(c)| (lower better), pooled and per clip. Constants: 4/3=1.333, sqrt2=1.414, 1.5, phi=1.618, pi/2=1.571, sqrt3=1.732, e/ ? excluded >2 scale mismatch, 2.0, 1.25, 1.0 (no-change).
P2 density excess: fraction r_t within +-5% of c vs adjacent equal-log-width bands below/above.
P3 key-interval successive ratios and breakdown fraction between surrounding keys vs 0.382/0.618 and vs 0.5, 1/3,2/3.
P4 hold-run durations, beat intervals: successive ratios, distributions.
P5 anticipation proxy: local spacing minima followed within 12f by peak >=2x; peak/min ratio and rise duration; descriptive only (proxy, not semantic anticipation).
P6 beat/key phase position /119 vs 0.382/0.618 descriptive.

## Falsifiers / verdict bars (fixed before scoring)
Phi SUPPORTED only if ALL: (a) phi best primary score pooled among constants; (b) phi best in >=4/5 clips; (c) pooled phi score better than 95% of 2000 within-clip shuffled-spacing controls (seed 20261219); (d) density excess at phi >0 vs adjacent bands.
If any fails: phi NOT ESTABLISHED as governing mechanism in these loops. A near-phi median alone, or winning a secondary metric, does not rescue.
Bounds: 5 loops, one character/style, spacing is aggregate flow magnitude (direction lost); semantic anticipation UNKNOWN from spacing alone.
