# Race44 — forever-2D law: with vs without modified fork, FAIL kept
Owner law: every video is 2D, eye logic built around 2D screen
watching straight, test with vs without modified fork.
Protocol RACE44_PROTOCOL.md pre-registered (1 compute amendment:
checkpoint resume after service restart killed run 1, 0 folds
scored). Representation strictly 2D: 225 screen cells (x,y)
x 9ch (smoothed-delta field, cumulative-flow field, seed RGB,
x,y). No t tokens/embedding, no phase/identity dimension.
Same data/target/loss/epochs (4+2) all arms; LOCO seed 0-2,
generate 3-62, warp seed own pixels.

## Result (mean LOCO)
- with_fork (10804 params): MAE 25.93, ratio 0.117, corr -0.099
- without_fork (2642 params): MAE 26.56, ratio 0.166, corr 0.029
- shuffled_screen: MAE 28.62, ratio 0.733, corr 0.047
- oracle_cum 19.24 / 0.951 / 0.775; copy 22.13
Bars: B1-B3 FAIL, B4 fork<nofork PASS, B5 fork<shuffled PASS,
B6 FAIL. Step3 FAIL stands; fork verdict (B4+B5) PASS — first
race where shuffled control does NOT beat main, and 2D layout
is provably used (shuffling screen cells costs +2.69 MAE).
2D-only fork MAE 25.93 < race43 (x,y,t) 27.11 and race42
26.54 (bounded: epochs differ, not a pre-registered bar).
But movement still shrunk (ratio 0.117) and direction wrong
(corr -0.099): beats neither copy nor stillness. Per fold fork
wins idle/milestone/waking/working, loses making_something.
Video actual|with_fork|without_fork|copy idle 60f/24fps
1920x480 verified. Test race44 1 OK. Likeness UNKNOWN.

## Freeze-bias audit (owner: "always stay still" law?)
No literal "stay still" law in code/docs. Freeze bias is real
but written as mathematics/rules in three places:
1. LOSS: MSE on flow increment. Measured on teacher targets:
   zero-motion MSE beats persistence-delta MSE ~2.5x every loop
   (idle 0.193 vs 0.481; milestone 0.651 vs 1.901; working
   0.052 vs 0.132); optimal gain on last delta is NEGATIVE
   (-0.04..-0.14, oscillation). Shrinking toward still is the
   MSE-rational move. Anti-shrink spacing term lam=0.05 is
   weak against this; fg weighting gives top-quartile cells
   only 32-41% of loss weight (background still dominates).
2. WRITTEN HOLD RULES: race33 confidence gate (Muse-written
   protocol, owner "give confidence"): cos<0.3 -> UNKNOWN hold,
   delta=0 exactly; 84.7-86.8% of elements held. Race25
   proposed abstain/damp doubt gate (never implemented).
   Unknown-verb abstain (fullstack core: "never invent
   acting") and race12 intention UNKNOWN are instruction/
   label abstention, not motion freeze. No written rule says
   "unseen -> don't move"; race33 hold is the closest, and it
   froze by design (ratio 0.006).
3. FORCING-MOVE COUNTER-RULES also written: anti-shrink loss,
   spacing-ratio bar [0.3,1.5], race39 spacing-budget scaling
   (ratio forced 0.945, direction still wrong), race33 MOVE
   at gain for confident elements. Forcing magnitude without
   direction = over-moving/ghosting (races35/36/39).
Verdict: stillness is not an owner law; it is the loss optimum
+ one Muse-written hold rule. Removing hold rules alone gave
over-moving; keeping MSE alone gives freeze. Direction/acting
knowledge remains the bottleneck, now under forever-2D law.

Files: examples/race44/{results.json,run.log,mid.png,
actual_vs_fork_vs_nofork_vs_copy_idle_loco.mp4,ckpt_*.pt},
src/uai/race44/run.py, tests/test_race44.py.
Next: acting data under 2D law (owner Q1-Q4), not architecture.
