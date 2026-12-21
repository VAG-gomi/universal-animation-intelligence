# Small Practise Protocol — pre-registered before scoring
Team: VERIFIER_SMALL_PRACTISE + RESEARCHER_SMALL_PRACTISE folded.
Deviation declared: primary has NO test label (researcher leak-free
continuation) instead of verifier categorical oracle label; mean_label
control therefore not an arm (2,880 stored scalars, banned); fixed
extrapolation is zero-learning control.
Model P3: 3 learned scalars theta=(a_c,a_i,c), box [0,1.5]x[0,1.5]x[0,1],
init 0=freeze, fixed phi=4(1-exp(-tau/4)), psi=1-exp(-tau/10),
prefix points 0..3, predict 4..14, Huber knee3, NLMS s0=2, eta=0.3,
trust clip 0.02/presentation, abstain mean||v||<0.05 (hold).
Dose: presentation=1 section=1 sequential update. Epoch=16.
Arms: freeze0, extrap(1,1,0)0, single16, dose48, repeated160 spaced,
massed160, shuffled_prefix160, eta_half160, eta_double160, dose480
checkpoint. Ledger counts exact; duplicates counted.
Retention: +64 sign-flipped train interference after single/repeated.
Bars:
B1 params<=8 (3) and ledger exact.
B2 repeated MAE < single, freeze, extrap pooled and >=4/5 folds each.
B3 repeated spacing median in [0.35,1.25] every fold; dose480 <=1.25 every fold and MAE<=1.05x160.
B4 repeated dir_cos >=0.30 pooled and > shuffled_prefix+0.10.
B5 endpoint repeated < freeze pooled.
B6 dose curve 16/48/160 not monotonically worsening MAE.
B7 eta sensitivity: sign(repeated-single MAE) same at eta/2 and 2eta.
B8 retention both delta and absolute: repeated delta<single delta and post MAE<=single post.
Pass = B1-B7 (B8 optional tier reported).
Kill: shuffled matches, loses freeze/extrap, spacing out of band -> FAIL kept, no retune.
Bounds: burned loops, continuation only, anatomy/likeness UNKNOWN,
step3 unseen FAIL stands, Q1-Q4 unanswered, owner UNJUDGED.
