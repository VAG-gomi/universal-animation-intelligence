# REVIEWER — UAI Dream Replication (independent, refutation attempted)

**Verdict: PARTIAL-mechanical.** This agrees with the builder's verdict
but with **additional downgrades the builder report understates**
(§5 below). Caps lead, per protocol §0.4/§10: stand-in plan provenance
(builder-authored motion targets; Step 5 executive choosing only),
independence PARTIAL (sealed double-load + freeze-hash deviation;
reviewer cannot attest sealed-unread), generic Neve CC0 **not her**,
likeness **UNKNOWN**, owner eye **UNJUDGED**, not acting, Step 8 not
earned, solar **1/5 UNKNOWN unchanged** (TinyTunes claim; the 5 cells
here are per-decision stop/freeze/verify discipline only).

Official as-scored result stands, **no rescore, no fix**: exam dream
0/8 PASS, 8/8 PARTIAL solar 3/5 (C1/C2/C4 charged; C3/C5 uncharged),
controls 4/5, abstain 4/4. Reviewer recomputation confirms the
builder's numbers (§2) and the substantive organ behaviour, but
reviewer-endorsed solar confidence is lower: **C1 and C2 only**;
C4's charge rests on defective geometry evidence (§5.4), and C3/C5
remain uncharged as scored. That is a confidence downgrade, not a
rescoring of the run.

Reviewer session `a87eda89-93ca-418f-aaff-5423dbed55d6`, distinct from
verifier `364053ac-3a5f-4ac8-a93a-d15472f8a37d`, sealer
`3eabacbe-f635-4628-912a-4ea426b3f563`, builder
`cc1a6030-d135-4f82-be1b-357415e4fcb2`. Reviewer read protocol,
builder report, `out/results.json`, `out/ledger.json`, calibration
results, freeze manifest, fixture log, and all code in
`examples/dream_replication/`. Reviewer did **not** read
`sealed_exam.json` content (sha256 only, matches commitment
`5180583427b9fc306cf9cd15b33e7b351f06a28138f6ee8796897c4a5bd065d7`).

## 1. What was recomputed independently

From saved pose tracks (`out/tracks/dream_*.json`), FK tracks
(`tracks_dream.json`, `tracks_controls.json`), batch control poses,
and the library (`step7_neve_bugs/out/tracks/tracks_clean.json`,
hello/walk/bow 57 frames each, hashes match manifest), using
reviewer-written formulas (not scorer imports) for hashes, RMS
distances, step/jump ratios, splice steps; judge re-run on saved FK
tracks as a diagnostic only.

## 2. Key numbers: builder table confirmed exactly

All 8 cells: frame counts (95/105/100/100/101/99/141/145, total 886),
track hashes, RMS-to-nearest-library (14.784–34.348°), blend-vs-hardcut
RMS (15.879–43.654°, coverage 1.0), jump ratios (1.425–1.971),
blend-max/core-max step ratios (0.636–1.205, bar ≤1.5),
per-cell blender/hard-cut ratios (0.125–0.329, bar ≤0.6),
core lengths (26–46, bar ≥18), monotonic blend weights, amp ratios
(0.991–1.035), key events within ±0.12 — every value matches
`results.json` to the printed precision. Judge re-run on saved FK
tracks reproduces accept 8/8, order = prompt 8/8, and every core
score/margin exactly (correct-segment scores 0.899–1.0, margins
0.899–1.0). Exact cell set = 17 ids (8 dream + 5 controls + 4
abstain), no duplicates. Calibration repeats are disjoint from exam
distinct-segment compositions; calibration novel word `spin` vs exam
`backflip` (outside burned set); seeds differ
(2026122101 vs 817915864840252807); calibration hashes disjoint from
exam hashes. Video ffprobe: 886 frames, 24 fps, sha256 matches;
render-frame counts match track lengths per cell; sheet sha256
matches, caps line visibly truncated at right edge (builder disclosed).

## 3. Organs: general, no pair table — confirmed with a caveat

- **Composer** (`composer.py`, 64 lines): no segment names, no
  per-pair/per-triple table; abstains for any word absent from library
  metadata through the same entry point (dance/sit/backflip/
  hello→backflip/empty all abstain in reviewer probe); composes
  unseen orders and synthetic-metadata segments (alpha/beta/gamma
  probe) by the same rule. Caveat: transform choice is three
  peak-step bands, which on this library amount to a per-segment-type
  recipe (hello scale 0.94/0.95 warp 1.06; bow scale 1.05/1.06 warp
  0.94; walk mid-band random), overlap is only same=8/distinct=14,
  phase ∈ {−1,0,1} never reaches the D3 phase threshold. General
  algorithm, narrow variation — D3 is met by scale/warp on every cell,
  but "dream variation" is small and recipe-like. Not a veto.
- **Blender** (`phase_blender.py`): slerp blends, smoothstep weights,
  scale-as-slerp-from-neutral (scale >1 extrapolates past library
  poses; still a declared transform of library material), root z
  clamp to [−0.037,−0.009] — root-range bar (<0.03 m) is therefore
  near-guaranteed by construction (observed max 0.028 m). No
  hand-authored keyframes, no external motion.
- **Judge** (`clarity_judge.py` + `measures.py`): prompt-blind in
  code — inputs are track, library signatures, plan targets
  (start/duration/scale/warp/overlap/stance-speed), no prompt or
  segment identity, no file opens in any organ. Two weakenings:
  (a) plan-target scale/warp bands latently encode segment class
  (see composer bands above); the judge code does not branch on them
  except scale as a common denominator and stance speed, so no leak
  is exploited, but "prompt-blind" is weaker than it looks;
  (b) signature scores saturate — hello/bow cores score exactly 1.0
  with runner-up exactly 0.0 on every exam core, so the ≥0.80/≥0.15
  margin bar is passed trivially on pure cores. Classification is
  real (wrong-order/shallow/shuffled/freeze all rejected), but the
  margin numbers carry little information beyond core purity.

## 4. Controls and abstain: substantively behave, as scored 4/5

Reviewer judge re-run on saved control FK tracks matches results:
shuffled reject/shuffled (jump mean 0.4799 m), freeze reject/freeze
(run 20, span [48,67], localisation overlap 1.0), copy-exact hash
identical to walk library, RMS 0.0, judge accept walk score 0.916
(novelty/clarity gates separate), no-verifier paired judge rejects
shallow track (unclear-order, scores 0.767/0.236). Abstain 4/4
verified in results, code path, and output listing (no abstain track
files). Control pose hashes all match results.

**Hard-cut indexing bug — effect recomputed, no rescore.** Source
dream_pair_5 (walk→hello, walk duration 55, blend window starts
frame 41, sealed splice offset 8). Builder measured
`hc_steps[blend_start−1]` = step into frame 41 = 0.428°, ratio
2.559/0.428 = 5.983, control NOT met. The actual splice is frame 47
(55−8); reviewer recomputation of the saved/reconstructed control
track (hash matches) gives splice step **8.602°**, jump ratio 5.437,
blend-max/splice ratio **0.298** — the numeric control bars
(jump >2.0, ratio ≤0.6) would have been met at the correct index.
As scored it remains NOT met; controls stay 4/5 and C3/C5 stay
uncharged on all 8 cells. Two further defects builder did not state:
sealed offset 8 ≠ blend overlap 14, so the control splice is **not**
at the same splice phase as the blender window (protocol §6) and its
length is 99 ≠ 101; and `phase_blender.hard_cut`'s "same total
length" docstring is false in general (pair_5's own hard-cut is 87
frames vs 101 blended), contradicting the manifest's hard-cut
definition. The blender-beats-cut evidence is still strong per cell
(0.125–0.329 at the true blend splice), but the control as
constructed is not the protocol's control.

## 5. Downgrades beyond the builder report

1. **Sealed double-load / freeze deviation (builder disclosed;
   reviewer adds):** current `run.py` sha256
   `2aa39b32…` ≠ freeze manifest `f18510fa…` (all other code/config/
   protocol/media hashes match manifest). Exam code prints
   "FREEZE DEVIATION" and **proceeds** where protocol §11 says exam
   scoring refuses on hash mismatch. `out/event_log.json` records
   `sealed_loaded count 1` and the manifest's `sealed_load_count` was
   overwritten to 1, contradicting the disclosed two loads — the load
   log is not append-only and understates the deviation. Parser
   remains heuristic prefix-matching with silent fallbacks (default
   control params, source-cell fallback to first dream cell), so a
   future sealed file could be silently misread. Per §11 a parser
   bug burns the run to at most PARTIAL-mechanical; reviewer cannot
   attest sealed-unread, whitelist-at-runtime, or code-frozen-before-
   scoring. Independence cap stands even with this review.
2. **Stand-in plan provenance** (builder disclosed): executive
   routing is a labelled stand-in dict authored in `run.py`;
   amplitude targets/key events are builder-authored metadata.
   Cap stands.
3. **Hard-cut control** as §4: indexing bug + splice-phase/length
   mismatch. C3 uncharged as scored stands; the same single control
   failure drains both C3 and C5 on all 8 cells (protocol §9 table
   as written), hence solar 3/5 rather than 4/5.
4. **Geometry evidence defect (not in builder report):**
   `geometry_snapshot()` copies baseline geometry hash/vertex/face
   counts into every snapshot, rehashing only VRM and sketch files;
   seq 1–8 are taken before the batch build, 9–16 after judging —
   not measured per cell immediately before/after. This is the
   "batch hash copied across cells" pattern protocol §5.6 calls
   evidence FAIL. Mitigation verified by reviewer: FK batch geometry
   hash pre = post = baseline (`3db5ae35…`, 5915 verts, 9101 faces)
   for dream and control batches, VRM sha256 and left-sketch sha256/
   mtime unchanged. No geometry damage occurred; but C4's as-scored
   charge is not reviewer-endorsed on this evidence. Abstain half of
   C4 is verified.
5. **Trusted booleans in scorer path (not in builder report):**
   orchestrator `behaviour_met` booleans feed
   `controls_all_correct` / `abstain_all_correct` /
   `hardcut_control_discriminates` context booleans that the scorer
   trusts for C3/C4/C5; judge scores/margins are trusted by the
   scorer (it recomputes signature bars and order, not the margin
   values); `freeze_localisation_overlap` appears in results despite
   §7.2's `localisation*` rejection rule (scorer checks only dream
   evidence). Reviewer recomputation found no lying values, but the
   scorer discipline is weaker than §7 claims. C5 uncharged stands.
6. **Fixture defects (builder miscounts):** fixture log has **15**
   entries, not 14/14 as reported. `no_verifier_UNVERIFIED` fixture
   is `check(..., True, ...)` — hardcoded, executes nothing;
   `partial_composition_for_abstain_FAIL` merely re-tests abstain,
   never constructs a partial clip. Likewise the exam
   `ctrl_no_verifier` pipeline verdict is a hardcoded `"UNVERIFIED"`
   string in `evaluate_controls`, and shuffled control behaviour is
   judge-reject only (scorer K-bars never evaluated on it). The
   paired judge rejections are real; the "pipeline emits UNVERIFIED"
   claim is asserted, not demonstrated.
7. **Calibration interpretation change:** attempt 1 failed bow→bow
   because its per-cell blender/hard-cut ratio is 1.18; scorer C3 was
   then reinterpreted as global-control-only and the freeze manifest
   re-completed (attempts: 3, at cap). The global reading is
   defensible from §6/§9, and exam per-cell ratios all pass anyway,
   but a bar interpretation was changed after seeing calibration
   results. Calibration PASS (3/3, 5/5, 4/4) is otherwise confirmed.
8. **Scorer gaps vs protocol:** segment spacing ±6, measured scale
   vs plan ±0.03, plan/segment hashes, and exact-set are not checked
   inside `score_dream_cell` (exact-set is checked in orchestrator;
   reviewer verified 17 ids). Ledger.json is one summary entry plus
   media note; per-cell detail lives in results.json, thinner than
   §12's ledger spec. Caps themselves respected: exam attempts 1,
   repair rounds 0 on every cell; calibration 3 attempts counted.

## 6. Solar cells (official as-scored; reviewer confidence)

| Cell | As scored (all 8 dream cells) | Reviewer |
|---|---|---|
| C1 Novel composition | charged | **endorsed** — hashes/RMS/variation recomputed |
| C2 Clarity / order | charged | **endorsed** — order/scores/signatures recomputed; saturation caveat §3 |
| C3 Transition | uncharged (hard-cut control) | uncharged stands — transition measures themselves pass (blend/core ≤1.205, jump ≤1.971, freeze ≤8, root ≤0.028 m, plausibility excess ≤2.54°), control as scored/constructed fails §4 |
| C4 Non-damage / abstain | charged | **not endorsed** — abstain verified, geometry evidence copied not measured §5.4 |
| C5 Ledger / controls | uncharged | uncharged stands — controls 4/5 as scored, trusted booleans, sealed/freeze deviations |

No starred veto is proven: no evidence builder read sealed content,
no per-pair table, no external/hand-authored motion, no geometry
change, no copy/shuffled/freeze acceptance, no PASS without judge in
scored cells, no likeness/acting/Step-8 claim. Hence PARTIAL, not
FAIL; and PASS is barred several times over (stand-in, independence,
parser double-load, hard-cut control, geometry evidence).

## 7. What this establishes / does not; wrong section; not authorised

Established mechanically under the caps: three general organs compose
the learned hello/walk/bow segments into all 6 ordered pairs + 2
triples that are novel (hash/RMS), judge-legible in prompt order with
surviving signatures, continuous through blends and measurably
smoother than hard-cut at the true splice, with correct abstain and
shuffled/freeze/copy/shallow rejection. Not established: clean PASS,
acting, likeness, owner-eye clarity, Step 8, dreaming/consciousness
beyond the operational definition, solar promotion (1/5 UNKNOWN
unchanged).

Wrong sections to fix only, carrying organs/knowledge forward
(ledger_trace_fix, never zero): sealed parser exact-schema +
append-only load log + refuse-on-freeze-mismatch; hard-cut control
splice definition/index/length; per-cell measured geometry snapshots;
scorer trusted-boolean inputs and the two vacuous fixtures. Any
re-proof needs fresh sealed prompts/seed/novel word; revealed sealed
material is burned. NOT authorised next without owner ruling: Step 8,
acting, likeness/form fixes, rescore of this run, reuse of revealed
material.
