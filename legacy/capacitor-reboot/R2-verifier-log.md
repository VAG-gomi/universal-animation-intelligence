# R2 Dere/Self Swap — Independent Verifier Log

Verdict: **FAIL — do not present to owner as-is.** Fixable within
retake 2/2 (retake 1/2 already used pre-owner for the swap fix).
This is a diagnostic only; no pass is claimed or implied by this log.
R1 remains bound with no score/pass (owner B1=C4 only, matching
incomplete), so R2 cannot pass the reboot by itself regardless of
owner matching outcome.

Scope read: `R0-CALIBRATION.md` (esp. §6, §10), `R2-SEALED-VARIABLES.md`,
`R2-OWNER-MATCHING-SHEET.md`, `R2-SEALED-KEY.md`. The sealed key was
used only for consistency counts; no card-to-answer mapping is quoted
or revealed anywhere in this log.

Method: every check below was recomputed from the sealed levels and
per-self baselines, with refutation attempted before any PASS was
recorded. Channel order: gaze, hand, breath, voice, posture, blush,
sweat, timing, silence, object. Levels absolute 0–5 (R0 §10.1).
Baselines: A = 1 1 0 0 1 1 0 1 1 0; B = 2 1 0 1 2 0 0 0 0 1;
C = 2 1 0 1 2 0 0 0 0 0.

## Check 1 — Leak discipline / budget (R0 §10.3): PASS 6/6, with law violations adjacent (F1, F2)

Recomputed per sealed card (primary level vs cap; secondary rises
above that self's baseline; remainder = charge − max(primary,
release) per §10.10):

| Card | Charge | Cap | Primary (level) | Secondary rises | Sum / count | Remainder |
|---|---|---|---|---|---|---|
| A×P | 4 | 2 | hand (2) | gaze+1, voice+1 (release) | 2 / 2 | 2 |
| A×Q | 4 | 2 | silence (2) | hand+1, blush+1 | 2 / 2 | 2 |
| B×P | 3 | 2 | object (2) | silence+1 | 1 / 1 | 1 |
| B×Q | 3 | 2 | hand (2) | gaze+1 | 1 / 1 | 1 |
| C×P | 3 | 2 | voice (2) | gaze+1 | 1 / 1 | 1 |
| C×Q | 4 | 2 | voice (2) | hand+1, breath+1 | 2 / 2 | 2 |

- Primary ≤ cap on all 6. High-charge cards (charge ≥4: A×P, A×Q,
  C×Q) all have cap 2 ≤ 2 per §10.3. ✓
- Secondary rise sum ≤2 and ≤2 secondary channels on all 6,
  release channel counted in budget per §10.10. ✓
- Remainder >0 on all 6. ✓ Release intensity ≤ cap+1 and ≤3 on
  every card with a release. ✓ Sub-channel rule (only one of
  blush/sweat, breath/voice, timing/silence above baseline+1)
  holds on all 6. ✓ No channel falls below its self baseline. ✓
- Refutation bound (not a law violation): every primary rise is
  only +1 above baseline, identical in size to every secondary
  rise, and on B×Q and C×P a secondary channel (gaze 3) sits
  higher in absolute level than the primary (2). The primary is
  therefore identifiable only by channel choice, not magnitude.
  Legal under §10.3 as written; owner readability is exactly what
  matching must prove, and a matching failure here would be
  ambiguous between "owner can't read it" and "primary not
  distinguishable by design."

Adjacent capacitor-law violations found while checking (these are
not §10.3 budget failures, but they break R0 §10.7/§2):

- **F1 (major): threshold > capacity on A×P.** Sealed capacity
  (public praise) 2, threshold 3. R0 §10.7: "threshold ≤ capacity;
  capacity operates as ceiling on threshold." Direct contradiction
  inside the sealed variables.
- **F2 (major): threshold met, no release, on A×Q.** Charge 4 =
  threshold 4, but release form is `small_leak_only` and the owner
  card states no sentence yet. R0 §2: when accumulated charge ≥
  threshold, a release must occur; withholding past threshold is
  as false as overexpressing. The sealed `release_delay3200` also
  has no release event to attach to, so the card's second timing
  point is unexplained. (B×P/B×Q releasing below threshold is not
  counted as a violation: voluntary ordinary action is in B's
  repertoire. C×Q charge 4 > capacity 3 with release occurring is
  likewise not counted; only F1's threshold-above-capacity breaks
  a stated inequality.)

## Check 2 — Swap similarity <80%: PASS (max 70%)

Metric: exact channel-level equality over 10 channels — confirmed
as the builder's metric by the retake note (pre-retake B×P vs C×P
recomputes to exactly 8/10 = 80%, matching the recorded reason for
retake 1). All 15 pairs recomputed; max is 70% (B×Q–C×P and
C×P–C×Q, 7/10 each), next 60% (four pairs). No pair reaches 80%. ✓

Refutation bound: under a within-1-level similarity metric most
pairs would score 90–100%, because all cards live in the 0–3 band
with cap 2. That metric is not the governing one and is not used
to fail the check, but it names the real risk the owner test
carries: cards are distinct in exact levels while being close in
overall shape (R0 §5.4 blank-restraint risk). The <80% pass is
therefore a pass of the stated bar, not proof of readability.

## Check 3 — Parameter difference ≥4/6, not volume alone: PASS 6/6

Same-scene comparison (primary leak / leak delay / release delay /
release form / capacity):

- Scene P: A = hand, 1100→2800ms, delayed_sentence, capacity 2;
  B = object, 300→1200ms, ordinary_action, capacity 4;
  C = voice, 600→1500ms, delayed_sentence, capacity 3.
- Scene Q: A = silence, 900→3200ms, small_leak_only, capacity 4;
  B = hand, 250→800ms, ordinary_action, capacity 4;
  C = voice, 700→2000ms, delayed_sentence, capacity 3.

Every card differs from both same-scene other selves in primary
leak and in both delays; capacity and release form also differ in
most pairings (A×P/C×P share release form but differ in primary,
delay, and capacity). Volume cannot be the differentiator: all six
cards have cap 2 and primary level 2, so there is no volume
difference to hide behind. 6/6 ≥ 4/6 bar. ✓ Design claim of 6/6
confirmed. Delay ordering also matches each self's sealed profile
(A long, B short, C medium) in both scenes.

## Check 4 — Caricature: PASS for B/C and A poses; one desire-visibility failure (F3)

- Self B: no jumping, no loud celebration, no genki cliché in the
  parameter set or either card; steadiness is expressed as fast
  helping action, object primary, practical words, cap 2. The
  tidying/fixing action repeats across both B cards — that is the
  sealed primary-leak preference, bounded at level 2, not a pose
  cliché. Not caricature.
- Self C: no shouting, no denial act, no tsundere cliché; precision
  is expressed as voice primary, medium composed delay, exact
  wording, cap 2 despite a ceiling of 3. Repeated exact-sentence
  release is the sealed repertoire. Not caricature.
- Self A cards: shoulders slightly in, gaze escape/down-side, fist
  at chin, hem clutch, blush at baseline or +1, long delay — shy
  floor preserved, never zero, no full hide, no simultaneous peak.
  Identity anchors present at paper level (posture 1, blush ≥1,
  timing 1 on both A cards; cardigan hem / fist-at-chin habits).
  M0 identity remains a separate gate; nothing here rescues or
  fails it beyond paper level.
- **F3 (major): desire not visible on A×Q.** R0 §5.7 and §3:
  desire and fear both present; fear-only is a mannequin. A×P
  shows desire weakly (the late soft sentence is an answer she
  chose to give). A×Q shows only withdrawal signals — gaze down,
  hem clutch, blush growth, long silence, no sentence — with no
  peek, reach, or answer within cap. The self description asserts
  desire+fear, but the card itself does not evidence desire.
  Note the budget bind: A×Q secondaries already sum to 2, so a
  desire leak cannot simply be added; a secondary must be swapped
  or the primary reassigned. That is a design fix, not a wording
  fix.

## Check 5 — Blindness leaks in owner sheet: FAIL (F4, F5, F6)

What is clean: no quoted dialogue content anywhere; format is
uniform (two bullets, one levels line, one answer line per card);
timing format uniform; presentation fixed and stated; no
capacitor/leak/dere vocabulary owner-facing; retake disclosure
reveals no answers.

- **F4 (major): ordering is perfectly periodic, not shuffled.**
  Scene alternates on all 5 adjacent steps (5/5) and the self
  sequence repeats with period 3 (3/3). A single confidently
  identified card plus this structure determines every other
  card's scene and self. The owner is told each pair is used
  exactly once, which makes structure-hunting legitimate play;
  a diagnostic whose answer grid is a deterministic cycle cannot
  distinguish reading the acting from reading the pattern.
- **F5 (major): keyword echo between self descriptions and cards.**
  The sheet defines each self in phrases the cards then repeat
  near-verbatim: "exact … sentence" appears in Self C's definition
  and on both C cards; "practical words" in Self B's definition
  and on both B cards; "blush grows" / "soft sentence" / long
  pause in Self A's definition and on the A cards. Matching can
  therefore succeed by lexical label-matching without the owner
  reading any capacitor parameter (delay, primary channel,
  release form). A ≥5/6 result under this wording would prove
  label recognition, not the dere law. Self definitions are
  necessary; verbatim phrase reuse on the cards is not.
- **F6 (moderate): scene- and self-identifying wording beyond
  acting signal.** (a) One card's "move attention elsewhere" with
  gaze "across the room" presupposes a watching group — scene
  facts stated in prose, not shown through the body. (b) Another
  card's "start putting it right" presupposes a mistake in shared
  work — again scene semantics, not acting. The B cards' scenes
  are thus given away by action description while other cards
  carry no equivalent scene cue, an uneven leak. (c) "Cardigan
  hem" names Miss Shy Lady's identity garment on one card; no
  other card mentions clothing, so garment alone identifies the
  self beyond behaviour. R0 §10.6 bound (no beat-unique props or
  detail identifying the beat without acting) is breached in
  spirit by (a) and (b), and identity clothing should either
  appear neutrally on all cards or on none.
- Bound (not counted as leak): baseline signatures make Self A
  separable from B/C by posture/blush/timing levels alone. That
  is partly the intended identity gate, but it means self-matching
  success for A may evidence baseline recognition rather than
  scene-response parameters; scene pairing within A is the real
  test there. B vs C baselines differ only in object, so B/C
  separation genuinely rides on primary channel and delay.

## Check 6 — Sheet vs sealed variables vs key consistency: PASS (consistent)

- All 6 owner-sheet cards' levels and both timing values match the
  sealed variables for the pair the key assigns them to: 6/6 exact,
  verified programmatically. Key contains 6 unique scene+self
  pairs, each used once, as the sheet promises.
- Sealed-variables SHA-256 printed on the owner sheet
  (`b8072653…c7d1`) matches the actual file hash. ✓
- No mapping is reported here, per sealing.

## Check 7 — Bars, diagnostic status, R1 bound: PASS

- Owner sheet and sealed variables both state: diagnostic only, no
  pass claimed, R1 bound with no score (B1=C4 only, incomplete),
  R2 cannot pass the reboot alone, retake 1/2 used, bar ≥5/6 with
  abstain ≤1 counted not correct, corrections after scoring are
  law amendments only, retest uses new scenes. Caricature fails
  even if matching succeeds; identity is a separate gate with no
  rescue. All consistent with R0 §6/§10 and the owner laws
  (metric capacitor small leak; self/dere changes parameters, not
  caricature; M0 identity separate). No pass claim found anywhere
  in the three R2 files.

## Findings summary

- F1 (major): A×P threshold 3 > capacity 2 — violates R0 §10.7.
- F2 (major): A×Q charge = threshold with `small_leak_only`, no
  release — violates R0 §2 threshold rule; release delay orphaned.
- F3 (major): A×Q card evidences fear only; desire leak absent
  (R0 §5.7), and budget leaves no room to add one without redesign.
- F4 (major): card ordering perfectly periodic (scene 5/5
  alternation, self period-3) — shuffle failure, structure alone
  can determine all answers from one card.
- F5 (major): self-definition phrases repeated near-verbatim on
  cards — matching can succeed by keyword, not parameter reading.
- F6 (moderate): scene-identifying prose on the B cards and
  identity-garment mention on one A card — leaks beyond acting
  signal, unevenly distributed.

Passing, recomputed: §10.3 leak budget 6/6; swap max 70% < 80%;
parameter difference 6/6 not volume; B/C non-caricature and A
shy-floor preserved; sheet/sealed/key consistent 6/6 with hash
match; diagnostic bars and R1 bound correctly stated, no pass claim.

## Required before owner matching (retake 2/2, pre-owner)

1. Fix F1/F2 inside sealed variables (threshold ≤ capacity
   everywhere; threshold-met cards release, or charge/threshold
   resealed so the rule holds honestly).
2. Redesign A×Q within budget so desire leaks visibly (swap a
   secondary or reassign primary; re-verify budget and swap).
3. Reshuffle to a non-periodic order; re-seal key.
4. De-echo card wording from self definitions; remove
   scene-presupposing prose and the lone garment mention, or
   neutralise them across all cards.
5. Re-hash sealed variables, update sheet hash, independent
   re-verify. Any change after owner scoring would instead be a
   law amendment with new scenes, per the stated bars.

Until then: **FAIL, bounded to R2 card/sheet construction.** The
capacitor budget, swap, and parameter-difference design underneath
are sound as recomputed; the failure is in law consistency of two
sealed cards, one card's desire evidence, and blindness of the
owner sheet — not in the owner's seeing and not a verdict on the
capacitor organ itself.

---

## Recheck — retake 2/2 final (independent verifier)

Verdict: **PASS bounded — construction ready for owner matching.**
Bounded exactly: this passes R2 card/sheet construction only. R2 is
diagnostic only; **no pass until owner matching** (≥5/6 pairing,
abstain ≤1 not correct) plus owner eye on caricature/identity.
**R1 remains bound with no score/pass** (B1=C4 only, matching
incomplete), so R2 cannot pass the reboot by itself regardless of
owner outcome. Retake 2/2 is now spent; any post-scoring correction
is a law amendment with new scenes, per stated bars. Sealed key used
for counts only; no card-to-answer mapping quoted or revealed here.

Method: all figures recomputed from sealed levels/baselines and
sheet text, refutation attempted before each PASS. Channel order
gaze, hand, breath, voice, posture, blush, sweat, timing, silence,
object; baselines A = 1 1 0 0 1 1 0 1 1 0, B = 2 1 0 1 2 0 0 0 0 1,
C = 2 1 0 1 2 0 0 0 0 0.

### F1 — A×P threshold > capacity: FIXED, with named bound

A×P now capacity 3, threshold 3: threshold ≤ capacity holds (R0
§10.7), as it now does on all 6 cards. Bound recorded, not a fail:
the Self A profile line still reads "public praise 2" without the
loud/small-group qualifier the per-card note relies on (R0 §6
INFERRED value was for *loud* public praise; Scene P is small-group
thanks, so capacity 3 is textually grounded, and capacity values
are INFERRED, owner to rule). The inequality F1 named is gone; the
profile wording should be aligned by owner ruling/law amendment,
not silently. Owner sheet carries no capacity number, so matching
is not contaminated by the wording lag.

### F2 — A×Q threshold met, no release: FIXED

A×Q redesigned: charge 4, capacity 4, threshold 4, cap 2, primary
silence (level 2), release `delayed_sentence` at release_delay
3200ms, levels 1 1 0 1 1 2 0 1 2 0. Charge = threshold and a
release now occurs (R0 §2); release delay is no longer orphaned.
Release intensity (voice 1) ≤ cap+1 and ≤3; remainder
4 − max(2,1) = 2 > 0.

### F3 — A×Q desire not visible: FIXED within budget

The redesign swaps the old hand secondary for voice+1 (release):
secondaries blush+1 and voice+1, sum 2, two channels — budget
intact. The card now evidences desire as an answer chosen late
(silence holds, words arrive at the end, quiet) alongside fear
(gaze low-side, shoulders in, blush one clear step, shy floor
never zero). That is the R0 §5.7 peek/reach/answer leak within
cap, not fear-only. Both A cards now show desire+fear.

### F4 — Periodic ordering: FIXED

Recomputed from the re-sealed key, counts only: scene alternation
3/5 adjacent steps (was 5/5); self period-3 matches 0/3 (was 3/3);
no period 1–5 reproduces either sequence. One identified card no
longer determines the grid by cycle. (Each pair used once remains
stated to the owner, as before; that is the declared game, not a
leak.)

### F5 — Keyword echo profiles↔cards: FIXED

Profiles rewritten in parameter language (delay length, escape
channel, ceiling, attention direction). Prior echo phrases are
absent from the sheet: no "exact … sentence", no "practical
words", no "blush grows", no "soft sentence" (grep-verified; the
sole "exact" is "exactly once" in the answering instructions).
Card prose now shows behaviour (measured/carefully placed words,
straightening, reaching in, late quiet words) whose resemblance
to a profile is the intended parameter signal — primary channel,
delay, release form — not verbatim label-matching. A ≥5/6 result
would now evidence parameter reading, within the bounds below.

### F6 — Scene-presupposing prose / identity garment: FIXED

"Move attention elsewhere / across the room" and "start putting
it right" are gone; no card presupposes a watching group or a
mistake in shared work. Object handling is neutral ("things in
front of her", hands reach in) per R0 §10.6. "Cardigan hem" is
gone; no clothing is mentioned on any card (grep-verified).
Remaining A-card habits (shoulders in, fist near chin, guarding
hands) are behaviour/baseline, present as shy floor, not a
garment identifier. Format uniform: two bullets, one levels line,
one answer line per card; no dialogue content; no
capacitor/leak/dere vocabulary owner-facing.

### Recomputed gates

- **Leak budget (R0 §10.3): PASS 6/6.** Every primary level 2 ≤
  cap 2; high-charge cards (charge ≥4) all cap 2; secondary rise
  sums 2/2/1/1/1/2 with ≤2 secondary channels, release channel
  counted (§10.10); remainders 2/2/1/1/1/2, all >0; sub-channel
  rule holds; no channel below its self baseline.
- **Swap similarity: PASS, max 70% < 80%.** Exact channel-level
  equality over 10 channels, all 15 pairs recomputed: max 7/10
  (two pairs), distribution 7,7,6,6,6,6,5,5,4,4,4,4,3,3,2; zero
  pairs ≥80%. The A×Q redesign did not raise the max. Prior bound
  stands: exact-level distinctness inside a shared 0–3 band is a
  pass of the stated bar, not proof of readability — owner
  matching is that proof.
- **Parameter difference: PASS 6/6 ≥ 4/6, not volume.** Same-scene
  primaries are all distinct in both scenes (P: hand/object/voice;
  Q: silence/hand/voice) and both delays differ in every
  same-scene pairing; capacity/release form differ in most. All
  caps and primary levels are 2, so volume cannot be the
  differentiator.
- **Caricature: PASS.** B: straightening/reaching, brief words,
  no jumping/loud/genki cliché. C: measured, carefully placed
  words, no shouting/denial cliché, cap 2 under a ceiling of 3.
  A: shy floor preserved on both cards, desire+fear both present,
  no simultaneous peak. Identity remains a separate gate, no
  rescue either way.
- **Consistency: PASS (counts only).** Key holds 6 unique
  scene+self pairs (scenes 3/3, selves 2/2/2). Sheet levels match
  the sealed variables for the key-assigned pair on 6/6 cards,
  timings 6/6 exact, all six level-sets and timing pairs unique.
  Sealed-variables SHA-256 printed on the sheet
  (`8fbf2930…bf2c`) matches the actual file hash.
- **Bars / diagnostic / R1 bound: PASS.** Sheet, sealed variables,
  and key all state diagnostic only, no pass claimed, R1 bound
  with no score (B1=C4 only), R2 cannot pass the reboot alone,
  retake 2/2 final, ≥5/6 with abstain ≤1 not correct, caricature
  fails even if matching succeeds, identity separate, post-scoring
  corrections are law amendments with new scenes. No pass claim
  found in any R2 file.

### Residual bounds (recorded, none counted as fail)

1. F1 profile-wording lag above (capacity qualifier), owner to
   rule; does not touch the owner sheet.
2. Primary rises are +1 above baseline, same size as secondaries,
   and on two cards a secondary sits higher absolutely than the
   primary — legal under §10.3; readability is what matching
   must prove, and a matching failure stays ambiguous between
   owner reading and primary distinguishability by design.
3. Baseline signatures still separate Self A from B/C by
   posture/blush/timing alone (partly the intended identity
   gate); scene pairing within A is the real test there. B vs C
   separation genuinely rides on primary channel and delay.
4. The sheet's answer-format example, read under the "no answers"
   title, could be treated as eliminating one pair for one card.
   Minor (one of six options on one card); format examples are
   conventional, and drawing attention to it would leak more than
   it saves. Recorded for future sheets: use a non-pair example
   format (e.g. `D1=?/?` only).

**Final: PASS bounded to R2 construction at retake cap.**
F1–F6 fixed as recomputed; budget 6/6; swap max 70% < 80%;
parameter difference 6/6 not volume; no caricature; blindness
leaks closed; sheet↔variables↔key consistent 6/6 with hash match.
Next step is owner matching only. No diagnostic pass, no reboot
pass, and no R1 score follows from this log.
