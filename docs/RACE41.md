# Race41 — true 2D (x,y,t) attention + dimension identification 1-5D
Owner: "Is it because you put an 1D limitation" — yes (race40).
Owner law added: future limitation 1D to 5D enough, model need
identify dimensions. Protocol RACE41_PROTOCOL.md sha 512dfd5c
(amendments pre-scoring only: compute epochs/stride, bars unchanged;
first run timed out 1500s zero folds scored). No tuning after scoring.

No 1D squeeze: one token per (x,y,t) cell, 15x15 grid x 3 times =
675 tokens/sample, 10 channels (delta-flow, cumulative flow, RGB,
x, y, dt), queries 225 latest cells, keys all 675, full learned
Wq/Wk/Wv/Wo (AIGRIM analytic-attention form, numpy manual backprop,
gradchecked), 2D locality bias, continuous delta head, warp seed
own pixels. LOCO seed panels 0-2, generate 3-62, same exam.

LOCO mean: attn2d MAE 25.686 vs copy 22.13 vs shuffled-time 25.783
vs oracle-delta 19.245. Spacing ratio 0.165 (race40 1D: 0.0),
corr -0.092. Bars B1/B2/B3 FAIL, B4 PASS narrow. Step3 FAIL stands.

What the 1D fix proved: channel now carries acting — oracle-delta
ceiling beats copy (19.24 < 22.13, ratio 0.951, corr 0.775) where
race40 oracle-token lost (24.19 > 22.13, ratio 0). Generation no
longer frozen-collapse; it moves (ratio 0.165) but wrong/under-
trained: train loss barely moved (e.g. idle 0.299 -> 0.282, 8
epochs stride-2 compute cap), MAE worse than race40. Model failure
now, not channel failure. Next honest: more training compute
(GPU platform) / lr schedule, fresh protocol — not tuned here.

Dimension identification (dimension.py): axes 1D=t, 2D=x,y,
3D=x,y,t, 4D=+channel, 5D=+phase/identity; ridge probe with
channel x axis interactions, smallest D within 95% of 5D R2, never
squeeze below identified D. Synthetic known-D controls recover
1,2,3,4,5 exactly (5/5, unit test). Real motion: identified 5D in
4/5 LOCO folds (idle/making/waking/working), 1D in milestone fold;
probe R2 weak/negative in waking/working folds — identifier bound
kept, majority says motion data is 5D, so 1D squeeze was illegal
by owner law and 5D representation is the ceiling needed.

Tests race41 4 OK (token shape, gradcheck, bias locality, dimension
synthetic). Video actual|2d-attn|copy idle 60f/24fps verified.
Owner verdict UNJUDGED, likeness UNKNOWN.
