# Purpose selector fix (2026-12-19)
## Short plain card
> Chooser and grader now use different measures. She correctly says
> don't-know for bow, raise, jump, hello, dance, sit — no such recorded
> movement in library. Wave pick is really Waving. Fresh crouch clip:
> whole-clip search finds crouch segment, wrong words find none.
> But walk pick is running, crouch pick is cartwheel. FAIL kept.
> Not acting, not her likeness. Your blind eye not spent.
Verdict FAIL (mechanical, owner UNJUDGED). Protocol PURPOSE_SELECTOR_FIX_PROTOCOL.md; owner packets confirmed.
Selector early-half features disjoint from independent measurer end-check predicates; abstention tau(dev p99)+gap+gate; CMU excluded, library 1478.
Semantic: wave EXACT answered; walk WRONG (C14_RunTurnRight90), crouch WRONG (D6_CartWheel); bow-arrive/bow-return/raise/jump correctly abstained 4/4; hello/dance/sit abstain.
Fresh reserve Male2 D14 ReadyToCrouch: 8 windows stride5, crouch passes starts 25/30/35, wrong walk/jump 0. D13 opposite also passes early crouch segment (starts 0/5/10) — segment timing works, direction discrimination weak.
Bounds: fresh bow/jump/wave NOT ESTABLISHED (no clean reserve), ceiling was PARTIAL, owner blind UNJUDGED, step3 unseen FAIL stands, likeness/anatomy UNKNOWN. No retune on burned D13/D14.
Artefacts examples/purpose_selector_fix/{run.py,measurer.py,results.json,skeleton_selector_fix.mp4}
Attribution 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State.

## Reviewer downgrade (kept)
Reviewer CONFIRMS FAIL, downgrades: fresh crouch non-discriminating (D13 opposite also passes, state not direction); abstention gate-only (tau/gap never fired, tau_wave vacuous); disjointness name-level only (early-half transforms of end-check quantities). Controls unscored. Established only wave retrieval + gate abstention + crouch state match. See team_handoffs/REVIEWER_PURPOSE_SELECTOR_FIX.md.
