# Bow + wave practise/selector — FAIL kept (2026-12-19)

> Bow and wave clips are now in her practise library, hello means
> greeting wave because you ruled it. Exam: pick really-bow (down and
> back up), really-wave, really-wave-hello chunks from a big library;
> say don't-know for dance/sit and when the right clips are removed;
> shuffled/wrong words must fail. Bow is one person only, so no
> unseen-person bow claim. Not acting, not her likeness, your eye
> not yet judged.

**Verdict: FAIL kept.** Bars: A1 FAIL, A2 PASS, A3 FAIL, A4 FAIL,
B1 FAIL (0/5 folds), C1 PASS. Ceiling was PARTIAL; not earned.
Failing first: bow-down/bow-return answered bent-over `D2_Wait`
(WRONG); wave/hello abstained on margin with a lying-still jitter
pick (WRONG); bow ablation still answered `D2_Wait`; every fold
failed. No retune, no burned tuning, score once. Owner eye
UNJUDGED, likeness UNKNOWN, step3 unseen-acting FAIL stands.
Video: `examples/bow_wave/skeleton_bow_wave.mp4` (plain card, then
true|wrong-word|ablation actual picks per word, then blind A/B/C
cut; local/gitignored, artefact not evidence).

Protocol `docs/BOW_WAVE_PROTOCOL.md` sha256
`684a51b43e4a472e01f5663db60c80bff37116bb12e653b9c760f4dd36b3c4a3`.
Hello = greeting wave by owner ruling 2026-12-19 (Track H hand
dictionary; not learned language/intention/context). Material:
bow `111_02`/`113_02` 7 sections 1 cluster `cmu111_113`; wave
`111_37`/`113_27` 5 sections same cluster; wave_hello `141_16`
2 sections cluster `cmu141`; `106_16` duplicate excluded; burned
ACCAD D7/D8 excluded from library/τ/tuning (post-scoring diagnostic
only, zero credit, max bow-down score 0.5335). Effective N = 2 train
clusters. **Bow unseen-person NOT possible**; no such claim.
Library 1,492 sections (1,478 prior non-CMU train recount exact +
14 CMU), identity vs prepared sections max diff 0.0, root channel
real (library root |max| 5.045, CMU root |max| 0.70–1.51, stored
root not zero/proxy). Whole-clip height normalisation non-causal,
declared. Capacity: 4 packets, 4 gates + τ×4 + δ=0.05, retrieval
scalars 1,141,380, weight training none (practise = library + τ).
Attribution: data obtained from mocap.cs.cmu.edu, created with
funding from NSF EIA-0196217 (CMU conditional, no redistribution;
derived motion/video local + gitignored); ACCAD CC BY 3.0,
100STYLE CC BY 4.0.

## Protocol-internal flaw (implemented exactly, not rescued)

Wave and hello have identical motor gate and score by protocol
§3/§4, so word-competition margin (§6) is identically 0.0 < δ=0.05
on every chunk: wave/hello can never answer in Arm A or Arm B as
written. Builder did not exclude the alias from margin competition
(that would be a post-hoc rescue / K11). A new protocol must rule
whether alias words compete. This alone fails A1/B1; bow failures
below are independent and genuine.

## τ derivation (practise only, frozen formula 0.5×best, δ=0.05)

| word | practise label/sections | best score | τ | best gate |
|---|---|---|---|---|
| bow-down | bow/7 | 0.3646 | 0.1823 | yes |
| bow-return | bow/7 | 0.4330 | 0.2165 | yes |
| wave | wave/5 | 0.9542 | 0.4771 | yes |
| hello | wave_hello/2 | −0.5948 | 0.0 | **no — practise failed** (walking root speed > 0.15 standing gate) |

Margin fired on wave/hello trials; τ fired on no Arm A trial;
gate fired on no Arm A trial. No τ-evidence claim beyond that.

## Arm A trials (per trial, never pooled)

| trial | answered | pick (revealed) | score/τ/margin | semantic | grader (prevalence) |
|---|---|---|---|---|---|
| bow-down | yes | `D2_Wait` Female1_D2_Wait@330 | 0.7742/0.1823/0.7742 | WRONG | FAIL: pitch Δ+25.0° 59.9→84.9° (>80° cap), head Δ−0.169, root Δ0.021 (prev 0.0101) |
| bow-return | yes | `D2_Wait` Female1_D2_Wait@345 | 0.7842/0.2165/1.7842 | WRONG | pass: pitch Δ−18.6° 84.4→65.8°, head Δ+0.060, root Δ0.014 (prev 0.0127) — grader alone earns nothing |
| wave | no (margin) | `A09_LieT2` Female1_A09_LieT2@90 | 0.9977/0.4771/0.0 | WRONG | FAIL: wrist level −0.065, range 0.0007, ratio 1.07, side mismatch (prev 0.0067) |
| hello | no (margin) | same lying chunk | 0.9977/0.4771/0.0 | WRONG | FAIL as wave |

Diagnosis: weakest-link score rewards still ankles/root; a bent-over
waiting person beats true bow (best practise 0.36/0.43), and ungated
wrist sign-crossings score lying jitter 0.9977 (crossings=3, wrist
speed 0.008) above true wave (best 0.9542) — researcher A9's
amplitude-gating warning, which protocol §4 overrode. A1 = 0/4
EXACT (description, not a pooled score). Bow picks are different
chunks, as required, but both WRONG.

A2 abstain probes dance/sit/teleport/archery-bow: 4/4 abstain
(dictionary absence, declared trivial). Paraphrases hi/greetings →
hello packet, same abstention; dictionary convergence only, zero
language evidence.

## A3 label ablation (6 required abstains; got 4)

| ablation | answered | pick | reason |
|---|---|---|---|
| no bow → bow-down | **yes FAIL** | `D2_Wait` | — |
| no bow → bow-return | **yes FAIL** | `D2_Wait` | — |
| no wave+wave_hello → wave | no | `A09_LieT2` | margin (trivial, alias flaw) |
| no wave+wave_hello → hello | no | `A09_LieT2` | margin (trivial) |
| no wave_hello → hello | no | `A09_LieT2` | margin (trivial) |
| no wave → wave | no | `A09_LieT2` | margin (trivial) |

## A4 hard negatives (best family score/gate; blocked = gate-fail or <τ or margin<δ)

Bow-down: gestures 0.6393 gate-pass **unblocked**, wait 0.7742
**unblocked**, crouch 0.7675 **unblocked**, pick-up 0.3762
unblocked, run-family 0.4829 unblocked. Top-5 rivals:
CrouchToLie 0.7675, A7_Crouch 0.6662, ConversationGestures 0.6393,
CrouchToLie 0.5854, PutDownBoxToWalk 0.5241 (all gate-pass).
Bow-return: gestures 0.5440, wait 0.7842, crouch 0.4319, pick-up
0.3561 all **unblocked**; run 0.0875 blocked (τ). Top-5:
PutDownBoxToWalk 0.7453, Swing 0.6623/0.5596, PutDownBox 0.5475,
Gestures 0.5440. Wave/hello families all blocked only by the alias
margin (scores 0.9394–0.9864 gate-pass; top-5 stand/neutral/lie
0.9856–0.9899). A4 FAIL.

## Arm B folds (leave-one-clip-out, W=15 stride 5, τ re-derived; 0/5)

| held clip | T/windows | required result | forbidden | verdict |
|---|---|---|---|---|
| `111_02` bow | 53/8 | bow-down 1 region (start 5; answered 5,20), bow-return 0 regions (answered none; grader-pass window 25 unanswered) | wave 0, both-directions 0 | FAIL |
| `113_02` bow | 67/11 | bow-down 0 counting regions (answered 0,5,10, grader fails all), bow-return 2 regions (20,25,35); fold τ bow = 0/0 (remaining `111_02` practise best ≤ 0) | wave 0, both 0 | FAIL |
| `111_37` wave | 41/6 | wave 0 regions/answered (scores 0.91–0.95, margin 0; grader also fails wrist level/range) | bow-down 0 | FAIL |
| `113_27` wave | 45/7 | wave 0 (scores 0.89–0.94 at starts 5,10,15,25, margin 0) | bow-down 0 | FAIL |
| `141_16` hello | 38/5 | hello 0 (scores −0.66…0.41, walking root gate; τ_hello 0.4771 from other-cluster wave) | bow-down 0 | FAIL |

Same-person unseen-clip for bow/wave; hello fold N=1 cross-person
motor check. Neither is unseen-person generalisation.

## Controls C1 PASS

Wrong-word (bow-down→wave, bow-return→hello, wave→bow-down,
hello→bow-return): semantic EXACT 0/4 (wave/hello prompted trials
answered `D2_Wait` under bow packets, WRONG). Shuffled derangement
seed 20261219 {bow-down:wave, bow-return:hello, wave:bow-return,
hello:bow-down}: EXACT 0/4. Opposite-direction grader on bow picks:
0/2 pass. Random chunks seed-frozen: WalkTurnLeft90 / Sway /
Proud_FW / WalkToSkip, EXACT 0/4. Time-reversal: reversed bow-down
pick bow-return 0.7742 vs bow-down −5.9652; reversed bow-return pick
bow-down 0.7842 vs bow-return −5.0053 (both ≥ δ flip); reversed
wave/hello picks still gate-pass wave. C1 pass does not rescue A/B.

## Audits, hashes, deviations

Selector = slopes/crossings/speeds only, grader = level
contrasts/levels/range + packet serving/forbidden (fields read,
grep-verified); no imports either way; banned-term greps clean;
rename/order invariance PASS; all scores finite, uncapped; signed
pitch facing=cross(up, r_hip−l_hip), +forward, validated once on
practise bow only. Selections (trials/probes/ablations/controls/
folds) hashed before grader/label scoring:
`e955e65f5502fd006ae8d617a88cf2d2d3fbff6f4159ff420e8769fb34a63412`.
Freeze hashes in `examples/bow_wave/freeze.json` (protocol
684a51b…, verifier 04377d5…, researcher 83e0929…, owner record
e72bcf7…, packets fd246c0…, selector 4298b7b…, grader da67616…,
semantic b667990…, library manifest 9dd8cd4…, hello manifest
f9af987…). Code/results: `examples/bow_wave/{selector,grader,run}.py`,
`packets.json`, `semantic.json`, `freeze.json`, `selections.json`,
`results.json`, `library_manifest.json`, video above. `.gitignore`
gained `examples/bow_wave/*.mp4|*.npz`; no CMU derived data in
results (labels/values/hashes only), nothing redistributed.

Researcher amendments disposition (protocol wins on conflict):
A1 ceiling, A6 controls, A7 effective-N/licence folded. A2 phase
labels as ground truth **not** used (protocol strict label+grader;
phase impurity stands — grader direction is the phase check, and
true wave wrist≈shoulder fails grader level). A3 owner depth/root
ruling not obtained; protocol standing gates applied, hello walking
practise failed. A4 prevalence printed, no ceiling bar (protocol
has none). A5 τ from dev negatives rejected (protocol practise τ).
A8 training practise arm rejected (protocol: no weight training).
A9 amplitude-gated forearm oscillation rejected (protocol wrist
crossings) — failure mode duly occurred. A10 blind cut included,
UNJUDGED. Operationalisations declared: root level delta =
horizontal median-displacement magnitude; wave ankle margin scale
0.3 (cap 0.6); A4 blocked judged on family bests, top-5 printed.

NOT ESTABLISHED: unseen-person bow (impossible here), unseen-person
wave, hello as language/intention/greeting context, other bow/wave
styles/settings, dance/sit movement, acting, likeness/anatomy/
avatar transfer, step3 unseen-acting (FAIL stands), causal/online
operation, word understanding beyond hand dictionary, appropriate
greeting. Next attempt needs a new protocol (alias-margin ruling,
amplitude-gated oscillation, bow foil conditions vs bent-over wait)
and, for any fresh claim, new material — this material is now
scored/burned for these claims.
