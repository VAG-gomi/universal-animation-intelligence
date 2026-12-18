# R0 Capacitor Calibration — Independent Verifier Log

Verdict: **FAIL (bounded, fixable on paper; no owner-gate pass recommended
until the must-fix amendments below are made).** Retake max 2/stage.
Scope verified: R0 paper calibration only. R0 file not edited by verifier.
This verdict bounds the calibration as written; it does not bound the
owner's author seeing, the capacitor idea, M0, or S1's diagnostic value.

## What passed refutation (verified, not assumed)

- **Baseline is grounded, not invented neutral.** §3 anchors A1/A3/A4/A5/
  A6/A7/A8/A9/A10/A11, fist-chin + hair-tuck, hem-smoothing, shy floor
  never zero, desire+fear both present — cross-checked against
  `uai-memory-vn/MEMORY-BIBLE.md` (§1 anchors, §4 habits, §10 resting
  level, §8 forbidden defaults). Match. One tension noted, not a fail:
  M0 A1 says "heavy pink blush" as anchor form while §10 resting level
  and R0 baseline say faint hatch; R0 uses the resting level, which is
  the correct choice for a baseline, but the heavy-vs-faint distinction
  should be stated so a card author does not read A1 as baseline=max.
- **Worked examples present and faithful to the summaries.** Father:
  fear, sweat, hesitation/pacing, hand over chest, whispered prayer,
  bowed release. Mother: warm smile, distant shadowed eyes, apron
  clench, practiced softness. BONK: epic vortex/fleet imagination cut
  by an ordinary can in a sunny park. Ice creams: four counted, truth
  deduced, father wobbles/hesitates/sweats, answer postponed. No
  example contradicts its summary; story treated as calibration, not
  product (§4 header).
- **Forbidden overexpression** is explicit (§5, ten patterns), including
  simultaneous peak, after-the-fact charge, universal quiet, blank
  restraint, presentation smuggling, baseline erasure, fear-only/
  desire-only, caricature, strawman comparator, identity rescue.
- **Dere/self as parameters, not caricature** (§6): difference must
  appear in capacity/leak/delay/threshold/release, not volume alone;
  cliché poses fail even if matched; Miss Shy Lady's parameter values
  are labelled INFERRED, owner to rule, not canon. Threshold-lowering
  by Shariya is likewise labelled INFERRED in §2.
- **S1 disposition correct.** §7: superseded diagnostic, not a pass,
  not scored under reboot rules, beats/cards burned, R1 uses 6 new
  beats, sealed files archived. Hashes re-verified against files in
  `uai-soul-animation/`: predictions v3 `ccaf53a5…9251d`, key v3
  `ce63fb7e…b917`, owner sheet v3 `d125d3be…43b08` — all match.
  Swap max 40.0% matches `S1-verifier-log.md` recomputation.
- **No scope creep in claims.** Header and §8: no drawing, scene, VN,
  Space edit, ML, pro-animation, first-organ, or SOUL.md edit; R1–R3
  explicitly not authorised by R0; silence is not a pass (§9).
- **Two-sided restraint stated** (§1): quiet-unreadable fails,
  readable-overexpressed fails; "capacitor" is not an excuse for
  doing almost nothing. §5 #3/#4 repeat both sides as fail patterns.

## Why it still fails: the checks as written can be gamed

The calibration's *intent* survives refutation; its *operational
checks* do not yet. Each finding below is a concrete card that passes
§2/§8 numeric checks while violating the capacitor law, or an internal
contradiction two honest authors could resolve oppositely.

### F1 — Scale contradiction: is `expression_cap` absolute or above baseline?
§2 preamble: "A level is always measured above the character's
baseline." §3 example: blush baseline is "level 1 in absolute terms";
cap 2 "means blush grows one clear step" — i.e. cap is absolute.
`secondary_cap` is explicitly baseline+1 (a delta). `charge`,
`capacity`, `threshold` are absolute internal levels, and stored
remainder subtracts expressed intensity from charge. So the preamble
is false for most variables, and an author can claim cap 2 = baseline+2
on one card and absolute 2 on another; both readings cite R0. Leak
discipline 6/6 (§8) is not checkable until one convention is fixed
per variable.

### F2 — No per-channel level anchors, no numeric baseline per channel
Nothing defines what gaze 1 vs 2 vs 3, hand 2, breath_voice 3, or
timing_silence 2 observably are, nor each channel's baseline level
(only blush baseline=1 is given). "Secondary ≤ baseline+1" therefore
has no checkable referent for six of seven channels. Who scores leak
discipline in R1, against what rubric, is unstated — as written it is
author self-scoring, the exact false-confidence shape §5 #2 forbids
for charge.

### F3 — Aggregate loophole: S1 disease passes the numeric checks
Construct: charge 5, capacity 5, threshold 5, expression_cap 4
(cap < charge ✓), primary `blush_sweat` at 4 (blush near-max **and**
sweat — one "channel" containing two signals), every secondary at
baseline+1 (gaze escape, clutch, hunch, rushed voice, long silence,
hem-grip), stored remainder 5−4=1 > 0 ✓, release `bounded_outburst`.
Every §2 derived check passes; the card is the simultaneous peak §5 #1
calls fail-on-sight. §2 and §5 contradict each other: there is no
aggregate expression budget, no absolute cap ceiling for high-charge
beats (cap 4 of 5 counts as "capacitor"), and compound channels
(`blush_sweat`, `breath_voice`, `timing_silence`) let two signals peak
inside one primary. A verifier's taste is the only guard, which is
what operational definitions were supposed to replace.

### F4 — Sealing order does not constrain authoring
§1 seals variables "before owner matching or drawing, never declared
after seeing the result." It does not seal them **before cards are
authored**. Author writes an expressive card first, then chooses
charge/cap/threshold to describe it, seals, and matching passes —
capacitor never constrained anything. No sealing mechanism is named
(hash, verifier-held key, timestamp) unlike S1's practice. Combined
with F3, restraint is unfalsifiable as specified, despite §5 #2
correctly naming that failure mode.

### F5 — Charge magnitude is unverifiable; matching ≠ charge recognition
§2 defines charge recognition as "owner identifies the beat/hidden
charge." Identifying which beat a card belongs to does not verify
charge was 5 rather than 3; charge is author-asserted. A mundane beat
sealed at charge 5 / cap 1 passes "high-charge/low-expression" on
assertion alone. R1's ≥2/3 high-charge recognition bar (§8) inherits
the conflation. Beat descriptions given to the owner (do they state
emotional intensity? who wrote them?) are unspecified.

### F6 — Object/context leak can carry readability without acting
§4.4 endorses `object_interaction` where truth leaks through a counted
object, not the character's expression; §5 #5 forbids presentation
smuggling but no rule limits beat-identifying props, dialogue content,
or object detail on R1 cards. Quiet card + unique prop = matching
passes, restraint passes, acting untested. This is the S1 semantic-leak
lesson (S1 verifier F3: paraphrase matching) re-entering through the
object channel; R0 does not carry that lesson forward. Foil
construction for R1's 2 foils is likewise unspecified.

### F7 — `delay_ms`, `threshold`, `capacity`, `release_form` under-defined
- `delay_ms` is one variable defined as two times (to leak onset, and
  separately to release) with no format; examples give "whole waiting
  duration," "continuous," "the whole epic," "years" — none in ms, and
  a static state card cannot show delay unless timing text is allowed,
  which reopens F6. Delay 0 is allowed when threshold already exceeded,
  but initial stored charge at stimulus is never defined.
- `capacity` (hold limit) vs `threshold` (release-unavoidable level,
  "normally ≤ capacity"): if threshold < capacity, capacity never
  operates; if equal, it is a duplicate. No accumulation rule connects
  per-beat charge, "accumulated charge," delay growth, and stored
  remainder carried between beats (reset? carried? §2 says capacity is
  never reset per beat but is silent on stored charge). Threshold can
  be sealed above charge to justify no release or below to justify
  release — both always satisfiable (see F4).
- `release_form`: does `expression_cap` ("maximum at any moment")
  bind during release? If yes, `bounded_outburst` is indistinguishable
  from a leak; if no, release is an uncapped-expression exemption with
  no stated bound, and §4.4's release-that-is-further-delay evades the
  threshold-must-release rule entirely.
- §4.3's "inside imagination, cap is off" is an unbounded exception:
  any overexpression can be relabelled the imagined layer. No rule
  requires marking layer, proportion, or return-to-reality cap on a card.

### F8 — Worked examples excuse the layering they should discipline
Father (§4.1) shows hand + sweat + pacing + whispered prayer + audible
heart; mother (§4.2) shows smile + distant gaze + apron clench + hair
brush + whisper, with charge/cap left as ranges (4–5, 1–2) and primary
unresolved ("hand — or gaze"). The text honestly notes a card must
choose and cap the rest, but no example actually demonstrates a fully
sealed, disciplined assignment — so the calibration contains zero
positive instances of its own check passing. §4.2's "smile is baseline
mask" also needs a bound: baseline-as-mask could justify any fixed
expression as "baseline," erasing the leak contrast (cf. §5 #6).

### F9 — Minor: bundling and unlabelled inference
- §8 pre-writes R1–R3 bars and §9's gate asks to "seal R1 beats under
  it": an owner pass on calibration silently also passes R1–R3 design
  and bars, which were never separately ruled. State whether the gate
  covers §8 or only §§1–7.
- §2's capacity row states Miss Shy Lady's high/low capacity as fact;
  the INFERRED label appears only in §6. Label at first use.
- §6 capacity high (4) for being-seen **with Shariya** vs threshold
  **lowered** by Shariya's praise/belief: both can hold (different
  charge kinds), but R0 does not say so; as written they pull opposite
  ways on the same witness.
- Authority order inserts M0 bible second (avatar > M0 > blueprint >
  SOUL subset); recorded animation authority order did not list M0.
  Plausible, but it is a new ordering presented as "unchanged" —
  owner to confirm, not assumed.

## Must-fix amendments before owner gate (paper only, retake 1)

1. Fix one scale convention per variable (absolute vs baseline-delta);
   correct §2 preamble; define stored remainder in those units.
2. Per-channel baseline levels + observable anchors for levels 0–5
   (or a coarser anchored scale), and name who scores leak discipline
   against them (not the card author alone).
3. Close the aggregate loophole: absolute cap ceiling for high-charge
   beats, an aggregate/secondary-sum budget or a ban on all secondaries
   rising together, and split or sub-cap compound channels so blush
   and sweat cannot both peak as one primary.
4. Seal variables before card authoring, by a named mechanism
   (hash + verifier-held key, as S1 did); state sealing order in §1.
5. Separate beat identification from charge verification: define what
   the owner is shown about beats/intensity and what would refute a
   sealed charge value.
6. Bound object/prop/dialogue information on cards (F6) and specify
   foil construction; carry the S1 semantic-leak lesson into §5.
7. Define delay format and card observability, accumulation/carry-over
   of stored charge, capacity-vs-threshold precedence, release bound
   vs cap, and the imagination-layer marking rule — or explicitly
   defer each to the R1 manifest as a named open item the owner gate
   does not pass.
8. Give at least one fully sealed worked example (single values, one
   primary, secondaries levelled) demonstrating the check passing.
9. Unbundle §8 from the §9 gate question; label §2 capacity inference
   at first use; reconcile Shariya capacity/threshold directions;
   confirm authority order with owner.

## Bounded statement

FAIL is bounded to R0's operational checkability. The diagnosis
(overexpression, missing capacitor), baseline grounding, example
faithfulness, dere-as-parameters, S1 disposition, two-sided law, and
no-claim scope all pass. With amendments 1–9 the same calibration
could pass without changing its seeing; without them, R1 could pass
its bars while reproducing the S1 disease or quiet prop-matching,
and neither outcome would refute anything.

---

## Recheck — Retake 1 (§10 amendments), independent verifier

Verdict: **FAIL (bounded, paper-fixable; retake 2 of 2 remains).**
No owner-gate pass recommended yet. R0 file not edited by verifier
(sha256 `b067d466…833cb0` before and after this recheck).
Scope: §10 amendments against prior findings F1–F9 only. This bounds
the calibration's checkability as written; it does not bound the
owner's seeing, the capacitor idea, M0, or S1's diagnostic value.
Method: each F re-tested by constructing gaming cards that satisfy
§10's stated checks while violating the capacitor law, per the
refutation-before-PASS rule. Several original gaming cards now fail;
the ones below still pass or expose a contradiction.

### Per-finding closure

- **F1 scale — CLOSED.** §10.1: all levels absolute 0–5, baseline a
  named absolute level, `secondary_cap` = baseline+1 absolute,
  `expression_cap` absolute, stored remainder in the same units,
  §2 preamble withdrawn. No second reading survives.
- **F2 baselines/anchors/scorer — PARTIALLY CLOSED, residual.**
  §10.2 gives numeric baselines and names the independent verifier as
  leak-discipline scorer (not the author). But anchors are generic
  (2 = "one clear step", 3 = "strong", 4 = "peak") with examples only
  for blush/gaze/hand; posture, object, breath, voice, timing, and
  silence have no observable per-channel anchors, so two verifiers can
  still score the same card differently with both citing §10.2.
  Split-channel baselines are also incomplete: `timing_silence` has
  baseline 1, but timing and silence are scored separately — baseline
  for each split half is unstated (likewise the §10.8 example still
  reports unsplit `timing_silence 1` and omits the object level).
- **F3 aggregate loophole — ORIGINAL CARD NOW FAILS, NEW HOLE OPEN.**
  Charge ≥4 ⇒ cap ≤2, secondary-rise sum ≤2, at most two secondaries
  rise, sub-channel rule: the F3 charge-5/cap-4 simultaneous peak is
  now impossible. But see gaming card G1: the release channel is
  exempt from the secondary budget in practice (the §10.8 example
  itself depends on that exemption), reopening multi-channel
  elevation through the release.
- **F4 sealing order — CLOSED.** §10.4 seals variables by SHA-256 +
  verifier-held key before cards are authored; author receives sealed
  variables; fitting variables to a finished card is process fail.
  (Who seals, and reveal timing, are R1-manifest details; the
  constraint order itself is now correct.)
- **F5 charge verification — PARTIALLY CLOSED, bounded residual.**
  §10.5 separates beat identification from charge: pre-registered
  beat facts without author intensity adjectives, owner ranks felt
  hidden pressure, sealed order must agree on the high-charge set
  ≥2/3. This refutes a mundane beat sealed as high-charge. Residual:
  it verifies ordinal set membership, not magnitude — sealing all
  high beats at 5,5,5 makes any owner ranking "agree" (tie handling
  unstated), so charge 5 vs 4 remains author-asserted within the
  high set. Bounded, not fatal alone; magnitude is partly inherent
  to a subjective quantity, but the bound should be named.
- **F6 prop/dialogue leak — CLOSED for R0, one R1 residual.**
  §10.6 bans beat-unique props, dialogue content, captions, and
  identifying object detail; object leak is handling of a
  shared/neutral object; foil construction is sealed. Residual for
  the separately-confirmed R1 manifest: §10.6 permits *competent
  dramatic* foils, but all true R1 cards are restrained, so a
  dramatic foil is eliminable by style alone, inflating matching.
  Restrained foils only, or a stated reason, should be fixed there.
- **F7 mechanics — PARTIALLY CLOSED, residuals.** Closed: split
  numeric `leak_delay_ms`/`release_delay_ms` in uniform format,
  carry-over with cap and decay, threshold ≤ capacity with capacity
  as ceiling, release bound cap+1 and never above 3, delayed-sentence
  must spend ≥1, imagination layer must be marked with proportion
  and return cap. Residuals: (a) remainder arithmetic after release
  is undefined when the release channel is the primary channel
  (charge − primary − spend double-counts; §10.8's numbers work only
  because release voice ≠ primary hand); (b) carried remainder is
  "capped at 5" and also ceilinged by capacity — which binds is
  unstated; (c) imagination proportion has no maximum and §4.3's
  "cap is off" inside imagination is not explicitly withdrawn, so
  G3 below is ambiguous between two honest authors; (d) initial
  stored charge on the first beat is unstated (presumably 0).
- **F8 sealed worked example — PRESENT BUT FAILS ITS OWN BUDGET.**
  §10.8 gives single sealed values, one primary, levelled
  secondaries, baseline-mask bound. However its check line claims
  "total secondary rise = 2" counting gaze +1 and blush +1, while
  voice rises 0→1 at release — a third secondary channel rising,
  total rise 3, exceeding §10.3's sum ≤2 and two-channel limit —
  unless the release channel is exempt from the budget, which §10.3
  never states. Either the example fails §10.3, or the exemption
  exists and G1 exploits it. Object level omitted; `timing_silence`
  unsplit (see F2).
- **F9 unbundling — CLOSED.** §10.9 limits the owner gate to §§1–7 +
  §10, makes §8 R1–R3 a separately-confirmed proposal, labels §2
  capacity values INFERRED, reconciles Shariya capacity/threshold as
  different charge kinds, and presents the M0 authority insertion as
  proposed, not unchanged. Owner confirmation of that ordering is
  still owed, but it is no longer silently assumed.

### Gaming cards tried on retake 1

- **G1 release-channel stacking (PASSES under the §10.8 reading).**
  Charge 4, cap 2, primary hand 2; secondaries gaze 2 (+1), blush 2
  (+1), sum 2 ✓; release `delayed_sentence` on voice at intensity 3
  (= cap+1, ≤3 ✓) while hand/gaze/blush remain elevated. Four
  channels signal at once (2,2,2,3 against baselines 1,1,1,0) — the
  layered peak §5 #1 forbids — yet every stated check passes if, as
  §10.8 assumes, the release channel does not count in the secondary
  budget. Sequential variant: rotate secondaries across time slices
  (gaze+blush, then posture+object, then voice) — §10.3 does not
  state whether the budget is per-moment or per-card, so a card can
  accumulate many signalling channels while each slice passes.
- **G2 non-high uncapped primary (FAILS on refutation — good).**
  Charge 3, cap 5, primary gaze 5, secondaries at baseline: passes
  §10.3 (cap ceiling binds only charge ≥4) but stored remainder
  3−5 = −2 violates the positive-remainder check (§2, §10.8), so
  actual expression on a non-high beat is bounded by charge. Not a
  live hole provided remainder > 0 is enforced as a check, which
  retake 2 should state explicitly for all capacitor beats.
- **G3 imagined-layer majority (AMBIGUOUS).** Charge 5, cap 2,
  `layer: imagined` 90% of beat with gaze 5 / blush 4 / sweat 4 /
  posture 4 inside the imagined layer, return-to-reality cap 2
  honoured for the final 10%. §10.7 requires marking, proportion,
  and return cap — all satisfied; §4.3 says cap is off in
  imagination; §10.3 says the secondary budget binds "any beat".
  §10 supersedes conflicting text, but does not say whether the
  imagined slice is exempt from §10.3. Two honest authors resolve
  oppositely; the dramatic card may pass.
- **G4 charge-magnitude ties (PASSES, bounded).** Seal the three
  high-charge beats 5,5,5 regardless of felt difference; §10.5
  ranking agreement on the high set is automatic. Matching and
  restraint still tested; magnitude within the high set is not.

### Must-fix for retake 2 (paper only, small)

1. State whether the release channel counts in the §10.3 secondary
   budget; if exempt, bound the release moment instead (e.g. release
   channel = primary channel, or non-release channels return to
   baseline at release, or release intensity counts toward the sum).
   Fix §10.8's arithmetic to match, and state budget scope:
   per-moment and per-card.
2. Per-channel observable anchors for posture, object, breath, voice,
   timing, silence (or an explicitly coarser anchored scale), split
   baselines for timing vs silence, and a complete §10.8 level list
   (object included, timing/silence split).
3. Imagination layer: maximum proportion in a capacitor card (or
   exclusion from R1), and explicit statement whether §10.3 budget
   and expression_cap bind inside the imagined slice; withdraw or
   bound §4.3 "cap is off".
4. Remainder formula after release for both release-channel cases;
   carried-remainder cap = min(5, capacity) or as ruled; first-beat
   initial stored charge; remainder > 0 enforced on all capacitor
   beats (closes G2 by statement, not inference).
5. Name the F5 bound (ordinal high-set agreement, not magnitude) and
   tie handling; carry the dramatic-foil residual into the R1
   manifest as a named item (restrained foils or stated reason).

### Bounded statement

Retake 1 genuinely closes F1, F4, F6, F9 and the original F3 card;
F5 is bounded-partial. It fails because F2 anchors remain generic
for six split channels, F7 leaves the imagination exemption and
remainder arithmetic ambiguous, and F8's own example either violates
§10.3 or establishes a release-channel exemption that G1 uses to
rebuild multi-channel signalling inside the checks. All fixes are
paper-small and do not change the seeing. With must-fixes 1–5, the
same calibration could pass bounded; without fix 1 in particular,
R1 leak discipline 6/6 could be earned by cards the owner would
read as the S1 disease in a release costume.

---

## Final recheck — Retake 2 (§10.10), independent verifier

Verdict: **PASS (bounded).** R0 paper calibration may go to the owner
gate (§§1–7 + §10 only; §8 R1–R3 bars remain a separately-confirmed
proposal per §10.9). Retake 2/2 used; no further retake exists at
this stage. R0 file not edited by verifier (sha256 `4d824be6…bbc7`
before this recheck; unchanged by it). This pass bounds only the
calibration's operational checkability as written. It does not pass
R1 design/bars, any card, drawing, scene, VN, ML, pro-animation, or
first-organ claim, and it does not pre-judge the owner's gate ruling
— silence is still not a pass (§9).

Method: §10.10 tested against recheck must-fixes 1–5 by replaying
the prior gaming cards and constructing new ones; budget/remainder
arithmetic recomputed mechanically, not eyeballed.

### Must-fix closure

1. **G1 release budget — CLOSED.** §10.10: release channel counts in
   the §10.3 budget; budget is per-card total (sum of all secondary
   rises at any point ≤2, at most two secondary channels rise in the
   whole beat, no sequential rotation); non-release secondaries
   return to baseline before release unless counted. G1 replay
   (hand 2 primary; gaze 2, blush 2, voice release 3) now computes
   secondary rises gaze +1, blush +1, voice +3 = sum 5, three
   channels — fails both limits. Softened G1 (voice 1) still fails:
   sum 3, three channels. Rotation variant (gaze+blush, then
   posture+object) fails on the per-card union: sum 4, four
   channels. The §10.8 exemption reading no longer exists.
2. **Anchors — CLOSED for the demanded channels.** Observable
   anchors now given for posture 2–5, object 1–5, breath 1–5,
   voice 1–5, timing 1–5, silence 1–5; split baselines timing 1,
   silence 1. Corrected §10.8 level list is complete: hand 2,
   gaze 2, blush 1, sweat 0, posture 1, breath 0, voice 1,
   timing 1, silence 1, object 0. Gaze/hand/blush/sweat rely on
   §10.2 anchors+examples as accepted at recheck; note sweat
   presence reads as the level-4 peak form (§10.2), so sweat
   cannot appear inside a high-charge cap-2 beat at all — coherent,
   not a loophole. Voice "breaks" is level 3 under §10.10,
   superseding §10.2's generic level-4 example.
3. **Imagination — CLOSED.** Excluded from R1 cards entirely; later
   use max 25% of beat, §10.3 cap/budget bind inside the imagined
   slice, "cap is off" (§4.3) explicitly withdrawn. G3 (90%
   imagined, uncapped inside) now fails on proportion, cap, and
   budget simultaneously.
4. **Remainder arithmetic — CLOSED.** Expressed = max(primary,
   release), never sum, no double count when release channel =
   primary; remainder = charge − expressed, >0 enforced on all
   capacitor beats (closes G2 by statement); carried remainder
   capped by min(5, capacity); initial stored charge 0 unless
   sealed. Corrected §10.8 recomputes clean: charge 4, cap 2,
   hand 2 ≤ cap, secondaries gaze +1 and voice +1 (sum 2, two
   channels, at budget), expressed max(2,1) = 2, remainder 2 > 0,
   threshold 4 met, release voice 1 ≤ cap+1. Supersession note:
   §10.8's original "spends 1, remainder carried 1" conflicts with
   the §10.10 formula and is superseded by it — carried remainder
   is the formula remainder (2 here, capped), and "spends ≥1"
   (§10.7) survives only as the gate for a delayed sentence
   counting as release, not as a second subtraction. The R1
   manifest must state this explicitly so the superseded line
   cannot be revived by a card author.
5. **F5 bound + foil style — CLOSED as named bounds.** Charge
   verification is ordinal high-set agreement only; sealed ties
   require owner tie or adjacent swap counted as agreement;
   magnitude inside the high set remains author-asserted, recorded
   as a bound (G4 passes only inside that named bound — matching
   and restraint are still tested, 5-vs-4 is not). R1 foils must
   be restraint-style only, so style cannot eliminate them;
   dramatic comparator is R3 only, superseding §10.6's dramatic-
   foil permission.

### New gaming attempts on retake 2

- **Max legal stack (passes, and is the intended ceiling).**
  Primary = release channel voice (2, releasing at 3 = cap+1),
  secondaries gaze 2 and blush 2 counted in budget and held at
  release: three channels at 3/2/2 against baselines 0/1/1,
  remainder 4−3 = 1 > 0. This is bounded multi-channel signal, not
  the simultaneous peak: no channel exceeds cap+1, secondaries
  rise +1 each, sweat/hide/outburst forms are unreachable. The
  budget permits exactly this much layering and no more.
- **Threshold-sealing to dodge release (bounded).** Sealing
  threshold above charge justifies `small_leak_only` for one beat,
  but carry-over (remainder adds to next beat, capped min(5,
  capacity), decay only on recovery beats) makes indefinite
  dodging accumulate against the sealed threshold, and R1's
  release-required beat count is a manifest check. Within R0 the
  dodge is visible in sealed variables, not hidden.
- **Delay inflation (residual, R1-manifest item).** No beat-duration
  ceiling bounds `leak_delay_ms`/`release_delay_ms`; a sealed
  60,000 ms delay beside a shown leak level is not ruled
  inconsistent by R0 text. Sealing-before-authoring (§10.4) keeps
  it from being fitted after the fact, and delay is itself acting
  signal, but the R1 manifest should bound delays to the card's
  beat window. Named here so the owner gate does not silently
  pass it.
- **Low-charge bound (consequence, not loophole).** Remainder > 0
  with absolute expressed intensity means charge 1 admits no
  capacitor beat (expressed ≤ 0) and charge 2 admits expressed
  ≤ 1, i.e. baseline level on most channels — no readable leak
  except on baseline-0 channels. Capacitor beats are effectively
  charge ≥ 3; any low-charge R1 beat must be declared
  non-capacitor or use a baseline-0 primary. Recorded so R1 beat
  selection does not quietly seal an impossible beat.

### Bounded statement

Retake 2 closes the recheck findings: G1 stacking and rotation
fail the per-card budget, anchors cover the six demanded channels
with split baselines, imagination is excluded/bounded with the
cap binding inside, remainder arithmetic is single-valued, the
F5 magnitude bound and restraint-only foils are named. Residuals
are the two manifest items above (carried-remainder statement,
delay window) plus the low-charge consequence — all R1-manifest
matters under separate confirmation, none reopening R0. PASS
bounded: the calibration is now checkable enough that an R1 card
earning leak discipline 6/6 under it would have to actually
restrain, and the owner gate can judge the seeing itself.
