# RESEARCHER — UAI redesign: find the solid core, remove the rest

Role: researcher audit for owner Shariya Kabir. Owner complaint audited:
too many ideas, no solid core.
Scope read: `docs/RACE44.md`–`RACE53.md`, `PREUNSEEN_LEARNING_LAYER.md`,
`FEEDBACK_LOOP.md`, `ORGAN_FEEDBACK.md`, `ORGAN_VECTOR.md`,
`MAF_LHE_ORGANS.md`, `CFHM_ORGAN.md`, `AIGRIM_LEARNING_CATEGORY.md`,
`FULLSTACK.md`, `NEURON_ATTACHMENT_AUDIT_RACE44-50_FULLSTACK.md`,
`STATUS.md` tail, `KNOWN_LIMITATIONS.md`; code spot-read
`src/uai/race47/run.py`, `race50/run.py` (rig/warp/graph) and module
inventory (73 entries in `src/uai/`, 153 docs in `docs/` — OBSERVED).
No code changed, no downloads, no rerun/rescore of burned loops.

## Laws held throughout (not negotiable in this redesign)

- Forever-2D: video is a 2D screen watched straight; no 3D squeeze.
- Warp own pixels only; code never paints her / invents identity pixels.
  Occlusion fill, if ever added, only from her own other panels.
- Identity/anatomy = observer only, never gate/shrink/freeze/select.
- Owner eye final; likeness UNKNOWN until owner judges. Builder eye ≠ verdict.
- Honest FAIL kept; burned loops are validation, never pristine unseen;
  no tuning after scoring.
- Q1–Q4 unanswered (clean-licensed + own capture vs research-only NC;
  download permission; own acting-capture burden; GPU platform).
  Silence is not yes. This redesign needs no download and no capture.

Evidence labels: OBSERVED = measured in cited doc/code;
INFERRED = researcher conclusion; UNKNOWN = not established.

---

## 1. Bottom line (INFERRED from OBSERVED below)

Owner is right. There is exactly **one proven generation chain** and
about a dozen attached ideas that each failed their own shuffled control
or never drove pixels. The solid core is not a predictor. It is an
**acting instrument**:

```
forever-2D screen
  → K=12 screen-part rig state (48 numbers, anatomy UNKNOWN)   [race47]
  → director intention (10-number Laban-proxy descriptor)      [race49/50]
  → motion-graph composition of WHOLE REAL excursion chunks    [race50]
  → rig state → flow → backward warp of her own seed pixels    [race47/48]
  → biomechanics + identity observers report; owner eye judges
```

Everything that tried to *learn unseen direction from 4 training loops*
failed the same way (direction cosine ≈ 0), across transformers
(44–46), GRU+fear/clock (51), weight-space consolidation (52), organ
integration (53), pre-unseen rehearsal, and three feedback loops.
That is not twelve separate failures. It is one fact repeated:
**direction knowledge is not in 4 loops; amount/timing structure is.**
Race50 passed precisely because it stopped hallucinating direction and
reused real excursion paths. Redesign = build the product around that
fact, demote everything else to observer/tooling/archive, and stop
adding organs until the core passes an owner-eye Exam B.

Two exams were conflated, which manufactured idea-proliferation:

- **Exam A — predict the held future** (warp MAE vs copy, direction cos).
  Every learned arm loses to copy/freeze. Step3 FAIL races31–53 stands.
- **Exam B — generate plausible acting under a director intention**
  (amount, intention adherence, seams, owner eye). Race50 mechanism
  PASS; owner verdict still UNJUDGED.

The core below is an Exam B instrument. It must never be sold as Exam A.

---

## 2. The triad: melt / freeze / direction are one mechanism

### Freeze = the loss optimum, not an owner law (OBSERVED, RACE44)
- Zero-motion MSE beats persistence-delta MSE ~2.5× every loop
  (idle 0.193 vs 0.481; milestone 0.651 vs 1.901; working 0.052 vs 0.132);
  optimal gain on last delta is negative (−0.04..−0.14, oscillation).
- Averaging is the same freeze in other clothes: WTA best-of-6 beats
  MSE-mean by 1.47 MAE (24.46 vs 25.93, RACE45) yet still loses copy
  22.13; DMP learned forcing (averaged shape) hurts vs plain spring
  (22.81 vs 22.36, RACE48); mean progress curve / mean path lose to
  retrieval (RACE49/50); ridge/taskvec rollout spacing 0.09–0.13
  (RACE53, PREUNSEEN). Retrieval-of-whole > averaging, every time.
- One written hold rule froze by design: race33 confidence gate
  cos<0.3 → delta=0, 84.7–86.8% held, ratio 0.006 (RACE44 audit).
  No literal "always stay still" owner law exists.

### Melt = wrong direction × coarse warp × gain overshoot (OBSERVED)
Ranked causes (AIGRIM_LEARNING_CATEGORY melting audit, race52):
1. Wrong predicted direction drags pixels to wrong places = smear.
2. Coarse 15×15 flow grid (32 px cells, `race47/run.py` G=15,
   CENTRES ×32) bilinear-upsampled to 480: face/hands below cell size
   cannot move as units. Oracle warp MAE is still 20.17 despite healthy
   Jacobian (fold fraction 0.0) — representation coarseness alone costs.
3. Occlusion: warp cannot create newly visible pixels; border-replicate
   stretches edge pixels.
4. Repeated resampling in rollout compounds blur.
Plus feedback overshoot: proxy-judge loop spacing 0.126→2.816→4.233→1.351,
owner label "third panel melted" (FEEDBACK_LOOP, ORGAN_FEEDBACK).
Damping fixed melt but under-corrected amount (0.126→0.192).

### Direction = the wall (OBSERVED, every learned arm)
Direction cosine: race44 −0.099, race45 best −0.027, race46 trace
spacing-corr +0.216 but MAE worse, race51 0.021, race52 taskvec 0.020,
race53 integrated 0.0339, pre-unseen combined 0.0010, feedback 0.0023,
organ-feedback 0.0025, organ-vector −0.0010. Persistence one-step
(0.0724–0.1288) beats all learned arms. INFERRED: no loss, organ, or
feedback knob creates direction that is not in the data; amount fixes
without direction trade freeze for melt (race51 spacing 0.56 vs MSE
0.13, but MAE 29.05 vs 24.00; organ-vector spacing 0.400, warp worse
in 5/5 folds). **Any future mechanism whose only effect is gain/amount
is already falsified as an acting claim.**

---

## 3. Evidence ledger races44–53 + organs/feedback (OBSERVED)

| Run | Mechanism | Verdict | Key numbers (mean LOCO/validation) |
|---|---|---|---|
| 44 | forever-2D fork transformer | FAIL kept; fork/layout PASS | with 25.93, without 26.56, shuffled-screen 28.62, copy 22.13, ratio 0.117, corr −0.099 |
| 45 | WTA K=6 + intention + aug | FAIL, kill triggered | best-of-k 24.46 < copy 22.13 false; top-head 27.47 selector fails; ratio 0.126 |
| 46 | snapshot-trace + TinyTunes ministries/story | FAIL all bars, kill | trace 26.84 ratio 0.252 corr +0.216; raw 26.09; shuffled-time 26.29 beats trace MAE |
| 47 | K=12 rig + phase | rig PASS, phase FAIL | rig flow resid 3.03 vs global 4.77/shuffled 4.34; warp 20.16 vs copy 23.21; phase 0.8299 = shuffled 0.8297 |
| 48 | DMP goal in rig space (Exam A, goal given) | goal real, forcing decoration | dmp 22.81 < copy 23.21 < shuffled-goal 24.31; linear-goal 22.20 best; spacing 0.279 |
| 49 | Laban-retrieved progress grammar + biomech observer | timing real/tiny, spacing FAIL | grammar 22.12 < linear 22.20 < mean 22.22 < shuffled 22.23; spacing 0.0807 all arms; COM path actual 37.82 vs straight 4.23 (~9× excursion-and-return) |
| 50 | motion-graph whole rig-path chunks by intention (Exam B) | **mechanism PASS B1–B7, owner UNJUDGED** | spacing 0.6754 (was 0.0807), COM ratio 0.7864, intention dist 1.0233 vs shuffled 1.9851/mean 2.0100, seam 0.8836, distinct segs 3.35/4; MAE diagnostic 25.03 loses copy (not a bar) |
| 51 | fear FiLM + camera-clock gate + direction/magnitude loss | FAIL kept | main MAE 29.05 vs MSE 24.00 vs shuffled 29.61 vs copy 23.21; spacing 0.56 vs 0.13; cos 0.021 |
| 52 | Aigrim consolidation-by-weight-space | FAIL kept, structure real | freeze 0.641 < taskvec 0.767 < persistence 0.896 < pooled 0.927 < soup 1.089 < shuffled-soup 1.107 (one-step norm. MAE) |
| 53 | organs LHE→MAF→CFHM→Aigrim integration | FAIL, kill triggered | integrated 0.6920 = shuffled-edges 0.6918; CFHM AUROC 0.7183; LHE coverage 0.6, EIG 0.0273 vs random 0.0191; rollout spacing 0.0909 |
| pre-unseen | rehearsal ridge + taskvec + CFHM/fear/MAF/LHE tests | FAIL, unseen LOCKED | warp 24.49 vs copy 23.21; spacing 0.1261; cos 0.0010; CFHM AUROC 0.7658 vs shuffled p95 0.7666 (edges decoration); MAF psi-swap changes nothing; fear shuffled matches main |
| feedback | proxy-judge reply loop | FAIL, melt overshoot | spacing 0.126→2.816→4.233→1.351; warp 30.90; cos 0.0023 < shuffled 0.0055; transfer theta better (spacing 0.625) = damping |
| organ-feedback | fullstack organs judge sections, damped | FAIL, sense not established | spacing 0.126→0.192 no melt; cos 0.0025 = amount-matched generic 0.0026; JEPA trust inert 1.0 |
| organ-vector | unsaturated per-part organ vector field | FAIL, kill triggered | saturation fixed (clip-binding 0.0) but cos −0.0010 << shuffled p95 0.0374; executive vector exactly zero (bug: seed pivots (0,0)) |
| fullstack v1 | executive→TRACE/S_t→JEPA→copied construction→observers | integration PASS, generation disconnected | idle MAE 1.3685 ratio 0.9573 (seen-loop memorised construction, declared); plan/JEPA/observers change 0 pixels (hash-proven) |

Attachment audit (OBSERVED): neurons drive warp in 44–46; races47–50
have no neurons (k-means/SVD, spring, 1-NN, beam search drive warp);
fullstack pixels are copied declared source. Disconnected pieces:
race45 per-step score selection, race46 story gate (meter, not gate),
race47 phase, race49/50 biomechanics (observer, correct), fullstack
executive/JEPA/CORA/efficiency (dashboard).

---

## 4. Keep / Remove / Add

"Remove" = remove from the core path and from claims; archive code/docs
as negative evidence, do not delete history. Nothing here authorizes
deletion, downloads, capture, or a push.

### KEEP — in the solid core
| # | Item | Evidence | Role in core |
|---|---|---|---|
| K1 | Forever-2D screen representation | shuffled-screen costs +2.69 MAE (44), again 45 B7 | input law |
| K2 | K=12 rig state, 48-dim similarity per part, anatomy UNKNOWN | resid 3.03 vs global 4.77/shuffled 4.34; warp 20.16 vs copy 23.21; violations 0 (47) | the state variable |
| K3 | Motion-graph composition of whole real chunks (beam search, replay forbidden, seam+effort cost) | only mechanism PASS B1–B7 (50); spacing 0.08→0.68 | the generator |
| K4 | Laban-proxy intention descriptor (10 numbers) as query interface | intention dist 1.02 vs shuffled 1.99/mean 2.01 (50); retrieval ordering correct (49) | director control, declared proxy not certification |
| K5 | Linear goal interpolation in rig space (director keyframe mode) | beats DMP/spring (48); goal true 22.81/22.20 vs wrong goal 24.31 | Exam A director mode when owner gives end pose |
| K6 | Backward warp of own seed pixels (`fast_warp`/`state_to_flow`) | identity preserved by construction; oracle ceiling known | renderer (upgrade resolution, §Add) |
| K7 | Biomechanics observer (COM path, jerk, momentum, secondary lag) | found excursion-and-return 37.82 vs 4.23 (49) — the finding that unlocked 50 | observer only, never gate |
| K8 | Identity/anatomy observer, hash-proven 0-pixel change | fullstack; never-gate law | observer only |
| K9 | Method discipline: pre-registered protocol+hash, shuffled/farthest/mean/copy/oracle controls, decomposed metrics (amount/corr/cos/seam, never MAE alone), FAIL kept | every race; LHE ledger is this discipline formalised | how core earns claims |
| K10 | Snapshot spacing-rhythm channel (corr +0.216, shuffling destroys it) | 46 | timing diagnostic / chunk-index feature candidate, not generator |
| K11 | Aigrim taskvec consolidation as offline tooling | taskvec < pooled and < shuffled weights in 52 + pre-unseen O4 PASS; direction still chance | specialist merge tool, no acting claim |
| K12 | CFHM self-history/fragility timing signal as observer | AUROC 0.72–0.77 ≫ fragility-only 0.58; edges = shuffled (53, pre-unseen) | "which part moves soon" meter only |
| K13 | Direction/magnitude anti-freeze loss lesson | unfreezes 0.13→0.56 (51) | diagnostic that freeze is loss-shaped; not a core generator |

### REMOVE — out of core path and out of claims (archive as evidence)
| # | Item | Why (evidence) |
|---|---|---|
| R1 | Learned unseen-direction predictors as core (44–46 transformers, 51 GRU) | cos ≈ 0, lose copy, kill criteria triggered (45, 46) |
| R2 | WTA score selector / intention channels / augmentation as fix | top-head 27.47 worse than control; intention/aug bars FAIL (45) |
| R3 | TinyTunes ministries + story reconstruction gate in generation | ministries hurt MAE vs raw; story head never drives warp (46, attachment audit) |
| R4 | Phase (race47 definition) | shuffled = phase 0.8297 vs 0.8299; decoration |
| R5 | DMP learned forcing / spring dynamics | forcing hurts vs spring; linear beats both; settle-then-still freeze (48) |
| R6 | Progress-only spacing grammar u(t) on straight path | spacing mathematically pinned 0.0807; timing without excursion (49) |
| R7 | Fear-vector FiLM + camera-clock gate as learned mapping | correspondence tiny/not established; shuffled fear matches main (51, pre-unseen O5 FAIL). Fear may return only as owner-set director knob, §Add |
| R8 | MAF mechanism/artifact psi organ | psi non-degenerate yet swap/sign-flip changes nothing at n=4; not separable (pre-unseen O3 FAIL, 53). Permanent-bound candidate until many environments exist |
| R9 | CFHM neighbour-edge contagion | shuffled edges = integrated MAE/AUROC (53, pre-unseen K2). Keep K12 meter only |
| R10 | LHE EIG/coverage as acting organ | coverage 0.70 vs nominal 0.88, very wide intervals, EIG tiny/diagnostic (pre-unseen). Keep ledger discipline K9 only |
| R11 | Feedback loops (proxy judge / organ scalar / organ vector) as correction | amount-only, cos ≤ shuffled/amount-matched, melt or under-correction; organs judge amount/coherence not direction (all three FAIL, kills triggered) |
| R12 | Fullstack executive/JEPA/CORA/efficiency as generation | dashboard/report only, pixels copied; JEPA trust inert 1.0; executive vector zero bug in organ-vector |
| R13 | Golden-ratio timing | falsified: median ratio 1.118, phi best 0/5, shuffling closer to phi (51/GOLDEN_RATIO) |
| R14 | Confidence-hold freeze (race33 form) and any identity gate | froze 85–87% by design; violates never-gate law |
| R15 | New-organ-per-race process itself | 73 src entries / 153 docs, one PASS mechanism; each organ added beside, then integration (53) proved attachment ≠ usefulness |

### ADD — only what the core needs to be judged (no new organs)
| # | Item | Why / bound |
|---|---|---|
| A1 | **One core module + contract**: `rig → intention query → chunk graph → warp → observers`, single entry, chunk library versioned from existing 5 loops only | kills beside-not-inside disease; library growth only from owner-approved own material, Q1–Q4 still gate downloads/capture |
| A2 | **Owner-word intention vocabulary**: small set of director moments (e.g. hears-name/startle-shy-settle) mapped by hand to descriptor targets + two-phase queries, declared mapping | race50 query was held-path proxy; true Exam B is owner-chosen moment + owner eye, still UNJUDGED |
| A3 | **Abstain/UNKNOWN when library lacks the intention** (distance threshold pre-registered; milestone fold spacing 0.3499/intention 1.872 shows sparsity) | honest bound instead of hallucinated acting; abstention is a label, never a freeze of a generated section |
| A4 | **Finer warp renderer**: finer/local flow than 15×15/32px + occlusion fill from her own other panels only; identity observer reports, never gates | melt causes #2/#3; renderer upgrade, not acting knowledge — must re-prove oracle ceiling improves without identity change (owner eye) |
| A5 | **Per-part secondary-lag preservation check** on composed chunks (chunks carry real per-part timing; single-clock arms forced lag corr 1.0 vs actual 0.7137, race49) | guards against reintroducing single-clock melt/freeze |
| A6 | **Owner-eye Exam B protocol**: capped sections, one recommendation, amount/intention/seam numbers shown with video, owner labels direction/timing/fear/body-part in own words before any reveal | owner eye is the missing label type every feedback loop lacked; burden-capped, separate sitting |
| A7 | **Exam A/B label on every future claim** + decomposed scorecard (spacing ratio/corr, cos where applicable, seam, intention dist, warp MAE diagnostic) | prevents MAE-freeze trap and prediction/generation conflation |
| A8 | Fear/clock **only as owner-set director knobs** (amount of shrink/hold-snap in query descriptor), never learned FiLM/gate | owner observation preserved without falsified learned mapping (R7) |

Explicitly NOT added: diffusion/foundation model, 3D, painted art,
new psychology organ, MPC on progress grammar, more loss tweaks on
burned loops. Each needs Q1–Q4 or a new falsifier first (§6).

---

## 5. Candidate solid-core mechanisms, ranked

Ranking criterion: passed its own shuffled/farthest/mean controls,
drives pixels causally, respects laws, needs no unanswered Q1–Q4.

1. **Motion-graph whole-chunk composition by intention (race50).**
   Only PASS. Amount restored (spacing 0.6754, COM 0.7864), intention
   adherence ~2× wrong-intention/mean, seams smoother than recorded
   boundaries (0.8836 vs oracle 1.4543), novel compositions (3.35/4
   source segments, replay forbidden). Bound: MAE diagnostic loses
   copy, spacing corr −0.027, milestone/waking folds weak, descriptor
   proxy, owner UNJUDGED. This is the core generator.
2. **Director-keyframe linear rig interpolation + retrieved progress
   (races48/49).** Goal direction is real structure (wrong goal +1.50
   MAE); linear is honest mechanism; retrieved timing ordering correct
   but margin ~0.3% MAE. Use when owner supplies end pose; never claim
   free acting (excursion missing by construction).
3. **Whole-path 1-NN retrieval (race50 whole_nn arm).** Best intention
   adherence (0.9356) and amount (spacing 1.0707) but it is replay —
   novelty 0. Keep as ceiling/control and fallback, not generator.
4. **Aigrim taskvec consolidation (race52/pre-unseen).** Weight-space
   structure real (beats pooled + shuffled weights twice), half-strength
   clamp helps. Direction chance. Offline tool for merging future
   specialists if data ever arrives; not in generation path now.
5. **CFHM self-history timing meter (53/pre-unseen).** AUROC 0.72–0.77
   real, edges decoration. Observer for "which part moves soon";
   must never scale/gate generation (that was R9/R11 failure shape).
6. **Anti-freeze diagnostics: WTA best-of-k + direction/magnitude loss
   (45/51).** Prove freeze is averaging/loss-shaped (best-of-k +1.47
   MAE; spacing 0.13→0.56). Selector/direction still fail. Keep as
   audit instruments when any learned arm is proposed again.

Not ranked (falsified as core): phase, DMP forcing, progress grammar,
ministries/story, fear FiLM/clock gate, MAF psi, CFHM edges, LHE EIG,
all feedback correction, fullstack generation. See R1–R15.

INFERRED core sentence for the owner: *She does not predict the future
from 4 loops; she performs by recomposing real movements she has
already made, chosen by intention, warped from her own pixels, and
judged by your eye. New acting knowledge needs new acting data (Q1–Q4)
or your labels — not another organ.*

---

## 6. Falsifiers — what would kill or earn each piece

Pre-register before scoring; burned loops = validation; fresh owner
material only for pristine claims. Any FAIL kept, no retune-and-rescore.

| Claim | Falsifier (kill if…) | Earns next step if… |
|---|---|---|
| Core graph generation (Exam B) | Owner eye rejects capped Exam B sections (A2/A6), or true-intention graph ≤ farthest-intention graph on intention dist + owner preference | Owner accepts sections as her acting; then library/intention vocabulary may grow by owner-approved material only |
| Intention descriptor (K4) | Owner-word queries (A2) retrieve no better than shuffled-word queries on adherence + owner preference | Descriptor is a real director interface, not held-path proxy |
| Rig state (K2) | Finer renderer (A4) or new seed pose makes rig warp ≤ copy, or parts incoherent to owner eye | Rig remains state variable for new poses |
| Warp renderer upgrade (A4) | Oracle-ceiling MAE does not improve vs 20.17, or identity observer/owner eye sees identity change, or fill uses non-own pixels | Melt cause #2/#3 reduced without painting |
| Abstain rule (A3) | Abstains on intentions owner judges present in library, or never abstains on milestone-like sparsity | Honest UNKNOWN bound works |
| Linear-keyframe mode (K5) | Wrong-goal control stops losing, or owner rejects arrival-without-excursion even with keyframe | Director mode kept beside graph |
| Taskvec tooling (K11) | On any future specialist set, taskvec ≤ pooled or ≤ shuffled weights | Consolidation stays in toolbox |
| CFHM meter (K12) | AUROC ≤ shuffled-edges p95 or ≤ fragility-only on fresh material (already edges-dead; meter itself must beat both) | Timing observer only |
| Any revived learned predictor | Direction cos ≤ persistence or ≤ shuffled p95, or spacing outside [0.5,1.5], or warp ≥ copy — on fresh, non-burned material under Q1–Q4 ruling | Only then may Exam A claim reopen; architecture tweaks on 5 burned loops are pre-falsified by races44–53 |
| Any revived feedback/organ correction | Cos ≤ amount-matched generic or ≤ shuffled p95 (exact kill that fired three times), or saturation clip-binding >0, or executive/identity signal exactly zero/inert | Correction must prove direction sense, not amount |
| MAF/LHE/CFHM-edge organs | Psi-swap / shuffled-edge / random-EIG controls match main again (as in 53/pre-unseen) | Stay archived; revisit only with many environments / fresh labels |

Stop rule for the whole redesign: if owner-eye Exam B fails, do not
add an organ. Report FAIL, keep core as instrument, and the next
decision is owner's: labels, Q1–Q4 data ruling, or stop. Silence ≠ yes.

---

## 7. Recommended next step (one, not a menu)

Build A1+A2+A3+A6 as a single pre-registered Exam B package on existing
material only (no downloads/capture): core module wrapping race47 rig +
race50 graph + warp + observers, 2–3 owner-word intention moments,
abstain threshold, capped owner-eye sitting with video + decomposed
numbers. A4 finer warp only if owner eye names melt in that sitting.
Everything in R1–R15 stays out of the path and out of claims.

UNKNOWN, unchanged: likeness, owner Exam B verdict, phone fps, long
generation >60 panels, anatomy naming of K=12 parts, general/final UAI.
Step3 free unseen acting FAIL stands regardless of Exam B outcome.
