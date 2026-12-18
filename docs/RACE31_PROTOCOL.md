# Race31 protocol — roadmap step3 learned construction generalisation (pre-registered)
Owner continue. LOCO unseen: each loop held out once, train other 4 only.
Seed context panels 0,1,2 of held loop only; generate panels 3..62 (60).
Space: race22/25 macroblock pose coef 30x30x45 (bound: low-freq, breaking
known, seed panel retains detail; construction adds coef delta to seed).
Cached race26 panels; pose coef cached once. No external intelligence,
no own-output training (inner-LOCO residuals are measured actual-vs-model
on train loops only).
Main: PC basis K=48 from train own-mean deviations; seed deviation vs
train global mean projected; full linear dynamics A (ridge lambda=10)
score_t+1=A score_t pooled train; rollout clipped per-PC to train
99.5th pctile magnitude. Delta = recon(score_t)-recon(score_seed).
Arms: copy; template-ID phase advance (race25, train loops only);
main; main+attention (race22 Q/K/V, diagonal Wv beta learned on
inner-LOCO residual regression); main+helper (residual-PC AR1 channels
learned inner-LOCO, correction pred_resid_t-resid_seed) + shuffled-alpha
control + unanchored decomposition; main+JEPA (masked encoder/EMA/VICReg
on train PC scores, latent predictor rollout, ridge decoder to scores).
Metrics panel MAE vs actual, spacing corr/median, per held loop + mean.
Bars: B1 main mean MAE < copy; B2 main < template; B3 main spacing corr
mean >0.5; B4 each ablation (attention/helper/JEPA) mean MAE < main AND
helper < shuffled. Step3 PASS iff B1+B2+B3. Step4 animate-reality
integration only if step3 PASS; else FAIL kept, no rescue, no tuning
after scoring.
