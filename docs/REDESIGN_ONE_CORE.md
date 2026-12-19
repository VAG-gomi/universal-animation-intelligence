# UAI Redesign — One Solid Core (draft, team review pending)

Owner 2026-12-19: she still melts and freezes; too many ideas,
no solid one. Redesign everything around ONE core. This doc is
revised iteratively: each revision adds/removes writings with
reasons. Nothing here rescues burned FAILs.

## Revision 0 — diagnosis in one paragraph
Freeze and melt are the same wound from opposite sides.
Predicting future pixels/flow by averaging (MSE) freezes:
uncertain direction averages to zero. Forcing amount by gain/
feedback melts: wrong direction drags her own pixels across
32px cells, occlusion cannot invent hidden parts. Every
organ added to fix amount (fear, clock, MAF, LHE, CFHM,
Aigrim consolidation, organ feedback/vector) moved amount,
never direction (cos ~0.00-0.03, races51-53, preunseen,
feedback, organ runs). Direction is not in the organs.
Direction is in real recorded movement.

## Revision 1 — candidate cores, only one survives evidence
1. Predict flow (races40-46,51): FAIL. Freeze or melt.
2. Feedback gain (feedback/organ/vector): FAIL. Amount only.
3. Goal interpolation (48-49): direction real only because
   goal given; straight path kills excursion (spacing 0.08).
4. Whole-chunk composition (race50): ONLY mechanism PASS.
   Real recorded rig-path chunks composed by intention;
   spacing 0.68, COM 0.79, intention adherence 2x shuffled,
   seams smooth, novel composition, no averaging, no gain.
   Because chunks are real movement, direction+timing+
   excursion arrive together, already correct inside chunk.

## Revision 2 — THE CORE (one sentence)
**UAI does not predict movement; it composes real recorded
movement chunks under intention, warping her own pixels.**
Living being performs from inside and cannot replicate;
UAI replicates chunks exactly and performs by composition.
That is the similar/opposite inversion turned into design.

Everything else is servant or removed:
- KEEP as servants: TRACE eye (trace chunks), rig state
  (chunk coordinates), intention descriptor (query),
  identity/anatomy observer (never gate), ledger/pre-reg
  discipline (LHE as record, not organ), owner eye (final).
- REMOVE from core path: flow prediction, MSE/WTA heads,
  fear/clock gain, organ feedback/vector, MAF psi masking,
  CFHM hazard scaling, Aigrim consolidation, fullstack
  report-only organs, golden ratio, jiggle/spring sway.
  They remain history/falsifiers, not architecture.
- ADD only what core lacks: (a) chunk library growth
  (acting data Q1-Q4 / owner capture / owner-chosen moments
  recorded as chunks), (b) intention-in-words -> descriptor
  mapping judged by owner eye, (c) seam/occlusion repair
  from her own panels at finer-than-32px local warp,
  (d) per-chunk owner labels (good/bad section) as library
  curation, not gain feedback.

## Why this fixes melt + freeze together
Freeze: impossible by construction — chunks carry real
spacing/excursion; no averaging to zero (mean_path control
spacing 0.456 proves averaging is the freezer).
Melt: bounded — flow comes from real recorded displacement,
not invented direction; remaining melt is seam/occlusion/
coarse-cell only, measurable and repairable locally.
Direction: correct inside chunk by recording; composition
choice is the only new decision, judged by intention
adherence + owner eye, not pixel MAE vs held future.

## Honest bounds
- Exam B generation, not Exam A prediction. Step3 unseen
  prediction FAIL stands forever under this core; do not
  claim it. New claim: plausible novel acting composition.
- Library sparsity at 5 loops: milestone/waking weak.
  Core quality = library quality. Data is the unlock.
- Anatomy UNKNOWN (K=12 screen parts), likeness UNKNOWN,
  owner eye UNJUDGED for race50 composition.

## Smallest falsifiable test (next)
Owner-chosen moment in words (e.g. hears name, shy settle)
-> descriptor mapping declared before generation -> compose
chunks -> owner judges movement sections good/bad + melt/
freeze labels. Controls: shuffled intention, mean path,
copy. Bars: spacing ratio in [0.5,1.5], intention adherence
beats shuffled, owner section labels majority good, no melt
label. Kill: owner labels majority bad/melt, or shuffled
adherence = true — core composition claim dies, library/
descriptor is decoration.

## Revision log
- R0 diagnosis, R1 candidates, R2 core chosen. Team
  researcher/verifier/reviewer revisions to follow; each
  removal/addition above must survive their audit or be cut.

## Revision 3 — team audit folded (researcher + verifier)
- REMOVED writing: "direction correct inside chunk" unqualified.
  Verifier: race50 descriptor came from held path; proves
  matching summary of answer, not owner-words -> acting.
  Core claim downgraded: composition mechanism PASS,
  owner-word intention mapping UNPROVEN, is the test.
- REMOVED: whole_nn as servant; it is replay ceiling/control
  (adherence 0.94 beats graph 1.02). If replay beats
  composition for owner, composition is decoration (kill K2).
- ADDED: abstain/UNKNOWN on library sparsity (milestone
  spacing 0.3499); fear/clock only as owner-set director
  knobs, never learned organs; Exam A/B label on every claim.
- ADDED test hardening: descriptor mapping hash-frozen and
  owner-confirmed in plain English BEFORE generation; 4
  prompts cap; blind anonymised arms graph_owner /
  graph_shuffled / whole_nn / mean_path; owner ranks +
  melt/likeness flags; bars beat shuffled >=3/4 and #1 >=2/4,
  >=whole_nn >=3/4, melt <=1/4; MAE diagnostic only.
- STOP RULE: owner-eye Exam B fail -> add NO organ. Next is
  owner labels / Q1-Q4 ruling / stop. Process itself was a
  removed item: 73 src entries, 153 docs, one mechanism PASS.

## Revision 4 — reviewer amendments M1-M10 folded
- M1 Candidate core under test, NOT solid yet. Goal flag:
  Exam B core proposed beside standing step3 FAIL; prediction
  goal neither met nor retired — owner ruling required.
- M2 Struck: freeze impossible / melt bounded / direction
  correct. Bounded: spacing 0.6754 under-amount, milestone
  0.3499 waking 0.4618, shuffled amount 0.8827 closer to 1,
  oracle warp 20.17, seams invented transitions.
- M3 Controls kept forever: whole_nn replay (0.9356 beats
  graph 1.0233), linear keyframe mode, snapshot rhythm.
- M4 Removals archive-not-delete; CFHM timing meter only,
  Aigrim taskvec offline tooling only, fear owner-set knob.
- M5 Keeps named: K=12 rig extraction (not TRACE organ),
  biomechanics observer, abstain/UNKNOWN on sparsity,
  Exam A/B label every claim, identity observer never gate.
- M6 Library growth gated Q1-Q4; words->descriptor frozen,
  hashed, owner-confirmed plain English before generation;
  finer warp and per-chunk labels DEFERRED post-test.
- M7 Test replaced: verifier section4 blind 4-arm, B1-B4
  K1-K4, leakage/burn/stop rules, adherence sanity only,
  spacing gate degenerate-amount only.
- M8 Claim ceiling: "Race50 mechanism PASS (Exam B, proxy
  intention): composing real rig chunks restores excursion
  amount without averaging, under descriptor summarised
  from held path. Owner-directed acting, likeness,
  generalisation beyond 5-loop library UNJUDGED/UNKNOWN.
  Step3 unseen prediction FAIL stands."
- M9 Small-n screen declared; verbatim rankings, ties visible.
- M10 One next step: pre-registered blind owner test package
  on existing material. No build-out before verdict. Fail ->
  redesign stops, no organ added; owner decides labels /
  Q1-Q4 / stop.
