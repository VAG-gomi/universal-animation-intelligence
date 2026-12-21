# REVIEWER — UAI Step 4 purpose/language (independent, refutation-first)

Date: 2026-12-19. Inspected: `docs/PURPOSE_STEP4_PROTOCOL.md`,
`docs/PURPOSE_STEP4.md`, `VERIFIER_PURPOSE_STEP4.md`,
`RESEARCHER_PURPOSE_STEP4.md`, `examples/purpose_step4/{packets.json,
run.py,results.json,selections.json}`. No code/results edited.
Read-only audit computations (hash recomputation; library predicate
prevalence on burned train) are labelled as such below.

## Verdict: FAIL CONFIRMED — and strengthened, not softened

The builder's `FAIL (mechanical, owner UNJUDGED)` stands. Under the
verifier's own terms it is stronger than reported: **K4 kill**
(owner confirmation absent on Track H) + **B6 UNJUDGED** + **B7
0/5 fresh**. PARTIAL was never available this run: verifier PARTIAL
requires B6 to pass on a named subset, and K4 kills the claim
outright. The builder's `mech_pass` logic in run.py would have
printed `PARTIAL-mechanical` had Exam P passed, despite K4/B6 —
that verdict branch is itself non-compliant and must not be reused.
Exam C's 6/8 is **not partial evidence of purpose** (see §2):
it is a tautological existence result over the selector's own
scoring function, and its selections are semantically wrong actions.

What survives refutation: the interface executes end-to-end;
hashes recomputed by reviewer match results.json (protocol
`247bff54…`, verifier `30e7e576…`, packets canonical-JSON
`a2962070…`, selections `0887714d…`); selector code takes features
only; hello/dance were not scored as known words; bounds are
mostly declared honestly; fresh clips are burned and no retune
was done. That is an executable-interface existence proof only.

## 1. Leakage — code level clean, builder level unresolved

- OBSERVED (code): `select()` maximises over `c['f']` + hash
  tie-break; hidden label/dataset are read only after selection
  for the report. No Male2 in the train library (reviewer count:
  Female1 618, actor1 555, Male1 305, CMU subjects 188), so the
  same-subject bow leak does not occur. Fresh acquisition logs
  HTTP 200 downloads (not `cached-existing`), consistent with
  acquire-after-freeze *within this run*.
- But freeze order is self-reported: hashes in results.json prove
  internal consistency, not that packets/protocol were never
  edited after a prior look at fresh motion. No external timestamp.
- Builder-level leakage is unresolved: 4/8 packets are
  `derived-from-dev` with no derivation log or named dev split,
  and the dev material is the same train library Exam C searches —
  thresholds may be tuned on the exam library itself (in-sample).
  Authored packets (bow/jump/raise) were written after the
  researcher/verifier label inventory disclosed style names and
  descriptions; that disclosure is declared, but "authored from
  meaning only" is NOT ESTABLISHED for the threshold values.
- Shuffled-chunks audit is near-vacuous: it permutes pool order
  only; hidden labels are not in the chunk dicts to permute, and
  `max` with hash tie-break is order-invariant by construction.
  It tests determinism, not rename-invariance.
- Library contains 188 CMU `unknown`-label sections (11%),
  against the researcher's "avoid CMU for Step 4" advice; the
  verifier permits it with the conditional bound declared, and
  attribution is present — but see §4: the sole raise-right-arm
  passing chunk in the library is a CMU unknown.

## 2. Tautology: selector = end-check (deciding refutation of Exam C)

`score()` sums capped normalised margins of the packet predicates;
`margins()` then passes a chunk iff all the same predicates hold.
Exam C therefore measures "a chunk maximising these margins
exists in 1,666 sections", not "the word selected the right
movement". Shuffled/wrong arms fail by the same construction
(optimise packet A, score against disjoint packet B) — 0/8 and
0/8 are near-guaranteed, not evidence the word matters
semantically. Reviewer prevalence audit (burned train, read-only):
walk-gait predicates pass 687/1666 (41%), stand-still 225 (13.5%),
wave 142 (8.5%), jump 67 (4.0%), crouch 27, bow-return 11,
bow-arrive 9, raise-right-arm 1. Easy words are passed by the
mean chunk (walk-gait) and freeze (stand-still) too.
Worse, the capped-margin objective is not even pass-maximising:
crouch (27 passing chunks exist) and raise-right-arm (1 exists)
both FAIL because a failing chunk outscored every passing one.
So 6/8 is neither an existence ceiling (8/8 exist) nor a semantic
score. Verifier B2's actual checks — direction cos ≥0.70,
magnitude ratio [0.5,1.5], forbidden ≤ serving motion, seam —
were adapted away in the protocol; serving/forbidden/timing/
wrongness fields are never read by run.py (grep: zero uses).
Packet schema also lacks verifier-required start state,
toward-whom, and confidence/Unknown fields. B1 "opposite diverge"
checks only 3 of 4 pairs (raise-right↔raise-left packet absent)
and only that predicate lists differ — not serving-part/direction
sign divergence. Exam P used the same `feats()/margins()` as the
selector, not the verifier's independent measurer; B7 cos check
was replaced by all-predicates-true. These adaptations were
declared in the protocol, but the result may not be cited against
verifier bars B1/B2/B7 as written.

## 3. Paraphrase/abstain by dictionary — zero evidence

`author()` is exact-string match against the 8 words and their 8
stored paraphrases; anything else abstains. Paraphrase 8/8 and
probes 6/6 are true by construction — the verifier required
paraphrases/probes absent from any dictionary; here they are the
dictionary. A novel paraphrase ("bend over", "hop") abstains; the
contradictory probe abstains because it is not a stored string,
not because contradiction was detected. "Walk forward" is accepted
into walk-gait although travel is unmeasurable — mismatch declared,
but the author still affirms a travel phrase it cannot serve.
Hello/dance abstention is correct behaviour with no evidential
weight beyond "not in dictionary". Coverage B4=8 is hardcoded
(`len(WORDS)`): the chooser always returns an argmax, even a
failing chunk (crouch, raise), so chooser-side Unknown/abstain —
half the ONE_CONCEPT contract — is not implemented.

## 4. Hidden-label semantic mismatch — predicate-pass ≠ purpose

True selections: bow-arrive=`B21_PutDownBoxToWalk` (head_y_end
−0.04, head below hips — a caricature), bow-return=`A5_PickUpBox`,
jump=`C04_RunToWalk1` (ankle_exc 1.69, running), wave=
`C10_RunBackwardsStopRunForward`, walk-gait=`PutDownBoxToWalk`,
stand-still=`A07_Crouch` (a still crouch section). 0/8 selections
are the named action; at best walk/crouch/raise are partial.
Margin-maximisation actively rewards exaggeration and wrong
actions; the dropped magnitude-ratio bound was the guard against
exactly this. The builder disclosed the labels and warned
predicate-pass is not purpose identity — credit for that — but
then Exam C cannot support any "word became target body state"
reading. Owner blind ID (B6) is the missing semantic check.

## 5. Fresh-window design — Exam P failure is packet×window, inseparable

Fixed edge/middle 15-frame windows on transition/periodic clips
assume phase alignment that the data refute: D7 last-15 is already
upright (head_y_end 0.422, drop −0.002); D8 first-15 head is still
dropping (−0.114, horiz +0.217 — bow-arrive-shaped, not return).
100STYLE windows are middle-15 of a 900-frame cap (cap undisclosed
in protocol), phase-arbitrary for jump rise (0.078<0.10),
Morris oscillation (1<2 in a 1 s window), raise mean (−0.119 vs
−0.10). N=1 window per word, no replicates. Therefore: the
pre-registered FAIL stands and the clips are burned — no window
search on them may rescue this run — but the builder's "packets do
not yet predict fresh end states" overclaims: packet validity on
correctly-phased material is NOT ESTABLISHED either way. Wrong-word
failing 3/3 while true fails 5/5 is zero discrimination, not a
passed control. The suggested "whole-clip window search declared
before scoring" needs *new* fresh material (reserve E/G, other
styles) plus multiplicity control, or it becomes tuning on burned
clips.

## 6. Owner confirmation absence — kill, not cap

Packets carry `owner_confirmed:false`; protocol caps verdict at
PARTIAL-mechanical/FAIL. Verifier K4: confirmation absent on
Track H = kill; Track H itself requires owner confirmation
*before generation*. This run is therefore Track H-pending
builder-authored material with no owner meaning check and no
blind eye (B6 UNJUDGED). Correct headline: FAIL (K4, B6
UNJUDGED, B7 0/5). Nothing here may be shown as owner-judged.

## 7. Capacity — arithmetic right, accounting incomplete

1,666×15×17×3 = 1,274,490 scalars ✓. Undercounted: 35 predicates
(not 37 as PURPOSE_STEP4.md states — doc error), 21-feature
extractor, selector scales/clips, opposites map, dictionary
8+8+6, and the retrieval library itself is the capacity that makes
Exam C pass. Near-duplicate report gives only max descriptor
cosine (0.991–0.9996 for all fresh targets) — no median-max, and
values that high on uncentred descriptors show the descriptor
space is degenerate as a near-duplicate measure, not that fresh
targets are near-duplicates. Effective N (bow 1 subject, styles
1 actor, 8 words) is declared ✓.

## 8. Claim ceiling

PURPOSE_STEP4.md's ceiling is mostly honest (hand dictionary, not
learned language/purpose/acting/likeness; step3 FAIL stands;
wave/walk mismatches; hello abstain). Downgrades required:
(a) "True passes 6/8" must carry the tautology qualifier wherever
cited — it is margin-existence over wrong-action chunks;
(b) paraphrase/abstain numbers carry zero language evidence;
(c) Exam P shows packet×fixed-window failure, not packet falsity;
(d) 37→35 predicates; (e) no PARTIAL-mechanical branch without
owner confirmation + B6. Controls also have duplicates
(jump shuffled=wrong=crouch; wave shuffled=wrong=stand-still),
no no-word arm, no nearest-label oracle — minor beside §2.

## What a next attempt must fix before fresh material is touched

1. Owner confirms packet meanings in plain words first (Track H),
   or declare Track L with held-out paraphrases absent from any
   dictionary. Owner blind B6 predeclared with burden cap.
2. Selector objective ≠ end-check, or Exam C renamed
   existence-only; restore verifier B2 (cos, magnitude ratio,
   forbidden≤serving, seam) with an independent measurer.
3. Chooser-side abstain threshold (Unknown when no chunk passes);
   coverage measured, not hardcoded.
4. Segment-level timing: predeclared window/phase rule with
   multiplicity control, on NEW fresh reserve material; burned
   D7/D8/TwoFootJump/RaisedRightArm/Morris never rescored.
5. Semantic check on selections (hidden-label table + owner ID)
   as a bar, since predicate-pass selected wrong actions 8/8.
6. Full capacity accounting; derivation log for derived packets
   on a named dev split disjoint from the Exam C library, or
   declare in-sample tuning.

Bottom line: FAIL confirmed and strengthened (K4 + B6 UNJUDGED +
B7 0/5); Exam C 6/8, paraphrase 8/8, probes 6/6 are construction
artefacts with no purpose/language evidential weight; packet
validity itself remains NOT ESTABLISHED. Step 4 not passed;
step3 unseen-acting FAIL and likeness UNKNOWN stand.
