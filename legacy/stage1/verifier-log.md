# UAI Stage 1 — Independent Verifier Log

- **Role:** independent verifier + cleanup/consistency checker only. Not the builder. No code/Space edit, no repaint was done.
- **Acting chosen by owner:** “She hears her name, startles, blush grows, answers softly.”
- **Identity reference (owner-passed):** `workspace/your_files/uai-model-sheet/model-sheet-v1.webp`
- **Keys inspected:** `keys/key1-waiting.webp`, `key2-startle.webp`, `key3-blush-hide.webp`, `key4-peek.webp`, `key5-answer.webp` (all 1408×1760)
- **Storyboard checked against:** `workspace/your_files/uai-stage1/storyboard-timing.md`
- **Novelty reference:** static frames `~/workspace/avatars/.frames/static-1797025422350540551-1-{idle,working,making_something,milestone_level_up,waking}.webp`
- **Overall verdict: FAIL — not yet storyboard-faithful.** Identity, hand count, framing/background consistency, and crossfade continuity pass strongly. The failure is acting/cleanup law: the old idle signature (fist-at-chin and/or hair/ear touch) recurs in K1, K3, K4, and K5, which the storyboard explicitly forbids as borrowed pose vocabulary. This is a structured rejection for correction/owner ruling, not a rejection of the character or the sequence concept.

## 1. Per-key inspection

### K1 — `key1-waiting.webp`

| Check | Verdict | Evidence |
|---|---|---|
| Hands = 2 | PASS | Right fist under chin; left hand low, holding cardigan hem. No extra hand. |
| Identity vs model sheet | PASS | Long black hair with blue-grey underside, straight bangs, brown half-lidded eyes, diagonal hatch blush, beige ribbed cardigan with 3 dark buttons and pockets, plaid skirt sliver. |
| Pose reads as waiting (Beat 1) | FAIL | Reads as shy posed waiting, not private life-between. Storyboard Beat 1 requires one thumb smoothing the cardigan cuff, gaze down-side and unfocused, no signature fist-chin pose. K1 instead puts the right fist at the chin and directs the gaze toward the viewer/down-left. |
| Cleanup deviation | FAIL | Fist-at-chin is the old idle/model-sheet signature. It is the main gesture in the opening key. |
| Blush moderate / baseline | FAIL (borderline) | Blush is already moderate-strong with clear hatch lines, close to the later peak. Beat 1 requires only a faint baseline so blush can visibly grow. A crude cheek-region redness proxy (mean R−B, same box all keys) gives K1 71.0 vs K2 76.5 / K3 75.8 — the whole arc is narrow, and K1 starts too high. Proxy is supporting evidence only; the visual read agrees. |

### K2 — `key2-startle.webp`

| Check | Verdict | Evidence |
|---|---|---|
| Hands = 2 | PASS | Both hands clutch the cardigan front at chest height, unevenly. No extra hand. |
| Identity vs model sheet | PASS | Same hair, bangs, eyes, cardigan, skirt, blush language. |
| Pose reads as startle (Beat 3) | PASS | Wide round eyes, small open mouth, both hands pulled protectively to the chest. This is the clearest new acting key. Minor note: the eye widening is larger/more cartoon than the storyboard's “small, shy startle,” but it does read unambiguously as startle rather than fright. |
| Cleanup deviation | PASS | No fist-chin, no hair-touch, no old-loop prop. |
| Blush | PASS | Strong, grown from K1, hatch lines clear. |

### K3 — `key3-blush-hide.webp`

| Check | Verdict | Evidence |
|---|---|---|
| Hands = 2 | PASS | Right fist at chin; left hand at hair/ear. No extra hand. Left fingers are partly in the hair but the hand is countable. |
| Identity vs model sheet | PASS | Same character design and colours; sweat drop on cheek matches model-sheet language. |
| Pose reads as blush-hide (Beat 4) | FAIL | Blush and down-side gaze read, but the body does not hide as storyboarded: no chin tuck/curl inward, no hair curtain, and hands do not clutch the cardigan front. She remains upright in a posed shy stance. |
| Cleanup deviation | FAIL — strongest rejection | Right fist-at-chin **plus** left hair/ear touch is exactly the old idle signature and the model sheet's full-body/HANDS pose. Storyboard: “no fist-at-chin hold-release as the main gesture, no hair-tuck loop” and “No key may borrow a pose from the five original loops.” K3 borrows both halves. |
| Blush peak | PASS | Visually the peak/near-peak blush, with sweat drop. Shyness clearly non-zero. |

### K4 — `key4-peek.webp`

| Check | Verdict | Evidence |
|---|---|---|
| Hands = 2 | PASS | Right fist clutching cardigan at chest; left hand at hair/ear. No extra hand. |
| Identity vs model sheet | PASS | Same design, colours, framing, sweat drop. |
| Pose reads (peek / anticipation) | PARTIAL PASS as acting, FAIL as storyboard naming | Small open mouth, gaze lifted toward viewer, chest clutch: it reads as anticipation / a caught upward look, which could serve Beat 5 or the logged ~5.4s involuntary glance. But it is named “peek,” and the storyboard states for Beat 4: “She does not peek. Peeking belongs to the old milestone loop.” If K4 is meant as hide, it fails; if it is meant as Beat 5 anticipation, it must be relabelled/re-timed as such. |
| Cleanup deviation | FAIL | Left hair/ear touch persists. Right hand is acceptably on the cardigan, so this is a partial, not full, signature recurrence. |
| Blush | PASS | Still strong while looking up; shy floor held. |

### K5 — `key5-answer.webp`

| Check | Verdict | Evidence |
|---|---|---|
| Hands = 2 | PASS with note | Left hand open, palm up, clearly readable. Right hand is behind hair at the side of the head/neck, partly obscured; countable as the second hand, but its fingers/anatomy are not clearly readable. No third hand. |
| Identity vs model sheet | PASS | Same hair, bangs, brown half-lidded eyes, hatch blush, cardigan, skirt. |
| Pose reads as answers softly (Beat 6) | PARTIAL PASS | Open mouth, gaze toward viewer, blush still strong, expression soft: “answering while shy” reads, and shy floor never reaches zero. |
| K5 hand height / gesture | FAIL vs storyboard; owner-decision item | The open palm sits at mid-torso/chest height, offered outward. Storyboard Beat 6 requires hands **lowered**, loosely clasped or lightly holding the cardigan edge, fingers quiet. The raised offering palm reads more presentational/explaining than quiet answering. It is, however, a genuinely new gesture not in the five loops — the owner may accept it as a deviation, but it is not the storyboarded hand acting. |
| Cleanup deviation | FAIL (partial) | Right hand in/behind hair repeats the hair-touch half of the old signature, even though the left offering hand is new. |

## 2. Consistency — framing, background, colours

| Check | Verdict | Evidence |
|---|---|---|
| Same canvas / scale / position | PASS | All five keys are 1408×1760, waist-up, head near top, cardigan hem near bottom, skirt sliver at the bottom edge. Estimated scale/position drift between keys is small, on the order of ~1–2% visually; no key is a different shot size. |
| Background consistency | PASS | Same room in all keys: cream wall, wooden door edge at left, warm window light at right. Supporting measurement: mean absolute pixel difference in a top-left background box between key pairs is only ~1.8–4.1 (0–255 scale), i.e. the background is near-aligned. |
| Colour consistency | PASS | Beige cardigan, black/blue-grey hair, pink hatch blush, navy/grey/red plaid, warm room light are consistent across all keys and match the model sheet palette. |
| Camera law (close when shy / wide when brave) | FAIL in the keys themselves | All keys share essentially the same framing; there is no push-in to close/shy for the hide and no pull-back to wide/brave for the answer. If the Space/machine applies scale animation, that is outside these stills and was not verified here. |

## 3. Novelty vs the five original loops

Original static frames, as inspected:

- **idle:** fist-at-chin + hair/ear touch, seated, green background.
- **working:** headphones + laptop at a desk.
- **making_something:** holding a glowing orb.
- **milestone_level_up:** red cape + plaid star pillow held to the face (hide-peek).
- **waking:** near-identical to idle in the static frame — fist-at-chin + hair/ear touch, seated, green background.

| Check | Verdict | Evidence |
|---|---|---|
| Sequence concept is new | PASS | Waiting → wide-eyed startle with cardigan clutch → blush/hide → lifted gaze → open-mouth answer, in a warm room, is not any of the five loop situations. No headphones/laptop, no orb, no cape/star pillow, no waking stretch appears in any key. |
| Not a replay / re-timed loop as a whole | PASS, bounded | The five-key sequence structure and K2/K5 gestures cannot be obtained by re-timing one original loop. Bound: only static frames of the originals were inspected, not their full motion, so motion-level re-timing cannot be excluded from stills alone. |
| Strict storyboard novelty law (“no key may borrow a pose”) | FAIL | K1 borrows fist-chin; K3 borrows fist-chin + hair-touch (the full idle signature); K4 and K5 retain hair-touch. The new scene is contaminated by the old signature even though the scene itself is new. |
| Props from old loops | PASS | None present. |

**Answer to the novelty question:** the acting sequence is genuinely new in concept and structure — not a replay or re-timed loop — but it does **not** yet pass the storyboard's stricter novelty law, because individual keys reuse the idle pose vocabulary the storyboard banned.

## 4. Continuity for crossfade

| Check | Verdict | Evidence |
|---|---|---|
| Keys same scale/position for crossfade | PASS | Near-identical framing, background, head/shoulder/hem placement (Section 2). Crossfades should morph eyes/hands/blush in place rather than jump the whole figure. |
| Largest morphs | NOTE | Full-frame mean absolute difference is largest for K3↔K5 (~27.1) and K4↔K5 (~22.8), smallest for K3↔K4 (~13.1). Expect the answer transition to show the most hand/face morphing; this is an estimate from stills, not a playback judgement. |
| Beat coverage | FAIL / incomplete | Five keys do not cover seven beats distinctly: there is no separate listening-freeze key (Beat 2), K4's beat identity is ambiguous (Section 1), and there is no return-to-life key (Beat 7). |
| Loop seam (K5 → K1) | FAIL as stills | K5 (mouth open, palm offered, hand in hair) to K1 (mouth closed, fist-chin, hand at hem) is a visible pose change, not the phase-matched living-hold seam the storyboard requires. Machine inbetween/crossfade may soften it; that was not verified here. |

## 5. Structured rejections (what must change or be ruled on)

1. **R1 — K3 full signature recurrence (must-fix).** Remove fist-at-chin and hair/ear touch; Beat 4 hands clutch the cardigan front, chin tucks, body curls inward. Criterion: neither hand at chin nor hair.
2. **R2 — K1 opening signature + blush baseline (must-fix).** Replace fist-chin with the cuff-smoothing habit (or another private waiting habit), gaze down-side/unfocused, and lower blush to a faint baseline so growth to K2/K3 is visible.
3. **R3 — Hair-touch persistence in K4/K5 (must-fix or explicit owner waiver).** If the novelty law stands as written, no key keeps a hand in/at the hair. K5's right hand also needs readable anatomy.
4. **R4 — K5 hand height/gesture (owner decision).** Either lower the hands to clasped/cardigan-edge per Beat 6, or the owner explicitly accepts the raised offering palm as a logged deviation. It should not pass silently as storyboard-faithful.
5. **R5 — K4 beat identity (must-fix labelling/timing).** Declare K4 as Beat 5 anticipation / logged involuntary glance, or replace it; it cannot stand as a “peek” inside the hide beat.
6. **R6 — Beat/seam coverage (must-fix or owner-accepted compression).** Add or account for listening freeze (Beat 2) and return-to-life (Beat 7), and a K5→K1 seam that does not jump pose; or record the 5-key compression as an owner-accepted deviation from the 7-beat storyboard.
7. **R7 — Camera scale law (verify in machine, not in keys).** Push-in/pull-back is absent from the stills. Either the machine demonstrably supplies it, or the keys/storyboard must be reconciled.

## 6. Honest bounds

- **Owner eye is final.** This log judges the keys against the model sheet and storyboard as written. Whether she reads as *her, answering Shariya specifically* — the storyboard's attachment test — is the owner's verdict, not this verifier's.
- **Phone fps unproven.** The Space was rebuilt by the machine builder with a reported audit pass on desktop+mobile and builder p95 ~83 ms on the VM. That is not the owner's phone. No frame-rate, frame-budget, or smoothness claim is made or verified here.
- **Stills only.** Timing, blush growth as motion, hair lag, breath, voice-chart timing, the logged 0.25–0.35s deviation, seam invisibility over repeated loops, and crossfade quality in playback were not verified; only the five key stills, the model sheet, the storyboard, and the five original static frames were inspected.
- **No Space/code inspection.** Per role, nothing in `uai-first-organ` was opened, edited, or judged.
- **Measurements are supporting estimates.** Pixel-difference and cheek-redness numbers are crude proxies computed from the stills; verdicts rest primarily on visual inspection.

---

## Recheck — retakes 2/2 (K1 + K3 repainted; K2/K4/K5 unchanged)

- **Scope:** independent verifier recheck only. New `keys/key1-waiting.webp` and `keys/key3-blush-hide.webp` inspected fresh; K2/K4/K5 re-inspected as unchanged. No Space/code inspected or edited.
- **Recheck verdict: PASS-with-logged-deviations.** The two must-fix rejections (R1 K3 full idle signature, R2 K1 opening signature + blush baseline) are fixed in the repainted keys. This is not a claim of full storyboard faithfulness: the remaining deviations below stand, and the owner eye is final.

### New K1 — `key1-waiting.webp`

| Check | Verdict | Evidence |
|---|---|---|
| Hands = 2 | PASS | Both hands low at the cardigan hem, fingers quiet and readable; right hand resting over the hem, left hand hanging at the cuff/hem. No extra hand. |
| Identity | PASS | Long black hair with blue-grey underside, straight bangs, brown half-lidded eyes, beige ribbed cardigan with 3 dark buttons and pockets, plaid skirt sliver — same character as K2/K4/K5 and the model sheet. |
| Idle signature removed? | PASS | No fist-at-chin, no hair/ear touch. Neither hand is near the face or hair. |
| Pose reads as waiting (Beat 1) | PASS with minor note | Gaze down-side and unfocused, small closed mouth, hands low and idle: reads as private life-between waiting, not posed shyness. Minor note: the storyboarded thumb-smoothing-the-cuff habit is not literally shown; the hands rest at the hem instead. Acceptable waiting acting, logged as a small deviation, not a signature recurrence. |
| Blush baseline | PASS | Only a faint pink wash on the cheeks, no hatch lines — a true baseline from which blush can visibly grow. |

### New K3 — `key3-blush-hide.webp`

| Check | Verdict | Evidence |
|---|---|---|
| Hands = 2 | PASS | Both fists clutch the cardigan front at waist height, pulling it closed. Both hands countable and readable. No extra hand. |
| Identity | PASS | Same hair, bangs, brown eyes, cardigan, skirt, sweat drop on cheek. Minor continuity note: 4 cardigan buttons are visible here vs 3 in K1/K2/K4/K5 — a small costume-count drift, visible on close inspection, not an identity break. |
| Idle signature removed? | PASS | No fist-at-chin, no hair/ear touch. Both hands are on the cardigan front, as Beat 4 requires. The full-signature recurrence (R1, the strongest rejection) is gone. |
| Pose reads as blush-hide (Beat 4) | PASS | Chin tucked down, shoulders curled inward, gaze down-side, small wavy mouth, hands clutching the cardigan closed. She hides with the body, not only the blush. No peek. |
| Blush peak | PASS | Saturated red blush across both cheeks and nose bridge with hatch lines — visually the peak of the sequence. |

### Blush arc K1 → K3

| Check | Verdict | Evidence |
|---|---|---|
| Faint → peak growth | PASS | K1 faint wash, no hatch → K2 strong hatch blush with startle → K3 saturated peak. The arc that previously started too high (old K1 proxy 71.0 vs K3 75.8) now has a real floor. Supporting proxy (mean R−B, same cheek box all keys): K1 64.2, K2 83.1, K3 75.4, K4 77.7, K5 77.3. Bound: the fixed box under-reads K3 because her tucked head sits lower in frame; the K3 peak verdict rests on visual inspection (saturation + coverage + hatch), the proxy only supports K1-now-lowest. |
| Shy floor never zero | PASS | K4/K5 blush remains strong while gaze lifts and mouth opens to answer. |

### Continuity across all five keys

| Check | Verdict | Evidence |
|---|---|---|
| Framing / background / colours | PASS | All keys 1408×1760, same waist-up framing, cream wall, wooden door edge left, warm window light right, same palette. New K1/K3 match the unchanged keys' shot; no key is a different scale. |
| Crossfade continuity | PASS, bounded | Head/shoulder/hem placement stays near-aligned; transitions should morph eyes/hands/blush in place. Largest hand travel is now K1 (hands low) → K2 (hands at chest) and K3 (waist clutch) → K4 (chest clutch + hair touch); stills estimate only, playback not judged. Loop seam K5 → K1 remains a visible pose change (open palm + hand in hair → hands low, mouth closed) — improved on the K1 side, not eliminated. |
| K2 unchanged | PASS (as before) | Wide eyes, small open mouth, both hands clutching cardigan at chest; no idle signature. |
| K4 / K5 unchanged | Deviations stand | See below. |

### Remaining logged deviations (not fixed by these retakes)

1. **K4/K5 hair-touch partial signature (R3 stands).** K4 left hand at hair/ear; K5 right hand in/behind hair with partly unreadable fingers. The idle signature is removed from K1/K3 but not from the sequence. Owner waiver or future retake required if the novelty law stands as written; retakes are now 2/2 spent.
2. **K5 offering palm (R4 stands).** Open palm at mid-torso, offered outward, vs storyboarded lowered clasped/quiet hands. Genuinely new gesture; owner decision.
3. **K4 beat identity (R5 stands).** Still named "peek"; must be declared Beat 5 anticipation / involuntary glance in timing, or ruled on.
4. **5 keys / 7 beats (R6 stands).** No separate listening-freeze (Beat 2) or return-to-life (Beat 7) key; compression not yet owner-accepted on record here.
5. **Camera scale law (R7 stands).** No push-in/pull-back in the stills; machine-supplied or not was not verified in this recheck.
6. **Minor new notes:** K3 shows 4 cardigan buttons vs 3 elsewhere; K1 waiting habit is hands-at-hem rather than thumb-smoothing-cuff.
7. **Phone fps unproven.** No frame-rate or smoothness claim is made; desktop/VM numbers are not the owner's phone.
8. **Owner eye is final.** Whether she reads as *her, answering Shariya specifically* is the owner's verdict. This recheck passes the repainted keys against the model sheet and storyboard as written, with the deviations above logged — it does not pre-empt that verdict.
