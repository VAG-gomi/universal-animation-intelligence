# Reviewer — rig template: FAIL kept confirmed, builder claims DOWNGRADED

> Plain card: I tried to refute the builder's FAIL and could not —
> every answered word fails frozen bars, recomputed independently.
> But three builder claims do not survive refutation and are
> downgraded: (1) "causation fixed / culprit exactly stage C, not
> the measurer" — walk's first failing stage is B, D loses another
> 17–24% on wave/walk, and the calibration that exonerates the
> measurer was not the protocol's calibration; (2) "plan is
> causal" — the runner overwrites the plan's word and the recorded
> plan hash is identical for all four words; (3) "bone-length bar
> jointly unattainable" — shown only for this nominal-anchor
> composite-bone geometry, not in general. Tear p95 improvement is
> real as measured but bounded (cell-centre field, fg–fg p95;
> max neighbour step still >8px). Amplitude got *worse* than
> Step 6 on wave/bow. 2 iterations used = protocol cap: stop on
> this material, no third tuning round. Eye UNJUDGED, likeness/
> anatomy UNKNOWN, waist-up/hand-down, bow material-insufficient
> for fresh claims, not acting, no Step 7.

## Verdict per word (frozen bars, never pooled)

| word | D/A spacing (bar 0.80–1.25) | D/A excursion (0.70–1.30) | tear p95 (≤8) | first failing stage | verdict |
|---|---|---|---|---|---|
| hello (=wave, zero extra credit) | 0.493 FAIL | 0.545 FAIL | 4.77 pass | C (C/B spc 0.593 <0.85) | **FAIL** |
| wave | 0.493 FAIL | 0.545 FAIL | 4.77 pass | C (0.593) | **FAIL** |
| walk | 0.687 FAIL | 0.734 pass | 3.72 pass | **B** (B/A spc 0.792 <0.90) | **FAIL** |
| bow | 0.698 FAIL | 0.681 FAIL | 2.42 pass | C (C/B spc 0.732 <0.85) | **FAIL** |
| dance / sit | — | — | — | abstain, 0 frames | abstain ✓ |

Overall: **FAIL** (not PARTIAL — no word passes; not
MEASURER-INVALID overall — stage bars B/A, C/B and bone-length
fail before pixels are involved, so the joint FAIL stands even
with the calibration defect below). Direction cosine passes
(0.941/0.967/0.998 ≥0.70), spacing corr, freeze, foldover, area,
bg flow, max disp all pass; controls wrong/shuffled/freeze
joint-FAIL every word (walk wrong-word cosine 0.822 passes alone,
joint bar correctly decides). Hello true arm is byte-identical
numbers to wave; its shuffled arm differs (different permutation)
— reported, zero credit, offsets nothing.

## What I recomputed (not just read)

- **Stage arithmetic**: B/A×C/B×D/C = D/A within rounding for
  every word, excursion and spacing (max diff 0.001). Ratios
  multiply out; no arithmetic gaming.
- **Omitted stage bar**: protocol also bars C/A spacing
  0.80–1.25; `results.json` stage_bars and the runner's verdict
  code omit it (also omit unreported-violations and paired-tear
  bars). Recomputed C/A spacing: wave/hello 0.593 FAIL, bow
  0.732 FAIL, walk 0.851 pass. The omission did not create a
  false PASS here, but the runner's PASS condition is weaker
  than the protocol — a future PASS from this code would need
  re-checking against §5 in full.
- **A/B from material**: rebuilt keyframes from the same sections
  (141_16@0, Neutral_FW@15, 113_02@9 — ids match protocol §6).
  Wave/bow B/A = 1.000 exactly because the serving bone
  displacement is bit-identical to A (max|B−A| = 0.0): stretch-only
  projection never moved the serving bone. That is not
  "keyframes preserve motion" in general — non-serving bones were
  clipped (projection hits wave 27, walk 74, bow 3 in the UAI
  venv; hit count is environment-sensitive, 21/68 under system
  numpy, headline numbers identical).
- **C, tear, field**: recomputed cell field, C/B, tear/area/
  foldover/max-disp — all match reported exactly. Weights sum
  error 4.4e-16. **D**: recomputed warp+Farneback in UAI venv —
  cosine/excursion/spacing/corr match reported for all words.
- **Hashes**: protocol sha256 and template_hash recompute and
  match results/template.json. Scale 48px/unit, cap 24px, no
  per-word gain found in rig/runner. Grep of rig.py + runner:
  no paint/generate/direction-invent/identity-gate.
- **Amplitude vs Step 6 baseline** (paired, same sections):
  wave spacing 0.580→0.493, excursion 0.596→0.545; bow spacing
  0.792→0.698, excursion 0.787→0.681; walk spacing 1.276→0.687
  (overshoot traded for undershoot). The rig bought tear with
  amplitude and is now further from the spacing bar on wave/bow
  than Step 6 was. Any "progress" claim must carry that trade.

## Refutations that succeeded (claims downgraded)

1. **"Culprit exactly stage C, not measurer" — DOWNGRADED.**
   Walk's first failing boundary is B (0.792), and its C/B >1
   (1.075 spc / 1.147 exc) is amplification, not dilution —
   because A double-weights l_ankle (parts 7/9/11) while B is the
   l/r mean. Walk stage ratios compare different quantities;
   causation separation is broken for walk, as the builder's own
   mismatch note admits but the headline does not. Wave/walk
   D/C spacing 0.833/0.807 (excursion 0.757/0.812) is a second,
   substantial loss after C. Exactly-one-stage blame (protocol
   §4) is not what the data show.
2. **Calibration exoneration — INVALID as run.** Protocol §4:
   known translations "in each serving region". Runner instead
   shifts the *whole seed* in x only (`warpAffine`, median over
   fg cells) — global-translation recovery 0.985–0.988 says
   almost nothing about local serving-region warp measurement,
   and nothing about bow's y-axis. Raw D is reported and no
   correction factor was applied (good), but "not measurer
   calibration" is unproven. Pixel-amplitude component alone
   would be MEASURER-INVALID under §4; joint FAIL stands on
   pre-pixel stage bars.
3. **Aggregation asymmetry contaminates C/B and D/C.** C is the
   *mean* over serving cells (wave 6 cells, bow 10, walk 48);
   D is the *median* over serving cells. Recomputed walk C/B
   under median aggregation: 1.442/1.318 vs reported mean
   1.147/1.075 — the stage ratio is largely an aggregation
   choice, exactly the mismatch the researcher handoff warned
   must be declared identically on both sides. It was not.
4. **"Plan is causal" — DOWNGRADED to bookkeeping-plus-gate.**
   Runner builds plan before selection (good order), then calls
   the rig with `{**plan, "word": family}` — overwriting the
   plan's word, so the rig's word check cannot fail for the true
   arm, and the wrong-plan counterfactual is manufactured by the
   same overwrite. Recorded `plan_hash` is identical
   (6c6fadbd…) for hello/wave/walk/bow: it binds neither word,
   packet, nor chunk (the binding `construction_plan_hash`
   exists in build_plan but is neither recorded nor passed to
   the rig). Wrong/no-plan abstention is real code behaviour,
   but hash-bound causal authorisation is not established.
5. **Template hash does not cover the iteration-2 change.**
   Template declares `rigid_length: true`; the actual semantics
   (stretch ≤+2%, shortening unlimited, tol 0.02, serving-bone
   and aggregation definitions) are not in the hashed template.
   Iteration 1→2 changed constraint meaning without changing
   what the hash covers. Freeze integrity is therefore partial:
   bones/sigma/limits-as-declared are hashed, behaviour is not.
6. **Constraint reporting is partly hardcoded.** Rotation is
   computed from the first child only; leaf bones (wrist, head,
   lower — the serving bones) get rotation 0 by construction, so
   rotation_max (3.97–6.08°) understates serving-bone rotation.
   The 75° limit is counted, never enforced or abstained on.
   `unreported_violations: 0` is a literal, not a measurement.
   Keyframe `source_frame` is 0–29 relative index, not the
   recorded frame (bow @9 traces to "0"), weakening the 30/30
   trace claim to count-only.
7. **Tear "fixed" — bounded, not general.** Tear is p95 of
   neighbour differences of the smoothed 15×15 cell-centre
   field, fg–fg pairs only — a different, smoother measurand
   than Step 6's part-constant grid, so the paired improvement
   (8.86→4.77 etc.) is partly definitional. Max neighbour step
   is still 11.76px (wave) / 10.8px (walk) >8px bar value; p95
   passes, visible boundary damage is not excluded. Sigma=56px
   smoothing guaranteeing lower neighbour steps is the mechanism
   — and the same smoothing is the C/B amplitude loss. The
   trade is real and measured; "fixed" overstates it.

## Bone-length bar conflict — ruling

Bar as frozen: length change ≤2% any bone/frame. Observed max:
wave 14.87% (wrist_r shortening), walk 14.61% (shoulder_l),
bow 12.28% (elbow_r) — **FAIL for every word, stands**. I do not
waive it retroactively; changing it is a new protocol.

Builder's "jointly unattainable with B/A" is **not established**
in general. What was shown: exact projected-length enforcement
on *this* geometry destroyed bow (iteration-1 B/A 0.007,
builder-reported, no artifact preserved). This geometry stacks
the deck: rest pose from nominal full-body anchors on a waist-up
seed, composite segments skipping existing joints (root→ankle
170px skipping hip/knee, torso→head skipping neck, hips→chest),
independent per-joint translation instead of FK rotation. Raw
recorded shortening is real foreshortening, but alternatives
were not tried: intermediate neck/knee/hip bones (joints exist
in the 17), rest lengths from the recorded section, 3D mocap
bone length (constant by construction) as the barred quantity,
or a stretch-only bar declared *before* the run. Honest label:
unattainable under the builder's chosen 2D nominal-anchor
template; protocol bar and template design conflict, and the
next protocol must resolve it on paper before code — which
quantity, which bones, which rest source.

## Bounds that still stand

Practise/burned sections only, 0 fresh clusters; bow
MATERIAL-INSUFFICIENT for fresh claims; region bones, anatomy/
likeness UNKNOWN, waist-up seed, hand-down; eye UNJUDGED and
final for acting/melt; not acting, no Step 7; licences as
Step 6 (CMU conditional local-only, 100STYLE CC BY 4.0).
Iteration-1 numbers are builder-only (no preserved artifact).

## Recommended next step (one, with why)

Stop rig iterations on this material (cap reached) and write the
next protocol fixing the *measurement* sections before any new
rig work: identical aggregation A/B/C/D, per-serving-region
calibration on both axes, plan hash that binds word+packet+
chunk without runner overwrite, template hash covering
constraint semantics, and a bone-length quantity that is
attainable by construction (declared bones/rest/3D-vs-projected).
Why first: stage C weight concentration (the builder's proposed
fix) cannot be judged while C/B moves 1.15→1.44 under an
aggregation change and the measurer is unexonerated — tuning
weights against these ratios would tune against the ruler.
Then fresh sections (bow supply first) and owner blind eye.
Do not rebuild executive/selector direction; they are still not
the wrong section.
