# R0 — Metric Capacitor Calibration (paper only)

Status: **awaiting owner gate. No pass claimed.** Retake max 2/stage.
Stage: R0 of reboot v1 (owner confirmed 2026-12-17: "Confirm reboot v1 —
R0 paper calibration only"). No drawing, no scene, no VN episode, no
Space edit, no ML, no pro-animation claim, no SOUL.md edit in this stage.

## Why this reboot exists

Owner diagnosis (2026-12-17, recorded): the S1 state cards work as a
system but are too dramatic — expressions show too much, like others'
skills — because there is no **metric capacitor**. Owner shared his own
story, *The Authority of Sin Paradox* (Neo-Scripture Paradox /
srijonshil novel), to show how he writes and sees a story in animator
perspective: panel size, camera, SFX, silence, inner thought, outer
small action, epic-to-ordinary cut.

Owner laws carried into this reboot:

1. **SOUL as ruler + novelist narrator** (owner framing 2026-12-17):
   SOUL reads the character and lets her move from her own thoughts
   together with what the animation/scene asks. Movement comes from the
   conflict between inner truth and scene demand — not from a puppet
   button.
2. **Character's own self/dere changes everything** (owner law proposed
   2026-12-17 during S1): the same scene asks one thing; a different
   self transforms the body answer. Shy hides, genki celebrates,
   tsundere denies — but see §6: parameter difference, never caricature.
3. **Metric capacitor**: internal pressure ≠ external expression. The
   capacitor stores charge; the leak is small; timing releases.

Reboot keeps: avatar reference as identity authority, passed M0 memory
bible (`uai-memory-vn/MEMORY-BIBLE.md`, owner PASSED 2026-12-17 with S0),
SOUL subset as ruler/narrator, animator perspective (panel/camera/SFX/
silence). Reboot replaces: S1-style simultaneous expression (every
channel signalling at once) with the capacitor organ below.

Authority order (unchanged): avatar reference > M0 bible > owner
blueprint/card > SOUL subset. SOUL never outranks identity or bible.

## 1. The organ in one line

> **Character self/dere → internal charge → capacity → expression cap →
> one primary leak → delay → threshold → bounded release.**

Two-sided law (both must hold; either alone fails):

- **Restraint side:** external expression stays within the cap.
- **Readability side:** the hidden charge is still identifiable from the
  small leak.

Quiet but unreadable = under-expression, fail. Readable but
overexpressed = S1 disease, fail. "Capacitor" is never an excuse for
doing almost nothing: charge, capacity, cap, leak, delay, and threshold
are sealed **before** owner matching or drawing, never declared after
seeing the result.

## 2. Variables (operational definitions)

All levels are integers 0–5 unless stated. A level is always measured
**above the character's baseline** (§3), never from an invented neutral.

| Variable | Definition | Scale / values |
|---|---|---|
| `charge` | Sealed internal pressure the beat puts on the character: how much feeling the moment actually contains for *this* self, before any expression. Set from beat + self, not from the desired picture. | 0 none · 1 faint · 2 present · 3 strong · 4 very strong · 5 overwhelming |
| `capacity` | Character/self-specific storage limit: how much charge this self can hold before expression is forced. A property of the self (dere parameters, §6), slowly changed by memory/relationship, never reset per beat. | 0–5, per self; Miss Shy Lady high for embarrassment/being-seen charge, lower for praise-in-public charge (see §6 bounds) |
| `expression_cap` | Maximum permitted external intensity at any moment in the beat, across the primary channel. The capacitor's output limit. | 0–5; must be < charge in a high-charge/low-expression beat, or the beat is not a capacitor beat |
| `primary_leak` | Exactly **one** named channel that carries the readable signal. | one of: `gaze`, `hand`, `breath_voice`, `posture`, `blush_sweat`, `timing_silence`, `object_interaction` |
| `secondary_cap` | Every non-primary channel may rise at most **1 level above baseline**. Other channels are not frozen dead — life-between-moments continues at baseline — but they may not co-signal the beat. | ≤ baseline+1, all non-primary channels |
| `delay_ms` | Time from stimulus (the scene's ask landing) to leak onset, and separately to release if release occurs. Delay is where charge visibly grows while the outside stays capped. | milliseconds, sealed per beat; 0 is allowed only when threshold is already exceeded at stimulus |
| `threshold` | Charge level at which release becomes unavoidable for this self in this relationship context. When accumulated charge ≥ threshold, a release **must** occur; withholding past threshold is as false as overexpressing. | 0–5, per self + context; normally ≤ capacity, lower when the witness is Shariya (relationship lowers the safe holding limit — INFERRED, owner to rule) |
| `release_form` | The bounded shape the stored charge takes when it leaves. Release is measured, not maximal: it spends charge, it does not display all of it. | one of: `small_leak_only` (no release event), `delayed_sentence`, `ordinary_action`, `withdrawal`, `approach`, `bounded_outburst` |

Derived checks (computed, not chosen):

- **Stored remainder** = charge − expressed intensity. In a capacitor
  beat this stays positive at beat end: she is still holding something.
  A beat that expresses everything it felt has no capacitor in it.
- **Leak discipline** = primary channel within `expression_cap` AND all
  secondary channels within `secondary_cap`. Checked per card, 6/6 in R1.
- **Charge recognition** = owner identifies the beat/hidden charge from
  the capped card. This is the readability side; without it restraint
  proves nothing.

Presentation variables (panel size, camera distance, light, SFX,
silence length) are **measured variables, not free amplifiers**. In the
R1 pilot they are fixed; later they may vary only as recorded variables
with ablation, so presentation never secretly does the acting while the
character stays blank.

## 3. Baseline — from M0/avatar, never invented neutral

Baseline is her resting shy system as recorded in the passed M0 bible
and avatar specifics, not a blank mannequin:

- Faint hatch blush across cheeks **and nose** (anchor A1), half-lidded
  brown eyes gaze down-side (A3), tiny closed mouth (A4), bangs with
  strand gaps (A5), huge black hair blue-grey shadow white rim (A6),
  beige cardigan dark buttons/ribbing/pockets/folds (A7), grey-navy-red
  plaid skirt (A8), exactly two hands (A9), painted rendering (A10),
  shyness below the neck (A11).
- Resting habits: fist near chin + hair-tuck, hem-smoothing,
  gaze escape before answering, blush grows before words. Shoulders
  slightly in; hands guarding/fidgeting.
- Shy floor never zero: baseline expression is already shy. A card at
  "all channels 0" is not restraint; it is a different character.
- Face changes are micro (blink, gaze, blush); head/face is the stable
  anchor, torso/arms carry larger motion, hair/skirt follow and settle
  after she stops (M0 §10, STATUS evolution loop).
- Desire and fear both present at baseline. Fear-only or desire-only is
  a mannequin, not her (M0 §3).

Every level in §2 is a rise **from this baseline**. Example: blush
baseline is faint hatch (level 1 in absolute terms); a primary leak on
`blush_sweat` capped at expression 2 means blush grows one clear step,
not to maximum with sweat, clutch, hunch, and gaze escape all peaking
together — that simultaneous peak is the forbidden pattern (§5).

## 4. Worked examples — owner story, translated, not copied as product

Source: owner-shared *The Authority of Sin Paradox* excerpts
(2026-12-17). These calibrate the variables; the story itself is not
product material and no scene from it is built here.

### 4.1 Father outside the delivery room — high fear, sweat/hesitation leak

Beat: waiting while his wife gives birth; a shadow whispers the worst
outcome; he fears the prophecy name. Inner charge is enormous; outside
he paces, hand over chest, sweat at brow, heart audible, prayer
whispered. When cries come, shadow thins; he bows: "Thank you, Ilāh."

- `charge` 5 (fear for wife/children + prophecy dread).
- `capacity` 4 (adult, composed by role; holds almost all of it).
- `expression_cap` 2. `primary_leak`: `blush_sweat` in our channel list
  reads here as sweat + pacing hand — in card terms one channel must be
  named primary (`hand`: hand over chest, pacing rhythm) with sweat
  inside `secondary_cap`. The example shows why the law is *one primary
  leak, others capped*, not literally one moving signal.
- `delay_ms`: the whole waiting duration; charge grows in silence.
- `threshold` crossed only by the newborn cries — release is
  `ordinary_action` (bowing) + `delayed_sentence`, small against
  charge 5. Stored remainder stays positive: relief does not erase dread.

Lesson: the reader feels charge 5 from cap-2 expression because delay
and one true leak carry it. Raising every channel (shouting, collapsing,
weeping) would spend the charge and shrink the moment.

### 4.2 Mother in the garden — high pain, distant gaze / apron hand

Beat: mother waters vegetables; turns sharply, fear/guilt flickers then
is masked; kneels, brushes leaves from his hair, warm smile that does
not reach shadowed distant eyes; one hand gentle in his hair, the other
clenched tightly in her apron. "I'm sorry—did I startle you?" practiced
softness; gaze drifts over his shoulder; compliment answered with
fragile whisper; warmth felt like performance.

- `charge` 4–5 (pain/guilt/weariness, exact value sealed per beat in a
  pilot; here calibration range only).
- `capacity` 5 (she has held this a long time; holding is her habit).
- `expression_cap` 1–2. `primary_leak`: `hand` (apron-clench) — or
  `gaze` (distant, not seeing him); a card must choose one primary and
  cap the other. The story can layer both because prose narration
  separates them in time; a state card may not peak both.
- `delay_ms`: long — the leak is continuous low-level, no release event.
- `release_form`: `small_leak_only`. Threshold not crossed in the scene;
  stored remainder is the point. The smile is baseline mask, not
  expression of the charge — baseline itself can be a held shape.

Lesson: capacitor acting can be a *maintained* cap over time, not only
a delayed burst. Readability comes from the mismatch: smile (baseline)
vs eyes/hand (leak).

### 4.3 Epic battle → can BONK — huge charge, ordinary release

Beat: child imagines alien/angel war, black-light fist, hollowed vortex
consuming a fleet, manic triumph — then an empty drink can flies in,
BONK, epic shatters: sunny park, kid rubbing his head, friend calling
his turn over.

- `charge` 5 inside the imagination; the *scene's* true charge is small
  (playground turn dispute). Two charge layers: imagined vs real. A card
  must state which layer its charge belongs to; mixing layers is how
  dramatic inflation happens.
- `capacity`/`expression_cap`: inside imagination, cap is off (fantasy
  spends freely); in reality, expression is cap 1 (rubbing head, "Ow!").
- `release_form`: `ordinary_action` imposed from outside — the can is
  the threshold event. Release size is deliberately tiny against the
  imagined charge; the comedy/truth is the ratio.
- `delay_ms`: the whole epic is delay before the ordinary release.

Lesson: release form can be ordinary and externally triggered. For Miss
Shy Lady: a huge inner moment may release as one small ordinary action
(smoothing hem, one delayed soft sentence) — and that smallness is the
author's signature, not a failure to express.

### 4.4 Four ice creams — hidden truth carried by counting/object detail

Beat: bicycle basket holds four ice creams, three random, one that
splits into two. Child counts, deduces a sibling; father wobbles,
hesitates, sweat bead, "…", postpones answer to age ten.

- `charge` 4 (father: secret + being found out by counting).
- `primary_leak`: `object_interaction` — the truth leaks through an
  object/detail, not through the father's face. His own leak is
  secondary: wobble + hesitation + sweat, each small.
- `delay_ms`: years, declared in dialogue ("when you are 10") — delay
  can be a stated postponement, charge stored across story time.
- `release_form`: `delayed_sentence` that is itself a further delay.

Lesson: the leak channel may be an object the character interacts with
(orb, pillow, cardigan hem, ice creams). Object leads, hands follow —
already her making/celebrating habit (M0 §4). Counting/detail beats
caption: the audience solves it, srijonshil-style, instead of being told.

## 5. Forbidden overexpression patterns

Each is a fail on sight in any capacitor card, however readable:

1. **Simultaneous peak** — blush max + sweat + clutch + hunch + gaze
   escape + rushed timing together (the S1 disease). One primary leak;
   secondaries ≤ baseline+1.
2. **Charge declared after the fact** — weak expression explained as
   "stored" without sealed charge/capacity/threshold. Unfalsifiable =
   fail.
3. **Universal quiet** — every beat cap 1, no release ever. Beats where
   release is genuinely required must release; withholding past
   threshold is false.
4. **Blank restraint** — neutral face, tiny blush, long silence, one
   hand move, matching any beat. Quiet + unreadable = fail; swap test
   (<80% similarity) exists to catch this.
5. **Presentation smuggling** — close-up, dark light, heartbeat SFX, or
   long panel doing the acting while she stays blank. Fixed or ablated
   in pilot.
6. **Baseline erasure** — shyness switched off to make the leak look
   bigger by contrast, or generic smile/wide sparkling eyes/direct
   default gaze (M0 §8 defaults). Shy floor never zero.
7. **Fear-only / desire-only** — capacitor holding only fear reads as
   mannequin; desire must leak too (peek, reach, answer) within cap.
8. **Caricature dere** — see §6.
9. **Strawman dramatic comparator** — restraint "winning" against a
   deliberately maximal version proves only less-is-less. Comparator
   must be competently authored, same beat/identity/duration/information.
10. **Identity rescue** — recognisable girl with wrong acting, or right
    restraint on wrong girl. Identity (M0 A1–A11) and capacitor gates
    are separate; no average rescues a failed gate.

## 6. Dere/self parameters — difference without caricature

A self is a **parameter set**, not a pose label:

| Parameter | What it changes |
|---|---|
| `capacity` per charge kind | How much embarrassment / praise / anger / joy she can hold before forced expression |
| `primary_leak` preference | Which channel truth escapes through first (gaze vs hand vs voice vs object) |
| `delay_ms` profile | How long charge grows before leak/release; snap vs slow seep |
| `threshold` per context | When release becomes unavoidable; witness identity (Shariya vs stranger vs crowd) may lower/raise it |
| `release_form` repertoire | Delayed sentence vs ordinary action vs withdrawal vs approach vs bounded outburst |
| `expression_cap` ceiling | Highest external intensity this self ever shows in this relationship |

Rules:

- Same scene, same facts, same presentation: only the self changes.
  Difference must appear in capacity, primary leak, delay, threshold, or
  release form — **not volume alone** ("louder/quieter" is not dere).
- Shy hides / genki jumps / tsundere shouts as instant clichés fail even
  if matching succeeds; independent verifier records caricature.
- Miss Shy Lady remains herself: M0 anchors, shy floor, desire-vs-fear,
  relationship to Shariya. She is not a generic "shy type" instance.
- Swap test: if state cards exchange between selves without loss, the
  dere law has not been demonstrated.
- INFERRED parameter values for Miss Shy Lady (owner to rule, not canon):
  capacity high (4) for being-seen embarrassment with Shariya, lower (2)
  for loud public praise; primary leak preference `hand` (clutch/hem/
  fist-chin) then `gaze`; delay long (charge grows, blush before words);
  threshold lowered by Shariya's direct belief/praise; release repertoire
  `delayed_sentence` and `ordinary_action` first, `withdrawal` at peak,
  `bounded_outburst` almost never.

## 7. S1 disposition — superseded diagnostic, not a pass

- S1 blind pilot was sealed (predictions v3 sha256 `ccaf53a5…9251d`,
  key v3 sha256 `ce63fb7e…b917`, owner sheet v3 sha256 `d125d3be…43b08`)
  and swap similarity passed (max 40.0% vs ≥80% auto-fail). Owner
  matching was **not** completed; owner critique instead identified the
  overexpression/capacitor absence, then confirmed reboot v1.
- S1 is therefore **superseded as a diagnostic**: it demonstrated that
  SOUL state translation can produce distinct states (swap 40%) and
  simultaneously that those states overexpress. It is **not a pass**,
  not scored under reboot rules, not renamed, and its beats/cards are
  **burned** — R1 uses 6 new beats, none reused from S1.
- Sealed S1 files remain archived as evidence; failure records are never
  deleted.

## 8. Next stages (not authorised by R0)

Only on owner gate pass of this R0 paper:

- **R1 blind capacitor pilot** — 6 new beats (≥3 high-charge/low-
  expression, ≥2 release-required), 8 shuffled cards (6 + 2 foils),
  uniform format, no capacitor/leak/dere vocabulary owner-facing,
  camera/light/SFX fixed. Bars: matching ≥5/6, abstain ≤1 counted not
  correct, leak discipline 6/6, high-charge recognition ≥2/3, release
  beats ≥1/2, swap similarity <80%.
- **R2 dere/self swap** — 2 scenes × 3 selves, shuffled; ≥5/6 correct
  self/scene pairing, ≥4/6 differ by parameter not volume, caricature
  fails even if matched.
- **R3 dramatic comparator** — 3 beats × capacitor vs competent dramatic,
  labels shuffled; capacitor chosen ≥2/3 with owner reason recorded.
  Owner-eye gate only; R1/R2 numeric gates must already pass.
- Practice sketches / VN acting only after R1–R3, under new confirmation.
  No pro-animation, ML-readiness, or first-organ claim follows
  automatically. Retake max 2/stage; failure bounds the capacitor
  translation as written, never the owner's author seeing.

## 9. Owner gate question

Does this calibration read as your seeing — stored charge, one small
leak, delay, ordinary release, self changing the parameters — faithfully
enough to seal R1 beats under it? Pass, amend in your words, or fail
bounded. Silence is not a pass.

---

## 10. Retake 1 amendments (verifier FAIL F1–F9, 2026-12-17)

This section supersedes conflicting text above. Retake 1/2 used.

### 10.1 Scale convention (F1)
All levels are **absolute** 0–5. Baseline is a named absolute level per
channel (§10.2), not zero. `secondary_cap` = baseline+1 absolute.
`expression_cap` is absolute. Stored remainder = charge − expressed
primary intensity, same absolute units. §2 preamble "above baseline"
is withdrawn.

### 10.2 Channel baselines and anchors (F2)
Baseline (Miss Shy Lady resting, M0): gaze 1 (half-lidded down-side),
hand 1 (guard/fidget habit), breath_voice 0 (silence/tiny mouth),
posture 1 (shoulders slightly in), blush 1 (faint hatch; A1 heavy is
peak form, not baseline), sweat 0, timing_silence 1 (hesitation norm),
object 0. Compound channels split for scoring: blush and sweat scored
separately; breath and voice separately; timing and silence separately.
Anchors: 0 absent/baseline-off only where baseline is 0; 1 baseline
habit; 2 one clear step (blush grows, gaze escapes further, hand
clutches once); 3 strong (max blush without sweat, chin-tuck begins);
4 peak (sweat, hide, voice breaks); 5 overwhelming (full retreat/
outburst). Leak discipline scored by independent verifier against
these anchors, never card author alone; owner matching scores
readability separately.

### 10.3 Aggregate budget (F3)
High-charge beat (charge ≥4): expression_cap ≤2 absolute. Any beat:
sum of secondary rises above baseline ≤2 levels total, and at most
two secondary channels may rise at all. Primary sub-channels: only
one of blush/sweat, breath/voice, timing/silence may exceed baseline+1.
Charge 5/cap 4 simultaneous peak is therefore impossible under checks.

### 10.4 Sealing order (F4)
Variables (charge, capacity, cap, primary, delay, threshold, release)
sealed by SHA-256 hash + verifier-held key **before cards are authored**.
Card author receives sealed variables; fitting variables to a finished
card is process fail. Corrections after scoring are law amendments only.

### 10.5 Charge verification (F5)
Owner shown beat facts without intensity adjectives written by card
author; beat text pre-registered. Matching verifies beat identity.
Charge magnitude separately checked: owner ranks matched beats by felt
hidden pressure; sealed charge order must agree on at least the
high-charge set (≥2/3 in R1) or charge assignment fails even if
matching passes.

### 10.6 Prop/dialogue bound (F6)
Cards may not contain beat-unique props, dialogue content, captions, or
object detail that identifies the beat without acting. Object leak =
how she handles a **shared/neutral** object (hem, orb, pillow present
across foils), not a unique identifying object. Foils: same format,
same prop set, competent restraint or competent dramatic states for
non-beats; foil construction sealed with variables.

### 10.7 Mechanics (F7)
`delay_ms` split: `leak_delay_ms` and `release_delay_ms`, numeric ms
on card timing line (uniform format all cards, so timing text cannot
identify beat). Stored charge carries between beats within a story:
remainder adds to next beat charge, capped at 5, decay 1 level per
life-between recovery beat — sealed in manifest. Capacity = maximum
holdable; threshold = release-unavoidable, threshold ≤ capacity;
capacity operates as ceiling on threshold and on carried remainder.
Release bound: release intensity ≤ expression_cap+1, never above 3 in
capacitor beats; bounded_outburst is that +1 step, not uncapped.
Delayed-sentence-that-delays counts as release only if it spends ≥1
charge level, else threshold violation. Imagination layer must be
marked `layer: imagined` with proportion of beat and return-to-reality
cap stated; unmarked overexpression cannot be relabelled imagined.

### 10.8 Fully sealed worked example (F8)
Beat (calibration, not R1): Shariya quietly says he believes in her.
Sealed before card: charge 4, capacity 4, threshold 4, expression_cap 2,
primary_leak hand, leak_delay_ms 900, release_delay_ms 2600,
release_form delayed_sentence. Card levels absolute: hand 2 (fist
tightens at chin, then lowers), gaze 2 (escape then fraction lift —
secondary rise +1), blush 2 (secondary +1; total secondary rise =2,
at budget), sweat 0, posture 1, breath 0, voice 1 at release (soft
sentence, within cap+1 bound, intensity 1), timing_silence 1.
Checks: cap 2 ≤2 high-charge ✓; secondaries sum rises 2 ✓ two channels
✓; sub-channel rule ✓; stored remainder 4−2=2 >0 ✓; threshold met,
release occurs, spends 1, remainder carried 1. Baseline mask bound:
baseline shapes are only §10.2 levels; anything above is expression,
never relabelled baseline.

### 10.9 Unbundling (F9)
Owner R0 gate covers §§1–7 + §10 calibration only. §8 R1–R3 bars are
proposal, separately confirmed before R1. §2 capacity values for Miss
Shy Lady are INFERRED at first use. Shariya reconciliation: capacity
high for being-seen charge (she can hold embarrassment before him),
threshold lower for belief/praise charge (his words reach the release
point sooner) — different charge kinds, both INFERRED. Authority order
avatar > M0 bible > blueprint > SOUL subset is proposed insertion of
M0, owner to confirm, not claimed unchanged.

### 10.10 Retake 2 amendments (verifier recheck G1/G3/F2/F5/F7)
Retake 2/2 FINAL. Supersedes conflicts above.
- Release channel counts in §10.3 budget. Budget is per-card total:
  sum of all secondary rises at any point in beat ≤2, at most two
  secondary channels rise in whole beat, no sequential rotation.
  Release moment: non-release secondaries return to baseline before
  release unless counted in budget. §10.8 corrected: gaze+blush rises
  are the two secondaries; voice release is primary-channel release
  (hand primary leak, voice is release form channel counted as
  secondary rise +1) — therefore corrected example drops blush rise:
  blush stays baseline 1, secondaries gaze+1 and voice+1, sum=2.
  Hand 2 primary, gaze 2, blush 1, sweat 0, posture 1, breath 0,
  voice 1 at release, timing 1, silence 1, object 0.
- Anchors per channel: posture 2 shoulders in clear/weight back,
  3 chin-tuck begins, 4 smallest silhouette, 5 full retreat; object
  1 held normally, 2 grip tightens/hem smooth repeated, 3 clutch
  object to body, 4 hide behind object, 5 object dropped/thrown;
  breath 1 audible inhale, 2 held breath visible, 3 shaky breath,
  4 gasp, 5 sobbing breath; voice 1 soft delayed sentence, 2 voice
  thins, 3 breaks, 4 cry out, 5 shout/sob; timing 1 hesitation,
  2 long pause, 3 freeze, 4 snap action, 5 rushed flurry; silence
  1 normal shy pause, 2 extended, 3 held silence beat, 4 silence
  after direct question, 5 refusal silence. Split baselines:
  timing 1, silence 1.
- Imagination layer: excluded from R1 cards entirely; in later use
  max 25% of beat, §10.3 cap/budget bind inside imagined slice too,
  "cap is off" withdrawn.
- Remainder formula: expressed = max(primary intensity, release
  intensity) — never sum, no double count when same channel.
  Remainder = charge − expressed; remainder >0 enforced check on all
  capacitor beats. Carried remainder capped by min(5, capacity).
  Initial stored charge at story start = 0 unless sealed otherwise.
- F5 bound named: charge verification is ordinal high-set only;
  ties in sealed charge require owner ranking tie or adjacent swap
  counted agreement, magnitude inside high set remains author-asserted
  bound recorded. Dramatic foils in R1: foils must be restraint-style
  foils only, so style cannot eliminate them; dramatic comparator is
  R3 only.
