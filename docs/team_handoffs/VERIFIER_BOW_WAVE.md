# Verifier — newborn UAI bow + wave practise/selector (frozen before scoring)

Date: 2026-12-19. Governing protocol: `docs/BOW_WAVE_PROTOCOL.md`
(bars A1–A4, B1, C1; kills K1–K16). This handoff is the verifier's
bar summary and builder checklist. No selector was built or run for
this handoff; no new-clip motion was inspected to set bars — thresholds
are a-priori, carried from the direction-selector protocol.

## Short plain card

> Bow and wave clips are now in her practise library, hello means
> greeting wave because you ruled it. Exam: pick really-bow (down and
> back up), really-wave, really-wave-hello chunks from a big library;
> say don't-know for dance/sit and when the right clips are removed;
> shuffled/wrong words must fail. Bow is one person only, so no
> unseen-person bow claim. Not acting, not her likeness, your eye
> not yet judged.

## Why these bars (prior failures they answer)

- Step4 FAIL: predicate-pass picks were the wrong actions
  (bow = PutDownBox, wave = RunBackwards) → label EXACT **and**
  grader pass both required, neither alone earns credit.
- Selector-fix FAIL: walk pick was running, crouch pick cartwheel →
  strict semantic table, PARTIAL named with no credit, hard
  negatives printed.
- Direction FAIL: bow falsely answered from gestures/wait when no bow
  was in the library; wave/crouch abstained on capped-score ties →
  label-ablation abstention is a bar (A3), score uncapped, gap bar
  moved to word-competition margin so two correct bow clips cannot
  tie-abstain her.
- Reviewer downgrades kept: selector≠grader is operational only;
  dictionary abstention (dance/sit) is trivial and declared; if
  τ/margin never fire, gate-only abstention, no τ claim.

## Material truth (cluster-honest)

Bow `111_02`/`113_02`: 2 clips / 7 sections / **1 cluster**
`cmu111_113`. Wave `111_37`/`113_27`: 2 / 5 / **same cluster as bow**.
Wave-hello `141_16`: 1 / 2 / 1 cluster `cmu141`. Burned ACCAD Male2
D7/D8 bow-transition: 2 / 10 / 1 cluster. Effective N = 2 train
clusters, 3 with burned. Sections are never independent; denominators
are trials/folds/clips; pooled accuracy and section p-values are
kill K3. `106_16` duplicate of `141_16` excluded. **Bow unseen-person
exam NOT possible** — ceiling is PARTIAL by design, and any
unseen-person bow claim is K4 regardless of results. CMU conditional:
no resale/redistribution even converted, local/gitignored only,
attribution mocap.cs.cmu.edu / NSF EIA-0196217.

Hello: owner-ruled 2026-12-19 hello = greeting wave. Hello packet is
hand-authored Track H; hello EXACT requires `wave_hello` label,
plain `wave` is PARTIAL-no-credit (strict table, declared). Wave
EXACT requires `wave` label, `wave_hello` PARTIAL-no-credit, so both
wave clusters must actually be retrieved. No result establishes
learned language, greeting intention, or social context (K5).

## Bars summary (all required for PARTIAL; any fail = FAIL kept)

- **A1** Library selector (~1,492 sections: 1,478 prior non-CMU train
  + 14 new CMU): bow-down, bow-return, wave, hello each pick an
  EXACT-label chunk **and** pass the independent grader on that chunk
  (bow: pitch/head level deltas in the named direction; wave/hello:
  raised wrist + lateral range ≥ 0.08, same wrist both measures).
  4/4, per trial, never pooled.
- **A2** Dance/sit/teleport/archery-bow abstain 4/4 (dictionary
  absence, declared trivial, zero movement evidence).
- **A3** Label ablation abstains 6/6: no-bow → bow-down/return
  abstain; no-wave/wave_hello → wave/hello abstain; no-wave_hello →
  hello abstains; no-wave → wave abstains. False-answering
  gestures/wait/crouch here is the named FAIL regression.
- **A4** Top-5 rivals + best gestures/wait/crouch/pick-up/run scores
  printed per word; all gate-fail or below τ/margin. Grader-pass
  prevalence in library printed beside every pass.
- **B1** Leave-one-clip-out window search (W=15, stride 5, τ
  re-derived without held clip), 5/5 folds named, never pooled:
  each bow fold finds bow-down and bow-return regions with zero
  windows answering both and zero wave windows; each wave fold finds
  wave, zero bow-down; hello fold (held `141_16`, practise from other
  cluster's wave) finds hello, zero bow-down. Bow/wave folds are
  unseen-clip **same-person**; hello fold is N=1 cross-person motor
  check. Neither is unseen-person generalisation.
- **C1** Controls scored at identical budgets: wrong-word and
  shuffled semantic EXACT 0/4 each, opposite-direction grader 0/2,
  random EXACT 0/4, time-reversal flips bow direction ordering by
  ≥ δ. Unscored controls = NOT ESTABLISHED, not pass.
- **Direction-aware throughout:** bow-down vs bow-return are separate
  trials with opposite signed pitch/head gates and grader deltas;
  wave/hello require oscillation crossings (selector) plus raised-
  wrist level/range (grader); standing guards (ankle/root speed)
  reject walk/run/cartwheel substitutes. Signed pitch required;
  unsigned-only amends protocol pre-scoring with backward-bend bound
  in the headline.
- **Selector ≠ grader:** selector = slopes/crossings/speeds only;
  grader = level contrasts/levels/range/labels only; no imports
  either way; grep + rename-invariance + input-schema audits.
  Operational disjointness only, no independence claim.
- **Abstention:** gate + τ_word (= 0.5 × best practise-section score,
  practise sections only — distractor scores must not set τ or the
  ablation test is rigged; values hashed before selections) +
  word-competition margin δ=0.05. No sentinel τ, no capped ties,
  no hardcoded lists (K8/K9).

## Kills (invalid, not merely failed)

K1 label/filename/identity selector input · K2 tuning/τ/sign-check on
burned ACCAD D7/D8 or any prior fresh exam (D13/D14, Superman,
BigSteps, RaisedLeftArm, Crouched, TwoFootJump, RaisedRightArm,
Morris, F1/F2/F3/val) · K3 pooled pseudo-replication · K4
unseen-person bow claim · K5 hello as learned language · K6 shared
selector/grader measures · K7 CMU converted redistribution · K8
hardcoded answers/abstention/owner confirmation · K9 sentinel τ /
cap ties · K10 held-fold inspection before freeze · K11 threshold/
table/window change after output · K12 loosened semantic matching ·
K13 acting/likeness claim · K14 owner-eye claim unjudged · K15
zeroed/renamed root channel · K16 clip substitution or `106_16`
duplicate use.

## Verdict ceiling and NOT established even if PARTIAL

Ceiling **PARTIAL (bounded retrieval + same-person unseen-clip
recognition)**; FULL PASS unavailable (owner eye UNJUDGED, bow
unseen-person impossible). Any bar fail = FAIL kept, failing
trial/fold/control named first; "3/4 words" is a FAIL description,
not a score. Even at PARTIAL, NOT ESTABLISHED: unseen-person bow;
unseen-person wave in general; hello as language/intention/greeting
context; other bow/wave styles or settings; dance/sit movement;
acting; likeness/anatomy/avatar transfer; step3 unseen-acting (FAIL
stands); causal/online operation; word understanding beyond the hand
dictionary; appropriate greeting behaviour.

## Builder checklist (freeze order)

1. Hash protocol + this handoff + owner hello ruling before code.
2. Write packets (hello = greeting wave, declared), selector,
   grader, semantic table; hash all + control maps/seeds + library
   manifest before any selection/score/plot of new clips.
3. Prove root channel real, joint map as expected, library recount
   (expected 1,492), burned/fresh exclusions; log mismatches
   pre-scoring, no substitution.
4. Derive τ by frozen formula from practise sections only; print +
   hash values before exam selections. Per-fold τ excludes held clip.
5. Write + hash all selections (trials/probes/ablations/controls/
   folds) before revealing labels or running grader.
6. Report per protocol §10: verdict first, per-trial/fold/control
   tables, hard negatives, prevalence, audits, capacity, hashes,
   attribution, bounds, blind video card with owner UNJUDGED.
7. Any deviation: stop, name it, new protocol — never retune on
   burned/fresh/held material to rescue a bar.
