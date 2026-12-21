# REVIEWER — Watch + Practise Step 3 (independent)

Verdict: **FAIL kept. Kill criterion triggered. Practise
mechanism NOT established in this substrate. No step-4 building
on practise state. Dream/review and curriculum are decoration
as defined. Do not retune dose/lr/ridge on these burned loops
to rescue.**

Reviewed: `docs/WATCH_PRACTISE_STEP3_PROTOCOL.md` (sha256
`018fd88d…e33`, matches `results.json:protocol_sha256` — that
proves the file is unchanged since the run, not that bars were
fixed before scoring; no timestamp/hash-chain evidence),
`VERIFIER_WATCH_PRACTISE_STEP3.md`,
`RESEARCHER_WATCH_PRACTISE_STEP3.md`,
`src/uai/newborn/{practise,run_practise}.py`,
`tests/test_practise.py`, `examples/watch_practise_step3/
results.json` + video name. No rerun; bars recomputed from
`summary`/`per_fold` in the JSON. Owner eye UNJUDGED,
likeness/anatomy UNKNOWN, step3 unseen-acting FAIL stands,
Q1–Q4 unanswered.

## 1. Recomputed bars (protocol numbering, not verifier's)

Summary = mean of 5 fold means, recomputed exactly, all match.
n = 4 held sections/fold, 20 total, 16 train/fold.

| Bar | Recomputed | Stored | Reviewer reading |
|---|---|---|---|
| B1 full MAE < single | 2.6816 < 2.2868 **FALSE** (+17.3%) | false | Repetition hurt held-loop MAE. Full beats single in **1/5 folds** (milestone only, 5.4107 vs 5.4340). |
| B2 full < shuffled | 2.6816 < 2.8989 TRUE | true | Pooled only: full loses to shuffled in 2/5 folds (making_something, milestone). Label signal real (§3), practise not shown. |
| B3 full endpoint < freeze | 5.9047 < 5.6088 **FALSE** (+5.3%) | false | **Protocol kill**: "full loses freeze endpoint → practise mechanism not established, stop." Full endpoint beats freeze in 2/5 folds. Full MAE also loses freeze (2.6816 vs 2.3020, +16.5%; 1/5 folds). Mid-path MAE same story (2.8019 vs freeze 2.3826, single 2.3672) — not an endpoint-only artifact. |
| B4 dir cos > 0.20, > shuffled | 0.7438 vs −0.0195 TRUE | true | True but **label-leaked** (§3); not retention evidence. |
| B5 spacing in [0.4,1.6] | 0.943 TRUE pooled | true | **Pooling rescue**: per fold milestone 0.2847 (below band, near-freeze amount) and working 1.6057 (above band). Pooled pass hides both. |
| B6 retention degrade less | full +0.0225 < single +0.2967 TRUE | true | Delta true, claim misleading (§4): after interference single 2.5835 still beats full 2.7041; full was worse before and after. |
| B7 curriculum ≤ repeated | 2.5895 ≤ 2.5910 TRUE | true | Gain 0.0015px at **1.5× the dose** (§2). Decoration. |
| B8 full < matched no-dream/review | 2.6816 < 2.6457 **FALSE** | false | Dream/review decoration-or-harmful: full loses to matched in **0/5 folds**. Dose not actually matched (§2), but confound runs against matched, so direction is robust, magnitude unquantified. |
| B9 correct-sign ≥0.70, ≥ shuffled+0.15 | 1.0 vs 0.5 TRUE | true | Label-leaked (§3); 20/20 vs 10/20 is label-following. |
| B10 dose-response MAE | 2.2868 ≥ 2.3530 ≥ 2.5910 **FALSE** | false | Monotonically **worse** with dose: single < repeated10 < repeated < curriculum < matched < full. |
| B11 abstain dance/jump/hello/bow | inherited `author_purpose` TRUE | true | Not the practise learner (it never abstains; always emits a path). Runner hardcodes `confirmed_by_owner=True` — the exact bound verifier/researcher flagged. Decoration as step-3 evidence. |

Pass B1–B6 = **FALSE** (B1, B3 fail). Note code bug, harmless
this run: `pass_B1_B6 = all(bars[k] for k in bars if not
k.startswith("B7"))` actually gates B1–B6 **plus B8–B11**;
mislabeled field, would misreport a future run.

## 2. Dose accounting is wrong; "order" does not exist

`SectionModel.epoch` is full-batch GD in blocks of 32; train
n=16, so every epoch is **one gradient step on all 16 sections
at once**. Permutation/order within the batch is mathematically
irrelevant: repeated, single, spaced, massed are
indistinguishable. This is not sequential per-section practise
(researcher §0/§5 required sequential updates on shared
parameters; verifier required an exposure ledger — none exists).
Repetition here = more full-batch GD iterations.

Curriculum "epochs" contain duplicates: phase orders have
32/24/16 entries for n=16, so 60 curriculum epochs = **90
epoch-equivalents**, not 60. True doses: single 1, repeated10
10, repeated 60, curriculum 90, full 90+20 dream+15 review =
**125** (declared 95), curriculum_matched (95 curriculum
epochs) = **142** (declared matched to full). Consequences:
B7 compares 90 vs 60 dose for a 0.0015px gain; B8's "matched"
arm received *more* dose than full — since extra dose worsens
MAE throughout this run, matched was handicapped and still won
every fold, so dream/review-as-defined earn nothing; but B8 is
not a clean matched ablation and no effect size may be quoted.
Curriculum "easy→hard order" is in fact duplicate-weighting of
easy sections inside one batch, not ordering.

Capacity: 36 features → 360 outputs, **12,960 parameters vs
16 training sections (5,760 target scalars)**. No verbatim
store, but heavily overparameterised for the material;
overfitting with dose (B10) is the expected behaviour, and it
is what happened. No capacity/decay declaration, sensitivity
grid, or calibration set as verifier §2.3/§7 required; lr=0.05,
ridge=1e-3, epoch counts have no stated provenance.

## 3. Label leakage bounds B2/B4/B9 to label-following

The cue contains the answer's endpoint in near-exact form:
sector one-hot + **exact magnitude** `||mean end displacement||`
+ sector-centre cos/sin, all computed from the held section's
own end state (`label_of`, `features`). Direction cosine and
correct-sign therefore largely read the cue back. Proof inside
the run: `mean_label` (no learning at all) gets dir cos 0.965
and correct-sign 0.9, better direction than full, while losing
freeze on MAE (2.9053). Shuffled-label destroying cos
(0.7438 → −0.0195) shows the label is used, not that sections
were retained. Protocol declared the label "given at test as
purpose descriptor", so this is declared, not hidden — but the
claim ceiling drops accordingly: B2/B4/B9 license "the linear
map follows a given endpoint descriptor's direction", nothing
about practise, retention, or purpose. Damning bound: even
with endpoint direction+magnitude handed to it, full loses to
freeze on endpoint error (B3) and path MAE.

Other leakage/overlap checks:
- **Overlap: clean.** Anchor 0 only, starts 3/18/33/48, W=15
  partitions frames 3–62 non-overlapping; held loop excluded
  from training and from k-means centre fitting (train loops,
  all anchors). Researcher's pseudo-replication warning was
  honoured. Same-extraction bound remains: held ground truth
  and cue come from the same rig extraction.
- **Start-state cue:** `start_disp` is absolute pivot
  displacement at section start, declared in protocol; path[0]
  is identically zero and included in MAE (trivial frame).
- **Retention selection leak:** interference set is chosen
  using held-loop labels (`opp` = train sectors opposite to
  `unique(sect)` of the held fold). Test information selects
  the interference material. Subset sizes per fold not
  reported; per-fold retention not in `results.json` (pooled
  mean only), so B6 cannot be checked per fold.
- **Shuffled control:** label features permuted (seed 7, same
  every fold; fixed points / same-sector swaps unreported),
  but curriculum ordering still uses true magnitudes `mags`,
  and start states stay paired with their paths. Adequate to
  show label use; not a clean shuffled-sections control.
  No shuffled-sections, shuffled-part-label, synthetic arm,
  oracle-retrieval ceiling, duplicate-determinism, visual
  ablation, transfer probe, or exposure ledger — most verifier
  §5 bars (whose B-numbering collides with the protocol's) were
  never implemented. Verifier tier (MECHANISM/RETENTION) was
  never declared; neither tier sentence is earned.

## 4. Retention (B6) downgraded: confounded delta

Single is near-freeze (spacing 0.0762, one GD step); 20
interference epochs are 20× its entire training and move it
+0.2967. Full (125 epoch-equivalents) barely moves (+0.0225) —
saturation/overfit inertia is indistinguishable from retained
learning here. Interference material is already-practised
training sections (opposite sector), so it is repetition for
both arms, asymmetrically. No dissimilar-filler control, no
delay/immediate disjoint subsets, repeated arm not probed
(protocol B6 said repeated/full). Absolute result: single
after interference (2.5835) beats full before (2.6816) and
after (2.7041). "Degrades less" must never be reported without
"and is worse at every point measured."

## 5. What the run actually shows (bounded)

1. **Dose trades amount/direction for accuracy.** Spacing
   0.076 → 0.398 → 0.811 → 0.943 and dir cos 0.638 → 0.710 →
   0.752 → 0.744 as dose rises, while MAE/endpoint worsen past
   freeze. Single wins MAE by barely moving (freeze trap);
   full moves the right amount in the cued direction with the
   wrong path detail. Neither arm wins both — the same
   freeze-vs-melt tension as races 44–53, now inside practise.
2. **Label descriptor is real signal** for direction (B2/B4/B9
   as bounded in §3); shuffled labels destroy it.
3. **Dream/review and curriculum earn nothing** as defined
   (B8 0/5 folds; B7 0.0015px at 1.5× dose). Dream is not a
   rollout in a warp sandbox: start features perturbed by
   0.5× endpoint error, target unchanged. Review upweights the
   worst quartile (4/16) ×3. Drop or redefine under a new
   manifest; do not credit in any summary.
4. **Owner's repetition claim is not established in this
   substrate** — and not refuted in general: full-batch GD
   iterations on 16 sections with 12,960 parameters is a weak
   instantiation of "sections practise many times". The honest
   sentence is about this mechanism on burned loops, label
   given. Video is one max-magnitude idle section, paths
   rescaled if >24px (clipping the verifier forbade for
   scoring; display only), owner UNJUDGED — not evidence.

## 6. Required before any re-attempt (new manifest, not retune)

Sequential per-section updates with a real exposure ledger;
dose counted in presentations and matched across arms
(including dream/review); capacity declared and small vs data
or regularisation set on disjoint calibration; cue without
exact endpoint magnitude (purpose packet as verifier §2.1, or
prefix cue per researcher §4) so direction is earned, not read
back; per-fold retention with filler control and no held-label
selection; abstention inside the learner, no hardcoded owner
confirmation; fix `pass_B1_B6` gating. Any lr/ridge/dose change
motivated by these numbers is tuning on burned material and
must be labelled re-run, never fresh evidence. Step 4 must not
build on this practise state.
