# Race33 protocol — confidence-gated velocity dynamics (owner: give confidence)
Pre-registered before scoring. LOCO unseen: each loop held out once,
train other 4 only. Seed context panels 0,1,2 of held loop only;
generate panels 3..62 (60). Cached race26 panels / race31 pose coef
30x30x45. No external intelligence, no own-output training.
Identity constant separate channel as race32: identity lives in seed
panel pixels, never projected; motion d=proj(P_t-P_seed), d_seed=0,
velocity proj(P_2-P_1). Dynamics velocity-only v'=A v (B=0, race32
safer channel), ridge lambda=10, PC K=48 train motion subspace.

Confidence gate (the change): inner-LOCO on train loops only (each
train loop held once, velocity dynamics on other 3, raw delta coef vs
actual delta). Per horizon bucket (6 buckets x 10 panels) and per
coefficient element (30x30x45), pooled inner folds (40 samples):
direction agreement cos = <pred,actual>/(||pred|| ||actual||),
optimal gain g = clip(<pred,actual>/<pred,pred>, 0, 1) (safety cap,
race32 milestone explosion). Gate tau=0.3 (TRACE lag-claim precedent
|r|>=0.3): cos>=tau -> MOVE with gain g; cos<tau -> UNKNOWN hold,
delta element = 0 exactly. No global horizon shrink: confident
elements move at their own gain, unsure elements hold. Report moved
fraction, UNKNOWN fraction, mean cos of moved, per bucket.
Construction: seed panel + delta_panel(gated delta coef).

Arms: copy; velocity_ungated (raw, gain 1); velocity_global_gain
(race32 velocity arm: per-horizon scalar gain inner-LOCO);
confidence_gated (main); shuffled_confidence (gate+gain permuted
across elements within bucket, seed 33, control: same amount of
movement, wrong places).
Metrics panel MAE vs actual, spacing corr + spacing median ratio
gen/actual, per held loop + mean. Video idle actual|confidence_gated|
velocity_global_gain 60f/24fps.
Bars pre-registered: B1 confidence_gated mean MAE < copy;
B2 confidence_gated < velocity_global_gain AND < shuffled_confidence;
B3 spacing corr mean > 0.5 (unchanged step3 bar, not lowered);
B4 not-paused: spacing median ratio mean >= 0.5.
Step3 PASS iff B1+B2+B3. Else FAIL kept, no rescue, no tuning after
scoring (tau, buckets, cap fixed here).
