# RESEARCHER — UAI Step 6 Construction connection blueprint (no build)

Skills read: `connection_blueprint_before_building`,
`stress_test_task_card_before_confirmation`, `ledger_trace_fix`
(all `~/workspace/custom-skills/*/SKILL.md`). This file is research
only. No code built, nothing run, no exam spent.

## Short plain card

> Step 5 executive PASS is choosing only (240/240, 41/41 bars,
> `docs/EXECUTIVE_ANCHOR.md`). It does not move a body: its plan
> keeps only a chunk source name and throws the chunk away.
> Step 6 as worded — executive plan → body movement on screen,
> warp own pixels, hello/wave/walk/bow, abstain dance — is
> **not buildable honestly yet**: the purpose packets, the mocap
> chunks, and the avatar warp speak three different languages,
> and no adapter between them exists. Bow has no fresh material,
> dance must abstain, hello = greeting wave by owner ruling.
> Recommendation: shrink first build to the single missing
> connection (plan carries a real chunk → warp → screen trace,
> one practise wave/hello + dance abstain), owner confirms the
> screen packets first, then walk, bow practise-only labelled.
> Owner eye UNJUDGED and final for melt/freeze/acting; likeness
> and anatomy UNKNOWN; step-3 unseen-acting FAIL stands.

## 1. What Step 6 is (definition before building)

Authority order: owner wording → existing system outputs/laws →
outside reference only. Standing definition
(`docs/AI_ENGINEERING_ORDER.md` Step 6): "Chunk composition under
purpose, warp own pixels, finer local flow + occlusion fill from
her own panels later. Gate: melt/freeze judged by owner eye +
spacing/direction bars; identity observer never gate (law)."
Standing laws: forever-2D screen; warp own pixels, code never
paints her; purpose selects/checks, real recorded chunks supply
direction; abstain over invention; pre-register bars, shuffled
controls, honest FAIL kept; burned sections never retuned.

Plain definition each word needs before any build (word → target
body state on screen, serving parts, timing, stop, wrongness,
abstain condition) — currently missing for every Step-6 word in
screen terms (see §3). A word without that packet is not a
construction target; building under it produces "nothing
happened" or a proxy the owner must reject.

## 2. Connection map: executive → purpose → selector/chunk → warp → screen

```
owner word
  │  (a) author_purpose / packet dictionary        [BROKEN for step-6 words]
  ▼
PurposePacket (frozen, hash) ──or── Unknown (abstain, first-class)
  │  (b) executive newborn_route / route_task      [chooses; discards chunk]
  ▼
NewbornPlan (status/route/chunk_source string)    [no chunk, no warp node]
  │  (c) ??? plan → chunk object → warp call      [MISSING — the step-6 build]
  ▼
choose_chunk / mocap selector → recorded Chunk    [two incompatible chunk types]
  │  (d) mocap section → screen rig displacement  [MISSING adapter]
  ▼
warp_servant(seed panel, lab, fg, chunk) → frames [exists, own pixels]
  │  (e) screen presentation                      [no screen module; mp4 only]
  ▼
owner eye (melt/freeze/acting) + machine bars     [judge, §4]
```

| Link | Exists today | Takes → gives | State |
|---|---|---|---|
| (a) word→packet | `src/uai/newborn/core.py:author_purpose` | word → `PurposePacket`/`Unknown` | Only `reach_up/down/left/right`, 12px lead-part mark, 16 steps. `hello/bow/dance/jump` in `OUTSIDE_LIBRARY` → Unknown. `wave/walk` not authored (contract violation, not abstain). |
| (a′) word→joint packet | `examples/purpose_step4/packets.json`; bow/wave packets inside `examples/bow_wave2/run.py`; `examples/direction_selector/{selector,grader}.py` | word → joint-relation predicates (wrist-vs-shoulder, pitch, oscillation…) | Real but a different type: no `PurposePacket`, no screen px target, no rig-part mapping. Step-4 verdict FAIL (hidden labels 0/8 named action; fresh Exam P 0/5). |
| (b) executive | `src/uai/newborn/executive.py:route_task` (generic contracts) + `newborn_route` (adapter); exam form `executive_json.py` | packet+record+library → `NewbornPlan` | PASS is over declared contracts / connection cases. `newborn_route` calls `choose_chunk` internally, then returns only `chunk_source=got.source_loop` — **the chosen Chunk object is discarded**; no warp/screen node, no chunk id/hash in plan. Local scan cap 64, widen once to 4096, tolerance never relaxed; target >24px → abstain/owner ruling, "never scale chunk". |
| (c) selector (avatar) | `core.py:choose_chunk` | packet+library → Chunk/`Unknown` | Endpoint only: end error ≤6px (`END_TOL_PX`) + 0.10×other-part motion; exact `timing_steps` match; `max_disp ≤ SAFE_WARP_PX=24`; optional start-centroid gate 64px. Cannot express wave (wrist returns near start — endpoint ≈ freeze) or bow (trajectory, not a mark). |
| (c′) selector (mocap) | `examples/bow_wave2/run.py`, direction/purpose selector fixes | packet predicates → section pick/abstain | Trajectory-aware (gated oscillation, pitch bands, τ/margin/grader separation) but picks mocap sections, not avatar chunks; results FAIL-kept except bounded wave/walk picks (§5). |
| (d) chunk types | `contracts.py:Chunk` vs clean practise sections | — | **Incompatible.** Avatar Chunk: `path (T=16, K=12, 2)` px displacement vs chunk start, from her loops. Mocap section: W=15 frames @15fps, 17 joints × 3D, height-normalised, root-relative (clean practise) or root-included (direction selector). No declared joint→rig-part map, no px scale, no y-sign/coordinate-frame adapter. `docs/CLEAN_DATA.md` already warns: "representation coord_frame mismatch must be handled by adapter, not silent pour-in." |
| warp | `core.py:warp_servant(seed, lab, fg, chunk)` | 480×480 seed + 15×15 grid labels/fg + Chunk → frames + report | Exists and lawful: per-frame flow from chunk part paths on fg cells, bilinear resize to 480², `cv2.remap` of the **seed's own pixels** every frame, border replicate, background flow 0. No painting, no occlusion fill (that is "later" in the order), identity reported never gated. Caps: G=15 grid (32px cells), K=12 parts, ≤24px, exact T. Melt risk lives at part boundaries — finer local flow does not exist yet. |
| rig | `src/uai/race47/run.py` (`G,K,ANCHORS=15,12,[0,15,30,45]`, `features/assign/rig_for_anchor`) | panel → lab/fg + part states | K=12 unlabelled parts; anatomy UNKNOWN — a "wrist" or "torso" serving part cannot be named from the rig today, only part indices/centroids. |
| notebook/world | `representation.py:Record` (7 slots), `world.py:observe/consistency` | record → state hash / consistency verdict | Executive reads semantic slot packet-hash + consistency; prediction exists but Step-2 predictive tier FAIL kept — must not be used as construction direction. |
| (e) screen | runners only (`run.py`, `run_practise.py`, …) | frames → side-by-side mp4 via ffmpeg subprocess, 12fps | No screen/player module, no blind-presentation contract. Video is artefact, not evidence (standing label). |
| measurer | `core.py:measure_endpoint` | seed+final pixels → lead-part median flow | Independent (Farneback, never sees chunk/packet) but endpoint-only; no trajectory/spacing/direction screen measurer exists. |

Missing connections, named: **(1)** screen purpose packets for
hello/wave/walk/bow (+ dance abstain packet) owner-confirmed;
**(2)** mocap-section → avatar-Chunk adapter contract (joint→part
map, scale to px within 24px cap, root policy, timing resample
15→T, y-sign) frozen before seeing output; **(3)** executive plan
carrying chunk identity/hash + warp node + screen node (today it
cannot hand construction anything); **(4)** trajectory checker on
screen pixels (spacing/direction/oscillation), disjoint from the
selector that picked the chunk; **(5)** screen/blind presentation
contract for the owner eye. Everything else is reuse, not rebuild.

## 3. Per-word feasibility (honest, from the record)

- **hello** — owner ruling: hello = greeting wave; they do not
  compete (`docs/BOW_WAVE2.md`). But `core.py` still abstains on
  hello and no screen packet exists. Must-fix: packet says
  hello→wave movement explicitly; no hello-as-intention claim.
- **wave** — bow_wave2 fresh pick exact: CMU 143_25@30, left
  wrist, gated 6, score 0.6729 vs τ 0.3514
  (`examples/bow_wave2/selections.json`, pick_id
  `f5d3017bdbc2b531`); ablation (wave family removed) abstains;
  wrong-word/shuffled EXACT 0. But idle-style `Waving_ID` fold
  FAIL (0 regions, best −0.6975) → wave-family FAIL kept, and the
  fresh material is now **burned** for these claims. Wave on
  screen = oscillation trajectory; endpoint selector cannot pick
  or check it.
- **walk** — direction selector: walk EXACT `Neutral_FW`
  answered, grader pass; but fresh BigSteps walk 0 pass, run
  hard-negative gate-passes (walk/run discrimination not
  established for transitions), root travel vs forever-2D screen
  undecided (in-place gait? root-relative only?). Purpose step-4
  walk pick was running. Walk packet must state root policy.
- **bow** — MATERIAL-INSUFFICIENT: 0 fresh clean clusters after
  two rounds; practise derivation 111_02 / validation 113_02
  only, zero fresh credit. Bow in Step 6 can only be
  practise-labelled construction plumbing, never a fresh claim.
  Owner capture is ruled out ("search without letting you see
  me"), so no new bow material path is currently open.
- **dance** — abstain. Dictionary absence (trivial) in every
  round; AIST dance quarantined (licence conflict,
  `data/external/aist_quarantine/` metadata only, excluded).
  Dance bar = correct abstention with reason, never movement.

## 4. Who judges (named before building)

1. **Owner eye — final** for melt/freeze, acting, and whether
   hello/wave/walk/bow on screen is the thing meant. Blind,
   capped, one clip at a time, why/burden/stop stated first;
   his stop is final. Numbers alone are not delivery: show the
   video beside copy/shuffled controls.
2. **Machine bars — disjoint from the selector.** Selector
   predicates ≠ grader predicates (bow_wave2 grep separation is
   the model: selector no label/clip/cluster; grader no
   score/slope). Screen checker measures pixels (trajectory
   spacing/direction/oscillation, endpoint where meaningful),
   never the applied flow. Identity observer reports, **never
   gates** (law). No invented proxy judge; if a bar cannot be
   measured on pixels, it is owner-eye or NOT ESTABLISHED.
3. **Executive ledger** — plan hash, packet hash, chunk
   id/hash, scan counts, abstain reasons; local edit leaves
   unaffected regions hash-identical (Step-5 F3 property carried
   into construction, must be re-proved on frames, not assumed).

## 5. Available assets — exact paths

Avatar / warp side (her own pixels):
- Panels: `~/workspace/uai/examples/race26/cache_panels_{idle,making_something,milestone_level_up,waking,working}.npy`
  (5 loops, `LOOPS` in `src/uai/race21/learn.py`; owner 100% PASS
  replication, codec/measurement bound only).
- Flow cache for avatar chunks: `examples/race40/flow_cache.npz`;
  chunk builder pattern `chunks_from` in
  `src/uai/newborn/run.py` (W=16, stride 4, anchors [0,15,30,45]).
- Warp + measurer: `src/uai/newborn/core.py`
  (`warp_servant`, `measure_endpoint`, `choose_chunk`,
  `author_purpose`, `SAFE_WARP_PX=24`, `END_TOL_PX=6`).
- Contracts: `src/uai/newborn/contracts.py`
  (`PurposePacket`, `Chunk`, `Unknown`, `Ledger`).
- Executive: `src/uai/newborn/executive.py`,
  `executive_json.py`; proof `docs/EXECUTIVE_ANCHOR.md`,
  artefacts `examples/executive_anchor/{report,sealed,freeze_manifest}.json`
  (burned exam; choosing only).
- Representation/world: `src/uai/newborn/representation.py`,
  `world.py`. Rig: `src/uai/race47/run.py`.
- Prior warp video/results: `examples/newborn/{copy_vs_true_vs_shuffled_vs_reverse_idle.mp4,end.png,results.json}`.

Mocap / selector side (recorded movement, clean licensed):
- Clean practise sections: `examples/clean_data/{practise_material.npz,sections.json,manifest.json,prepare.py}`
  (174 clips, 1,740 sections W=15; CMU derived local/gitignored,
  never redistributed) and
  `examples/clean_practise2/{prepared_sections.npz,split_manifest.json,config.json,results.json,run.py}`
  (train 1,666; verdict FAIL 1/3 exams — spacing/direction
  objective evidence, not purpose/acting).
- Raw (local only, gitignored): `data/external/100style/`
  (incl. `Waving_FW.bvh`, `Neutral_FW.bvh`), `data/external/accad/`
  (Female1/Male1/Male2 zips), `data/external/cmu/`,
  `data/external/cmu_hello_bow_wave/{106_16,111_02,111_37,113_02,113_27,141_16}.bvh`
  (106_16 ≡ 141_16 duplicate, excluded), licences
  `data/external/licences/`. AIST quarantine excluded.
- Hello/bow/wave material: `examples/hello_bow_wave/{prepare.py,manifest.json,sections_material.npz,SHA256SUMS.txt}`
  (7 clips, 24 sections, 1 bow cluster).
- Bow/wave round 2: `examples/bow_wave2/{run.py,selections.json,results.json,manifest.json,skeleton_bow_wave2.mp4}`
  (exam library 49 sections/9 clips/7 clusters; fresh burned).
- Purpose/direction selectors:
  `examples/purpose_step4/{packets.json,run.py,selections.json,results.json}`,
  `examples/purpose_selector_fix/{run.py,measurer.py,results.json}`,
  `examples/direction_selector/{selector.py,grader.py,run.py,selections.json,freeze.json,results.json}`.
- Docs: `docs/{AI_ENGINEERING_ORDER,EXECUTIVE_ANCHOR,BOW_WAVE2,PURPOSE_STEP4,PURPOSE_SELECTOR_FIX,DIRECTION_SELECTOR,CLEAN_DATA,CLEAN_PRACTISE2,HELLO_BOW_WAVE_DATA,NEWBORN_CORE}.md`.

Licence bounds travel with material: 100STYLE CC BY 4.0 (Ian
Mason), ACCAD CC BY 3.0 (Ohio State), CMU conditional
(mocap.cs.cmu.edu, NSF EIA-0196217; no resale/redistribution of
raw or derived data — screen video derived from CMU chunks stays
local unless owner rules otherwise).

## 6. Stress-test of the Step-6 task card — must-fix before build

Verdict: **confirm with exact amendments** (shrink scope), not
confirm as worded. Categories: diagnosis sound (executive
choosing PASS, construction missing); scope unexecutable as
written (three incompatible types, bow fresh impossible);
bars absent; attainability unprobed.

Must-change (card passes dishonestly / unattainable / unexecutable
without these):
1. **Owner-confirmed screen packets first**, one per word:
   target trajectory (not just endpoint), serving/forbidden rig
   part indices, amplitude in px (≤24 or declared sequence),
   timing/fps, stop, wrongness, abstain condition. Hello packet
   states hello:=greeting-wave. Hardcoded confirmation = kill
   (Step-4 lesson). No packet → word abstains.
2. **Adapter contract frozen before output**: joint→part map,
   px scale derivation (from practise distribution, not hand
   caps), root policy for walk, y-sign, 15-frame→T resample,
   what fidelity is lost. Scaling a chunk to fit is forbidden
   by executive law; if amplitude exceeds 24px the plan abstains
   or sequences owner-confirmed packets — declared in advance.
3. **Plan must carry the chunk**: chunk id/hash + warp/screen
   nodes in `NewbornPlan` (or successor), ledgered; a plan that
   names only `source_loop` cannot be checked for local-edit
   hash-identity or provenance. Connection trace: one real word
   through word→packet→plan→chunk→warp→screen shown before any
   scored run or owner-eye spend.
4. **Per-word bars, never pooled**; every promise numeric:
   wave oscillation count/amplitude on pixels, walk spacing/
   direction + no-flight/root rule, bow pitch trajectory
   (practise-labelled only), dance abstain, hello=wave alias
   consistency with no double credit. Controls per word:
   copy/freeze, wrong-word, shuffled chunks, reversed time
   (wave time-symmetric declared), ablation (family removed →
   abstain). Selector/grader disjointness grep-audited.
5. **Burned-material honesty**: bow_wave2 fresh, direction
   fresh reserve, executive 240, step-4 fresh targets are
   burned. Step-6 v0 on practise/burned material is plumbing
   proof with that label; any fresh claim needs new material
   and a seed drawn after manifest hash (seed fixes which
   sections/clips are drawn; no seed is luckier; searching for
   a passing seed destroys the proof).
6. **Attainability probe before bars**: can warp at G=15/K=12/
   ≤24px render wave amplitude and bow pitch without melt?
   Trace one practise chunk end-to-end and measure spacing/
   direction on pixels vs copy/shuffled. If the mechanism
   cannot move the label, shrink claim (plumbing only) instead
   of amending bars in a loop (amendment cap: second infeasible
   amendment → smaller honest move).
7. **Caps disclosed with result**: 480² seed, 15×15 grid, K=12,
   24px, exact T, bilinear remap, border replicate, no
   occlusion fill, fps, scan caps 64/4096. Undisclosed cap =
   hidden limitation owner catches by eye.
8. **Owner-eye protocol in card**: blind A/B (true vs shuffled/
   wrong-word), capped clips, plain card first, stop final;
   eye verdict separate from machine bars; PARTIAL ≠ PASS and
   does not earn Step 7.

Should-change: name screen artefact format (mp4 panels
true|copy|shuffled|wrong-word, plain card first frame);
predeclare τ/margin derivation from practise distribution;
record effective N (clusters, not sections — pseudo-replication);
state effort split (build / machine / owner gate) and what
failure would mean (connection vs packet vs warp — traced, §7).

Gaming attacks the bars must survive: freeze passing endpoint
bars (wave), stillness compensating weakest-link score
(bow_wave2 amplitude gating is the counter-model), pooled
averages hiding bow, alias double-counting hello+wave, selector
maximising the same predicates the grader tests (Step-4
tautology), identity metric quietly gating, CMU-derived video
leaving local scope.

## 7. Ledger trace — wrong sections carried, never start from zero

Best ledger to start from: Step-5 anchor PASS (240/240 tasks,
41/41 bars, independence established) on top of 231→240 ledger
repairs. Carry all of it; fix only the construction connection.

| Account | State carried into Step 6 | Wrong section (traced) |
|---|---|---|
| Executive choosing | PASS, choosing only | Not wrong — but plan discards chunk (connection gap, §2b) |
| Purpose packets | Step-4 FAIL; selector-fix FAIL; direction FAIL | Packet×timing/semantics: hidden labels 0/8, walk=run, bow=gestures/wait; direction discrimination weak |
| Wave | Fresh pick exact, family FAIL (idle style) | Packet form too narrow for idle wave; material burned |
| Bow | MATERIAL-INSUFFICIENT (0 fresh clusters) | Supply, not mechanism; no clean path open |
| Walk | EXACT practise pick, fresh FAIL | Transition walk/run discrimination; root policy undefined |
| Dance | Abstain correct (trivial) | No material; AIST licence-blocked |
| World model | Tracker pass, prediction FAIL | Prediction must not supply direction |
| Watch+practise | FAIL kept (repetition unfreezes, MAE overfits) | Practise ≠ construction evidence |
| Representation | PASS bounded (synthetic equivalence) | Coord-frame mismatch mocap↔screen unhandled |
| Warp | Endpoint control PASS bounded (reach mark) | Trajectory/melt at G=15 unproven; no occlusion fill |

Rule applied: knowledge/code/diagnosis carry forward; only a
fresh proof score resets. Do not rebuild executive or purpose
from zero, do not retune burned sections, do not let Step 6
rescue Step-3/4 FAILs by relabelling — construction plumbing
PASS (if earned) claims plumbing only until owner eye + fresh
material earn more.

## 8. Recommended first build (for parent/owner ruling, not done here)

Shrink to the single missing connection: owner confirms wave/
hello + dance-abstain screen packets → adapter for one practise
wave section → executive plan carries chunk hash → warp own
pixels → screen video true|copy|shuffled|wrong-word + pixel
trajectory bars + blind owner eye. Then walk (root policy
ruled), then bow practise-labelled. Each word earns the next;
failure traces to packet, adapter, selector, or warp — named,
kept, never restarted from zero.
