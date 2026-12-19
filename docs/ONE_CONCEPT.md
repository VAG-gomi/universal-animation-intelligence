# ONE CONCEPT — Purpose: what a movement is FOR

Owner 2026-12-19: target one concept UAI / every code does not
understand, make each connection understandable. That is the fix.

## The one concept

**PURPOSE (intention as goal-state).** A movement's meaning is
not its pixels, flow, speed, or style numbers. It is:

> start state → target relation/end state, served by named body
> parts, in a direction, with a timing shape, a stop condition,
> and a definition of what counts as wrong.

Examples (plain):
- bow = head/torso go down toward the other person, hold, return.
  Wrong: sideways sway, no return.
- hello = hand rises toward viewer, waves, lowers. Wrong: hand
  rises but never waves; body dances instead.
- jump = whole body leaves ground up, lands back. Wrong: arms up,
  feet never leave.
- dance = rhythmic repeated body movement to a beat. Wrong: one
  sway, no repetition.

## Evidence no code has it (OBSERVED)

- planner.py: word → keyword → hand preset. "hello" is a stopword;
  unknown action defaults to idle. No target relation checked.
- fullstack/core.py: verb → one desire scalar (dance=.7, jump=.75).
  A number is not a purpose; construction copies seen video.
- race50 laban_descriptor: 10 statistics (weight/time/space/flow/
  excursion/reach/spacing/return/secondary/hold). Smoking gun:
  essentially invariant to permuting the 12 parts, swapping which
  part moves, reflecting direction. It literally cannot represent
  hello (hand up+oscillate) vs bow (torso down+hold); z-vectors
  only request more/less, faster/slower, longer/shorter hold.
  B4 sanity passed while owner saw nothing: metrics never test
  action identity.
- one_core_test/run.py: owner words → hand-invented Z vectors.
  Nobody derived dance/jump/hello/bow from body meaning; library
  chunks contain none of those actions, system could not say so.
  Result owner: "Nothing happened."
- Predictors/feedback/organs (races40-53, preunseen, feedback,
  organ vector): optimise amount/error. Direction cos ~0 because
  numbers never said where movement must arrive. Freeze = safest
  average; melt = forced amount, wrong destination.
- Shuffled controls repeatedly equal/beat main: if purpose were
  represented, shuffling purpose must destroy result. It does not,
  because purpose is absent, not shuffled.

Alternatives ruled weaker: direction (symptom — direction toward
what?), timing/camera clock (when, not why), fear-body (one
purpose family), anatomy (which part, not what for), data shortage
(real bound, but more unlabelled numbers still lack purpose).
Purpose is upstream of all five.

## Connection map — every component to the one concept

| Component | Understands now | Missing purpose connection |
|---|---|---|
| TRACE eye / S_t | what moved, where, when | label each trace with purpose it served + end state reached |
| Rig K=12 | screen parts move | parts need roles in purpose (hand serves hello; torso serves bow); anatomy UNKNOWN bound stays |
| Motion graph chunks | real movement pieces, seams | chunk library indexed by purpose + start/end state, not only style stats; abstain if purpose pieces absent |
| Warp own pixels | moves her pixels | servant only: executes purpose path; never decides |
| Predictors/JEPA | next numbers | predict progress toward target state; error = distance to purpose, not pixel average |
| Fear/camera clock | shrink, hold/snap amounts | fear = purpose conflict (approach vs hide); clock = timing shape inside purpose |
| MAF | mechanism vs memorised artifact | mechanism = purpose law across loops; artifact = loop style |
| LHE ledger/EIG | commit, choose query | hypotheses = candidate purposes; EIG picks moment that separates purposes |
| CFHM contagion | which parts move when | spread order follows purpose roles (gaze→shoulder→hand for shy hello) |
| Aigrim consolidation | merge specialists | consolidate per purpose, not per loop |
| Fullstack executive | keyword + desire scalar | executive owns purpose object: target, parts, timing, stop, wrongness; organs report progress to it |
| Identity/anatomy observer | same girl? | observer only, never gate (law kept); checks purpose did not break her |
| Feedback loops | amount correction | feedback = purpose progress error per section (closer/farther from target), never gain alone |
| Owner eye | final judge | labels purpose success/failure per section; those labels teach purpose, not amount |

One shared object passes through all: PURPOSE {trigger, word,
start, target relation/end state, avoid state, toward whom,
lead/serving/forbidden parts, timing shape, stop, wrongness,
owner success test, confidence/UNKNOWN}. Frozen in plain
English before generation; abstain if unknown. Each connection
reads/writes named fields. No field, no connection.

Purpose is NOT a 15th organ or another scalar (that repeats
races51-53). Only two components consume it as a decision:
executive/planner authors the packet (or abstains), motion
graph chooses/abstains chunks by purpose. Everything else
measures, times, renders, records — or is removed from core:
JEPA prediction, fear/clock gain, MAF psi, CFHM hazard scaling,
Aigrim consolidation, feedback gain, efficiency, verb→keyframe.
Feedback kept only as owner labelling/curation of chunks by
purpose ("served it? wrong part? too much fear?"), never gain.

## Narrowing (verifier, anti-tautology)

Purpose must not swallow everything. Testable split:
- Purpose SELECTS and CHECKS: target relation/end state,
  serving/forbidden parts, stop condition, abstention.
- Real recorded chunks SUPPLY direction, timing, excursion.
- Purpose never invents direction from nothing (cos≈0 refutes
  that at current data). Concept missing + data sparse: both
  bounds real, neither alone sufficient.

## Smallest test: understanding vs decoration

No new organ, no training; existing chunk library + warp.
1. Freeze/hash plain-English mapping before generation: two
   opposite purposes same seed (shrink-and-settle vs
   rise-and-open), one unseen paraphrase, mapping rules.
   Owner confirms word meanings before seeing output.
2. Spec first: per prompt emit goal spec only (parts, direction
   signs, timing shape, end/stop, abstain) before any pixels.
3. Generate by chunks only from that spec.
4. Blind arms: true-word vs shuffled-word vs wrong-word
   (opposite spec); owner picks match + melt flag, no arm names.
5. Abstain probes dance/jump: outside library → UNKNOWN, never
   confident invention.
6. Mechanical end check: final part/COM displacement matches
   frozen spec, spacing in [0.5,1.5], end/return met;
   wrong-word arm must fail that prompt's end check.
Pass: owner true-word ≥3/4 incl. paraphrase; end check true
pass / wrong fail; both abstains; no majority melt.
Kill: true ≤2/4, shuffled = true mechanically, dance/jump
confident generation, or mapping retuned after outputs →
word is decoration; stop, add no organ.
Bound: pass proves executable word→goal→chunk interface, not
self-learned meaning if mapping hand-authored; paraphrase +
abstention separate understanding from dictionary trick.
Q1-Q4 still owner-pending; step3 FAIL stands; likeness UNKNOWN.

## Short card for owner

One missing concept: PURPOSE — what movement is for.
Every code has numbers; none knows destination.
Bow/hello/jump/dance failed because word never became
target body state. Fix: one purpose object through every
connection; test understanding first, generate after.
