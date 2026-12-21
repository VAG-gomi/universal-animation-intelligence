# Bow/wave round 2 protocol — FROZEN before scoring (2026-12-20)

> Plain card: hello is greeting wave by owner ruling, so wave and hello
> never compete against each other. No new clean bow person was found:
> bow fresh exam is MATERIAL-INSUFFICIENT, bow is practise/feasibility
> only, never scored as fresh. Fresh exam is wave-family only, on new
> clips CMU 143_25 (provisional new cluster) and 100STYLE Waving_ID
> (same actor as before, fresh clip only), against fresh handshake
> foils. Caps come from practise, a perfect practise pick must pass
> before any exam scoring, lying jitter must lose by amplitude gating.
> Not acting, not likeness, owner eye UNJUDGED.

Verifier `docs/team_handoffs/VERIFIER_BOW_WAVE2.md`, researcher
`docs/team_handoffs/RESEARCHER_BOW_WAVE2.md`, round-1 FAIL
`docs/BOW_WAVE.md` are the regression set. This protocol implements
the verifier fixes within the material that actually exists; every
reduction from the verifier ceiling is pre-declared here, before
scoring, not after output.

## 1. Material gate and ceiling (pre-declared)

- Bow: 0 fresh bow clusters (bow still 1 cluster cmu111_113, burned;
  ACCAD D7/D8 burned; 106_26 compound dance bow phase is not a clean
  bow cluster). **Bow verdict ceiling: MATERIAL-INSUFFICIENT.** No
  bow fresh scoring, no bow selector verdict. Burned bow clips serve
  only as declared practise derivation/validation (feasibility).
- Wave family: 1 provisional fresh cluster (cmu143, identity vs
  cmu141/106 UNKNOWN per CMU same-person warning) + 1 fresh clip from
  a known cluster (100STYLE Waving_ID, same actor as Waving_FW).
  Ceiling PARTIAL-N1 for wave family, further reduced: no fresh
  wave_hello-labelled clip, so no hello-specific claim — wave-family
  only, hello pick label printed. Fresh foil families in exam
  library: handshake greeting, bow-compound dance. Bent-wait, crouch,
  pick-up, gestures, lie/still, walk/run foils are practise-library
  feasibility only (burned as fresh rivals in round 1), named as a
  missing fresh bar, not a passed bar.
- Excluded pre-declared: CMU 13_26 traffic wave (wave motor form,
  non-greeting context; scoring it WRONG would repeat the alias
  infeasibility — post-scoring diagnostic only, zero credit);
  Mesh2Motion hand-authored GLB (not mocap, not a person);
  141_26/106_26 duplicate trap (106_26 used once, as foil).
- Licence: CMU conditional free-use no-resale (acknowledge
  mocap.cs.cmu.edu, NSF EIA-0196217; raw/derived local, gitignored,
  never redistributed); 100STYLE CC BY 4.0 (The 100STYLE Dataset —
  Ian Mason); ACCAD CC BY 3.0 practise foils. No NC, no Mixamo, no
  AIST, no owner capture/viewing. `.gitignore` covers
  `examples/bow_wave2/raw/`, `*.mp4`, `*.npz` (added before build).

## 2. Practise split (before derivation)

Chunk = W15 frames at 15 fps, canonical 17 joints, root-relative,
whole-clip height normalisation (non-causal, declared). Practise
windows stride 5; library/exam sections stride 15.

- Derivation true: bow clip 111_02, wave clip 111_37 (burned round-1,
  declared). Derivation true windows selected by source label +
  packet direction signs only: bow-down pitch_slope > 8 and
  head_slope < 0; bow-return pitch_slope < -8 and head_slope > 0;
  wave serving-wrist mean level > -0.10 (raised-hand sign).
- Validation true: bow clip 113_02, wave clip 113_27. Clip-disjoint
  from derivation, same person-cluster cmu111_113, previously scored
  in round 1 — feasibility demonstration only, no generalisation
  claim, named as such.
- Hello practise: 141_16 wave_hello is walking; packet context is
  standing greeting wave (frozen here), so 141_16 is a declared
  practise failure / context exclusion (P5), never used for caps.
  Standing hello derivation = wave derivation windows (alias packet).
- Practise foils: round-1 library (1,478 non-CMU train sections +
  14 CMU practise sections), families wait / crouch / pick-up /
  gestures / lie / walk-run / random. Single-clip families (wait
  D2_Wait, gestures ConversationGestures) are derivation foils —
  they cannot be clip-disjoint validation; multi-clip families are
  split derivation/validation by frozen hash of clip id, seed
  20261220. Derivation foil bests are reported; P2 separation is
  judged on validation foils. Gestures/wait separation is therefore
  a reduced, named bar, not a passed fresh bar.

## 3. Selector (dynamics; alias and amplitude rules)

Packets: bow-down, bow-return, wave-family (wave = hello, identical
motor packet by owner ruling). **Alias rule: wave and hello are
excluded from margin competition against each other.** Margin is
computed only against non-alias packets (bow-down, bow-return, and
bow vs wave-family); bow-down vs bow-return do compete. δ = 0.05.
Wave and hello picks from the same library are expected identical;
identity is consistency, zero extra credit. Wave↔hello swap is never
a wrong-word control.

Amplitude-gated oscillation: wrist lateral (hip-axis) extrema
excursions count only if excursion ≥ A_min, A_min = 0.5 × median
over derivation wave windows of median serving-wrist excursion.
Ungated sign-crossings are banned. Serving wrist = side with more
gated excursions (tie: left); grader checks that same wrist.
Score = weakest-link minimum of terms; stillness terms cannot raise
the score above direction/amplitude evidence. Lying jitter
(range 0.0007) has gated count 0 and scores below τ by construction.

Selector terms (all bounds derived in §4, scales frozen here):
- wave: cross = gated_n − 3; amp = (median gated excursion −
  A_min)/A_min; level = (serving wrist mean level − level_floor)/
  0.10; hstab = (3·ystd_cap − serving wrist height std)/(3·ystd_cap);
  ankle = (ankle_cap_wave − ankle_speed)/ankle_cap_wave;
  root = (root_cap_wave − root_speed)/root_cap_wave.
  Gate: gated_n ≥ 4, median gated ≥ A_min, level mean ≥ level_floor,
  height std ≤ 3·ystd_cap, ankle ≤ ankle_cap_wave,
  root ≤ root_cap_wave.
- bow-down: pitch = (pitch_slope − 8)/40; head = (−head_slope)/0.20;
  headstart = (head_first − head_first_floor_down)/0.15;
  headend = (head_last_cap_down − head_last)/0.15;
  arms = (wrist_fwd_cap + 0.10 − max wrist forward)/0.20;
  leglevel = (leg_ext_med − leg_ext_floor)/0.10;
  legdelta = (leg_delta_cap − |leg_ext_delta|)/leg_delta_cap;
  ankle/root stillness vs bow caps. Gate: every term > 0 with
  pitch_slope > 8, head_slope < 0.
- bow-return: mirror signs; headstart uses head_first_cap_ret,
  headend uses head_last_floor_ret. Gate likewise.
  Head start/end levels are the bent-wait discriminator in the
  selector (already-bent start / still-bent end fail); arms-forward
  cap is the pick-up discriminator; leg-extension level/delta is
  the crouch/lie hip-height discriminator.

Selector inputs: chunk joint/root arrays + derived parameter dict
only. No labels, filenames, clip/cluster/dataset identity, grader
thresholds. Rename/order invariance audit required.

## 4. Grader caps from practise distribution (no hand caps)

Grader measures are level contrasts only, disjoint from selector
measures (grep audit): pitch first/last-third medians and delta,
leg-extension delta, serving-wrist last-third level and lateral
range. Formulas frozen here; derivation windows only (§2):

- Upper cap = Q3 + max(margin, 0.5·IQR); lower floor = Q1 −
  max(margin, 0.5·IQR). Margins: pitch bands 10°, head levels
  0.05, wrist-forward 0.05, leg-extension level 0.05, wrist mean
  level floor 0.05, wrist height-std cap 0.02.
- Bow bands: down pitch_first ≤ start_cap and pitch_last ≥
  bent_floor; return pitch_first ≥ bent_floor_ret and pitch_last ≤
  upright_cap (bent-wait exclusion: already-bent start, still-bent
  end). Pitch delta floor = 0.5 × Q1 derivation |pitch delta|.
- Wave grader: serving-wrist last-third level ≥ Q1 derivation
  last level − 0.02 (true wrist ≈ shoulder passes by construction);
  lateral range ≥ Q1 derivation range − 0.005.
- Delta/stillness caps: leg_delta_cap = 1.5 × max derivation
  |leg delta|; ankle/root bow caps = 1.5 × derivation max;
  ankle_cap_wave = derivation max + max(0.10, 0.5·max);
  root_cap_wave = derivation max + max(0.05, 0.5·max).
- τ per packet = 0.5 × best derivation true window score
  (practise positives only; foil separation is P2, not τ tuning).
  τ_wave serves both wave and hello (alias).

## 5. Feasibility pre-check P1–P5 (before exam is loaded/scored)

All must pass on validation practise; any failure =
STOPPED-PRECHECK, exam stays sealed/unburned, no scoring, no cap
widening (widening burns validation; new attempt needs new
validation material and protocol).

- P1 Perfect-pick: each trial (bow-down, bow-return, wave, hello)
  has ≥1 validation true window passing full grader + selector
  gate + τ + non-alias margin ≥ δ.
- P2 Separation: best validation true window score exceeds best
  validation foil-family score by ≥ δ per trial (validation foils
  per §2 split; derivation foil bests reported alongside).
- P3 Amplitude: gated count ≥ 4 on ≥1 validation true wave window;
  practise lie/still jitter foils score < τ_wave.
- P4 Grader prevalence per trial in practise library ≤ 5%.
- P5 Practise honesty: 141_16 walking hello reported practise
  failure/context exclusion; no score-based exclusion anywhere.

## 6. Fresh exam (wave family only; score once, no retune)

Exam library: stride-15 sections from fresh clips only — 143_25
(wave), Waving_ID (wave_idle), handshake 18_01/18_02/19_01/19_02/
79_06/141_23 (greeting_handshake foil), 106_26
(bow_compound_dance foil). Practise true sections excluded.
Selections (trials, ablations, controls, folds) hashed before
labels/grader scoring in code order.

Semantic exact (strict): wave/hello EXACT iff label in
{wave, wave_idle} and grader pass and serving-side match; label
alone or grader alone earns nothing; PARTIAL = wave-family label
with grader/side fail; everything else WRONG. Bow trials are not
scored fresh (MATERIAL-INSUFFICIENT); bow packets on the exam
library are controls only.

Bars: A1 wave and hello answered (gate+τ+non-alias margin) and
EXACT, same pick expected; A2 abstain dance/sit/teleport/
archery-bow 4/4 dictionary absence (trivial, zero evidence),
hi/greetings paraphrases dictionary only; A3 ablation wave-family
removed → wave and hello abstain with reason, answering handshake/
bow-compound = FAIL; alias-consistency (remove only 143_25 or only
Waving_ID) reported, no credit, abstention not required; A4 hard
negatives per fresh foil family + top-5 rivals, each family best
blocked (gate/τ/margin) and below pick by ≥ δ; B1 Arm B folds
143_25 and Waving_ID separately (never pooled): stride-5 windows,
≥1 contiguous answering+grader wave-family region, zero bow-down
answering windows; C1 controls identical budgets: wrong-word
cross-family (wave trial under bow-down, hello under bow-return;
EXACT 0), shuffled derangement over {bow-down, bow-return,
wave-family} seed 20261220 (EXACT 0), random chunk seed 20261220
(EXACT 0), time-reversal (reversed wave pick still gate-passes,
declared time-symmetric; reversed practise bow down/return windows
flip score order by ≥ δ — practise falsifier only, bow fresh
insufficient).

Verdicts, failing item first: bow MATERIAL-INSUFFICIENT always in
headline; wave PARTIAL-N1 only if P1–P5 + A1–A4 + B1 + C1 all pass
(with reduced-ceiling bounds named); wave FAIL kept if any exam bar
fails after passed pre-check (material then burned, no retune);
STOPPED-PRECHECK if P1–P5 fails (exam unburned).

NOT ESTABLISHED regardless: unseen-person bow, hello as
language/intention/greeting context, wave-vs-hello movement
distinction, bow/wave other styles/speeds/people, dance/sit
movement, acting, likeness/anatomy/avatar transfer, step-3 unseen
acting (FAIL stands), causal/online operation, word understanding
beyond hand dictionary, appropriate greeting. Owner eye UNJUDGED
caps ceiling. Capacity, audits (grep/import, rename invariance,
root proof), freeze hashes, attribution reported. Video: plain
card + skeleton true|wrong|ablation, blind cut, UNJUDGED on card;
local/gitignored, artefact not evidence.
