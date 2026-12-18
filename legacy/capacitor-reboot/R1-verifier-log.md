# R1 Independent Verifier Log — Blind Capacitor Pilot (pre-matching)

Status: **FAIL (bounded, pre-matching seal check). No pass claimed for the
pilot itself.** Owner matching has not occurred and must not be scored
against this seal as-is. Sheet and key were not edited by this verifier.
Retake/amendment is an owner/parent decision; this log only records findings.

Files checked (sha256 at verification):
- `R0-CALIBRATION.md` `4d824be6bcd1ee77e3ffd13b097f0a18ff4c19a29294911f07e37548e672bbc7`
- `R1-SEALED-VARIABLES.md` `bca769d45db96ec132573d71e4d13112517b6c5de150e7bae4cf47b39d709c81`
- `R1-OWNER-MATCHING-SHEET.md` `14b0527656569f6ef7c5cc3f6d00cb528f77d7a19248602fd87b84eae91a3ff4`
- `R1-SEALED-KEY.md` `2b516f199c2e8c3b68009e0e5acf1d9a24683a714c0dfb5fb26ce4182b180aff`

Method: independent recomputation from the four files above. Channel order
gaze/hand/breath/voice/posture/blush/sweat/timing/silence/object; baselines
per R0 §10.2 (1/1/0/0/1/1/0/1/1/0). Swap similarity = exact level matches
over the 10 channels, all card pairs recomputed by script.

## Checks that PASS

1. **Six new beats, none from S1.** B1 ribbon returned/thank, B2 drink for
   tired Shariya, B3 credit given to another/correct truth, B4 choose
   favourite song, B5 rain/one umbrella/step close, B6 blanket over sleeping
   Shariya. None reuses S1 (believe, stranger directions, orb praise,
   footsteps, applause, disagree theory). B3 (factual credit correction) is
   a different scenario from disagree-theory, not a reuse.
2. **High-charge/low-expression count.** B1, B3, B4, B5 have charge ≥4 with
   expression_cap 2 (≥3 required; 4 present). B2/B6 charge 3, cap 2.
3. **Release count.** Release forms sealed for B1, B2, B3, B5, B6
   (≥2 required; 5 present); B4 alone is `small_leak_only` (but see F2).
4. **Eight cards, 6 + 2 restraint foils.** C1–C8 present; foils C2/C6 are
   restraint-style (max level 2), per R0 §10.10 foil rule; no dramatic foil.
   Key mapping is internally consistent with sealed levels and delays:
   B1=C4, B2=C8, B3=C7, B4=C1, B5=C5, B6=C3, foils C2/C6.
5. **Owner-facing vocabulary.** Grep of the sheet for
   capacitor/leak/dere/charge/threshold: no matches. ("Hidden pressure"
   ranking wording is not banned vocabulary.)
6. **Presentation fixed.** Sheet states same room, same medium framing, same
   neutral warm light, no sound effects on every card; variables file agrees.
7. **Mostly uniform card format.** Every card lists all 10 channels in the
   same order plus a `timing_ms` line, in 5 bullets (but see F6).
8. **Budget arithmetic as sealed (most beats).** Secondary-rise sums:
   B1 gaze+1/voice+1 = 2; B2 posture+1/voice+1 = 2; B4 blush+1 = 1;
   B5 hand+1/breath+1 = 2; B6 hand+1/object+1 = 2; foils F1 gaze+1/timing+1
   = 2, F2 hand+1/breath+1 = 2. All primaries at level 2 = cap 2; release
   intensities ≤3 and ≤ cap+1; stored remainder charge − max(primary,
   release) > 0 on all six beats (B1 2, B2 1, B3 3, B4 2, B5 2, B6 1).
9. **Bars stated.** Sheet: matching ≥5/6, abstain ≤1 counted not correct,
   two cards match no moment, ranking with ties allowed. Variables/key:
   leak discipline 6/6, high-charge ≥2/3, release ≥1/2, swap <80%.
   Key's denominator translations (high ≥3/4, release ≥3/5) are stricter
   ceilings, and are in any case implied by a 5/6 matching pass.

## FAIL findings

### F1 — Not deranged: B5 = C5 fixed point
The shuffle places B5 (rain/umbrella) on card C5. A deranged shuffle has no
position where beat number equals card number; this one does, so a
number-matching guess scores B5 free. All other beats are off-position.
Reshuffle required.

### F2 — B4 threshold exceeds capacity (R0 §10.7 violation)
B4 sealed: charge 4, capacity 4, **threshold 5**. R0 §10.7: threshold ≤
capacity, capacity is the ceiling on threshold. The only non-release beat
achieves non-release by setting threshold above capacity — exactly the
withholding-past-holding-limit shape §10.7 forbids. As sealed, B4 either
must release (charge 4 ≥ any legal threshold ≤4) or its capacity/charge
must be re-sealed. Leak discipline therefore cannot be certified 6/6.

### F3 — Swap similarity fails when foils are included; key's 70% is real-only and undisclosed
Recomputed exact-match similarity, all 28 card pairs, max values:
- C1 (B4) vs C2 (foil F1): **9/10 = 90%** — differ only in timing (1 vs 2)
- C5 (B5) vs C6 (foil F2): **8/10 = 80%** — differ in posture and timing
- Next: 70% (C3–C6, C3–C5, C1–C4); all other pairs ≤60%.

Real-beat-only max is 70% (C3/B6 vs C5/B5), which matches the key's claim —
but the key does not state that foils are excluded, and neither R0 §8
("swap similarity <80%") nor the variables file defines the denominator.
Under the plain reading (all 8 shuffled cards), swap is 90% ≮ 80%: FAIL.
If real-only is intended, that definition must be sealed before authoring,
not inferred from the key's number after the fact. Note the foils are
near-clones of B4 and B5 respectively; that makes them hard foils, but it
is precisely what the <80% bar exists to bound.

### F4 — Sealing order not evidenced; foil variables incomplete (R0 §10.4/§10.6)
§10.4 requires variables sealed by SHA-256 hash + verifier-held key before
cards are authored. The provided files contain no hash of the variables,
and all three R1 files carry the same modification minute, so
sealed-before-authoring cannot be verified from the artifacts. Foil
construction is also incompletely sealed: F1/F2 have no sealed charge,
capacity, threshold, cap, delays, or release form, yet cards C2/C6 carry
`first_change 1100` / `1300` values that appear nowhere in the variables
file — timing invented at card-authoring time. The F2 entry even contains
in-file deliberation ("voice1? … corrected in card authoring only if…"),
showing the foil was still being corrected during authoring. Process fail
as evidenced, whatever the actual order was.

### F5 — Prop/action description leaks (R0 §10.6) and description-level blindness leaks
No beat-unique prop is *named* and no dialogue content appears — that part
passes. But descriptions identify beats by action semantics rather than
body state alone:
- C8 object 2: "grip tightens, **then sets it down**" + posture "leans
  forward a step" — the drink-delivery action (B2).
- C3 hand 2: "rises slowly and **steadies what it holds**", object 1
  "held normally", breath "held, visibly careful" — carrying the blanket
  without waking him (B6).
- C5 posture 2: "weight shifts clearly **toward him**" — stepping close
  under the umbrella (B5); C1 gaze "lift a fraction **toward him**" (B4).
- Object channel is nonzero on exactly the two object beats (C8, C3) and
  zero on both foils, contrary to §10.6's shared/neutral object present
  across foils. Object presence alone narrows a card to B2/B6.
- Hand-2 descriptions are beat-specific variants (steadies-holds / fist
  tightens / clutch cardigan / hem-smoothing repeats) and gaze-2 has three
  direction variants (escape-stay / escape-lift / escape-return), encoding
  beat identity in wording beyond the level. Some of this is legitimate
  acting signal (desire peek vs escape), but "sets it down" / "steadies
  what it holds" are prop actions, not body leaks.

### F6 — Timing / main_action pattern and format non-uniformity
- `main_action none` occurs on exactly C1 (B4, the sole non-release beat)
  and the two foils C2/C6. Combined with beat semantics (thank / bring /
  correct / step close / cover all imply an action; choose-a-song is the
  only beat that can plausibly have none), the none-pattern plus the
  C1-vs-C2 gaze wording effectively identifies B4 before matching.
- Timing values semantically track beat urgency (rain-sudden 400 ms
  fastest; credit-correction 1200/3600 ms longest), and beat texts carry
  intensity cues ("quietly", "suddenly", "embarrassing") against R0
  §10.5's no-intensity-adjectives bound. Delay is a legitimate state
  variable, but here it is redundant with the wording cues.
- Line grouping is not uniform: posture-2 cards (C5, C8) start posture on
  its own bullet line while other cards bury posture mid-line, giving the
  two posture cards extra visual salience. Channel order is preserved;
  grouping is not.

### F7 — B3 secondary-cap ambiguity; ranking criterion undefined
- B3: primary silence 2, secondary voice 2 = baseline+2, exceeding the
  §2/§10.1 secondary_cap (baseline+1) for a non-primary channel. It fits
  the §10.3 sum budget (2) and the release bound (≤ cap+1), but no sealed
  text explicitly exempts the release channel from the per-channel
  secondary cap. Discipline 6/6 cannot be certified until that exemption
  is stated or the card re-sealed. (Related anchor drift: C5/C8 posture-2
  descriptions "weight toward/leans forward a step" do not match the
  §10.10 posture-2 anchor "shoulders in clear/weight back".)
- Charge-ranking check: sheet asks for a ranking and key cites "ranking
  high-set agreement per R0", but no numeric criterion is sealed for a
  4-beat high set (B1/B3/B4/B5, charges 4/5/4/4 vs 3/3) — e.g. how many
  of the owner's top four must be high-set beats. §10.5's "≥2/3" was
  written for a 3-beat high set. Define before matching, not after.

## Verdict

**FAIL — do not run owner matching on this seal.** The pilot design is
close (new beats, counts, vocabulary, fixed presentation, budget sums all
pass), but F1 (fixed point), F2 (threshold > capacity), F3 (swap 90%
including foils / undisclosed denominator), and F4 (sealing not evidenced,
foil timing unsealed) each independently break a stated bar or R0 §10 rule;
F5–F7 are blindness/definition leaks that would contaminate a matching
result even if the numeric bars were repaired.

Minimum repair before re-seal (for parent/owner ruling, not done here):
reshuffle deranged; re-seal B4 with threshold ≤ capacity (accepting the
release that follows, or re-sealing charge/capacity with reasons); seal
the swap denominator and bring all-card similarity <80% if foils count;
seal complete foil variables including delays, with hash recorded before
card authoring; remove prop-action descriptions ("sets it down", "steadies
what it holds") or put a shared neutral object on foils too; uniformise
bullet grouping; state the release-channel secondary-cap exemption (or
re-seal B3); seal the numeric ranking-agreement criterion for the 4-beat
high set. No claim is made here about whether the capacitor translation
itself works — that is what a repaired R1 matching would test.


---

# R1 Independent Verifier Log — Retake 1 (v2 seal, pre-matching)

Status: **FAIL (bounded, single residual finding). No pilot pass claimed.**
Owner matching has not occurred and must not be scored against the v2 seal
until the residual finding below is re-sealed. This verifier did not edit
the v2 sheet, key, or variables; only this log was appended.

Files checked (sha256 at verification):
- `R0-CALIBRATION.md` `4d824be6bcd1ee77e3ffd13b097f0a18ff4c19a29294911f07e37548e672bbc7` (unchanged from prior check)
- `R1-SEALED-VARIABLES-v2.md` `8d54fc6977aaa329ea6b0d4a0300e69d7b8e71abaa003a1aaace5357c9a88065`
- `R1-OWNER-MATCHING-SHEET-v2.md` `061f40cafa8639b5f05ed88f636319cf00de0637ce515b24a6f5a91ac06a67b2`
- `R1-SEALED-KEY-v2.md` `55107075f4f8e5b8c080ebe5bc11cbfc36c4ab7663afe1cc8fa09d3d0ee3fcec`

Method: independent recomputation from the v2 files. Channel order
gaze/hand/breath/voice/posture/blush/sweat/timing/silence/object; baselines
as sealed in v2 variables (1/1/0/0/1/1/0/1/1/1 — object baseline 1 is the
declared pilot shared-object baseline, see bound below). Swap similarity =
exact level matches over 10 channels, all 28 pairs among all 8 cards,
recomputed by script.

## Original bars — all pass as sealed

1. **Six new beats, none from S1.** Same six beats as the failed v1 seal
   (ribbon/thank, drink, credit correction, favourite song, rain/umbrella,
   blanket), which the owner never matched, so they are not burned; none
   reuses an S1 beat.
2. **High-charge/low-expression count.** B1, B3, B4, B5 charge ≥4, all
   expression_cap 2 (≥3 required; 4 present). B2/B6 charge 3, cap 2.
3. **Release count.** Release forms sealed for B1, B2, B3, B5, B6
   (≥2 required; 5 present); B4 alone `small_leak_only`, legally
   non-release (charge 4 < threshold 5 ≤ capacity 5).
4. **Eight cards, 6 + 2 restraint foils.** Foils C4/C5 max level 2,
   restraint-style per R0 §10.10; key mapping B1=C3, B2=C6, B3=C1, B4=C7,
   B5=C2, B6=C8 is internally consistent: every card's 10 levels and both
   timing values exactly match its sealed variables.
5. **Owner-facing vocabulary.** Grep of sheet for
   capacitor/leak/dere/charge/threshold: no matches.
6. **Presentation fixed.** Same room, medium framing, neutral warm light,
   no SFX on every card, stated on sheet and in variables.
7. **Discipline/budget arithmetic (real beats).** Every primary at level 2
   = cap 2; secondary rises per beat — B1 gaze+1/voice+1, B2 posture+1/
   voice+1, B3 silence+1, B4 blush+1, B5 hand+1/breath+1, B6 hand+1/
   timing+1 — sum ≤2, at most two channels, no secondary above
   baseline+1, sub-channel rule (§10.3) respected; release intensities
   ≤ cap+1 and ≤3; stored remainder charge − max(primary, release) > 0
   on all six (B1 2, B2 1, B3 3, B4 2, B5 2, B6 1); charge ≥ threshold
   exactly on the five release beats, charge < threshold on B4; initial
   stored charge 0, beats independent, no carry, as sealed.
8. **Bars sealed, stricter than R0 §8 where denominators changed.**
   Matching ≥5/6, abstain ≤1 counted not correct, discipline 6/6,
   high-charge matched ≥3/4 plus ranking top-4 overlap ≥3/4, release
   matched ≥3/5, swap <80% over all 8 cards.

## Prior findings F1–F7 — repair check

- **F1 (derangement) REPAIRED.** B1=C3, B2=C6, B3=C1, B4=C7, B5=C2, B6=C8;
  no Bn=Cn fixed point.
- **F2 (threshold > capacity) REPAIRED for real beats; RESIDUAL in foils —
  see FAIL finding.** All six real beats now satisfy threshold ≤ capacity
  (B1 4≤4, B2 3≤4, B3 4≤4, B4 5≤5, B5 3≤3, B6 3≤4). Both foils do not.
- **F3 (swap denominator/similarity) REPAIRED.** Denominator sealed in
  variables and key as all pairs among all 8 cards. Recomputed all 28
  pairs: maximum 7/10 = **70%** (C4–C8, C4–C7, C3–C7, C2–C8, C1–C5), all
  other pairs ≤60%. 70% < 80% ✓. The key's "max 70%" claim is exact.
- **F4 (sealing evidence, foil completeness) REPAIRED as evidenced.**
  Variables sha256 `8d54fc69…88065` is printed on both the owner sheet
  ("Seal sha256") and the key, and matches the variables file byte-for-byte
  at verification. Artifact mtimes order variables (07:45:59 UTC) before
  sheet (07:46:04) before key (07:46:07), consistent with §10.4
  sealed-before-authoring as far as artifacts can evidence it (bound: this
  evidences file order, not authoring cognition). Foil variables are now
  complete: charge, capacity, threshold, cap, primary, leak delay, release
  form, all 10 levels, secondary rises, and sealed neutral second_change
  values (B4 2600, F1 2400, F2 2800); every card timing value is traceable
  to the variables file, none invented at card time.
- **F5 (prop/action leaks) REPAIRED.** Cards are numeric levels plus timing
  only: no descriptions, no prop names, no dialogue, no captions, no
  "sets it down"/"steadies what it holds" action semantics. The shared
  neutral object is present on all 8 cards at object 1 (object 2 only as
  B2's sealed primary leak, a legitimate channel signal, not a unique
  prop). Beat-unique props appear only in the moment texts, not on cards.
- **F6 (timing/main_action pattern, format) REPAIRED.** No `main_action`
  field; every card carries first_change and second_change, and
  second_change 2400 occurs on both a release beat (B1/C3) and a foil
  (F1/C4), so non-release is not marked by absence. Format is uniform:
  8/8 cards have identical 3-bullet grouping (gaze–posture / blush–object /
  timing_ms), same channel order. Intensity wording from v1 ("quietly",
  "suddenly") is gone from beat texts; remaining wording states
  desire/fear facts. Delay values still vary by beat, but delay is a
  sealed state variable in uniform format, not a wording cue.
- **F7 (B3 secondary cap, ranking criterion) REPAIRED.** B3 re-sealed with
  primary voice 2 and sole secondary silence +1; no secondary channel on
  any card exceeds baseline+1, so no release-channel exemption is needed.
  Ranking criterion is now numeric and sealed before matching: owner's
  hidden-pressure top-4 must overlap the sealed high set (B1, B3, B4, B5)
  by ≥3/4, ties allowed on the sheet (charge ties inside the high set are
  bounded by R0 §10.10 tie/adjacent-swap agreement).

## FAIL finding (residual, F2-class)

### R1-1 — Both foils seal threshold 5 > capacity 4 (R0 §10.7)
Foil F1: charge 3, **capacity 4, threshold 5**. Foil F2: charge 3,
**capacity 4, threshold 5**. R0 §10.7: "threshold ≤ capacity; capacity
operates as ceiling on threshold," with no foil exemption sealed anywhere
in R0 or the v2 variables. Each foil achieves its non-release exactly the
way original F2 forbade — by setting threshold above capacity — so neither
foil is a legal restraint state under the organ it is meant to imitate,
even though foil discipline is not part of the 6/6 bar and the owner cannot
see the variables. Consistency with the F2 ruling does not permit waving
the same violation because it moved to the foils. Leak discipline for the
six real beats is certifiable; the sealed variable set as a whole is not.

Minimum repair before re-seal (for parent/owner ruling, not done here):
re-seal foils with threshold ≤ capacity while keeping charge < threshold
(e.g. capacity 5, or threshold 4 — either preserves non-release), record
the new variables sha256 on sheet and key, and re-verify. No card level,
timing value, beat text, or key mapping needs to change; only the foil
parameter lines and the seal hash. This uses retake 2/2 if counted as a
stage retake — parent/owner to rule.

## Bounds recorded (not findings)

- Object baseline 1 in v2 vs R0 §10.2 object 0: declared in the sealed
  variables as the pilot shared-object baseline implementing §10.6's
  shared/neutral object across foils; applied uniformly to all 8 cards.
  Recorded as a sealed pilot deviation, not silently assumed canon.
- Sealing-order evidence is artifact-level (hash match + mtime order), the
  strongest evidence the files themselves can carry.
- Nothing here claims the pilot passes or fails on matching; matching has
  not run. This verdict covers only the pre-matching seal.

## Verdict

**FAIL (bounded) — do not run owner matching on the v2 seal.** Every
original bar and every F1–F7 repair verifies except one residual: both
foils seal threshold above capacity, the exact F2 violation, relocated.
The repair is two parameter values and a re-hash; after re-seal and
re-verification the design as checked here would be certifiable for owner
matching, with no pilot pass claimed in advance.


---

# R1 Independent Verifier Log — Retake 2 (v3 seal, pre-matching, final)

Status: **PASS (bounded, pre-matching seal check only). No pilot pass
claimed.** Owner matching has not occurred; this verdict certifies only
that the v3 seal is internally consistent and legal under R0 for owner
matching to be run/scored. This verifier did not edit any v3 file; only
this log was appended.

Files checked (sha256 at verification):
- `R0-CALIBRATION.md` `4d824be6bcd1ee77e3ffd13b097f0a18ff4c19a29294911f07e37548e672bbc7` (unchanged)
- `R1-SEALED-VARIABLES-v3.md` `850fface112e24204ae14b44bd1db8be6d8d3285076b1d5f0b9a39ce6523bd54`
- `R1-OWNER-MATCHING-SHEET-v3.md` `1d0efa6effa3af21958278fd825774cf8ddf66c5826a9c7b54c73a3f598cf843`
- `R1-SEALED-KEY-v3.md` `b2eb4ae73235b676e7807a76f7599b7d03e0e1b4e884f96bc733bbcbaa518944`

Method: independent recomputation from the v3 files plus byte diff
v2→v3 for all three files; swap similarity recomputed by script over
all 28 pairs among all 8 cards (exact level matches / 10 channels).

## Residual finding R1-1 — REPAIRED

Both foils now seal capacity 5 with threshold 5 (was capacity 4,
threshold 5): F1 charge 3 < threshold 5 ≤ capacity 5; F2 charge 3 <
threshold 5 ≤ capacity 5. Threshold ≤ capacity (R0 §10.7) now holds
for all eight sealed states — B1 4≤4, B2 3≤4, B3 4≤4, B4 5≤5, B5 3≤3,
B6 3≤4, F1 5≤5, F2 5≤5 — and charge ≥ threshold exactly on the five
release beats (B1, B2, B3, B5, B6), charge < threshold on B4 and both
foils, so foil non-release is preserved by the legal route.

## Hash / seal integrity

Variables sha256 `850fface…bd54` printed on the owner sheet
("Seal sha256") and in the key matches the variables file byte-for-byte
at verification. Artifact mtimes order variables (07:46:57 UTC) before
sheet (07:46:59) before key (07:46:59), consistent with §10.4
sealed-before-authoring at artifact level (bound as before: file order,
not authoring cognition).

## No other change breaks anything (v2→v3 diff, complete)

The full v2→v3 diff is exactly: foil capacity 4→5 (×2), retake/version
labels, and the two seal-hash lines. No card level, timing value, beat
text, key mapping, or bar changed. Re-verified on v3 bytes:

- **Bars unchanged:** matching ≥5/6, abstain ≤1 counted not correct,
  discipline 6/6, high-charge matched ≥3/4 + ranking top-4 overlap
  ≥3/4, release matched ≥3/5, swap <80% all-8.
- **Discipline/budget unchanged:** every primary at level 2 = cap 2;
  secondary sums ≤2, ≤2 channels, none above baseline+1; remainder
  >0 on all six beats (2/1/3/2/2/1); foils restraint-style, max
  level 2, secondary sums 2.
- **Swap:** recomputed max 7/10 = 70% < 80%; key's "max 70%" exact.
- **Deranged:** B1=C3, B2=C6, B3=C1, B4=C7, B5=C2, B6=C8; foils C4/C5;
  no Bn=Cn. Every card's 10 levels and both timing values match its
  sealed variables.
- **Blindness unchanged:** sheet grep for
  capacitor/leak/dere/charge/threshold: no matches; cards numeric
  levels + timing only, uniform 3-bullet format 8/8, shared object 1
  on all cards (2 only as B2's sealed primary); fixed presentation
  stated; no prop/action descriptions, dialogue, or captions.

## Bounds recorded (not findings)

- The variables file's internal heading still reads "v2 (retake 2)"
  while its filename, the sheet, and the key read v3. The seal hash
  binds the exact bytes regardless of the heading label, and the
  retake-2 marker is correct; recorded as a cosmetic label mismatch,
  not a seal defect. Fixing it would change the hash and require a
  re-seal, which this verifier does not order.
- Object baseline 1 (declared pilot shared-object baseline vs R0
  §10.2 object 0) and artifact-level sealing-order evidence carry
  forward from the retake-1 bounds unchanged.

## Verdict

**PASS (bounded) — the v3 seal is certifiable for owner matching.**
The sole retake-1 residual (foil threshold > capacity) is repaired by
the minimal change the prior log prescribed, hashes match across
sheet/key/variables, and nothing else changed. This claims nothing
about whether the pilot itself passes: matching ≥5/6, ranking, and
the remaining bars are the owner's matching to decide.
