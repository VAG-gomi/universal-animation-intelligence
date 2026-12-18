# Race40 protocol — AIGRIM analytic-attention motion-token LOCO
Pre-registered before scoring. Owner approved local Aigrim test run.
Original aigrim repo unmodified; import read-only from clone.

Question: does AIGRIM TinyTransformer with full learned Q/K/V +
analyticGrads (vs race22 diagonal/Wv-only) learn unseen acting?

Data: 5 avatar loops cache_panels (120x480x480). LOCO: held loop
never in PCA/kmeans/tokenizer/model training. Seed context panels
0,1,2 only; generate panels 3..62 (60), same exam as races31-39.
No external intelligence in loop. Identity/anatomy step1+2 observer
report only (boundary16), never brake/feedback.

Motion token: block flow 32px (15x15x2) seed-anchor->panel, smoothed;
PCA K=8 + mean from train-loop flows only; deterministic k-means
vocab=64 on train coeff vectors only; one token per panel.
Train anchors per train loop a in {0,15,30,45}: token seq panels
a..a+62 (flow rel. a+2). Model TinyTransformer(vocab=64,d=32,seed=42),
analyticGrads SGD lr=0.3, 200 epochs over 16 sequences/fold, fixed
order. Generation: greedy argmax from held context tokens panels
0,1,2, 60 tokens; decode centroid coeff -> flow -> warp seed panel
own pixels (no additive ghost).
Controls: copy seed; shuffled-token training (same model/hparams,
deterministic frame-order shuffle of train seqs); oracle-token
ceiling (held future encoded nearest centroid, ceiling only).
Bars mean LOCO: B1 aigrim MAE<copy; B2 spacing ratio in [0.3,1.5];
B3 spacing corr>0.3; B4 aigrim MAE<shuffled. Step3 pass=B1&B2&B3.
No tuning after scoring. Video idle actual|aigrim|copy 60f/24fps.
Owner verdict UNJUDGED, likeness UNKNOWN.
