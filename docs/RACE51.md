# Race51 — fear-to-body + camera clock + direction/magnitude
# loss: FAIL kept, mechanism partially real, direction still weak

Owner observations (2026-12-19): fear exists but body parts do
not respond correctly; no acting time mechanism — think modern
camera clock hold/snap/spacing; neurons must attach to tools;
freeze rewarded by average loss. Protocol RACE51_PROTOCOL.md
pre-registered sha256 70b5549e before scoring. Existing 5 loops
only, no downloads/capture, LOCO unseen, warp seed own pixels.
Replication of seen loops is not this exam, not claimed unseen.

Built: race47 K=12 rig (anatomy UNKNOWN). GRU (26,537 params)
per-step: prev rig delta + fear vector (seed-motion only:
inward/downward/shrink/speed) + clock (progress sin/cos, prev
gate) -> per-part delta head with fear FiLM scale/shift per part
(fear-to-body mapping) x camera-clock gate g in (0,2)
(hold~0/snap>1), gate supervised by actual spacing/median.
Loss main = MSE + (1-cos direction) + 0.5 log-magnitude +
0.1 gate. Arms: main / mse_control (fear+clock zeroed, plain
MSE) / shuffled_pure (fear+gate targets permuted, identical
otherwise) / copy / oracle_rig. 100 epochs, seed 51, runtime
288s. Test test_race51 1 OK. Video actual|main|mse|shuffled|
copy idle LOCO 60f/24fps 2400x480 verified; mid.png identity
intact to builder eye (likeness UNKNOWN, owner eye final).

## Results (mean LOCO)
- Warp MAE: main 29.0467, mse 24.0011, shuffled 29.6099,
  copy 23.2084, oracle 20.1739.
- Spacing ratio: main 0.5598, mse 0.1297, shuffled 0.6811.
- Spacing corr: main 0.0393, mse -0.0171, shuffled -0.0350.
- Direction cosine: main 0.0212, mse -0.0092, shuffled 0.0083.
- Gate-spacing corr: main 0.0830, shuffled -0.0511.
- Gate hold quartile 0.9567 vs snap quartile 0.9771.
Bars: B1 FAIL (main>copy), B2 FAIL (main>mse), B3 PASS
(main<shuffled), B4 PASS (ratio in [0.5,1.5]), B5 FAIL
(corr<=0.3), B6 PASS (direction >0 and >shuffled), B7 FAIL
(gate corr<=0.2), B8 PASS (snap gate>hold gate).
RACE51 PASS = FALSE. Kill criterion NOT triggered (B3+B6 pass).
Step3 unseen acting FAIL stands.

## Honest reading
Owner diagnosis confirmed in mechanism, not yet in outcome:
direction/magnitude loss unfreezes her (spacing ratio 0.56 vs
MSE control 0.13 — MSE arm wins MAE by near-freezing, exactly
the rewarded-laziness trap), fear/clock correspondence is real
but tiny (beats pure shuffled on MAE, direction, gate corr;
snap gate > hold gate), yet direction cosine 0.021 is near
chance and spacing corr 0.039 ~ none, so she moves bravely in
mostly wrong directions and loses to copy on pixels. Moving
more is not acting correctly. Bounds: fear vector is a
seed-motion proxy, not felt fear; gate separation 0.957/0.977
is weak; 4 training loops cannot teach unseen direction —
acting data Q1-Q4 still unanswered, silence is not yes.
Next honest step: owner eye on video; then either acting data
under Q1-Q4, or Exam B owner-chosen moment with fear/clock as
director controls judged by eye — not more loss tweaks on
5 loops claiming unseen prediction.
Files: src/uai/race51/{run.py,NOTES.md}, tests/test_race51.py,
examples/race51/{results.json,run.log,mid.png,
actual_vs_main_vs_mse_vs_shuffled_vs_copy_idle_loco.mp4}.
