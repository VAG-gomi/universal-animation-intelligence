# Neuron attachment audit — races44–50 + fullstack

Date: 2026-12-19. Static code trace only; no rerun, no rescoring.

## Verdict

Owner is right that jiggle/physics sway is not neuron acting, but that specific
bypass is **not** what races44–46 do. In races44–46 torch neuron outputs do
drive the warp. Races47–50 contain **no neurons at all** — they are
k-means/SVD rig fitting, DMP spring physics, 1-NN retrieval, and beam-search
motion-graph composition driving the same warp tool. Fullstack's rendered
construction is a copied declared source; its plan/JEPA/observers do not
drive the pixels. So attachment is correct in 44–46, absent-by-design in
47–50, and disconnected in fullstack generation.

## Attached: neuron output drives warp

### Race44
- Fork/NoFork are `nn.Module` transformers with linear flow head:
  `src/uai/race44/run.py:78-125` (head `wh` :100/:117, forward :102-106/:119-122).
- Generation: `inc = clip(p.predict_np(X)*8)` :61, accumulated into `cum`
  :63-65, then `warp_panel(seed, f.reshape(G,G,2))` :67.
- Only non-neuron steps between head and warp: clip ±24, linear split of the
  K-step increment (`step=inc/K`, :62-64), cumulative sum. No spring/jiggle.
- Warp tool itself is pure resampling, no additive term:
  `src/uai/race35/construction.py:46-74`.

### Race45
- WTA transformer, 6 flow heads + score head: `src/uai/race45/run.py:145-169`
  (`wh`/`ws` :154, heads/scores :162-164).
- Generation: chosen head `heads[0,head]*8` clipped :81-82 → cumulative flows
  :85-88 → `warp_panel` :90. Attached.
- Caveats: (a) head is fixed for the whole rollout; score head only picks the
  top head once from the first screen (`first_scores` :92-100, used :261),
  it does not re-select per step in generation (it does in rollout training
  data :65-66). (b) `best_of_k` is oracle selection using actual MAE
  :255-262 — diagnostic only, not a deployable selector. (c) Intention input
  is a hand-set constant table :16-18 tiled into the input :32-33, attached
  as input but not learned/derived by neurons.

### Race46
- Snap model: Conv1d temporal + transformer blocks + flow head `wh` and
  story head `ws`: `src/uai/race46/run.py:121-150`.
- Generation: `pred` → `dl=clip(pred*2)` :205-207 → cumulative :208 →
  `warp_panel` :212-213; predicted dl is also written back into the snapshot
  bank :209, so neurons drive both warp and next input. Attached, per-panel.
- Disconnected part: story head output never drives dl/warp. In generation it
  only computes `gate` error vs true story :206; in training it is an
  auxiliary loss :171. "Reconstruction gate" is a meter, not a gate.
- Ministries/story features are hand-computed inputs :21-51, attached as
  input channels, not neuron-derived.

## No neurons: classical tools drive warp (47–50)

No `torch`/`nn.Module` import exists in race47–50 or fullstack (grep-verified).
Warp attachment itself is real in each — state → `state_to_flow` → `fast_warp`
(cv2.remap, `src/uai/race47/run.py:128-137`) — but the state source is not
neurons:

- Race47: k-means parts :35-50, per-part similarity fit by SVD from oracle
  flow :52-117; warp from fitted rig flow :235-239. Phase is a bin-mean
  table :206-217 scored :244-253, never drives warp/render except overlay
  bar :156-159. Observability only, as declared :1-5.
- Race48: DMP spring-damper physics `acc=K_SPRING*(g-y)-D_DAMP*v+(g-y0)*f`
  :53-65 with ridge-learned forcing weights :28-51 (linear regression, not
  neurons); goal state given :137-146; traj → flow → warp :152-160. This is
  the closest to "physics sway": spring toward a given goal, forcing was
  decoration per race48 result. No neuron anywhere in the path.
- Race49: Laban features hand-computed :31-51, 1-NN retrieval of a progress
  curve :144-160, linear interpolation seed→goal `y0+u*(g-y0)` :87-89 →
  flow/warp :169-177. Biomechanics :53-85 is observer-only (appended to
  metrics :185, never feeds traj).
- Race50: hand Laban descriptor :24-56, beam search over retrieved real
  rig-path chunks :58-148, composed delta → flow/warp :268-275.
  Biomechanics observer :284-296 only. Retrieval/composition, no neurons;
  descriptor query comes from held whole path (declared proxy :4-6, :226-227).

## Fullstack: disconnected generation
- Executive plan is keyword table + hand capacitor constants:
  `src/uai/fullstack/core.py:18-41`. Plan verb/fear/desire never alter pixels;
  only displayed on dashboard :196-199.
- Construction is loaded pre-rendered side-by-side video :44-49 and copied
  verbatim :169-174 (`construction.copy()`), provenance declared :240-241.
- Eye TRACE/S_t :62-102, JEPA report :105-109, identity/anatomy observer
  :112-138 (`applied_to_output: False` :137), evaluator :141-157, CORA and
  efficiency observers :178-187 — all report/dashboard only; hash check
  proves observers change nothing :170,179,228.
- Therefore fullstack proves integration/reporting, not neuron-driven
  generation. Any claim "fullstack generates acting" would be false; the
  code itself declares seen-loop copied construction.

## Jiggle search
`jiggle` appears nowhere in `src/uai` generation code for races44–50/fullstack.
Spring/sway code exists only in older races (race8/9/10/12-14 secondary
springs, race34 `physical_secondary`) and race48 DMP. None is imported by
races44–47, 49, 50, or fullstack (import grep-verified).

## Bottom line for owner question
"Are neuron components correctly attached with tools?"
- Races44–46: yes — transformer flow head → cumulative flow → warp_panel →
  metrics/video, with only clip/linear-split/cumsum between.
- Races47–50: tools attached to rig state, but no neurons exist to attach;
  physics (48), retrieval (49/50), oracle fitting (47) drive the warp.
- Fullstack: no — plan/JEPA/observers are dashboard; pixels are copied.
- Remaining disconnected pieces: race45 per-step score selection + oracle
  best-of-K, race46 story gate, race47 phase, race49/50 biomechanics,
  fullstack executive/JEPA/CORA/efficiency.
