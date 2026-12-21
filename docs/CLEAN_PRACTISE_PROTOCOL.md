# Clean practise protocol — frozen before training (2026-12-19)
Verifier bars: team_handoffs/VERIFIER_CLEAN_PRACTISE.md. Researcher:
team_handoffs/RESEARCHER_CLEAN_PRACTISE.md. Deviation declared:
researcher retrieval library violates verifier capacity cap (stored
sections count), so learner is parametric calibrator only; purpose
selection remains newborn slot, not claimed here.
Task: frames0-7 -> 8-14, root excluded, no label input.
Model 27 params: coeff[7 horizons x 3 features v_last,v_mean,accel]=21
+ gain[6 joint groups torso/head/Larm/Rarm/Lleg/Rleg]=6. <=32 small tier.
Init a_h=b_h=0.5h,c_h=0,gain=1. Online Adam lr0.01, batch1 section,
MSE, order shuffled per epoch (spaced interleaved), seeds 11,22,33.
Dose ladder 1/5/10/20/50 epochs, epoch=935 presentations exact,
selection lowest median-seed val MAE, ties smaller dose.
Arms: main, 1-epoch, shuffled context-future pairing (perm seed 999,
same dose/seeds), freeze, mean-label (train only; ACCAD canonical key=
alpha-only action, trailing s stripped; unseen/CMU=global mean), CV.
Val gate then test once per verifier. Skeleton video: val example if
gate fails (test unopened), else first E2 test section, predeclared.
