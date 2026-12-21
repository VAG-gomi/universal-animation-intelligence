# Reviewer — newborn UAI bow + wave practise/selector (independent audit, 2026-12-19)

> Bow and wave clips are in her practise library, hello means greeting
> wave because you ruled it. She picked a bent-over waiting person for
> bow, and a lying-still jitter for wave/hello, then said don't-know
> only because wave and hello are the same movement competing with
> each other. Exam failed. Bow is one person only, so no
> unseen-person bow claim. Not acting, not her likeness, your eye
> not yet judged.

**Verdict: CONFIRM FAIL kept. No upgrade; A2/C1 PASS downgraded to
literal-but-trivial/vacuous (below).** Bars as built: A1 FAIL, A2
PASS (trivial), A3 FAIL, A4 FAIL, B1 FAIL (0/5 folds), C1 PASS
(literal bar, near-zero discrimination evidence). Ceiling was
PARTIAL; not earned, and as written A1 was not earnable at all
(oracle check, §2). Owner eye UNJUDGED, likeness UNKNOWN, step3
unseen-acting FAIL stands. No retune/rescue attempted; this material
is scored/burned for these claims. Attribution: mocap.cs.cmu.edu,
NSF EIA-0196217 (CMU conditional, no redistribution); ACCAD CC BY
3.0, 100STYLE CC BY 4.0.

Material truth, cluster-honest: bow `111_02`/`113_02` 7 sections =
**1 cluster** `cmu111_113`; wave `111_37`/`113_27` 5 sections = same
cluster; wave_hello `141_16` 2 sections = 1 cluster `cmu141`;
effective N = **2 train clusters**. Sections/folds are not persons;
bow unseen-person is impossible from this data, wave unseen-person
NOT ESTABLISHED (hello fold is N=1 clip/cluster cross-person motor
check). Hello = greeting wave is owner-ruled Track H dictionary,
not learned language/intention/context.

## 1. Refutation attempts (builder FAIL and PASS sub-bars)

- **Try to refute FAIL via alias flaw:** wave/hello identical gate+
  score (selector.py `margins`/`gate` same branch) ⇒ word margin
  identically 0.0 < δ=0.05 on every chunk; recomputed max
  |wave−hello| score over 14 CMU sections = 0.0. True, and it alone
  kills A1 wave/hello and B1 wave/hello folds. But excluding the
  alias post-hoc would be K11 rescue, and bow fails independently
  (below), so FAIL stands even under that counterfactual.
- **Try to refute bow FAIL:** bow-down pick `D2_Wait`
  Female1_D2_Wait@330 score 0.7742, grader FAIL (pitch last 84.9°
  > 80° cap); bow-return `D2_Wait`@345 score 0.7842, grader pass,
  label WRONG both. Best true practise bow scores recomputed
  0.3646/0.4330 — the foil beats the true material by ~2×, and bow
  ablation still answers `D2_Wait` 2/2. No reading rescues this.
- **Try to refute wave/hello FAIL beyond alias:** top wave chunk is
  lying `A09_LieT2`@90, score 0.9977 (crossings 3, wrist speed
  0.008, lateral range 0.0007, wrist level −0.065, side mismatch)
  above best true wave 0.9542. Ungated sign-crossings score jitter
  as oscillation — researcher A9's warning, protocol §4 overrode it.
  Even with alias margin removed, pick is WRONG and grader-FAIL.
- **A2 PASS — downgrade:** dance/sit/teleport/archery-bow abstain
  4/4 by dictionary absence, declared trivial, zero movement
  evidence. Also `run.py` hardcodes `A2=True`; outcome is correct
  (packets `no_packet_abstain` = exactly those 4, selections record
  abstain), but the bar is asserted, not derived. Literal PASS only.
- **C1 PASS — downgrade:** wrong-word EXACT 0/4, shuffled
  (seed 20261219 derangement) 0/4, opposite grader 0/2, random 0/4,
  reversal flips bow ordering (0.7742 vs −5.9652; 0.7842 vs
  −5.0053) and reversed lying pick still gate-passes wave. All
  recomputed/consistent. But true trials also scored 0/4 EXACT, so
  controls discriminate nothing here; wave/hello control abstentions
  are the alias identity, bow controls answer the same wrong
  `D2_Wait`. C1 is a passed bar with ~no evidential weight; it must
  not be quoted as discrimination. (Minor: control
  `semantic_vs_prompted` uses packet-word grader; picks are
  `D2_Wait`/`A09_LieT2`, never an EXACT label, so no effect.)
- **A3:** 4/6 abstain, all 4 by alias margin (trivial); the 2 real
  bow ablations FAIL. **A4:** FAIL stands, but builder text
  overstates it: bow-down pick-up (0.3762, margin 0.0) and run
  (0.4829, margin −0.2533) are **blocked** in results.json, not
  "unblocked" as BOW_WAVE.md says. Gestures/wait/crouch unblocked
  for both bow words is sufficient for FAIL. Correction recorded,
  verdict unchanged.
- **B1 0/5 folds:** window counts match ⌊(T−15)/5⌋+1 (8/11/6/7/5);
  per-fold τ re-derivation spot-verified (hold `113_02`: remaining
  `111_02` bow best −0.0465/−0.1677 ⇒ τ=0/0; hold `111_37`: τ_wave
  0.4621 from `113_27` best 0.9242; hello fold τ_hello 0.4771 from
  other-cluster wave). Bow folds partially answer (111_02 bow-down
  1 counting region, bow-return 0; 113_02 bow-down 0 counting,
  bow-return 2) — same-person unseen-clip fragments, not a pass,
  never unseen-person. Wave/hello folds answer 0 (alias margin;
  hello also walking root speed vs standing gate).

## 2. New finding: A1 was oracle-impossible as written

Recomputed grader on all 14 true CMU sections: **every exact-label
section fails its own grader**, so even oracle retrieval earns
0/4 EXACT in Arm A. Bow-down: `111_02@15` pitch last 87.0° > 80°
cap; `113_02@0` root Δ 0.0837 > 0.06. Bow-return: `111_02@30` /
`113_02@30` root Δ 0.0685/0.0664 > 0.06. Wave: all 5 sections
wrist level ≤ 0 (best −0.016) and serving/forbidden ratio
0.38–0.60 < 1 (true wave wrist ≈ shoulder — researcher §3 warned;
lying jitter ratio 1.07 passes that term). Hello: `141_16@0`
passes wrist level/range but ratio 0.787 < 1; @15 wrist level
−0.285. Builder diagnosed alias + foils but not this: protocol
grader thresholds are incompatible with the frozen true material
at W=15 section cuts. This strengthens FAIL and indicts the
protocol, not only the selector. (Fold windows at stride 5 can
grader-pass, so B1 bow was not oracle-impossible; Arm A was.)

## 3. Recomputation and audits

- **Hashes/freeze:** all 10 freeze hashes match current files
  (protocol 684a51b…, verifier 04377d5…, researcher 83e0929…,
  owner e72bcf7…, packets fd246c0…, selector 4298b7b…, grader
  da67616…, semantic b667990…, library manifest 9dd8cd4…, hello
  manifest f9af987…); selections sha e955e65f… matches
  results.json; freeze embedded in results identical. Content
  consistency proven; temporal freeze-before-selection rests on
  run.py code order (freeze → selections → scoring in one script),
  not independent timestamps — bound stated, no contrary evidence.
- **Library:** manifest 1,492 rows, 1,492 unique chunk IDs;
  datasets accad 923 + 100style 555 = 1,478 prior + 14 CMU
  (bow 7/wave 5/wave_hello 2, clusters cmu111_113×12, cmu141×2).
  No burned D7/D8, D13/D14, named 100STYLE fresh clips, or `106_16`
  duplicate in manifest. Prior-library identity (1,478 matched,
  max diff 0.0) taken from freeze record, not independently
  rebuilt. Capacity 1,492×15×17×3 = 1,141,380 scalars, no weight
  training — practise = library + τ only.
- **τ:** recomputed from CMU sections exactly: bow-down best
  0.3646→τ 0.1823, bow-return 0.4330→0.2165, wave 0.9542→0.4771,
  hello best −0.5948 gate-fail (root speed 0.239/0.249 > 0.15
  standing gate; walking greeting wave) ⇒ τ=0, practise failed for
  hello. τ fired on no Arm A trial; margin fired only via alias;
  gate fired on none — no τ/δ evidence claim is licensed.
- **Selector/grader disjointness:** grep clean outside docstrings
  (selector: no label/clip/filename/cluster/dataset, imports numpy
  only; grader: no slope/crossings/speed/score, reads
  packet serving/forbidden). Labels enter run.py only for
  τ practise pools, ablation filtering, and post-hash reveal —
  protocol-sanctioned, not selector scoring. Bound: both modules
  share the signed-pitch facing construction and hip-axis wrist
  projection (slope vs level-delta, crossings vs range) —
  operational disjointness only, correlated by design, as protocol
  declared. Semantic table file is hashed but not read by run.py
  (hardcoded `semantic()` matches it); packet target/timing/stop
  fields are hashed, only serving/forbidden are operational.
- **Root/joints:** CMU root |max| recomputed 0.70–1.51 per clip,
  stored root, not zero/proxy; joint map as protocol expected.
  Whole-clip height normalisation non-causal, declared.
- **Prevalence:** bow-down 0.0101 (~15/1492), bow-return 0.0127
  (~19), wave/hello 0.0067 (~10) grader-pass in library; wave/hello
  prevalence excludes serving-side match, so it is grader-check
  prevalence only. Low prevalence + wrong picks = grader not
  certifying retrieval here.
- **CMU/gitignore:** `.gitignore` covers `examples/bow_wave/*.mp4|*.npz`
  and hello_bow_wave sections npz; no npz in bow_wave/, video local
  only, results/selections carry labels/values/hashes, no motion
  arrays. Note: `~/workspace/uai` is not itself a git repo, so
  exclusion-from-commit cannot be verified from here — gitignore
  pattern is the evidence available. Video blind cut follows the
  labelled cut in same order, so it is not a clean blind judging
  instrument; owner eye UNJUDGED regardless.

## 4. Deviations and researcher amendments

Builder dispositions verified against protocol/code: A1 ceiling,
A6 controls, A7 effective-N/licence folded. A2 phase labels not
used (protocol strict label+grader) — phase impurity duly bit:
true sections are raise/hold/lower/stand mixtures and grader
direction did not rescue them (§2). A3 owner depth/root ruling not
obtained — standing gates applied, walking hello practise failed.
A4 prevalence printed, no ceiling bar. A5 τ from dev negatives
rejected for practise τ (protocol) — τ then never fired. A8
training arm rejected (no weight training). A9 amplitude-gated
oscillation rejected — jitter failure occurred as predicted. A10
blind cut included, UNJUDGED, order-compromised (above).
Operationalisations declared and code-true: root level delta =
horizontal median-displacement magnitude; wave ankle margin scale
0.3 under 0.6 cap; A4 blocked judged on family bests (top-5
rivals all gate-pass bow, blocked for wave only by alias margin).
No K1–K16 kill found; the alias-margin and grader-vs-material
incompatibilities are protocol design flaws implemented faithfully,
not builder deviation.

## 5. Bounds and what a next attempt needs (new protocol, new material)

NOT ESTABLISHED: unseen-person bow (impossible here — 1 cluster),
unseen-person wave, hello as language/intention/greeting context,
other bow/wave styles/settings, dance/sit movement, acting,
likeness/anatomy/avatar transfer, step3 unseen-acting (FAIL
stands), causal/online operation, word understanding beyond hand
dictionary, appropriate greeting. Ceiling remains PARTIAL for any
rerun of this shape; FULL PASS unavailable while owner eye is
UNJUDGED and bow is 1 cluster.

A new protocol must rule before scoring: (1) alias words do not
compete in margin (or wave/hello are one trial); (2) grader
thresholds compatible with true material or phase-pure sections
(researcher A2/A9: amplitude-gated forearm oscillation, wrist
level vs shoulder reality, deep-bow pitch cap, root-Δ tolerance);
(3) bow foils vs bent-over wait/crouch/gestures (knee/root/feet
conditions); (4) standing vs walking root condition for hello,
owner-ruled. Fresh claims need fresh material; tuning on this
scored set, burned ACCAD, or held folds is K2/K10/K11.
