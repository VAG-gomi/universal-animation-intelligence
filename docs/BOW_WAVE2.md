# Bow/wave round 2 — bow MATERIAL-INSUFFICIENT; wave-family FAIL kept (2026-12-20)

> Bow: no new clean person found, so bow fresh exam is
> MATERIAL-INSUFFICIENT (practise only). Wave/hello: hello is
> greeting wave by your ruling, they do not compete. Fresh wave
> clips vs handshake foils; say don't-know for dance/sit and when
> wave clips are removed; wrong/shuffled words must fail. She picked
> the new person's wave exactly and abstained without it, but the
> idle-wave clip never answered, so wave FAIL kept. Not acting, not
> her likeness, your eye not yet judged.

**Verdict: bow MATERIAL-INSUFFICIENT; wave-family FAIL kept.**
Failing first: B1 Waving_ID fold 0 wave regions (best window score
−0.6975, gate/grader fail — idle clip does not meet the standing
wave packet). Wave bars A1/A2/A3/A4/C1 PASS, B1 FAIL. Pre-check
P1–P5 PASS before exam load. Score once, no retune; fresh material
now burned for these claims. Owner eye UNJUDGED, likeness UNKNOWN,
step-3 unseen-acting FAIL stands. Video
`examples/bow_wave2/skeleton_bow_wave2.mp4` (plain card, then
true|wrong-word|ablation per row incl. bow practise-only rows, then
blind A/B/C cut; local/gitignored, artefact not evidence).

Protocol `docs/BOW_WAVE2_PROTOCOL.md` sha256
`4cf3d26ba1dac7f2c305f39070bddaeeaa183731f00bc5056dcd58f656706fa4`
(frozen before scoring; verifier `66b1e851…`, researcher
`376f1e5b…`, manifest `29874ba9…`, run.py `d3d4a855…`, selections
`fc0088ac…` hashed before grader/label scoring). `.gitignore` gained
`examples/bow_wave2/raw/`, `examples/bow_wave2/*.mp4`,
`examples/bow_wave2/*.npz` before build. Attribution: CMU data
obtained from mocap.cs.cmu.edu, NSF EIA-0196217, conditional
no-resale (raw/derived local, gitignored, never redistributed);
100STYLE CC BY 4.0, The 100STYLE Dataset — Ian Mason; ACCAD
CC BY 3.0 practise foils.

## Material (clusters, licences, burned/fresh)

Bow fresh clusters 0 (cmu111_113 1 cluster burned, ACCAD D7/D8
burned, 106_26 compound dance not a clean bow cluster) →
MATERIAL-INSUFFICIENT per verifier gate; burned bow used only as
practise derivation (111_02) / validation (113_02), zero fresh
credit. Wave fresh: 143_25 provisional new cluster cmu143
(identity vs cmu141/106 UNKNOWN), Waving_ID fresh clip same
100STYLE actor. No fresh wave_hello label → wave-family claim only,
no hello-specific wording. Exam library 49 sections / 9 clips /
7 clusters: 143_25 wave ×5, Waving_ID wave_idle ×27, handshake
18_01/18_02/19_01/19_02/79_06/141_23 ×12, 106_26
bow_compound_dance ×3. Fresh foils handshake + bow-compound only;
wait/crouch/pick-up/gestures/lie/walk-run are practise-only
feasibility (missing fresh bar, named). 13_26 traffic wave excluded
pre-declared (wave motor form, non-greeting context), post-scoring
diagnostic only: best section wave score −0.7921, gate fail, zero
credit. Mesh2Motion hand-authored GLB excluded (not mocap/person).

## Fixed protocol implemented

Alias wave/hello excluded from margin competition (margin vs bow
packets only; wave/hello same pick = consistency, no credit;
wave↔hello never a control). Amplitude-gated oscillation:
A_min = 0.0107 (0.5 × median derivation median excursion); gated
count ≥ 4 gate; stillness cannot compensate weakest-link score.
Grader caps from practise distribution + frozen margins (no hand
caps): bow bands start ≤ 53.243°, bent ≥ 35.999° (down), bent
≥ 61.490°, upright ≤ 50.400° (return), pitch delta ≥ 15.984°;
wave wrist last level ≥ −0.0505 (true wrist ≈ shoulder passes),
range ≥ 0.0211; leg-delta cap 0.2562 (hip-height/crouch
discriminator), head start/end + arms-forward discriminators in
selector. τ = 0.5 × best derivation true window: bow-down 0.2013,
bow-return 0.1667, wave/hello 0.3514. δ = 0.05, seed 20261220.

## Pre-check P1–P5 (validation practise, before exam load) — PASS

Validation clip-disjoint, same cluster, round-1 scored (feasibility
only). P1 perfect picks: bow-down windows 0/5 (best 0.3082),
bow-return window 25 (0.5099), wave/hello window 10 (0.5203), each
gate+τ+margin+grader pass. P2 separation best true vs best
validation foil: bow-down 0.3082 vs 0.1333 (pickup/walkrun),
bow-return 0.5099 vs −0.1247, wave/hello 0.5203 vs −1.0.
Derivation foils reported: gestures wave 0.5263 unblocked
(single-clip family, derivation only — wave-form gesture chunk,
reduced bar named), wait wave 0.0 blocked, wait bow-down −0.2899,
crouch bow-down −0.121. P3 gated counts validation wave
[1,3,6,5,3,3,3], lie best wave score −1.0 < τ (jitter loses by
amplitude gating; round-1 lying pick 0.9977 is dead). P4 grader
prevalence practise library 1,492: bow-down 0.008, bow-return
0.0034, wave 0.0462 (≤ 5%). P5 141_16 walking hello declared
practise failure/context exclusion, not used for caps/τ.

## Fresh exam (wave family only, per trial, never pooled)

| trial | answered | pick (revealed) | score/τ/margin | semantic | grader |
|---|---|---|---|---|---|
| wave | yes | wave 143_25@30, left wrist, gated 6 | 0.6729/0.3514/1.1562 | EXACT | pass: wrist last +0.0958, range 0.1742 |
| hello | yes | same chunk (alias consistency) | 0.6729/0.3514/1.1562 | EXACT (family) | pass as wave |

A2 dance/sit/teleport/archery-bow 4/4 abstain (dictionary absence,
trivial); hi/greetings dictionary convergence only. A3 ablation
wave-family removed → wave and hello abstain (gate+τ+margin; best
remaining handshake 79_06 −0.7691). Alias consistency: remove
Waving_ID → still answers 143_25; remove 143_25 → abstains
(handshake best) because Waving_ID never gate-passes — reported,
no credit, consistent with B1 failure. A4 hard negatives:
handshake best −0.7691 blocked, 1.442 below pick; bow-compound
best −8.4132 blocked; top-5 rivals 143_25@15 0.0 gate-fail,
143_25@45 −0.575, handshake 79_06@30/45, Waving_ID@240 −1.0732.
Exam grader prevalence (49 sections): wave 0.1429, bow 0/0
(small fresh library, reported; P4 bar was practise library).

Arm B folds (stride-5 windows, per fold): 143_25 PASS — 2 wave
regions, counting starts [10,25,30,35], zero bow-down answering.
Waving_ID FAIL — 0 regions / 80 windows, best wave score −0.6975
@145 gate+grader fail, zero bow-down answering. Idle-wave form
does not meet standing packet (root/ankle/level/gated terms);
no retune, FAIL kept.

Controls C1 PASS: wrong-word wave→bow-down pick handshake WRONG,
hello→bow-return pick Waving_ID PARTIAL (EXACT 0); shuffled
derangement {bow-down:bow-return, bow-return:wave, wave:bow-down}
EXACT 0; random chunks bow-compound WRONG / Waving_ID PARTIAL
(EXACT 0); reversal wave pick still gate-passes (time-symmetric,
declared), practise bow down/return reversed flip by 1.5793 /
3.3399 ≥ δ (practise falsifier only).

## Audits, capacity, bounds

Selector/grader grep separation clean (selector: no label/clip/
cluster/pitch levels; grader: no slope/gated/excursion/score);
rename/order invariance PASS; finite scores; alias margin excluded
by construction; root channel real (practise library root |max|
in results freeze). Capacity: 3 packets, derived params + τ×3 +
δ, exam retrieval scalars 37,485, weight training none. Code/
results `examples/bow_wave2/{run.py,selections.json,results.json}`,
video above; no derived motion in JSON (labels/values/hashes only).

NOT ESTABLISHED: unseen-person bow (material-insufficient), hello
as language/intention/greeting context, wave-vs-hello movement
distinction, wave in idle/other styles or people beyond tested
clusters (Waving_ID failed), fresh wait/crouch/pick-up/gestures/
lie/walk-run foil separation, dance/sit movement, acting,
likeness/anatomy/avatar transfer, step-3 unseen acting (FAIL
stands), causal/online operation, word understanding beyond hand
dictionary, appropriate greeting. Next attempt needs new clean bow
material (none found in two rounds; owner capture ruled out by
"search without letting you see me") and, for wave, fresh material
again — this exam material is now scored/burned for these claims.
