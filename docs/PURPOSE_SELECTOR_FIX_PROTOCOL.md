# Purpose selector fix protocol (frozen before scoring, 2026-12-19)
Owner confirmed packets verbatim: "Bow: torso bends forward, head down, then return upright. Wave: one hand up, moves side-side. Walk: legs alternate, body travels. Crouch: knees bend, body low. Raise arm: hand above shoulder. Jump: feet leave ground, land. Hello/dance/sit: unknown, abstain." Owner reply: "Packets correct" 2026-12-19 15:48 -06.
Trials: bow-arrive,bow-return,wave-while-walking,walk-gait,crouch,raise-right-arm,jump. Abstain probes hello,dance,sit.
Selector features (early half frames0-7 only): head_vy_early,chest_vy_early,ank_sp_early,wrist_sp_early,ankle_phase_early,wrist_zc_early,wrist_h_early,head_y_early,knee_rel_early,rw_vy_early,rwh_early,ank_vy_early. No end-check feature names/thresholds/margins.
End-check (independent measurer.py): full-section packet predicates from purpose_step4/packets.json + prevalence.
Abstention: answer iff best selector score >= tau_word (99th pct of dev val sections scores, computed before library selection) AND gap to best different-clip rival >=0.02 AND qualitative gate passes; else Unknown-with-reason.
Semantic bar: wave/walk/crouch must answer EXACT label family; bow x2/jump/raise must abstain (no gold in library). CMU excluded from library.
Fresh reserve: ACCAD Male2 D14_ReadyToCrouch (crouch, unseen action, subject seen) + D13_CrouchToReady opposite control; whole-clip W15 stride5 segment search, end-check predicates, wrong-word same budget. No fresh bow/jump/wave exists: ceiling PARTIAL, those NOT ESTABLISHED.
Controls: shuffled derangement + wrong/opposite map, same tau/gates/budget; semantic EXACT for controls counted.
Verdict PASS impossible (owner blind UNJUDGED + fresh missing); PARTIAL if semantic+abstain+fresh crouch pass; else FAIL kept.
