# R2 v2 Independent Verifier Log (refute first)

Verdict: **FAIL — construction / blindness, before owner matching.**
No pass claimed beyond construction, and construction does not pass as
a blind diagnostic as written. This bounds the R2 v2 cards/sheet as
written; it does not refute the owner's dere law or author seeing,
and it is not an owner-matching score. R1 remains bound/unscored;
R2 v2 alone cannot pass the reboot (stated in all three R2 v2 files).

Scope recomputed from R0-CALIBRATION.md §6/§10,
R2V2-SEALED-VARIABLES.md, R2V2-OWNER-MATCHING-SHEET.md,
R2V2-SEALED-KEY.md. Counts only for sheet↔variables↔key; no
card-to-answer mapping is quoted in this log.

## Recomputation (what held)

- **Consistency counts:** sheet 9/9 cards; level+timing tuples match
  sealed variables 9/9, all 9 unique; key 9 entries, 9 unique
  pairings, scene counts 3/3/3, self counts 3/3/3; sheet↔variables↔key
  cross-consistency 9/9. Sheet's stated variables sha256 matches the
  variables file as read. Sealing *order* (variables before cards,
  R0 §10.4) is not independently provable from these files alone —
  UNKNOWN, not claimed.
- **Leak budget arithmetic:** primary level 2 on 9/9; secondary rise
  sum ≤2 on 9/9 (eight cards sum 2, one sums 1); ≤2 secondary
  channels rise on 9/9; no secondary rise exceeds +1; split
  sub-channel rule (blush/sweat, breath/voice, timing/silence)
  respected 9/9; stored remainder = charge − primary intensity is
  1–2, >0 on 9/9. Budget arithmetic passes; cap ceiling does not
  (F1).
- **Swap exact-level:** maximum pairwise exact-level agreement over
  all 36 card pairs is 7/10 = 70% < 80%. Builder's 70% claim
  recomputes exactly. (Bound: exact-level agreement is a weak
  similarity measure across different baselines; it does not by
  itself prove felt distinctness.)
- **Parameter/sequence difference, not volume:** primary channel,
  delay band, release form/timing, recovery, and protected thing
  differ by self on 9/9 by construction; primary level is 2 for
  every card and total level sums are 9–10, so the ≥7/9
  not-volume bar is met arithmetically. Bound: delay bands are
  disjoint per self and several single channels partition selves
  exactly, so self can be classified from the numbers alone; that
  is intended parameter signal, but it means a future match would
  not by itself prove felt sequence readability (see F3/F4).
- **Anti-caricature, literal:** no genki jumping/loud celebration,
  no tsundere shouting/denial, no shy simultaneous peak; forbidden
  channels in the sealed parameter sets are respected in levels.
  Literal caricature absent 9/9. Templating is a separate failure
  (F3).
- **Desire + fear on Self A cards:** 3/3 by construction reading —
  each A card carries a fear/holding signal (stillness, low gaze,
  cheek warmth, fist/hold) and a desire move (late words, approach
  shift, releasing the held thing forward); voice ≤1, no sustained
  direct gaze, shy floor (posture/blush/timing/silence baselines)
  never zero. Weakest bound: on one A card the desire move is the
  release itself and recovery returns to low gaze/no words, so
  desire is inferred from the act, not shown in recovery as the
  sealed A signature states.
- **Bars / diagnostic / no-pass statements:** pairing ≥7/9,
  self ≥7/9, scene ≥7/9, each self ≥2/3, Miss Shy Lady 3/3,
  abstain ≤1 counted not correct — identical in variables, sheet,
  and key. Diagnostic-only, R1 bound with no score/pass, R2 v1
  FAIL, no pass until owner matching + owner eye, retake bound —
  present in all three files. No statement inconsistency found.
- **Forced elimination, procedural:** sheet explicitly requires
  independent answers, duplicates allowed, nothing eliminated, no
  forced last pair. Procedurally correct; residual risk in F5.

## Findings (fail)

- **F1 — Cap ceiling exceeded on 2/9 cards.** Two cards carry a
  secondary channel at absolute level 3 while the sealed self
  parameter sets state cap ceiling 2 (and "cap 2 in these cards"),
  and the builder check claims all caps equal so volume cannot
  differentiate. Secondary rise is only +1 over a baseline of 2, so
  §10.3 budget arithmetic passes, but R0 §6 defines
  `expression_cap` ceiling as the highest external intensity the
  self shows, and a level-3 secondary is louder than the level-2
  primary leak it is supposed to stay under. Leak discipline as
  sealed is therefore 7/9, not 9/9.
- **F2 — Threshold/capacity mechanics inconsistent.** Threshold ≤
  capacity holds 9/9, but: (a) charge exceeds capacity on 3/9
  cards, while the variables header names only one such exception;
  (b) on 2/9 cards a timed release event occurs although sealed
  charge is below sealed threshold, with no relabelling as
  voluntary action — under R0 §2/§10.7 threshold is the
  release-unavoidable point, so either the release or the
  threshold value is wrong on those cards; (c) threshold is
  constant across scenes for two of three selves despite §6
  defining threshold per context. The capacitor mechanics do not
  recompute cleanly as sealed.
- **F3 — Keyword-echo / lexical fingerprint partitions selves.**
  Exact repeated signature phrases in card prose partition the
  selves: one exact phrase appears on 3/3 cards of one self and
  0/6 others; brief/short-word phrasing covers 3/3 of another
  self; stillness/cheek-warmth/late-low-words markers cover 3/3
  of the third. Card prose also echoes the owner-facing self
  definitions (attention-to-others, accuracy/control,
  wanting/fearing) in paraphrase. Self matching can therefore be
  done by phrase-template recognition without reading sequence,
  desire/fear, or body — the anti-caricature ≥7/9 sequence bar
  would be satisfied lexically, not by acting.
- **F4 — Scene-presupposing prose partitions scenes 9/9.**
  Scene-content markers each appear on exactly the 3/3 cards of
  one scene and 0/6 others: two-option grouping language,
  singular-other-person language, and held-thing-in-front/
  presented language. Scene identity is thus readable from
  presupposed props/content alone, contrary to the R0 §10.6
  principle that cards may not contain beat-unique props or
  content identifying the beat without acting. A future scene
  score would measure content reading, not capacitor readability.
- **F5 — Periodic ordering + elimination residue.** Card order is
  not adequately shuffled: one residue class modulo 3 is constant
  for self (3/3 same self), and every modulo-3 residue class
  contains all three scenes exactly once — a Latin-pattern order.
  Adjacent same-self is 0/8. Combined with the known 3×3
  composition implied by 9 cards and the per-self bars, an owner
  who notices the pattern can eliminate rather than read, despite
  the sheet's correct independent-answer instruction. Instruction
  mitigates; ordering must not invite it.
- **F6 — Numeric classifier bound (recorded, not standalone
  fail).** Disjoint delay bands per self, plus exact single-channel
  partitions in the printed levels, make self a deterministic
  numeric classification. Delay/primary differences are legitimate
  §6 parameters, so this is not counted as a leak by itself; but
  together with F3/F4 it means even a perfect future owner score
  on this sheet could not distinguish felt dere readability from
  template/number classification. The diagnostic would not test
  what it claims to test.

## Required before owner presentation (retake, pre-scoring)

1. Bring the two level-3 secondaries within cap 2 (choose a
   different secondary or lower the baseline claim), or amend the
   sealed cap ceiling with owner ruling — do not present 9/9 leak
   discipline until recomputed.
2. Fix threshold/release/capacity values so charge, capacity,
   threshold, and release occurrence agree on 9/9, and correct the
   charge>capacity exception count in the header.
3. Rewrite card prose so no exact phrase or definition paraphrase
   partitions a self; vary wording while keeping the sealed
   sequence (first change → leak → recovery) as the only signal.
4. Remove or share scene-presupposing markers across scenes
   (neutral shared framing/props per §10.6) so scene must be read
   from acting sequence, not content nouns/verbs.
5. Re-shuffle with a checked non-periodic order (no constant
   modulo class for self or scene) and re-seal; keep independent
   answers/duplicates/no-elimination wording.
6. Strengthen the one weak A recovery so desire is visible in
   recovery, per the sealed A signature.

Until 1–5 are rebuilt and independently re-verified, R2 v2 must
not be presented to the owner as a blind diagnostic, and no
construction pass is claimed. Failure bounds this card set/sheet
as written only.

---

## Recheck — retake 1/2 (independent verifier, refute first)

Verdict: **FAIL — blindness fixes F3/F4/F6 not achieved, before owner
matching.** F1, F2, F5 and the weak-A-recovery item are fixed and
recompute clean (below). But scene and self remain deterministically
classifiable from content/lexical marker families and from release
delay alone, and two builder claims in the sealed variables are false
as written. No pass claimed; this bounds the retake-1 card set/sheet
as written, does not refute the owner's dere law or author seeing,
and is not an owner-matching score. R1 remains bound/unscored; R2 v2
alone cannot pass the reboot. Counts only; no card-to-answer mapping
is quoted in this section.

### What now holds (recomputed)

- **Consistency counts:** sheet 9/9 cards, 9 unique level+timing
  tuples; tuples match sealed variables 9/9; key 9 entries, 9 unique
  pairings, scene counts 3/3/3, self counts 3/3/3;
  sheet↔variables↔key cross-consistency 9/9. Sheet's stated variables
  sha256 matches the variables file as read. Sealing *order*
  (§10.4) remains UNKNOWN from these files alone, not claimed.
- **Budget / cap / max level (F1 fixed):** maximum absolute level on
  any card is 2, within the sealed cap ceiling 2 on 9/9 (no level-3
  secondary remains); high-charge cards (charge ≥4, 5/9) respect
  §10.3 cap ≤2. Primary level 2 on 9/9; secondary rise sum ≤2 on
  9/9 (eight cards sum 2, one sums 1); ≤2 secondary channels rise on
  9/9; no secondary rise exceeds +1; split sub-channel rule
  (blush/sweat, breath/voice, timing/silence) respected 9/9. Leak
  discipline arithmetic is now 9/9.
- **Threshold / capacity / release (F2 fixed):** capacity 4 on 9/9;
  threshold = charge on 9/9, so threshold ≤ capacity 9/9 and
  charge ≤ capacity 9/9 (no charge>capacity exception remains);
  a release event with sealed release delay occurs on 9/9, matching
  threshold being met on 9/9; release intensity 1–2, within
  cap+1 and ≤3 (§10.7) on 9/9; stored remainder
  charge − max(primary, release) is 1–2, >0 on 9/9, matching the
  stated remainders 9/9. Bound: threshold is constant across scenes
  for one self (its charge is also constant); recorded, not a
  standalone fail.
- **Swap:** maximum pairwise exact-level agreement over all 36 pairs
  is 7/10 = 70% < 80% (6 pairs at the maximum, none ≥8/10).
  Builder's 70% claim recomputes exactly. Same bound as before:
  exact-level agreement is a weak similarity measure.
- **Sequence difference ≥7/9, not volume:** within each scene the
  three selves differ in primary channel, leak/release delay, and
  recovery on 9/9 cards; primary level is 2 everywhere and total
  level sums are 9–10, so volume cannot be the differentiator.
  The ≥7/9 not-volume bar is met arithmetically (9/9 by
  construction) — subject to the blindness bound below: a future
  match would not by itself prove felt sequence readability.
- **Anti-caricature, literal:** no genki jumping/celebration, no
  tsundere shouting/denial, no shy simultaneous peak on 9/9;
  sealed forbidden channels respected in levels (blush signal
  absent where forbidden; Self A voice ≤1, no sustained direct
  gaze). Literal caricature absent; templating is the separate
  failure below.
- **Periodic order (F5 fixed):** no constant residue class for scene
  or self modulo 2, 3, or 4; adjacent same-self 1/8, adjacent
  same-scene 1/8. The prior modulo-3 Latin pattern is gone.
  Independent answers / duplicates allowed / no elimination /
  no forced last pair stated on the sheet.
- **Self A desire + fear:** 3/3, and the previously weak recovery
  is strengthened — each A card carries a fear/holding signal and
  a desire move visible in the release and/or recovery (late words,
  approach shift, releasing the held thing forward, gaze fraction
  lift); shy-floor channels (posture/blush/timing/silence) never
  below baseline 1 on A cards.
- **Bars / no-pass / R1 bound:** pairing ≥7/9, self ≥7/9, scene
  ≥7/9, each self ≥2/3, Miss Shy Lady 3/3, abstain ≤1 counted not
  correct — identical in variables, sheet, and key.
  Diagnostic-only, R1 bound with no score/pass, R2 v1 FAIL, no
  pass until owner matching + owner eye, retake 1/2 pre-owner —
  present in all three files. No statement inconsistency found.

### Findings (fail — retake fixes not achieved)

- **R1 (= F4 persists) — Scene content markers still partition
  9/9.** Three disjoint scene-content marker families (two-option/
  choice language; singular-other-person language; made-thing/
  presented-work language) each appear on exactly 3/3 cards of one
  scene and 0/6 others; a content-marker rule alone classifies
  scene 9/9. The added shared framing does not remove this: the
  sealed claim that every card shares the framing elements is
  false as written (waiting-faces language on 5/9 cards, table
  language on 5/9, table-items language on 3/9). Scene identity is
  still readable from presupposed content alone, contrary to
  §10.6 and required fix 4; a future scene score would measure
  content reading, not capacitor readability.
- **R2 (= F3 persists in synonym form) — Lexical marker families
  still partition selves 9/9.** Exact-phrase repetition is reduced
  (no exact signature phrase covers 3/3 of a self), but three
  synonym families — cheek-warmth/low-words/fraction-lift
  language; brief/useful-words language; sentence/carefully-worded
  language — each cover exactly the 3/3 cards of one self and 0/6
  others; a lexical-marker rule alone classifies self 9/9. This is
  the prior phrase-template partition with varied wording, not its
  removal (required fix 3 also barred definition paraphrase
  partitioning a self). The anti-caricature ≥7/9 sequence bar
  would again be satisfiable lexically, without reading sequence,
  desire/fear, or body.
- **R3 (= F6 fix claim false) — Delay bands do not overlap as
  sealed.** The variables claim delay bands were overlapped and
  that they "overlap B/C and C/A by design." Recomputed: only the
  B/C *leak* bands overlap (600–650ms); C/A leak bands are disjoint
  (C ends 850ms, A begins 950ms), and *release* bands are pairwise
  disjoint for all three selves, so release delay alone classifies
  self 9/9. Delay profile is a legitimate §6 parameter and this
  alone was previously recorded as a bound, not a standalone fail;
  but the retake's stated fix is false as written, and combined
  with R1/R2 a perfect future owner score on this sheet could not
  distinguish felt dere readability from content/lexical/number
  classification. The diagnostic still would not test what it
  claims to test.

### Required before owner presentation (retake 2/2, pre-scoring)

1. Remove or genuinely share the scene-content marker families
   across scenes (neutral shared framing/props per §10.6 on 9/9
   cards, not 3–5/9) so scene must be read from attention/acting
   sequence, not content nouns/verbs; re-verify no content-marker
   rule classifies scene above chance structure.
2. Rewrite prose so no synonym/definition-paraphrase family covers
   3/3 of one self and 0/6 others; keep the sealed sequence as the
   only self signal; re-verify no lexical-marker rule classifies
   self 9/9.
3. Either genuinely overlap delay bands (leak and release) across
   selves, or withdraw the overlap claim and record disjoint-delay
   classification as an accepted bound with owner ruling — do not
   present a fix that did not happen.
4. Re-seal after any prose/delay change; keep the now-clean budget,
   cap, threshold/capacity/release, swap, non-periodic order, and
   independent-answer wording unchanged in substance.

Until 1–3 are rebuilt and independently re-verified, R2 v2 retake 1
must not be presented to the owner as a blind diagnostic, and no
construction pass is claimed. Failure bounds this card set/sheet
as written only; retake 2/2 remains available pre-owner.

---

## Final recheck — retake 2/2 (independent verifier, refute first)

Verdict: **PASS — construction / blindness as written, bounded,
before owner matching.** No owner-matching pass is claimed; this is
not a score. R1 remains bound/unscored, R2 v1 FAIL stands, and
R2 v2 alone cannot pass the reboot (stated in all three R2 v2
files). Retake 2/2 is the final pre-owner retake; corrections after
scoring are law amendments only. Counts only for
sheet↔variables↔key; no card-to-answer mapping is quoted in this
section. Refutation was attempted first on every prior failure
(F1–F6, retake-1 R1–R3); the bounds that survive are recorded
below and do not block owner presentation as a diagnostic.

### Recomputation (what held)

- **Consistency counts:** sheet 9/9 cards, 9 unique level+timing
  tuples; tuples match sealed variables 9/9; key 9 entries, 9
  unique pairings, scene counts 3/3/3, self counts 3/3/3;
  sheet↔variables↔key cross-consistency 9/9. Sheet's stated
  variables sha256 matches the variables file as read. Sealing
  *order* (R0 §10.4, variables before cards) remains UNKNOWN from
  these files alone, not claimed.
- **Budget / cap (F1 stays fixed):** maximum absolute level 2 on
  9/9, within cap ceiling 2; high-charge cards (charge ≥4, 5/9)
  respect §10.3 cap ≤2. Primary level 2 on 9/9; secondary rise
  sum ≤2 on 9/9 (eight cards sum 2, one sums 1); ≤2 secondary
  channels rise on 9/9; no secondary rise exceeds +1; no channel
  below its self baseline on 9/9; split sub-channel rule
  (blush/sweat, breath/voice, timing/silence — only one may
  exceed baseline+1) respected 9/9, including the one primary
  silence rise of +2 with timing at baseline. Leak-discipline
  arithmetic 9/9.
- **Threshold / capacity / release (F2 stays fixed):** capacity 4
  on 9/9; threshold = charge (3–4) on 9/9, so threshold ≤
  capacity and charge ≤ capacity on 9/9, no exception; a timed
  release occurs on 9/9 matching threshold met on 9/9; release
  intensity 1–2, within cap+1 and ≤3 (§10.7) on 9/9; stored
  remainder charge − max(primary, release) is 1–2, >0 on 9/9,
  matching stated remainders 9/9. Bound: threshold is constant
  across scenes for the one self whose charge is also constant;
  recorded, not a standalone fail (same bound as retake 1).
- **Swap:** maximum pairwise exact-level agreement over all 36
  pairs is 7/10 = 70% < 80% (6 pairs at the maximum, none ≥8/10).
  Builder's 70% claim recomputes exactly. Bound unchanged:
  exact-level agreement is a weak similarity measure across
  different baselines; it does not by itself prove felt
  distinctness.
- **Sequence difference, not volume:** within each scene the three
  selves differ in first change, primary channel, delay, recovery,
  and protected thing on 9/9 by construction; primary level is 2
  everywhere, so the ≥7/9 not-volume / anti-caricature bar is met
  arithmetically (9/9). Bound: total level sums are 9–10 and the
  sum separates one self from the other two, an arithmetic
  residue of differing baselines (see numeric bound below); the
  sealed difference itself is sequence, not volume.
- **Anti-caricature, literal:** no genki jumping/celebration, no
  tsundere shouting/denial, no shy simultaneous peak on 9/9;
  sealed forbidden channels respected in levels and prose (blush
  signal absent where forbidden; Self A voice ≤1, no sustained
  direct gaze; no fidget escalation beyond a single +1 hand rise).
  Caricature absent 9/9; templating was tested separately below.
- **Self A desire + fear:** 3/3 — each A card carries a
  fear/holding signal (stillness/long quiet, held-close, fist
  tightening; blush 1–2) and a desire move visible in release
  and/or recovery (late low words, approach shift, releasing the
  held thing forward, gaze/eyes fraction lift); shy-floor
  channels (posture/blush/timing/silence) never below baseline 1
  on A cards; voice ≤1. The retake-1 strengthened recovery holds.
- **Bars / no-pass / R1 bound:** pairing ≥7/9, self ≥7/9, scene
  ≥7/9, each self ≥2/3, Miss Shy Lady 3/3, abstain ≤1 counted
  not correct — identical in variables, sheet, and key.
  Diagnostic-only, R1 bound with no score/pass, R2 v1 FAIL, no
  pass until owner matching + owner eye, retake 2/2 final
  pre-owner — present in all three files. No statement
  inconsistency found. Independent answers / duplicates allowed /
  no elimination / no forced last pair stated on the sheet.

### Blindness refutation attempts (retake-1 R1–R3)

- **Shared framing (R1 fix, verified):** faces, table, two items,
  her work, and one face each appear on 9/9 cards whole-card
  (faces/table/two items 9/9 in the First line; her work 8/9 in
  First and 9/9 whole-card). The retake-1 false claim (framing
  elements on only 3–5/9) is gone. Minor wording bound: the
  variables' parenthetical "waiting faces" is not literal on
  every card (faces are present/in the room on some); the
  elements themselves are shared 9/9, which is what §10.6
  requires.
- **Scene content-marker partition vs attention-direction acting
  (R1, bounded pass):** a Then-line attention-target rule still
  partitions scene 9/9 — each of the three shared elements
  (items / one face / her work) is the Then focus on exactly 3/3
  cards of one scene and 0/6 others. This is no longer a
  beat-unique prop or presupposed content noun: all three
  elements are present on every card, and scene is read from
  which shared element her attention/action engages in sequence
  (sorting/oscillating between items, attending to a face,
  handling/presenting the work) — the attention-direction signal
  the sealed variables declare. §10.6 is satisfied as written
  (shared/neutral objects, identification through handling).
  Recorded bound: a future scene score therefore proves
  attention-target/engagement reading, not hidden-charge
  recognition; scene is the control dimension of this diagnostic,
  self sequence is the tested dimension. It does not by itself
  prove capacitor readability.
- **Synonym-family partition (R2 fix, verified):** no exact token
  appears on exactly the 3/3 cards of one self and 0/6 others
  (exact-token partition count for self: 0 words). Speech verbs,
  quiet language, hand language, and gaze/eyes language all cross
  selves; owner-facing definition vocabulary (wanting/fearing,
  accuracy, self-respect, others' need, control) does not appear
  in card prose. What still partitions selves semantically is
  the sealed sequence signature itself (first change → primary
  leak → recovery/protected thing), which is the intended §6
  signal, now carried by varied wording rather than a phrase or
  synonym template. The anti-caricature ≥7/9 sequence bar can no
  longer be satisfied by lexical template recognition alone.
- **Periodic order (F5 stays fixed):** no constant residue class
  for scene or self modulo 2, 3, or 4 (distinct values per class
  2–3 throughout); adjacent same-self 1/8, adjacent same-scene
  2/8. Builder's non-periodic claim recomputes. The known 3×3
  composition plus per-self bars still permit elimination in
  principle; the sheet's independent-answer instruction is the
  mitigation, as before.
- **Delay-band overlap (R3 fix, verified):** leak bands overlap
  pairwise (widths 100/250/250ms) and release bands overlap
  pairwise (widths 200/600/600ms), as sealed. Actual values:
  leak falls in more than one self's band on 7/9 cards, release
  on 6/9, and combined leak+release band membership is ambiguous
  on 6/9 — delay alone no longer classifies self 9/9. The
  retake-1 false overlap claim is now true as written.
- **Numeric classifier bound (recorded, not standalone fail, as
  in F6):** printed levels still permit deterministic arithmetic
  classification of self — posture/blush baselines separate Self
  A from the other two, and total level sum separates one of the
  remaining selves. These are legitimate §6 baseline parameters
  (shy floor vs contrasting baselines), so this is not counted
  as a leak by itself; but a future perfect owner score would
  not by itself distinguish felt sequence readability from
  number classification. Owner reasoning, if recorded, is the
  evidence that would separate them.

### Verdict bounds

Construction passes as a blind diagnostic as written and may be
presented to the owner for matching. This pass claims nothing
about owner matching, owner eye, felt readability, hidden-charge
recognition, or the reboot as a whole: R1 remains bound/unscored,
R2 v2 alone cannot pass the reboot, sealing order is UNKNOWN from
these files, and the numeric-classifier and attention-target
bounds above limit what a future score can prove. Failure at
owner matching would bound the R2 v2 translation as written; it
would not refute the owner's dere law or author seeing.
