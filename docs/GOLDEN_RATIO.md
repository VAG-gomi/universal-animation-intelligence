# Golden-ratio spacing test — verdict: NOT ESTABLISHED / falsified as governing mechanism here
Protocol pre-registered before scoring: `docs/GOLDEN_RATIO_PROTOCOL.md` sha256 bfc40a2df898e08561f9771606f70927ce5bcee8ef5275fc2bfba9460b84386e. Data: race11 S_t, 5 avatar loops x120f. Raw output: `examples/golden_ratio/results.txt`.

## Primary: successive spacing ratio r=max(s_t,s_{t+1})/min(...)
Pooled n=590, median r=1.118, mean 1.253. Per-clip median r: idle 1.108, making 1.078, milestone 1.139, waking 1.094, working 1.218.
Median |log r - log c| pooled (lower better): 1.0:0.112, 1.25:0.146, 4/3:0.195, sqrt2:0.246, 1.5:0.302, pi/2:0.346, phi:0.373, sqrt3:0.441, 2.0:0.583.
Phi best in 0/5 clips (1.0 wins 4, 1.25 wins working). Bars (a),(b) FAIL.
Shuffled control (2000 within-clip shuffles): phi score median 0.345, observed 0.373; 99.2% of shuffles score <= observed (closer to phi). Ordered animation is smoother than phi; shuffling destroys smoothness and moves ratios toward phi. Bar (c) FAIL — opposite direction.
Density within +-5% of phi: 2.88%, excess +1.02pp vs adjacent bands, but every tested constant shows similar excess (sqrt2 +4.03pp largest) — not phi-specific. Bar (d) technically pass, non-unique.

## Secondary
Key intervals: median 9f, successive-ratio median 1.25, best constant 1.25 not phi.
Breakdown fraction between keys: n=54, median 0.50, mean 0.504; closest target 0.5 (median abs dev 0.125) vs 0.382 (0.154) / 0.618 (0.164). Centre, not golden section.
Holds: idle 24/119 (runs 2,4,3,15f), milestone 25 (one 25f run), waking 24 (6,15,3), working 1, making 0. Hold placement is situation-specific, no phi pattern.
Beat intervals median 16f, range 11-54.
Anticipation proxy (local min then >=2x peak within 12f): n=43, peak/min median 3.11, rise median 7f; concentrated in working (23). Proxy only; semantic anticipation UNKNOWN.
Spacing medians differ hugely by situation: working 0.228, making 0.401, idle 0.530, waking 1.553, milestone 2.421 px/f.

## Interpretation
No golden-ratio mechanism is missing. Real timing structure present: smooth successive spacing (ratio ~1.08-1.22), centred breakdowns, situation-specific holds/beats. Forcing phi spacing would make motion jumpier than the actual animation. What UAI lacks remains acting direction + camera-clock hold/snap/ease attached to body parts, not phi.
Bounds: 5 loops, one character/style, aggregate spacing magnitude (direction lost).
