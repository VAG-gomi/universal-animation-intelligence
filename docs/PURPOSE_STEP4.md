# Step 4 Purpose/Language — word to packet to chunk (2026-12-19)

## Short plain card
> Step 4: can a word become a target body state? Word to purpose packet
> (where body must arrive, which parts serve, when to stop, what counts
> as wrong) or I don't know. Real practised chunks chosen, never invented.
> Hello has no recorded movement yet, so she must say don't-know.
> Not acting, not her likeness. Owner eye not yet judged.

**Verdict: FAIL (mechanical, owner UNJUDGED).** Owner packet confirmation
and blind eye were not obtained this run (hardcoded confirmation = kill),
so FULL PASS was impossible by design; packets are builder-authored hand
dictionary (Track H-pending), NOT learned language.

Protocol `docs/PURPOSE_STEP4_PROTOCOL.md` sha256
`247bff54436cf4d5ab15e299fb60be42949b3caf1d1f93a4e8b69e4ddb080d21`;
verifier `30e7e576...e105036`; packets sha256
`a296207042864258386c8bbfe9ec8cc7315c1c9bce25d8c01f4e4856de9332d4`;
selections hashed before fresh scoring
`0887714d2defee988ea46457d62d44f18d0f9b053d5b3e9777f1c876c4aec2d0`.

## What was built
Packet v2 (`examples/purpose_step4/packets.json`): 8 words, serving/
forbidden joints, target relation, timing, stop, wrongness, machine-
checkable predicates over joint-relation features (head/chest drop,
wrist-vs-shoulder, oscillation, ankle excursion/rise; y-up, facing rotates
so no signed forward claim). Selector over practise2 train 1,666 sections,
features only, no label/clip/subject input, hashed chunk IDs.
Capacity: 8 words + 8 paraphrases + 6 probes, 37 predicates, library
1,666 sections = 1,274,490 scalars retrieval capacity.

## Exam C (chunk choice, per word, never pooled)
True passes 6/8: bow-arrive, bow-return, jump, wave-while-walking,
walk-gait, stand-still (core 3/3). Fails: crouch (head_y_mean 0.314 >
0.30), raise-right-arm (wrist-shoulder distance 0.154 < 0.22).
Shuffled-word 0/8, wrong-word 0/8, random 1/8, shuffled-chunks audit
identical, paraphrase converges 8/8 (by hand dictionary, declared),
abstain probes 6/6 incl hello+dance (by dictionary absence, declared).
Hidden labels of true selections (revealed after, never input) warn
predicate-pass is not purpose identity: bow-arrive=PutDownBoxToWalk,
jump=RunToWalk, wave=RunBackwardsStopRunForward, stand-still=Crouch
(still section), walk-gait=PutDownBoxToWalk, bow-return=PickUpBox.

## Exam P (fresh targets, gold reference only) — 0/5, deciding failure
Acquired after freeze: ACCAD Male2 D7_WalkToBow (92f, last-15 window),
D8_BowToReady (65f, first-15); 100STYLE unseen TwoFootJump_FW,
RaisedRightArm_FW, Morris_FW (middle-15). All predicate sets failed:
bow-arrive window already upright (head_y_end 0.422, head drop -0.002);
bow-return window head still dropping (-0.114) — predeclared windows do
not align with bow timing inside transition clips. Jump ankle rise
0.078 < 0.10; raise-right wrist mean -0.119 < -0.10 (near miss);
Morris wave oscillation 1 < 2. Wrong-word packets also failed 3/3, so
packets do not yet predict fresh end states. Fresh clips now burned;
no retune/rescore on them. Next attempt needs segment-level timing
(whole-clip purpose window search declared before scoring, or owner-
confirmed packet + new fresh material from reserve E/G/other styles).

## Bounds
Hello/dance/sit: no clean label, abstain correct, own capture needed.
Wave = while-walking, walk = gait only (root-relative). Effective N:
bow 1 subject, jump/raise/wave-style 1 actor, 8 words. Likeness/anatomy
UNKNOWN, step3 unseen-acting FAIL stands, not acting, not avatar
transfer, practise2 spacing is not purpose evidence.
Attribution: 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State;
CMU conditional chunks may be in library, never redistributed.

Artefacts: `examples/purpose_step4/{packets.json,run.py,selections.json,
results.json,fresh_targets.npz (derived, local),skeleton_purpose_true_
shuffled_wrong.mp4}`; team handoffs VERIFIER/RESEARCHER_PURPOSE_STEP4.

## Reviewer downgrade (kept)
Independent reviewer confirms and strengthens FAIL: owner-confirmation
absence is verifier K4 kill + B6 UNJUDGED, PARTIAL was never available.
Exam C 6/8 is tautological (selector maximises same predicates end-check
tests; walk predicates pass 41% of library); hidden labels 0/8 are the
named action. Paraphrase/probe scores are dictionary artefacts, zero
language evidence. Exam P 0/5 is packet x fixed-window failure,
inseparable: packet validity NOT ESTABLISHED either way. Predicates are
35, not 37 as above. Next: owner confirms packets first, selector !=
end-check, chooser abstention, predeclared segment timing on new fresh
reserve, semantic + owner-blind bar. See
docs/team_handoffs/REVIEWER_PURPOSE_STEP4.md.
