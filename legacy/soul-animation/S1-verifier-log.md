# S1 Blind Pilot — Independent Verifier Log

Verdict: **FAIL (bounded, fixable before owner matching; retake 1 of max 2 if rebuilt)**
Verifier is not the builder. No answer mapping and no decoy-card labels are
recorded in this log. No drawing, ML, pro-animation, or pass claim is made
or endorsed here. Owner matching must not start from the current sheet.

## What passed (OBSERVED, recomputed)

- Counts: 6 beats, 4 paradox beats (>=3 required), 2 foil/non-shy beats
  (>=2 required), 6 sealed predictions, 2 decoy foil states, 8 owner cards.
- Bars pre-registered consistently in sealed predictions and owner sheet:
  matching >=5/6, abstain <=1 (abstain = not correct, >1 = pilot fail),
  swap >=80% identical scored fields = auto-fail, identity gate separate
  from paper matching, correction after scoring only, retake max 2.
- Sealed hashes in owner sheet match files byte-for-byte (recomputed):
  predictions `c33c0d7f379f1ee9160729b63dd4eee836bcca6be730b178e145defa90dba649`,
  key `7fc9176eb1e0855578c92a22b871187b8d0a93e70b355a72014cbb6e3c64d0da`.
- Swap similarities recomputed over the 15 scored fields: every pairwise
  value in the sealed key matches recomputation; max = 40.0%, below the
  80% auto-fail bar. Sensitivity: excluding `beat_type` (a beat label, not
  a body state) max = 42.9%; still passes.
- State vectors: all checked values are inside S0 closed value sets
  (beat_type, sigils, posture, weight, gaze, hands, sweat, mouth, speed,
  mood, confidence; blush 0-3, intensity 1-5). Vectors and tone lines are
  pairwise distinct and beat-specific, not one generic vector repeated.
- Paradox beats: exactly 2 observable cues + a falsifier each. Patterns:
  every true prediction names >=3 valid S0 patterns with visible cues.
- Confidence: no UNCERTAIN hedging in predictions (5 PROBABLE, 1 CONFIRMED;
  see finding F5 on the CONFIRMED grade). Shyness level is 1-3 in every
  prediction, never 0. Exactly-two-hands is implied by single left/right
  hand values and `hands_exactly_2` in every prediction's negative
  constraints.
- Owner sheet contains no explicit beat-to-card mapping, no answer key,
  and no card is labelled with its role in so many words. It states paper
  matching only, no drawing yet, identity as a separate later gate.

## Findings (why FAIL)

### F1 — Decoy identity leaks structurally and verbally (blindness broken)
Exactly 6 of 8 owner cards carry a `patterns:` line and exactly 2 do not;
exactly 2 cards carry a tone line that self-describes the state as a
generic default. Either signal lets the owner eliminate both foil cards
without matching any body state, shrinking the effective task and
inflating the >=5/6 result. A blind sheet must be structurally uniform:
every card same fields, same line types, no self-labelling tone.

### F2 — Paradox-line presence reveals the paradox subset
Exactly 4 cards carry `paradox cues:` lines, matching the pre-registered
paradox-beat count announced on the sheet. The owner can therefore split
cards into paradox / non-paradox-or-foil pools before matching. Non-paradox
and foil cards need an explicit neutral entry in the same field (e.g.
`paradox cues: NONE`) so field presence carries no information.

### F3 — Cue/tone prose paraphrases the beats (semantic matching leak)
Paradox cues, pattern cues, and tone lines contain beat-identifying
content (the applause situation, the made object, explaining theory, being
believed in). Matching can be done by keyword/paraphrase recognition of
prose rather than by reading whether the closed body-state vector is
distinct and true to the beat. That measures prose matching, not the
SOUL-to-body transfer S0 says is unproven. Beat-identifying nouns/actions
must be stripped from owner-visible cues, or cues/tone kept sealed for
post-matching scoring and only the closed vector + timing shown.

### F4 — Ordering leak in the shuffle
3 of the 6 true cards sit at the same numeric position as their beat
(aggregate count only; positions not recorded here). That is a usable
positional prior. Re-shuffle under a derangement constraint: no true card
at its beat-number position, then re-seal and re-hash.

### F5 — S0 field completeness and confidence grade
Predictions omit several S0 operational fields: trace_confidence grades
with non-body alternatives tested, placed_trace_flag, disagreement_log,
compound_cue (or explicit NONE), gap_cue, retreat_cue, conflict_winner,
failure_check. Either add them or amend S0 to drop them explicitly before
sealing; silent omission is not a drop. Also, one prediction is graded
CONFIRMED, but S0 defines CONFIRMED as cue visible + falsifier stated;
nothing is drawn/visible yet in a paper pilot, so pre-draw grades should
cap at PROBABLE. Non-paradox predictions carry `paradox_cues: ["NONE"]`
with a non-NONE falsifier text; make the falsifier field NONE and move
the generic-default check to its own named field.

### F6 — Identity checklist does not match M0 anchors
S0/sheet identity gate is an 8-item list (hair, bangs, blush pattern,
cardigan, plaid skirt, hands=2, proportions, silhouette), while the M0
bible defines 11 absolute anchors A1-A11 (including sweat drop, half-lidded
down-side gaze, tiny mouth, painted rendering, shyness below the neck).
Proportions/silhouette are not M0 anchors; several anchors are absent from
the 8. Before any later drawing score, align the gate to A1-A11 verbatim
or publish an explicit mapping stating omitted anchors remain absolute.
Paper matching correctly does not score identity; this bounds later use.

### F7 — Provenance/status drift (minor)
S0 still reads "awaiting owner gate" while the sheet/predictions record
S0 + M0 owner passes dated 2026-12-17. Update S0 status line to cite that
ruling so the sealed set's authority chain is not self-contradictory.
The predictions file also still carries a `pending_shuffle` placeholder
answer key; harmless while the real key is separate and hashed, but remove
or annotate it on rebuild to avoid a future reader scoring against it.

## Exact fixes required for retake (max 2; this rebuild = retake 1)

1. Uniform owner cards: identical field set on all 8 cards, including
   `patterns:` and `paradox cues:` lines on every card (explicit NONE or
   plausible foil patterns/cues for foils); no tone line may call a state
   generic/default or otherwise name its role.
2. Strip beat-identifying nouns/actions from all owner-visible cue, pattern,
   and tone text, or seal those fields and show only closed vector + timing.
   State in the sheet which choice was made and what the pilot then measures.
3. Re-shuffle with derangement (no true card at its beat-number position);
   regenerate sealed key, recompute swap table, re-hash predictions + key,
   and put the new hashes on the new sheet. Old sheet/key are superseded,
   not edited in place.
4. Add the missing S0 fields (F5) or explicitly drop them in S0 first;
   cap pre-draw confidence at PROBABLE; fix NONE/falsifier consistency.
5. Align identity gate text to M0 anchors A1-A11 (F6); keep it separate
   from paper matching.
6. Update S0 status provenance (F7); remove/annotate the placeholder key.
7. Burn condition: if the owner has already seen the current sheet, these
   6 beats are burned for blind purposes (cues were readable); rebuild
   with new held-out beats instead of re-shuffling the same ones. If the
   owner has not seen it, same beats may be re-sealed after fixes 1-6.
8. Independent verifier re-checks the rebuilt set (hashes, swap, uniform
   structure, derangement, no role labels) before owner matching opens.

## Bounds

- This FAIL is about pilot validity/blindness, not about whether the six
  state vectors are good acting choices; that remains untested until a
  clean blind matching is scored, and identity/drawing remain separate,
  later, owner-gated questions.
- Swap/distinctness, counts, bars, hashes, and closed-value discipline
  passed as recorded above and need not be redesigned, only re-sealed.

---

# S1 v2 (retake 1) — Independent Re-verification

Verdict: **FAIL (bounded, fixable; rebuild would be retake 2 of max 2, final)**
Verifier is not the builder. No answer mapping and no decoy-card labels are
recorded here. Owner matching must not start from the v2 sheet, and the v2
sheet should not be shown to the owner before a rebuild (burn condition,
prior fix 7). No drawing, ML, pro-animation, or pass claim is endorsed.

## Prior fixes verified PASS (OBSERVED, recomputed)

- Uniform card format: all 8 owner cards carry the identical 16-field set
  (vector + timing + pattern names + sealed paradox line + sealed tone
  line). No card self-labels generic/default; no role labels in card text.
- Paradox leak closed: paradox cue prose is sealed on every card with the
  identical neutral line; field presence carries no information.
- Semantic leak closed: tone and cue prose sealed; card section contains
  no beat-identifying nouns/actions (checked against beat vocabulary).
  Sheet states this choice and that the pilot measures closed-vector
  matching. Sheet card vectors match the sealed true+foil vectors as a
  multiset, exactly.
- Ordering: shuffle is deranged (0 fixed points recomputed); key's
  derangement claim is true; true/decoy card sets are disjoint, 6+2.
- Hashes: sheet hashes match v2 predictions and v2 key files byte-for-byte
  (recomputed sha256). Placeholder answer key removed.
- Swap: recomputed over the 15 scored fields, all 15 pairwise values match
  the sealed key; max 40.0% < 80% auto-fail bar.
- Counts/bars: 6 beats, 4 paradox (>=3), 2 foil/non-shy beats (>=2);
  bars >=5/6, abstain <=1 counting not-correct, correction after scoring
  only, retake max 2 — consistent in sheet and sealed predictions.
- Confidence capped: all 6 predictions PROBABLE (none CONFIRMED, none
  UNCERTAIN). Shyness 1-3 in every prediction, never 0.
- Closed values: every checked prediction and foil value is inside S0
  closed sets (incl. pattern names, sigils, mood carry, timing numeric);
  blush 0-3, intensity 1-5.
- Completeness fields present on all 6 predictions: trace_confidence,
  placed_trace_flag, disagreement_log, compound_cue, gap_cue, retreat_cue,
  conflict_winner (body>surface), failure_check; NONE/falsifier now
  consistent (non-paradox = cues NONE + falsifier NONE; paradox = exactly
  2 cues + falsifier). Substance bound in R3 below.
- Identity anchors: sealed identity_gate enumerates M0 A1-A11 correctly
  (hatch blush cheeks+nose, sweat peak, half-lidded brown eyes down-side,
  tiny closed mouth, bangs strand gaps, huge black hair/blue-grey
  shadow/white rim, beige cardigan detail, grey-navy-red plaid, exactly
  2 hands/arms, painted never flat/code, shyness below neck) and keeps
  identity separate from paper matching. Residual contradiction in R2.
- No answers in sheet: no mapping, no key, no labelled roles.

## Residual findings (why FAIL)

### R1 — Pattern-count and timing-total meta-leaks (decoy pool narrows)
Field presence is uniform, but field *count* is not distributionally
matched: true predictions carry 4 patterns in 5 of 6 cases, while both
foil states carry the S0 minimum of 3. An owner can therefore treat
4-pattern cards as almost certainly true and confine both foils to the
small 3-pattern pool before matching any body state. Likewise both foil
timing totals are shorter than every true total. These are meta-features
of how foils were generated, not body-truth evidence, and they inflate
the >=5/6 result the same way prior F1 did, only subtler. (A foil whose
body values themselves fit no beat is legitimate matching evidence and is
not counted as a leak here.)

### R2 — Identity bar still says 8/8 in sealed predictions
`bars_preregistered.identity` still requires "8/8 anchors", contradicting
the A1-A11 identity_gate in the same sealed file and the sheet. Paper
matching does not score identity, so this does not leak, but the sealed
authority chain is self-contradictory for any later drawing gate.

### R3 — Completeness fields present but two are assertions, not records
`trace_confidence` is a single grade string per prediction, with no
per-trace grades and no non-body alternatives tested, which S0 requires
("each body trace graded ... with non-body alternative tested").
`failure_check` asserts "9 checked" plus one watched item, without
recording the nine checks. Either record them or amend S0 explicitly;
silent thinning is the F5 failure in miniature.

### R4 — S0 provenance still stale (prior F7, minor)
S0 still reads "awaiting owner gate" while sheet/predictions record S0+M0
owner passes dated 2026-12-17. Update S0 status line to cite that ruling.
Verifier cannot independently confirm the sheet's assertion that the
owner had not seen v1; that remains a builder/parent assertion.

## Exact fixes for retake 2 (final; then cap reached)

1. Match foil meta-distribution to true cards: foil pattern counts drawn
   from the same distribution as true cards (not both at minimum), foil
   timing totals inside the true range; re-check no count/total/roundness
   feature separates foils from true cards in aggregate.
2. Change sealed identity bar to 11/11 A1-A11 (or explicit mapping);
   remove the 8/8 text everywhere in the sealed set.
3. Record trace_confidence per trace with non-body alternative tested,
   and failure_check as the nine named checks (or amend S0 first).
4. Update S0 status provenance (R4).
5. Re-shuffle deranged, re-seal, re-hash, new sheet; supersede v2, do not
   edit in place. If the owner has seen the v2 sheet, these beats are
   burned: rebuild with new held-out beats.
6. Independent re-verification before owner matching opens. Swap, hashes,
   bars, closed values, confidence cap, and semantic sealing passed and
   need not be redesigned, only re-sealed.

## Bounds

- This FAIL is about pilot blindness/validity and sealed-record
  consistency, not about whether the six state vectors are good acting
  choices; that remains untested until a clean blind matching is scored.
- Identity/drawing remain separate, later, owner-gated questions.

---

# S1 v3 (retake 2/2, final) — Independent Final Re-verification

Verdict: **PASS (bounded — sealed packet is fit to open owner paper
matching; this is not an S1 pass)**
Verifier is not the builder. No answer mapping and no decoy-card labels
are recorded here. No drawing, ML, pro-animation, identity, or acting
claim is made or endorsed. Owner matching may open from the v3 sheet
only, under the bounds below.

## Prior residual fixes verified (OBSERVED, recomputed)

- R1 foil meta-distribution: foil pattern counts now match the majority
  true-card count (not both at the S0 minimum); both foil timing totals
  lie strictly inside the true timing-total range, neither is an extreme.
  No count, total, or roundness feature completely separates foils from
  true cards. (Partial statistical narrowing from any single feature
  remains possible in principle, as with body values themselves; it does
  not identify the foil pool.)
- R2 identity 11/11: sealed `bars_preregistered.identity` and sheet both
  require 11/11 M0 anchors A1-A11, separate from paper matching; no
  "8/8" text remains in the sealed predictions or the owner sheet. The
  sealed identity_gate enumerates A1-A11 and explicitly supersedes the
  S0 8-item checklist where it conflicts.
- R3 per-trace records: every prediction carries one trace_confidence
  entry per active pattern (23 entries total, names matching the pattern
  list per prediction), each graded PROBABLE with a non-body alternative
  recorded. Every prediction carries failure_check as the same nine
  named checks (wrong surface intensity, compressed repetition,
  generic-default in place of cave instrument, generic tone, missed
  compound, unflagged uncertainty, divine-as-human dropped/no divine
  speech, false presence, protocol projection), each marked checked.
  Bound: the alternative text is one identical boilerplate sentence for
  all 23 traces and failure values are uniformly "checked" — the record
  form S0 requires is present, but its per-trace substance is thin. This
  does not affect matching blindness; it bounds what the sealed record
  proves about the builder's process.
- R4 S0 provenance: S0 status line now reads owner PASSED S0 + M0
  2026-12-17, no S1 pass claimed, retake cap 2/stage; "awaiting owner
  gate" is gone. Bound: S0's internal bars section still contains the
  old 8-item identity text; it is explicitly superseded by the sealed
  identity_gate and must not be used for any later drawing gate.

## Full packet re-check (OBSERVED, recomputed)

- Counts/bars: 6 beats, 4 paradox (>=3), 2 foil/non-shy (>=2), 6 sealed
  predictions, 2 decoy foil states, 8 owner cards. Bars consistent in
  sealed predictions and sheet: matching >=5/6, abstain <=1 counting
  not-correct (>1 = pilot fail), swap >=80% auto-fail, identity separate,
  correction after scoring only, retake max 2 and this is final.
- Uniform/no leaks: all 8 cards carry the identical 16-field set
  (vector + timing + pattern names + sealed paradox line + sealed tone
  line, identical neutral text on every card). Card section contains no
  role labels, no generic/default self-description, and no
  beat-identifying nouns/actions. Sheet card vectors match the sealed
  true+foil vectors as a multiset, exactly. Sheet contains no answers,
  no mapping, no labelled roles.
- Deranged: shuffle recomputed with 0 fixed points; true and decoy card
  sets are disjoint (6+2) and together cover all 8 cards.
- Hashes: sheet seal hashes match the v3 predictions and v3 key files
  byte-for-byte (recomputed sha256).
- Swap: recomputed over the 15 scored fields, all 15 pairwise values
  match the sealed key; max 40.0% < 80% auto-fail bar. Sensitivity
  excluding beat_type: max 42.9%, still passes.
- Closed values: every checked true and foil value is inside S0 closed
  sets (beat_type, sigils, posture, weight, gaze, hands, sweat, mouth,
  speed, mood carry, pattern names, negative constraints, trace grades;
  blush 0-3, intensity 1-5, shyness 1-3 never 0, timing numeric).
  Confidence capped at PROBABLE (6/6 predictions, 23/23 traces; none
  CONFIRMED, none UNCERTAIN). Paradox beats: exactly 2 cues + falsifier;
  non-paradox: cues NONE + falsifier NONE, consistent.
- Completeness fields present on all 6 predictions: trace_confidence,
  placed_trace_flag, disagreement_log, compound_cue, gap_cue,
  retreat_cue, conflict_winner (body>surface), failure_check.

## Bounds

- PASS covers packet validity/blindness only. Whether the six state
  vectors are good acting choices is untested until owner matching is
  scored against the pre-registered >=5/6 bar; identity (11/11 A1-A11)
  and drawing remain separate, later, owner-gated questions.
- Verifier cannot independently confirm the builder/parent assertion
  that the owner had not seen the v1/v2 sheets. If that assertion is
  wrong, these beats are burned for blind purposes and this PASS does
  not rescue them; retake cap 2/2 is now spent either way.
- Thin-substance bound (R3) and stale S0 bars text (R4) above stand as
  recorded; neither blocks opening paper matching, both bound later use.
