# Race32 protocol — step3 fix: seed-relative delta dynamics, identity constant
Pre-registered before scoring. Owner continue fix. LOCO unseen: each loop
held out once, train other 4 only. Seed context panels 0,1,2 of held loop
only; generate panels 3..62 (60). Space: macroblock pose coef 30x30x45,
cached race26 panels / race31 pose coef. No external intelligence, no
own-output training (inner-LOCO residuals measured actual-vs-model on
train loops only).

Fix vs race31: identity offset is a separate CONSTANT channel. It lives
in the seed panel pixels and is never projected into dynamics. Motion
state is seed-relative delta score d_t = proj(P_t - P_seed), d_seed = 0
exactly, velocity v_seed = proj(P_2 - P_1) from seed context. PC basis
K=48 from train own-mean deviations (motion subspace only).
Main dynamics: v' = A v + B d, d' = d + v', full matrices ridge lambda=10,
trained pooled on train loops with origins o in 0..58, horizons 1..60
(d = x_t - x_o, v = x_t - x_{t-1}, target x_{t+1} - x_t).
Per-horizon scalar gain g_h in [0,1] learned inner-LOCO only
(<pred,actual>/<pred,pred> pooled inner folds), applied to main delta.
Construction: seed panel + delta_panel(g_h * recon(d_t)).

Arms: copy; template-ID (race31, train loops only); race31-main control
(identity-rotated, for fix attribution); main (delta dynamics + gain);
main_nogain ablation; velocity-only ablation (B=0, gain inner-LOCO);
main+attention (race22 Q/K/V diagonal Wv fit inner-LOCO residual delta);
main+helper (horizon-bias residual-PC channel: mean inner-LOCO residual
trajectory, KR=64) + shuffled-horizon helper control; main+JEPA
(race31 JEPA on train scores, seed score = 0 = mean pose, identity
constant, raw no gain, epochs=120).
Metrics panel MAE vs actual, spacing corr/median, per held loop + mean.
Bars re-registered (same as race31): B1 main mean MAE < copy;
B2 main < template; B3 main spacing corr mean > 0.5;
B4 each ablation (attention/helper/JEPA) mean MAE < main AND
helper < shuffled. Fix attribution: B5 main < race31-main control.
Step3 PASS iff B1+B2+B3. Step4 only if PASS; else FAIL kept, no rescue,
no tuning after scoring.
