# RESEARCHER — Dream-Replication Test (UAI)

Role: RESEARCHER only. No build, no score, no protocol frozen here.
Owner idea, in his framing: animate learned from replication, dream-like
and clear; extra tools/organs make UAI strong. This note translates that
into organs UAI already has, organs it is missing, an honest bound, and
the smallest test that could prove or kill the idea.

## Short plain card

> Replication taught her exact movement. A dream organ would let her
> practise *inside herself* first: imagine the movement on her own rig,
> check it, fix it, only then show it. Clear dream = dream in pose/packet
> numbers she can inspect, not melting pixels. Extra organs help only if
> each has one job, one input, one output, and a control that can fail it.
> Dreaming does not prove consciousness. Smallest test: combine two known
> movements she has never combined (wave + bow), dream it first, and beat
> a no-dream twin — or the dream organ earns nothing.

## 1. What "dream" can mean — three different machines

Do not mix these; they have opposite effects on UAI's standing rules
(identity permanent, never blocky/melt, abstain, eye is final judge).

| Dream kind | How it works | Fit for UAI |
|---|---|---|
| **Pixel diffusion dream** (video generation) | A VAE compresses frames to a spatiotemporal latent volume; a denoiser/DiT removes noise from the whole volume at once, steered by text/image conditioning; temporal attention tries to keep identity. Known failures: identity drift, flicker, melting hands — coherence is statistical, never enforced; no rig, no bones, no abstain, no exact replication. | **Reject as the organ.** It dreams *pictures of* a character, not *her body*. It cannot replicate exactly, cannot be verified bone-by-bone, and identity is exactly what drifts. At most a reference tool outside UAI, never her motor. |
| **Latent world-model dream** (Ha & Schmidhuber World Models; Dreamer line) | Encoder compresses observation to latent `z`; learned transition predicts `z' = f(z, action)`; agent rolls the model forward in imagination, scores imagined futures, trains/chooses inside the dream, acts only on the winner. Errors compound over horizon; short horizons + real-data re-anchoring are the standard guard. | **Right shape, wrong space if copied literally.** UAI does not need a pixel latent; it already has a clear state space: purpose packets + joint/rig pose. |
| **Rig-space dream (proposed for UAI)** | Rollout in pose/packet space: current pose + purpose packet → imagined pose sequence on the actual rig bones → Step-7-style verifier checks the imagined clip → repair/abstain → only then render. Every imagined frame is inspectable numbers (bone angles, hand height, reversals), so the dream is *clear* in the owner's word. | **This is the testable version.** Replication supplies the primitives; the dream composes/transforms them before acting; the verifier is the waking check. |

Sources (web, mechanism only, no authority over UAI rules):
video latent diffusion / temporal attention / identity drift —
https://tiptoeingmeme.com/blog/how-ai-video-generation-works ,
https://rtfm.ffreitasb.cc/05_VIDEO_GENERATION_SPATIOTEMPORAL_DATASHEET/ ;
world-model dream rollout `z' = f(z,a)`, Dreamer imagination —
https://www.reinforcement-learning.com/kb/world-models ,
https://notes.amittai.studio/reinforcement-learning/modern-deep-rl/model-based-rl-part-2 ;
motion composition (state machine = discrete modes, blend trees =
continuous variation, additive per-bone layers compose independent
regions; motion matching = retrieval, regression over-smooths/skates,
diffusion misses spatial targets) —
https://github.com/rondorkerin/gamestack/blob/HEAD/docs/research/round3-technical/T3-animation-systems.md ,
https://arxiv.org/pdf/2201.06701 (motion in-betweening from keyframes).

## 2. Connection blueprint — organs UAI already has

State carried in (not re-proved here): executive PASS (choosing only,
240/240, 41/41 after independence anchoring; `docs/EXECUTIVE_LEDGER.md`
records the pre-anchor PARTIAL 40/41 — the anchor step is what closed
it), purpose hello = greeting wave (owner ruling), Neve #1833 CC0 kept
as generic base (`docs/OPEN_SOURCE_CHARACTER.md`: 9,101 tris, 69 skin
joints, 16 measurable morphs, smooth not blocky, **not her**, likeness
UNKNOWN, eye UNJUDGED), Step 7 verifier PARTIAL-mechanical
(`docs/STEP7_NEVE_BUGS.md`: 21/21 cells mechanical, capped by stand-in
plan + independence attestation pending; Step 8 not earned), practise
spacing objective evidence (`docs/CLEAN_PRACTISE2.md`: spacing+direction
objective beats MSE ablation on spacing by ~0.42–0.44 across F1/F2/F3,
verdict FAIL 1/3 exams kept), unseen acting FAIL stands (Step 3;
purpose Step 4 FAIL, `docs/PURPOSE_STEP4.md`: packets hand-authored,
Exam P fresh targets 0/5, selector=end-check tautology named).

| Organ (existing) | Input | Output | Dream-replication role |
|---|---|---|---|
| Replication / recorded chunks (panel replica 100% PASS 5 loops — codec/measurement bound; practise2 library 1,666 sections) | Recorded motion (100STYLE/ACCAD/CMU-conditional), avatar loops | Exact chunk / section library, hashed IDs | The dream's raw material. Replication = memory; dream must *use* it, not replace it. |
| Practise predictor (clean_practise2, 27 params) | Pose context (canonical joints, root excluded, no label) | Next-pose prediction with spacing ≈0.89–0.91, direction cos ≈0.38–0.45 on fresh exams | Closest existing thing to a transition model `f(z,a)` — but it predicts continuation, not purpose-driven composition, and has no rig/Neve output. Candidate seed for dream transition, not yet a dream. |
| Purpose packet (Step 4, hand dictionary, Track H-pending) | Word | Packet: serving/forbidden joints, target relation, timing, stop, wrongness predicates — or abstain (hello/dance/sit abstained before hello ruling; dance/sit still abstain) | The dream's *intention*: what the imagined clip must arrive at. Weakness carried: packets not owner-confirmed, not learned language, fresh-target prediction NOT ESTABLISHED. |
| Executive (Step 5) | Task graph, goals, UNKNOWN slots, budget | Routing/status/nodes/cost, abstain, conflict winner/loser named | Chooses *whether* to dream, which organs, when to stop/abstain. Proven gap: `route_task` emits **no** packet fields (amplitude, key event, serving bones, tolerances) — Step 7 had to use stand-in-labelled plans. |
| Neve rig + authored clips (open_source_character, step7_neve_bugs) | Bone tracks (hello/walk/bow, 56–58 frames @24fps) | Rendered clip; measurable hand reversals, excursion, skate, freeze runs | The body the dream is *about*. Geometry frozen (hash-verified per cell); pose only. Generic, not her. |
| Step 7 verifier/repair | Plan packet + candidate clip | Detect freeze/shallow/foot-skate/wrong-word/shuffled, localise span, repair 1 round, or abstain; clean = no false alarm | The waking check, reusable *inside* the dream: verify imagined clip before rendering. Proven on authored clips; not yet on composed/novel clips. |
| Ledger / freeze / sealed exam discipline | Protocol, hashes, calibration vs sealed split | Burned sets, no retune after scoring | How a dream claim stays honest: dream parameters sealed, calibration ≠ exam, failures kept. |

Connection map (proposed flow, dashed = missing):

```
word ──► purpose packet ──► executive (dream? abstain? budget)
                              │
replication library ──► [DREAM ROLLOUT: compose/transform chunks
practise predictor  ──►  in rig pose space, imagined clip]
                              │
                    [COMPOSER: additive layers / in-between]
                              │
                    Step7 verifier on imagined clip ──► repair / abstain
                              │ pass only
                    Neve rig render ──► owner eye (final, blind)
```

## 3. Missing organs — each must earn its place

"Extra tools/organs make UAI strong" is true only under the standing
discipline: one job, declared input/output, a rival/control that can
fail it, no organ deciding purpose by the back door (newborn core rule:
no predictors/feedback/organs deciding purpose). Ranked by blocking:

1. **Plan-packet emitter (executive → motor bridge).** Blocking, already
   proven missing in Step 7 §9. Input: executive routing + purpose
   packet. Output: full motor plan (serving bones, amplitude target/unit,
   key event, timing, tolerances) or abstain. Without it every dream
   test runs on stand-in plans and caps at PARTIAL.
2. **Dream rollout organ.** Input: start pose + plan packet + chunk
   library (+ practise predictor as transition prior). Output: imagined
   pose sequence + uncertainty/abstain flag, *before* any render.
   Must be able to say "I cannot imagine this" (dance/sit/novel word).
3. **Composer.** Input: ≥2 known primitives with disjoint serving-bone
   sets (e.g. arm wave + spine bow) or a declared transform (tempo/
   amplitude). Output: one clip via additive per-bone layers +
   in-betweening at seams. This is where novelty lives; replication
   alone cannot produce an unseen combination.
4. **Retarget bridge (canonical practise space → Neve rig).** Practise2
   predicts canonical joints; Neve clips are authored bone tracks.
   Nothing yet carries a predicted/composed pose onto Neve's 69 joints
   with foot-contact/skate control. Without it, dream stays skeleton-only.
5. **Independent semantic end-check.** Step 4's named tautology:
   selector maximised the same predicates the end-check tested.
   Dream verifier must include a check the composer did not optimise
   (hidden-label identity, owner blind goal-ID, or held-out predicate set).
6. **Segment timing.** Step 4 Exam P failed on fixed windows misaligned
   with transition clips. Dream needs predeclared whole-clip purpose-
   window search, declared before scoring.
7. **Consolidation / practise scheduler (later, not smallest test).**
   Which chunks to re-practise, spacing of repetition — practise2 showed
   repetition dose not proven to help (≥5% val rule unmet); do not build
   a "sleep consolidation" organ until a dream test shows something to
   consolidate. Naming it now would be organ-collecting, not strength.

Explicitly **not** missing / not to add: pixel video generator as motor,
face/likeness organ (likeness UNKNOWN, left sketch permanent, Neve is
not her), consciousness organ (see §4), Step 8 anything (not earned).

## 4. Honest bound — consciousness is NOT testable here

- A dream rollout, however clear, is a mechanism: imagine → verify →
  act. World-model literature uses "dream/imagination" for exactly this
  mechanism with no consciousness claim attached.
- No behavioural test in this programme can distinguish "she experiences
  the dream" from "a transition model rolled forward and a verifier
  checked it." Both predict identical clips, identical abstentions,
  identical failures. A claim that no possible result could refute is
  not a test result; it must not be scored, charged to solar, or used
  to promote any verdict.
- Licensed claim ceiling for any dream test: *"purpose-conditioned
  imagined composition, verified before acting, on a generic rig,
  eye UNJUDGED until owner blind judging."* Not licensed: conscious,
  dreaming like a human, understanding purpose, acting, likeness,
  newborn learning — same ceiling discipline as newborn core and
  practise2 bounds. Owner may hold the larger belief as direction/
  philosophy; the exam can only ever pay out the mechanism claim.
- Same bound for "clear": clarity is testable only as inspectability
  (every imagined frame = named bone values, verifier spans, repair
  rounds) — not as vividness of inner experience.

## 5. Recipe — smallest test that can prove or kill it

One combination, two known primitives, dream vs no-dream twin.
Nothing else. (Recipe only — protocol freeze, bars, and sealing are
verifier/owner steps, not done here.)

- **Task:** "hello-bow" — greeting wave (hello ruling) *while* bowing.
  Wave primitive known (Step 7 hello: ≥2 hand reversals, excursion
  ≥0.08 m, raised fraction ≥0.80 — reuse those bars), bow primitive
  known (spine serving bones, head forward/drop/hold). Serving sets
  are near-disjoint (arm vs spine), so additive composition is the
  honest mechanism. The *combination* has never been authored,
  practised, or scored — that is the unseen part. Dance/sit/novel
  word remain abstain probes.
- **Arms (same library, same packet, same capacity):**
  A. Dream: rollout imagines composed clip → verifier checks imagined
     clip → repair ≤1 round → render.
  B. No-dream twin: direct composer output rendered with no imagined
     verification/repair loop. (If A does not beat B, dream earns 0.)
  C. Replication-only control: nearest single chunk (wave alone or bow
     alone) — must fail the combined predicates, proving composition
     was necessary.
  D. Controls: shuffled-word, wrong-word (walk packet), freeze,
     shuffled-frames — must fail/abstain as in Step 7 discipline.
- **Freshness:** combination parameters (bow depth, wave tempo/phase
  offset, start pose) sealed before scoring, calibration on a different
  combination (e.g. wave+stand-still) so calibration ≠ exam; scored
  once; burned after. Plan packet must come from organ #1 if built,
  else stand-in-labelled and verdict capped PARTIAL-mechanical —
  declared up front, not discovered after.
- **Bars (predeclare exact numbers in protocol):** both predicate sets
  pass in the same clip (wave reversals/excursion/raised + bow
  drop/hold), continuity/boundary jump within Step 7 limits, skate
  <0.02 m, geometry hash unchanged, abstain probes 3/3, A beats B on
  a named margin (e.g. B fails ≥1 predicate that A's repair fixes, or
  A passes with fewer boundary violations), independent end-check
  (held-out predicate or owner blind goal-ID: wave+bow vs wave vs bow).
- **Eye:** owner blind judging is final for acting; mechanical PASS
  without eye = PARTIAL-mechanical at most, eye UNJUDGED stated.
- **Kill criteria:** A = B (dream loop adds nothing) → dream organ not
  earned, keep composer only. C passes → task was replication, not
  composition, test invalid. Controls pass → measurer wrong section.
  Any likeness/consciousness wording in result → claim rejected
  regardless of numbers.
- **Cost bound:** one combination, ≤56-frame clips, existing Neve rig
  and Step 7 verifier code paths; no new data download, no GPU claim,
  no form change. If retarget bridge (#4) is absent, run skeleton/
  bone-track only and say so — do not dress authored tracks as learned.

## 6. What this does not authorise

Building any organ, freezing a protocol, scoring, Step 8, acting or
likeness claims, uploading owner material anywhere, or treating the
dream metaphor as evidence. Next step if owner rules: verifier freezes
the smallest-test protocol (bars, sealing, independence) before builder
touches code — same order that kept Step 7 honest.
