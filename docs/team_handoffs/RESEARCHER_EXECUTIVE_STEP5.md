# RESEARCHER — Executive Step 5 connection map (newborn UAI)

Role: researcher / connection mapper only. No code built, no
protocol frozen, no bars set here (verifier's job). Sources read:
`docs/AI_ENGINEERING_ORDER.md` Step 5 + standing laws;
`src/uai/newborn/{contracts,core,representation,world,practise}.py`;
`docs/{REPRESENTATION_STEP1,WORLD_MODEL_STEP2,WATCH_PRACTISE_STEP3,
PURPOSE_STEP4,BOW_WAVE2,CLEAN_PRACTISE2}.md`, plus selector-fix /
direction-selector verdict lines. Evidence labels:
OBSERVED = in code/doc read; INFERRED = design consequence;
UNKNOWN = not established.

## Short card (owner-readable)

> Step 5 executive is a traffic controller, not a new brain.
> PURPOSE still decides where she must arrive. The executive only
> decides: which existing servant works, in what order, on which
> parts, with how much compute — or "don't know, stop."
> A small change to one part must not rebuild the whole animation.
> It must never use the failed future-guessing or failed word
> selectors as if they were true. Not acting, not likeness.

## 1. What Step 5 is, and is not (OBSERVED)

Engineering order, Step 5: "Executive + adaptive computation —
chooses engines/order/compute; local change stays local (do not
reconstruct whole animation for one part). Gate: routing ablation
— wrong routing measurably worse; local edit leaves unaffected
regions unchanged."

Therefore the executive's product is a **plan** (route + order +
scope + budget + abstentions), not movement, not a purpose, not a
prediction. Construction is Step 6, verification/repair Step 7,
memory separation Step 8 — the executive may *schedule* servants
from earlier steps, it may not absorb later steps' claims.

Anti-organ-pile rule (order doc: "No organ added to rescue a
failed step"; "PURPOSE stays core inside v2 so v2 does not become
an organ pile again"): the executive is **one deterministic router
function + a frozen plan record + ledger entries**. No learned
router, no new embedding, no specialist engines, no second
representation. If a route needs a capability that does not exist
as a servant, the route is `Unknown`, not a new organ.

## 2. Connection map

```
owner word / edit request
        |
        v
[core.author_purpose]  word -> PurposePacket (hash-frozen,
        |               owner-confirmed) | Unknown  ---- abstain route
        v
[representation.Record]  shared notebook R_t (7 slots, provenance,
        |                Unknown slots) — executive reads, never edits
        v
[world.observe + world.consistency]  S_t tracker fields only:
        |   objects/geometry/poses/events/constraints/uncertainty;
        |   consistency verdict.  (world.predict: QUARANTINED, §4)
        v
   EXECUTIVE route()  ---- reads packet + record hashes + S_t +
        |                  request scope; writes Plan | Unknown
        |                  + Ledger entry. Decides NOTHING about
        |                  purpose, direction, or pixels.
        +--> route A: abstain (Unknown, reason)          [no compute]
        +--> route B: local chunk choice, one part/window
        |             [core.choose_chunk on scoped library]
        +--> route C: full chunk choice (all parts in scope)
        |             [core.choose_chunk, declared wider budget]
        +--> route D: practise scheduling (offline; sections
        |             repeated, worst-section review list)
        |             [practise.train_arm repeated arm only, §3]
        +--> route E: conflict -> owner ruling request
        |             (packet change needs re-confirmation)
        v
   Plan handed to Step 6 construction later; warp_servant /
   measure_endpoint remain servants, identity report never a gate.
```

Connection rules that keep it one core, not a pile (INFERRED from
contracts in code):

1. **Purpose enters once, hash-bound.** Executive receives a
   `PurposePacket` (contracts.py: frozen, `packet_hash`,
   `confirmed_by_owner`) or `Unknown`. It may not author, widen,
   shrink, retime, or re-target a packet; any such change is a
   new packet needing owner confirmation (`author_purpose`
   requires `confirmed_by_owner`, core.py). The executive checks
   `packet_hash` against the Record semantic slot
   (`representation._slots` stores word/packet_hash/lead_part)
   and abstains on mismatch — notebook and packet must agree.
   Note OBSERVED gap: semantic slot does **not** carry
   `target_disp` (world.py `_goal` comment says so), so the packet
   object itself must travel beside the Record; the executive
   must not reconstruct a target from the notebook.
2. **Representation is read-only shared state.** Executive reads
   slots/provenance/hashes (`Record`, `decode_explicit`,
   `compare`); a slot that is `Unknown` (audio always; visual /
   spatial when absent) routes around that servant or abstains —
   never fills the slot. Visual/identity slot is never read for a
   routing decision (Step 1 B7, world B9: visual swap must leave
   output identical; executive inherits this as a testable law).
3. **World model is a tracker servant, not an oracle.**
   `observe()` fields the executive may use: constraints
   (`safe_warp_ok`, `panel_bounds_ok`, `goal_distance_px`),
   events (hold/peak/reversal/arrival/violation), per-object
   `uncertainty_px` (declared heuristic `1+2*jerk+0.5*speed`),
   goal/Unknown, camera = declared fixed-panel assumption with
   camera motion `Unknown`. `consistency()` verdict gates routing:
   inconsistent history -> abstain/repair route, never plan over
   shuffled material. Locality comes from `DEPENDENCY_GRAPH`
   (single-object swap touches only that object's fields; goal
   swap only goal fields; visual swap nothing) — this is the
   existing mechanism the Step 5 local-edit gate should reuse,
   not reinvent.
4. **Practise is offline scheduling, not online generation.**
   Executive may decide *which sections get repeated practise and
   in what dose* (route D) and record it; it may not call a
   practise model to invent a path at request time. Direction at
   request time still comes only from real recorded chunks
   (standing law: purpose selects/checks, chunks supply direction).
5. **Every route is ledgered.** `contracts.Ledger` append-only:
   request, packet hash, record hash, S_t hash, route chosen,
   scope (parts × time window), budget spent, abstention reason.
   This is what makes routing ablation auditable later.

## 3. Existing code reusable as servants (OBSERVED)

| Servant | Reuse as-is | Executive may use it for | Limit carried with it |
|---|---|---|---|
| `contracts.PurposePacket / Unknown / Chunk / Ledger`, `requires/ensures` | yes | plan inputs/outputs, abstention, audit | packet = hand-authored dictionary today, not learned language |
| `core.author_purpose` | yes | word -> packet or Unknown (reach_* only; dance/jump/hello/bow abstain) | owner confirmation required; hello=wave ruling and bow/wave packets live in examples, **not** merged into core — executive must declare packet source, never silently merge dictionaries |
| `core.choose_chunk` | yes | routes B/C chunk choice; end-tolerance, safe-warp eligibility, start-state gate already inside | exact `timing_steps` match only; cost = end error + 0.10·other-part motion; returns Unknown when nothing serves — executive must propagate, not relax tolerance |
| `core.warp_servant`, `core.measure_endpoint` | later (Step 6/7) | preview/measurement servants named in plan | identity report never gate; warp ≤ `SAFE_WARP_PX=24` |
| `representation.Record / encode_chunk / encode_motion_data / decode_chunk / compare` | yes | notebook read, hash checks, motion/purpose/temporal equivalence kept separate | Step 1 ceiling: roundtrip integrity on synthetic set; cross-format equivalence downgraded (same-array trap) — executive cannot claim video-derived = motion-data equivalence |
| `world.observe / consistency / SceneState / DEPENDENCY_GRAPH` | yes | S_t constraints/events/uncertainty; locality scope; shuffled-history refusal | tracker-tier bars partly downgraded by reviewer (single-item probes); part-label permutation detection NOT established (5/24) |
| `practise.label_of / features / SectionModel / train_arm("repeated") / interfere` | offline only | route D practise scheduling + retention checks | Step 3 FAIL: mechanism not established, dream/review = decoration vs matched dose (dropped — do not route to `full` arm), curriculum ~neutral; label is computed direction descriptor given at test, not purpose |
| clean-practise2 spacing+direction objective (examples, not newborn module) | reference only | evidence that spacing objective fixes amount (~0.91) where MSE halves it (~0.47) | FAIL 1/3 exams; not a newborn servant until promoted by its own step/ruling |

Nothing else is needed for the smallest Step 5. In particular no
new selector: chunk choice already exists (`choose_chunk`), and
the purpose/direction selectors in examples are failed (§4).

## 4. What must NOT be claimed or used as truth

- **World predictive tier FAIL** (WORLD_MODEL_STEP2): `predict()`
  loses to persistence/freeze on real loops at h4/h8 (ratios
  1.08/1.05), direction cos median −0.15 at h4. Executive must
  **not** route, rank, or budget based on predicted future
  displacement. `predict` stays quarantined: callable only as a
  labelled diagnostic (`PREDICTION_NOT_FACT`), never a routing
  input. Any plan whose correctness needs the future guess is
  `Unknown`. Tracker fields (observe/consistency) are the only
  world outputs in the routing path, with reviewer downgrades
  attached.
- **Selector FAILs** (PURPOSE_STEP4 FAIL, Exam P 0/5, hidden
  labels 0/8 named action; PURPOSE_SELECTOR_FIX FAIL — walk pick
  running, crouch pick cartwheel; DIRECTION_SELECTOR FAIL —
  bow falsely answered from gestures/waiting, wave/crouch
  abstained on ties): executive must not present a routed chunk
  as "the word understood." Routing a word to a servant does not
  repair predicate/selector validity. Packet validity itself is
  NOT ESTABLISHED either way (packet × fixed-window inseparable).
- **Bow MATERIAL-INSUFFICIENT** (BOW_WAVE2): 0 fresh bow clusters;
  bow routes are practise-only, zero fresh credit. Wave-family
  FAIL kept (idle Waving_ID never gate-passes); hello = greeting
  wave by owner ruling is a dictionary merge, not learned
  language, and wave/hello must never compete or control each
  other in routing margins.
- **Practise claims**: repetition mechanism not established
  (Step 3 reviewer: dose miscounted, 12,960 params vs 16
  sections, label cue carries endpoint); clean-practise2 FAIL
  1/3. Executive scheduling practise ≠ she learned.
- Standing bounds inherited whole: step-3 unseen-acting FAIL
  stands; likeness/anatomy/camera-motion UNKNOWN; owner eye
  UNJUDGED for acting; burned material never retuned/rescored;
  Q1–Q4 acting-data ruling pending (silence is not yes); no
  causal/online claim from whole-clip normalisation material.

## 5. Conflict examples and resolution order

Resolution hierarchy (INFERRED, must be declared in protocol
before scoring): **(1) hard contracts** (packet hash, owner
confirmation, safe-warp 24px, panel bounds, Unknown slots) >
**(2) purpose packet** (target, stop, wrongness) > **(3) observed
world state** (constraints/events/consistency) > **(4) recorded
chunk supply** (what material exists) > **(5) style preference**
(exaggeration). A lower level never overrides a higher one; an
unresolvable conflict routes to abstain or owner ruling — never
silent compromise (e.g. never quietly shrink a target to fit).

1. **Exaggerated style vs safe warp / melt.** Request: bigger,
   more exaggerated reach (style, level 5) -> packet magnitude
   beyond `SAFE_WARP_PX=24` or chunk `max_disp` over limit.
   `choose_chunk` already excludes such chunks; `warp_servant`
   refuses. Executive options: (a) abstain with reason, or
   (b) propose a *sequence* of owner-confirmed packets each
   within limit — but chunk composition/sequencing is Step 6
   construction, not yet earned, so in Step 5 this is a plan
   naming sequential packets, not executed composition.
   Forbidden: scaling a recorded chunk up (invents direction/
   amount; amount-vs-melt is exactly the races21–53 failure).
2. **Exaggerated vs physics.** OBSERVED: there is **no physics
   servant** — no gravity, balance, joint limits, or contact in
   world.py; constraints are only safe-warp, panel bounds, goal
   distance. A request like "jump higher but land believably"
   or exaggerated lean with feet planted cannot be checked.
   Executive must route to `Unknown("no physics servant")` or
   owner ruling, and must not fake physics with uncertainty_px
   or event names. Naming this gap is the honest Step 5 output;
   building physics is a later gated step, not an executive
   rescue organ.
3. **Duration vs chunk supply.** Packet `timing_steps` must match
   chunk length exactly in `choose_chunk`; practise sections are
   fixed T=15; Record temporal slot preserves dt/duration and
   `compare` keeps temporal equivalence separate. Request: same
   bow, twice as slow. Options: search library for a genuinely
   longer recorded section (route C, wider budget), or abstain /
   owner re-confirm a new packet. Forbidden: time-stretching a
   chunk and still claiming recorded direction/timing, or
   normalising dt away (representation contract: dt declared,
   never normalised away). Bow specifically: material-insufficient
   (§4), so duration variants of bow are practise-only.
4. **Camera-fixed assumption vs request.** Coord frame is
   `screen_px_480_y_down`; world camera = fixed 480 panel,
   camera motion `Unknown`. Request: pan/zoom/follow her, or a
   chunk whose part centroids leave panel bounds
   (`panel_bounds_ok` false). Executive cannot compensate camera
   motion it cannot measure: route to abstain/owner ruling, or
   scope the plan to the fixed panel and declare the bound in
   the plan. Forbidden: treating panel-relative displacement as
   world-relative movement, or clipping positions into bounds
   (world constraints are flagged, never clipped).
5. **Purpose arrival vs observed hold/reversal.** S_t events say
   lead part is in hold / just reversed; packet demands arrival
   by timing_steps. Executive may widen search (route C) or
   abstain; it may not use `predict()` to argue she will arrive
   anyway (§4 quarantine), and may not edit stop/wrongness.
6. **Local edit vs serving parts.** Request: change only lead
   part; but chosen chunk's other parts move (cost term 0.10·
   other-motion exists because serving parts follow). Executive
   declares scope = lead + named serving parts from packet;
   parts outside scope must be bit-identical in plan/record
   hashes (Step 5 gate). If every serving chunk moves an
   out-of-scope part beyond declared tolerance -> abstain, not
   whole-animation rebuild.

## 6. Adaptive compute routing table (proposal, INFERRED)

Compute unit = servant calls + library sections scanned, declared
in plan before execution; budget is a cap, not a target. Routing
signals are only: packet present/Unknown, consistency verdict,
constraint flags, uncertainty_px, scope size, library supply.
Never: predicted future, visual/identity slot, word confidence
from failed selectors.

| Signal (checked in order) | Route | Servants called | Budget | Output |
|---|---|---|---|---|
| word outside library / packet Unknown / hash mismatch | A abstain | none | 0 | Unknown + reason, ledger |
| consistency = inconsistent | A abstain (repair is Step 7) | observe+consistency only | minimal | Unknown naming field |
| conflict §5 unresolvable (physics, camera, magnitude) | E owner ruling | observe only | minimal | ruling request, no plan |
| packet ok, single-part edit, constraints ok, low uncertainty | B local | choose_chunk on scoped sub-library (start-gate + timing pre-filter) | small scan cap | Plan, scope = lead+serving |
| packet ok, B finds no chunk within tolerance | C full (once, declared) | choose_chunk wider library | larger scan cap, declared before scan | Plan or Unknown — tolerance never relaxed |
| high uncertainty_px / reversal / constraint near limit | C with verification flag for Step 7, or abstain if violation flag set | observe + choose_chunk | medium | Plan carrying uncertainty label, or Unknown |
| no request, idle/background time, practise sections due | D practise scheduling | train_arm repeated arm, offline | dose cap in sections×epochs, ledgered | practise schedule only, no movement claim |
| visual/audio slot Unknown | same route as above minus that servant | — | unchanged | plan notes slot Unknown; visual swap must not change route |

Adaptive-computation claim ceiling: this table *allocates*
compute; whether allocation helps is exactly the Step 5 gate
(routing ablation: wrong routing measurably worse — e.g. forced
route C for local edits, forced B where C needed, shuffled route
assignment). Until that ablation is run under a frozen protocol,
"adaptive" is CONSTRUCTION, not EXPERIMENTAL.

## 7. Smallest executable design (for builder, after protocol)

One new module, no changes to existing servants:

- `executive.py`: frozen `Plan` dataclass (route, packet_hash,
  record_hash, state_hash, scope parts, time window, budget cap,
  servant call list, abstention/ruling reason) + pure function
  `route(request, packet_or_unknown, record, library_index) ->
  Plan | Unknown`, deterministic rule table = §6 order. Library
  index = metadata only (timing, max_disp, centroids) so B-route
  scan cap is real. Appends one `Ledger` entry per call.
- Hard refusals inside `route`: packet/record hash mismatch,
  inconsistent history, constraint violation, physics/camera/
  magnitude conflicts (§5), any need for `world.predict`.
  Grep-able absence: executive imports no predict, no selector
  code from examples, no visual slot access.
- Tests the design must make possible (verifier sets bars):
  local-edit invariance (out-of-scope part/record hashes
  bit-identical), visual-swap route identity, routing ablation
  arms (correct vs wrong vs shuffled routing on same requests),
  abstention on outside-library/conflict/inconsistent inputs,
  budget never exceeded, ledger append-only, deterministic
  repeat = same plan hash.
- Material: reuse existing recorded chunks/records only; any
  fresh exam material needs its own manifest and burns after
  scoring. Bow routes labelled practise-only in every plan.
- Explicitly out of scope: construction/composition (Step 6),
  repair loops (Step 7), memory writes beyond ledger (Step 8),
  learned routing, physics, camera motion, new words.

## 8. Bottom line

Executive Step 5 is earnable as a small deterministic router over
servants that already exist, provided it (a) keeps PURPOSE the
only decider of target, (b) treats world model as tracker only
and quarantines prediction, (c) propagates selector/bow/practise
FAIL bounds instead of routing around them rhetorically, and
(d) proves locality + routing ablation under a pre-registered
protocol. Anything larger is organ pile; anything that claims
acting, language, or future knowledge from routing alone is
corruption of the record. Owner eye remains final; UNJUDGED.
