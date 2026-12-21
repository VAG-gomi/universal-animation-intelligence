# Direction-aware selector (2026-12-19)
## Short plain card
> Walk fixed: pick is really Neutral walking, no flight, slow travel.
> Crouch state negative correctly rejected; raised-left correctly rejected.
> But bow words falsely answered from gestures/waiting, wave and crouch-down abstained on score ties, fresh BigSteps/Superman failed. FAIL kept.
> Not acting, not her likeness. Your blind eye not spent.
Verdict FAIL (mechanical, owner UNJUDGED). Protocol DIRECTION_SELECTOR_PROTOCOL.md; owner packets confirmed.
Library 1478 train non-CMU reprepared with root; dev 134; identity matched 1612 max diff 0.0026.
Semantic: walk EXACT Neutral_FW answered grader pass; wave abstain gap tie pick B03_Walk1 WRONG; crouch-down abstain gap tie pick A5_PickUpBox PARTIAL grader down-pass; bow-arrive answered D3_ConversationGestures WRONG, bow-return answered D2_Wait WRONG (expected abstain); raise/jump abstain.
Hard negative: best run-family C08_RunBackwardsToStand gate-passes walk (transition section slow/no flight) — walk/run discrimination not established for transitions.
Fresh reserve burned: Superman raise 0 pass, BigSteps walk 1 answered window 0 pass, RaisedLeftArm negative pass, Crouched state negative pass. Fresh bow/jump/wave/crouch-down exact NOT ESTABLISHED.
Reversal dev bow flip 0.731 crouch flip 0.955.
Bounds: ceiling PARTIAL, owner blind UNJUDGED, step3 unseen FAIL stands, likeness/anatomy UNKNOWN, Track H, whole-clip ground non-causal, tau jump=1.0 sentinel-like, weakest-link cap ties cause gap abstentions. No retune on burned fresh.
Artefacts examples/direction_selector/{run.py,selector.py,grader.py,results.json,freeze.json,selections.json,skeleton_direction_selector.mp4}
Attribution 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State.

## Reviewer downgrade (kept)
Reviewer CONFIRMS FAIL wider: EXACT 1/3, abstain 2/4 by cap ties, fresh positives 0/2, run hard-negative gate-passes, controls grader arm fail/random absent, packet hash-binding incomplete, unsigned pitch, wave/jump gate deviations. Survives only walk EXACT pick + held-crouch/raised-left negatives bounded. See team_handoffs/REVIEWER_DIRECTION_SELECTOR.md.
