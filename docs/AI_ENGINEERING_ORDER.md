# AI Engineering Order — Newborn UAI v2

Owner ruling 2026-12-19: create an AI engineering order, start
step 1. V2 draft parts taken into newborn core; rest later.
Short card first, full order after. Evidence labels kept:
CONSTRUCTION = proposal, IMPLEMENTATION = code exists,
EXPERIMENTAL = measured, UNKNOWN = not established.

## Short card (owner-readable)

> She is a newborn, not a finished machine. One core: PURPOSE.
> Build in order, one step earns the next:
> 1 Representation — one shared notebook every part can read.
> 2 World model — what exists, where, what changed.
> 3 Watch + practise — repeat sections until material learned.
> 4 Purpose/language — word becomes target body state.
> 5 Executive — chooses who works, in what order.
> 6 Construction — make movement, own pixels, no melt.
> 7 Verification/repair — check, fix, retrain sections.
> 8 Memory — separate notebook / skill / foundation.
> 9 Production — editable project out, not only video.
> No step claims acting. Owner eye decides acting.

## Why this order (diagnosis kept)

Races21-53: creation attempted before sections existed.
Watch/practise/dream/review-repair/retrain were never written.
Amount fixes traded freeze for melt; direction cos ~0.
Purpose missing: word never became target body state.
Newborn reach-the-mark PASS bounded (true .85, shuffled .00)
proves goal-conditioned retrieval only, not acting.
V2 adds missing architecture; newborn PURPOSE stays core
inside v2 so v2 does not become an organ pile again.

## Parts taken from v2 / left for later

TAKEN now, in order below: shared representation (HUAR-lite),
world model, language->purpose, executive, memory separation,
training phases, verification/revision loop, production
interface (editable data out).
LATER, gated: many specialist engines as separate networks,
3D construction, big foundation model, audio engine,
creative engine beyond purpose packets. Each later part needs
its own step, bars, and owner ruling. No organ added to
rescue a failed step (kill rule from redesign).

## The order

### Step 1 — Representation foundation (STARTED 2026-12-19)
One shared hybrid representation R_t, explicit slots:
semantic / visual / spatial / motion / temporal /
production / audio. Not one embedding: coordinates, timing,
part identity, keyframes stay readable. Unknown slot =
Unknown abstention, never invented filler.
Contract: encode -> decode roundtrip exact for explicit
slots; same motion from video-derived chunk and from
motion-data array gives same motion slot; shuffled parts /
reversed time are detected as different, not silently equal.
Gate: tests + falsifiers pass. Claim ceiling: notebook
integrity only. Not understanding, not acting.

### Step 2 — World model (scene state)
S_t = objects, geometry, poses, motion, camera, events,
constraints, uncertainty. Servant state tracker over R_t;
predict future only with uncertainty label, never as fact.
Gate: state-swap test — change one object/goal, only its
state changes; shuffled state detected.

### Step 3 — Watch + practise sections (training phases A/B)
Watch: repeated replication of recorded sections until
material retained (not once). Practise: action-labelled
small set, purpose packet attached per section.
Dream: rollout own errors in warp sandbox, cycle back.
Gate: section retention after delay/interference vs
single-exposure control; shuffled-section control worse.

### Step 4 — Purpose / language
Word -> PurposePacket (target body state, serving parts,
timing, stop, wrongness) or Unknown abstain. Owner confirms
packet meaning before generation (spec gate).
Gate: opposite purposes diverge, paraphrase converges,
outside-library words abstain (dance/jump/hello/bow today).

### Step 5 — Executive + adaptive computation
Chooses engines/order/compute; local change stays local
(do not reconstruct whole animation for one part).
Gate: routing ablation — wrong routing measurably worse;
local edit leaves unaffected regions unchanged.

### Step 6 — Construction
Chunk composition under purpose, warp own pixels, finer
local flow + occlusion fill from her own panels later.
Gate: melt/freeze judged by owner eye + spacing/direction
bars; identity observer never gate (law).

### Step 7 — Verification / repair / retrain
Independent checker inspects output, localises error,
revision loop, verified corrections become training sections.
Gate: planted defects detected; repair improves held section
without retuning burned sections.

### Step 8 — Memory separation
Foundation / specialised / adaptive / external / working
state separate, update permissions explicit. Learning !=
foundation update. Gate: project correction does not leak
into foundation; reusable pattern does transfer.

### Step 9 — Production interface
Editable project out (keyframes, curves, layers, purpose
packets, ledger), not only rendered video. Gate: roundtrip
project -> edit one key -> re-render, rest unchanged.

## Standing laws (all steps)
Forever-2D screen; warp own pixels, code never paints her;
identity observer never gate; purpose selects/checks, real
recorded chunks supply direction; abstain over invention;
pre-register bars, shuffled controls, honest FAIL kept;
burned sections never retuned; Q1-Q4 acting-data ruling
still owner-pending, silence is not yes; likeness/anatomy
UNKNOWN; step3 unseen-acting FAIL stands until earned;
owner eye final at every gate.

## Step 1 status
See REPRESENTATION_STEP1.md (implementation + results) and
team handoffs VERIFIER/RESEARCHER/REVIEWER_REPRESENTATION_STEP1.
