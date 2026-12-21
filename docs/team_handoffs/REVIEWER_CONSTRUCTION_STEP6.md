# REVIEWER — UAI Step 6 Construction v0 (independent refutation attempt)

Verdict: **CONFIRM FAIL kept; DOWNGRADE three sub-claims** (below).
No retune, no rescore-as-pass was done; this review read the
protocol, doc, researcher handoff, `results.json`,
`src/uai/newborn/construction.py`, `examples/construction_step6/run.py`,
and the `warp_servant` path in `core.py`, plus a grep/hash audit.

Plain card: every answered word really does fail the joint
direction+spacing+melt bar on its single practise trial, the
controls really do fail, dance/sit really abstain, and nothing
paints her or gates on identity. But "connection built" is a
ledger connection, not executive control; the blind cut is shown
after the labelled grid of the same clips, so it is not blind in
the protocol sense; and owner packet confirmation is a hardcoded
`True` in code, not evidence in the artefacts. Owner eye UNJUDGED
and final; likeness UNKNOWN; bow MATERIAL-INSUFFICIENT-fresh;
Step 7 not earned.

## 1. Bars applied correctly? — Yes for the subset applied; subset is incomplete

- `run.py:bars()` implements exactly protocol §5 thresholds
  (cosine ≥0.70; excursion 0.70–1.30; spacing ratio 0.80–1.25;
  corr ≥0.70; freeze ≤0.20; over-move ≤0.10; foldover =0;
  area p95 ≤0.70; max disp ≤24px; tear p95 ≤8px; background
  ≤1px), joint = AND of all, per word, n=1 practise trial.
  Recomputing the AND from `results.json` values reproduces
  joint FAIL for hello/wave (excursion 0.596, spacing 0.580,
  tear 8.86), walk (spacing 1.276 — just over, correctly not
  rounded in), bow (spacing 0.792 — just under, correctly not
  rounded in; tear 8.30). No pooling; hello/wave rows are the
  identical chunk (`hello_wave_same_chunk: true`, same chunk
  hash) and the doc states zero extra credit — alias rule held,
  though `answered_words` still lists 4 words for 3 distinct
  movements; read as 3.
- Missing protocol bars: forbidden-parts excursion, locality,
  endpoint error, provenance remap check, semantic grader G,
  ≥20 trials / ≥2 clusters / fold reporting, P1–P5 pre-check,
  C2 shuffled-word, C3 shuffled-parts, C6 ablation, C7
  identity-ablation, C8 random chunk. Because every word already
  fails the applied subset, the omissions cannot rescue a pass —
  FAIL is robust to them. But they do mean the code's counter-
  factual branch (`PARTIAL-mechanical-practise` if joint had
  passed) would have overclaimed; it did not trigger. Under the
  protocol, P2 (≥1 practise trial per word jointly passing) also
  fails, so any future exam is STOPPED-PRECHECK until a practise
  trial passes; the practise FAIL label is the right ceiling.
- Measurer deviations from §5 text (named, not fatal to FAIL):
  spacing s_t is ‖median flow vector‖ over serving cells, not
  median of flow magnitudes; intended serving trajectory is the
  mean over serving parts, so walk's intended path averages
  parts 7/9/11 where 7 and 11 are both mapped `l_ankle`
  (left weighted 2/3, alternation partly cancels — walk pixel
  evidence is travel/sway, alternation corr −0.89 is recorded-
  section only, as the doc attributes it); melt quantities are
  computed from the warp-field grid (protocol allows warp-field
  cells) but tear/area use fg–fg pairs / fg cells only, excluding
  the fg–bg boundary where melt is most visible; wave excursion
  axis is lateral only (intended 7.24px) while the dominant
  motion is the ~20px raise, so the excursion failure is a
  lateral-amplitude failure specifically. Semantic signs are
  ungated diagnostics (wave direction-changes 13 measured vs 9
  recorded suggests flow jitter counts as changes); no grader
  caps exist, so no semantic EXACT claim is available — none is
  made.

## 2. Controls — adequate for practise falsification, with one disclosed hole

Wrong-word, shuffled-time, freeze all fail joint D+S+M per word,
measured against the true intended path. Freeze spacing ratio
0.00 with clean melt proves melt alone cannot pass (C5 intent).
Shuffled-time cosine 0.05–0.17, spacing ratio 1.87–9.71 (C4
intent). Hole, disclosed in the doc and confirmed here: walk
wrong-word (wave chunk) cosine 0.823 passes direction alone;
only excursion/spacing/corr/tear fail it. Direction therefore
does not separate walk from wave-family motion on this seed —
any future walk claim needs the semantic grader, not cosine.
Hello/wave shuffled controls differ (rng stream continues)
although true arms are identical — harmless, but alias controls
are not identical twins. Seeds are fixed constants in code
(20261220), not hash-committed before generation as §3.5/§6
require for an exam; acceptable only because this is labelled
practise, not a fresh exam.

## 3. Adapter scaling / cap — honest, but derivation unevidenced

Fixed 48px/height-unit, no per-chunk scaling anywhere in
`adapt_section`/`select_section`; sections over the 24px cap at
that scale are ineligible and the counts are reported (wave
102/104, bow 12/21, walk 3/91 — walk's pick is an early slow
start because full-speed travel exceeds cap; disclosed).
`warp_servant` re-requires `chunk.max_disp ≤ 24`. Refutation
residue: 48.0 and the selector score weights (1.0·direction-
changes + 20·raise − 0.5·root, etc.) and the nominal rig anchors
are hand constants in code with "declared before output" as a
comment; no pre-build freeze anchor in the artefacts proves
they were not tuned on this practise material. That is exactly
why this material is burned for tuning-to-pass — the doc says
so; keep that bound attached. Projection-plane sign choices
(bow forward oriented by head excursion, walk by root travel)
are data-derived per section, declared in code; they cannot
invent magnitude but they do guarantee the sign convention
matches the section — direction cosine is therefore partly
sign-assisted for bow/walk. Named here so a future fresh claim
pre-declares sign handling.

## 4. Burned material / claim ceiling — held

0 fresh clusters every word, bow MATERIAL-INSUFFICIENT in the
headline, licences stated, CMU-derived video local/gitignored,
capacity declared (4 packets, 7 labelled clips, 0 trained
weights). Selector searches only labelled clips of the word's
own family, so no word-understanding or selector-generalisation
claim is available; none is made. Seed bounds (waist-up, no
legs, hand not raised, "hand up" position NOT established) are
stated in doc and results. Ceiling "plumbing connection on
labelled practise/burned sections; NOT acting, NOT likeness,
NOT fresh proof, NOT Step 7" is the correct ceiling — with the
downgrades in §6 narrowing "plumbing" further.

## 5. Painting / identity gate — none found

`warp_servant` is `cv2.remap` of the seed panel only, bilinear,
border-replicate (edge pixels of her own panel; no occlusion
fill, no new colours beyond interpolation). Grep of
construction + core + run paths: no paint/generate/inpaint
capability; the only `fill=` is video title-card text, and grid
tiles get a black label bar painted over the tile top in the
artefact video (not in measured frames; it can cover the head
region in the labelled grid — artefact flaw, not a frame flaw).
Identity: report is literally `identity_gate_applied: False`
plus MAE; no identity metric exists to gate with, so K3 holds
trivially and C7 would be hash-identical by construction.
The builder's grep audit covers only `construction.py` and only
exact forbidden strings; this reviewer's wider grep found
nothing more.

## 6. Downgrades (sub-claims that exceed the evidence)

1. **"Connection built" → ledger connection, not executive
   control.** In `run.py` the chunk is selected first and
   `build_plan` is called afterwards to hash packet+chunk into
   a plan whose goals/engines are constructed to match each
   other; the plan never authorises, blocks, or is consulted by
   the warp. The traced Step-5 gap (plan discards chunk) is
   closed as bookkeeping, not as control flow. Do not cite
   Step 6 v0 as "executive plan → movement" causation.
2. **Blind cut is not blind under §8.** The video shows the
   labelled grid (same true/shuffled/freeze clips, looped
   twice) before the 9 blind clips of the identical frames;
   recognition from the grid, not word identification, can
   drive answers. Owner eye remains UNJUDGED and final, but a
   future eye cut needs fresh clips not shown labelled first,
   or the grid and blind cut in separate sittings/files.
   Mechanical FAIL stands regardless; the eye can only cap
   further, never rescue — correctly stated in the doc.
3. **Packet confirmation is asserted, not evidenced.**
   `packet_for` hardcodes `confirmed_by_owner: True`; packets
   lack forbidden parts and an owner test (§3.1), and protocol
   §3.1 names hardcoded confirmation a STOPPED kill for an
   exam. For practise plumbing with owner ruling relayed in
   session this is a labelling bound, not a hidden pass — but
   no artefact here proves confirmation, and a fresh attempt
   must hash-freeze owner-confirmed packets before generation.

## 7. What would change this verdict

Nothing on this material: it is burned for tuning-to-pass.
A future attempt needs a new protocol/freeze, owner-confirmed
packets, fresh clusters (bow first), P1–P5 passing on practise
(including a jointly-passing practise trial per word — the
amplitude-attenuation and tear sections traced in the doc),
the missing controls/bars, and a genuinely blind owner cut.
Until then: **FAIL kept (practise), connection = ledger-level,
owner eye UNJUDGED, likeness UNKNOWN, Step 7 not earned.**
