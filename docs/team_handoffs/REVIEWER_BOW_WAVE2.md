# Reviewer — UAI bow/wave round 2 (independent, refutation-first)

**Verdict: CONFIRM headline — bow MATERIAL-INSUFFICIENT; wave-family
FAIL kept. DOWNGRADE three supporting claims** (P2 separation,
selector/grader independence, freeze proof; below). No downgrade can
rescue or worsen the headline: it is already the conservative outcome,
and B1 failure is in the raw numbers. Owner eye UNJUDGED, likeness
UNKNOWN, step-3 FAIL stands — all correctly carried.

## Refutations attempted

- **Alias fix — REAL.** `PACKETS=[bow-down,bow-return,wave]`, hello is
  literally `choose('wave',…)`; `margin_of` competes only against
  non-alias packets. Round-1 margin≡0 impossibility is gone by
  construction. Cost, correctly named: hello A1 is the identical call,
  same-pick is tautological consistency, zero credit. (Audit field
  `alias_margin_excluded=True` is a hardcoded literal, not computed —
  cosmetic, code inspection settles it.)
- **Grader feasibility — GENUINE but thin, not same-practise circular.**
  Caps derive from derivation clips (111_02/111_37, direction-sign
  window selection only); P1 perfect picks are on clip-disjoint
  validation (113_02/113_27): bow-down starts 0/5, bow-return 25,
  wave/hello 10, each gate+τ+margin+grader. So "caps from practise then
  perfect pick on same practise" is refuted as stated. Bounds that
  remain: derivation sets are 4/3/5 windows (Q1/Q3/IQR caps on 3–5
  points), validation is same person-cluster and round-1 scored, P1 is
  best-of-windows existence (wave 1 of 7 windows). Feasibility within
  one cluster only — report says so. Fresh wave grader pass was not
  borderline (wrist last +0.0958 vs floor −0.0505; range 0.1742 vs
  0.0211). Bow grader has still never faced a fresh clip.
- **P2 separation — DOWNGRADE.** P2 PASS holds only under the
  protocol's reduced bar (validation foils only). The strongest
  practise foil, gestures wave 0.5263 gate-pass unblocked, exceeds
  validation true 0.5203 and τ 0.3514; under the verifier's original
  separation intent there is no true/foil interval for wave (fails by
  0.006). τ is positives-only (0.5×best derivation true), not set
  inside a true/foil interval as verifier §2 required. Both reductions
  were pre-declared in the protocol and the gestures number is printed
  in the report — honest, but "P1–P5 PASS" is protocol-relative, not
  verifier-full, and practise wave-vs-gestures separation is NOT
  ESTABLISHED. Exam scoring was licensed by the reduced bar; since B1
  then failed, material is burned either way.
- **Fresh wave EXACT vs Waving_ID FAIL — CONSISTENT, A1 is weak.**
  Pick 143_25@30 (0.6729, margin 1.1562, gated 6, grader pass) is
  exact; but only 1 of 5 stride-15 wave sections answers (@15 score
  0.0 gate-fail, @45 −0.575), and 27 of 49 exam sections are
  Waving_ID wave_idle, none answering (fold best −0.6975 @145, 0/80
  regions). A1 rewards the single best section; B1 correctly catches
  the idle-style failure. FAIL kept is the right aggregation, never
  pooled. Report's B1 root-cause parenthetical "(root/ankle/level/
  gated terms)" is NOT in results.json (fold windows store scores
  only) — unverifiable as filed. Exam grader prevalence wave 7/49 =
  0.1429 with no per-section grader record: which sections pass is
  likewise unrecorded.
- **Bow MATERIAL-INSUFFICIENT — CORRECT.** 0 fresh clean bow clusters
  in searched sources; 106_26 compound dance and hand-authored GLB
  correctly refused as bow clusters; burned bow used practise-only
  with zero fresh credit. Bounded correctly as "none found", not
  nonexistence. No bow fresh claim anywhere in headline/bounds.
- **Leakage / burned reuse — no burned-as-fresh found; freeze proof
  DOWNGRADE.** Exam clips are new (143_25 provisional cluster,
  Waving_ID same-actor fresh clip, handshake/bow-compound foils);
  practise true sections excluded from exam library; 13_26 traffic
  diagnostic post-scoring, zero credit. But: researcher measured exam
  motion before protocol freeze (143_25 wrists +0.27/+0.29, Waving_ID
  wrist ≈ shoulder, 106_26 pitch 37°) and the protocol cites that
  handoff, so exam material was characterised pre-freeze (caps still
  formula-derived from practise; no exam scores pre-freeze shown).
  Hashes in results.json match current protocol/verifier/researcher/
  manifest/run.py/selections files (verified), yet all are computed
  inside the single run and selections.json itself contains exam
  labels/clips — hash consistency proves file identity, not temporal
  freeze-before-scoring. Freeze order is self-attested, not proven.
- **Semantic — mostly strict, one gap.** EXACT = wave-family label +
  grader pass; label or grader alone earns nothing; PARTIAL/WRONG
  used correctly in controls. Protocol §6 also required serving-side
  match; code has no ground-truth side and no explicit side check —
  grader is evaluated on the selector's serving wrist, which is
  side-consistency in effect but weaker than the written bar. No
  hello-specific/language claim made; family-exact named as such.
- **Controls — PASS as frozen, weaker than they look.** Wrong-word
  and shuffled EXACT 0, random EXACT 0 (wave/hello only), reversal
  flips practise bow by 1.5793/3.3399, reversed wave gate-passes
  (declared). But C1 requires only EXACT 0, not abstention:
  shuffled bow-return→wave answered 143_25 (WRONG vs prompted word,
  correctly scored). A2 and P5 are hardcoded `True` (dictionary
  absence / declared exclusion — trivial by design, zero evidence,
  named). A3 ablation genuinely abstains (best handshake −0.7691,
  gate+τ+margin); alias-consistency reported without credit.
- **Selector/grader separation — DOWNGRADE.** Grep audit is lexical.
  Grader `leg_delta` is the identical computation as selector
  `leg_ext_delta` and shares the same `leg_delta_cap`, so the grader
  leg condition is redundant given the selector gate; pitch series
  and wrist-lateral series are also computed in both. Level-vs-slope
  contrast is real for pitch/wrist, but "disjoint measures / grep
  separation clean" overstates independence (verifier K7 territory).
  Does not change any verdict number; the wave grader's wrist/range
  floors remain the operative fresh check.

## Bottom line

Headline CONFIRMED: bow MATERIAL-INSUFFICIENT (0 fresh clusters),
wave-family FAIL kept (B1 Waving_ID 0 regions; A1/A3/A4/C1 pass as
frozen, A2 trivial). Carry forward as NOT ESTABLISHED, in addition to
the report's list: practise wave-vs-gestures separation, grader
independence in full, temporal freeze proof, B1 failure root cause
per term. Next attempt needs fresh material again (this exam burned)
and, for any PARTIAL claim, the verifier-full foil set — protocol
reductions must not silently become the ceiling.
