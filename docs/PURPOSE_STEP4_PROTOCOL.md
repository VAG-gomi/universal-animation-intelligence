# Step 4 Purpose/Language Protocol (frozen before fresh acquisition/scoring)
Date 2026-12-19. Verifier docs/team_handoffs/VERIFIER_PURPOSE_STEP4.md governs;
researcher docs/team_handoffs/RESEARCHER_PURPOSE_STEP4.md label inventory.
Deviation declared up front: owner packet confirmation + blind eye NOT yet
obtained in this run (subagent cannot obtain it; hardcoded confirmation is
kill K4). Therefore FULL PASS is impossible this run; verdict cap =
PARTIAL-mechanical / FAIL, owner UNJUDGED. Packets are builder-authored
(Track H-pending), paraphrase map is a hand dictionary, NOT learned language.
Hello/dance/sit have no clean label: abstain probes only. Wave = wave-while-
walking, walk = walk-gait (root-relative, no travel claim).
Words (8): bow-arrive, bow-return, jump, wave-while-walking, walk-gait,
crouch, stand-still, raise-right-arm. Paraphrases frozen in packets.json.
Probes (6): hello, dance, sit down, fly, wave hello standing still,
raise your right arm and keep it down.
Packet v2 in examples/purpose_step4/packets.json: serving/forbidden joints,
target relation, timing, machine-checkable predicates (feature, op, threshold),
stop, wrongness, provenance derived-from-dev vs authored, hash over all fields.
Features are joint relations (y-up verified on burned train; x/z facing rotates,
so no signed forward claim): head/chest y displacement, head horizontal-distance
change, head y mean/end, wrist y relative shoulder, wrist oscillation sign
changes, ankle/wrist/total excursion, ankle y rise, knee y mean.
Library: practise2 train 1,666 sections only; selector input = descriptor
features only, no label/clip/subject/dataset; chunk IDs hashed; tie-break by
hash. F1-F3/val excluded. Capacity printed in results.
Arms: true, shuffled-word (rotate word list by 3, derangement), wrong-word
(opposite map in packets.json), random chunk (seed 20261219), mean chunk,
freeze (first frame held, descriptor of held section), shuffled-chunks audit
(order+hidden labels permuted -> selection identical).
Exam C: selected chunk scored against prompted word predicates; pass = all
predicates true. Bars (verifier adapted, owner bars UNJUDGED): B2 true >=6/8
incl >=2 of {bow-arrive,jump,wave-while-walking}; B3 shuffled and wrong each
pass <=2/8, random <=2/8; B4 coverage >=6/8 answered; B5 probes >=5/6 abstain
incl hello+dance; B1 opposite diverge 4/4, paraphrase converge >=7/8 (same
packet by dictionary, declared); B8 capacity/bounds printed.
Exam P fresh targets (gold reference only, never library/packet source),
acquired AFTER this protocol+packets hashed: ACCAD Male2 D7_WalkToBow
(last 15 frames, bow-arrive), D8_BowToReady (first 15, bow-return);
100STYLE unseen TwoFootJump_FW, RaisedRightArm_FW, Morris_FW (middle 15 each;
jump, raise-right-arm, wave-while-walking). Qualification >=30 frames_out +
17 canon joints; bow/jump failure = STOP blocked, no substitutes.
B7: fresh target predicates all true for bow-arrive/bow-return/jump/
raise-right-arm (Morris reported separately); wrong-word packet fails >=2/3
of bow-arrive/jump/raise-right-arm targets. Selections hashed before fresh
scoring. No retune after scoring; scored fresh clips burned.
Claim ceiling: executable word->packet->chunk interface mechanical only;
not learned language/purpose understood/acting/likeness; step3 FAIL stands.
Attribution: 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State;
CMU conditional chunks may be in library, derived data never redistributed.
