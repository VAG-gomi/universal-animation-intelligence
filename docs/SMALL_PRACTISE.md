# Small Practise Substrate — FAIL kept, no overshoot, under-move
Protocol SMALL_PRACTISE_PROTOCOL.md pre-registered; verifier+researcher
folded; reviewer REVIEWER_SMALL_PRACTISE.md.
## Short plain card
> Tiny practise: only 3 numbers learned, exact dose, no answer label.
> She did not overshoot or melt from amount.
> But she barely moves: staying still still wins.
> Repetition made error worse, not better. FAIL kept.
## Built
src/uai/newborn/small_practise.py P3 theta=(a_c,a_i,c), prefix 0..3
predict 4..14, box projection, Huber+NLMS+trust clip, abstain floor.
Runner run_small_practise.py LOCO 16 train/4 held, tests 3 OK.
## Results
MAE freeze 2.231 < single 2.2476 < dose48 2.2575 < repeated160 2.2747
< dose480 2.2883 < shuffled_prefix 2.3085 < massed 2.3472 < extrap 2.7274.
Repeated spacing median 0.24 (below [0.35,1.25] band every-fold bar),
dir_cos -0.1281, endpoint 5.1767 vs freeze 5.1037. Wins vs single/freeze 0/5,
vs extrap 5/5. Bars B1/B7 PASS, B2-B6/B8 FAIL, pass=false.
Theta small (a_c 0-0.22, a_i 0.03-0.21, c 0.05-0.22): freeze shrinkage.
## Diagnosis
Overshoot removed by construction, opposite failure: shared continuation
gains optimum near freeze because prefix direction reverses/multimodal.
3 scalars cannot store section content; neither establishes nor refutes
owner repetition idea generally. No retune on burned loops, no step4.
Bounds: burned loops, continuation only, anatomy/likeness UNKNOWN,
step3 unseen FAIL stands, Q1-Q4 unanswered, owner UNJUDGED.
Video examples/small_practise/actual_vs_repeated_vs_single_vs_freeze_idle.mp4
