# Race-12 protocol (pre-registered before scoring, 2026-12-17)
Owner law: learn ONLY from actual animation. Training input = race11
S_t records of 5 activated-avatar loops ONLY. Own demo output
(race8/9/10) forbidden in training; provenance audit must prove it.
Animation = animate reality: simulator state is intention->body->
contact/weight->secondary->world, not picture jiggle.

Descriptor/frame (21d): fg centroid, log fg area, bbox w/h,
5 region centroids + log pixels, log blush. Standardised on train fold.
Models: persistence, linear extrapolation, ridge-direct (window4),
JEPA latent (MLP enc 21->32->8 on window-mean+last, predictor 8->32->8,
EMA target 0.996 stop-grad, VICReg var/cov, ridge decoder eval-only).
Validation: leave-one-clip-out (5 folds), horizons 1/4/8/15 frames.
Shuffled-time control: same ridge trained/evaluated on shuffled frames.
Bars:
 B1 provenance: 600/600 frames actual_animation, manifest hashes,
    zero own-demo paths in race12 code/manifest.
 B2 predictor: report all; JEPA claim only if beats persistence at
    h>=8 mean LOCO MSE. Ridge vs linear/persistence reported.
 B3 shuffled control worse than ordered ridge at h4 (mean MSE).
 B4 timing grammar: spacing/hold/key-interval/ease stats per clip +
    pooled; no claim beyond these 5 loops.
 B5 secondary lag: lagged-ridge LOCO R2 vs lag-0; claim only if
    improves and |r| gate from race11 met somewhere.
 B6 beat/intention: nearest-centroid situation proposal LOCO with
    margin abstain -> UNKNOWN; accuracy on non-abstained reported,
    intention truth = clip situation label only (bound).
 B7 simulator invariants: planted foot slide 0, COM-in-support or
    step event, secondary lag >0, spacing profile has hold+ease
    (not constant), state JSON exported. No picture claim.
No tuning after scoring. Failures kept.

AMENDMENT (disclosed, after LOCO absolute scoring): absolute descriptors
encode per-clip framing/pose; LOCO absolute failure preserved as scored.
Task also required held-out FRAME validation. Supplementary arm:
predict DELTA from last frame (motion, not position), LOCO + within-clip
last-24-frame holdout, same baselines/bars. Not a rescue of B2 absolute.
