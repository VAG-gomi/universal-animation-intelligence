# RESEARCHER — Step 7 Neve freeze fix: hello wave regeneration + non-identical repair

Research only; no code/protocol/results edited, nothing built or scored.
Sources read: `docs/STEP7_NEVE.md`, `docs/STEP7_NEVE_PROTOCOL.md` (§4.3, §5.2, §6),
`examples/step7_neve/{repair.py,verifier.py,rig_map.json,scorer.py}` and the
plan/motor shapes in `run_step7_neve.py` / `construct_neve_blender.py`
(plan fields and bone/axis conventions only — construction parameters are
blacklisted repair inputs and are **not** used below).
Neve is a generic downloaded CC0 model, **not her**; likeness **UNKNOWN**;
owner eye **UNJUDGED**; not acting; solar **1/5 UNKNOWN unchanged**.
Any future run needs fresh fault instances + a new protocol hash
(exam material is burned for this claim, `STEP7_NEVE.md` FAIL trace).

## Short card

> Wrong section (OBSERVED): freeze repair slerps boundary→boundary.
> Hello's span (18f) ≈ 2 wave periods (≈9.3f), so boundaries are
> near-identical and slerp manufactures a longer freeze (18→24f, 3 rounds
> exhausted). Walk's integer periodic copy is the mirror defect: exact
> restoration of withheld poses = D2 veto risk.
> Fix (PROPOSED): keep the slerp/periodic-copy **base** (slow trend), add a
> **plan-shaped oscillatory residual** fitted from the *unfrozen faulted*
> segments, with a deterministic phase/amplitude offset derived from the
> plan hash — bounded away from zero, so the result is provably
> non-identical to any exactly-periodic withheld original, yet inside
> plan bars (amplitude ±20%, key event ±15%, freeze run <12f, boundary
> jump ≤2× median, ≤3 rounds, geometry untouched).

## 0. Ground rules (unchanged whitelist)

Repair inputs only: word, plan + plan hash, diagnosis, measures, faulted
pose track (per-frame bone local quats `[w,x,y,z]` + `arm_loc`), neutral
pose. No clean clip/params, injection record, seed. Pure Python
(`math`/`copy`; jitter needs no new import — §3). Only serving bones are
modified; forbidden/audit bones (fingers, eyes, clavicles, morphs per
`rig_map.json`) are copied through untouched, so geometry and forbidden-part
checks cannot move. Anchor the **originally detected span** `[a,b]` for all
rounds: never re-expand the span from a re-measured freeze run (that
expansion is how 18f became 24f). Aim: pass in round 1; rounds 2–3 only
re-jitter (§3) if verifier bars still fail.

One plan gap to close in the next protocol freeze (OBSERVED): the current
hello plan carries `amplitude_target` (peak hand.R z above neutral),
`key_event_norm`, duration/fps, `neutral_hand_z_m` — but no wave period,
lateral-excursion target, or serving-bone/axis declaration (walk already
declares `period_frames=28`; bow declares `pitch_roles`). Add for hello:
`wave_period_range_frames` (e.g. [6,16]), `wave_excursion_target`
(rad, forearm), `serving: {bone: RightForeArm, axis: Z}`. Until then the
estimator below works from unfrozen data alone, with the ranges as
hard-coded repair bounds declared in the protocol, not tuned per clip.
Also align the freeze bar: protocol §5.2 says no constant segment ≥12f,
but `verifier.py` uses `FREEZE_RUN_MIN=13` (a 12f freeze passes the code,
fails the text). New protocol: fail at ≥12, both places.

## 1. Hello: estimate wave from unfrozen faulted segments

Signal: forearm wave angle from the faulted quats themselves (repair has
no FK/head positions; do not add any).

```python
def axis_angle(q, axis):            # q=[w,x,y,z], axis unit, e.g. (0,0,1)
    return 2*math.atan2(sum(q[1+i]*axis[i] for i in range(3)), q[0])
theta[i] = axis_angle(pose[i]["quats"]["RightForeArm"], (0,0,1))  # unwrap
raise_amt[i] = angle between RightArm quat and neutral RightArm quat
```

Raised mask: `raise_amt[i] >= 0.5 * max(raise_amt outside span)` and
`i not in [a,b]`. Fit on raised unfrozen frames only, grid over period
`P in [6.0, 16.0]` step 0.1 (or plan range; if plan later declares a
nominal period, restrict grid to ±25% of it):

```
theta[i] ≈ c0 + c1*(i-i0) + A*sin(2πi/P) + B*cos(2πi/P)   # least squares
```

4-parameter normal equations, solved by hand (Gaussian elimination,
~20 lines, no numpy). Pick `P` minimising residual RMS; then
`R = hypot(A,B)` (wave angular amplitude), `phi = atan2(B,A)` so the
oscillation is `R*sin(2πi/P + phi)`. Guards (else abstain, do not force):

- ≥10 raised unfrozen frames spanning ≥1.2 fitted periods total
  (both sides combined), else phase is underdetermined → abstain.
- `R >= 0.10 rad` and fit residual RMS `<= 0.35*R`, else the unfrozen
  motion is not a clean wave (wrong-word/shallow territory) → abstain.
- Alias guard: if best `P` sits on a grid edge, or a `2P`/`P/2` fit is
  within 5% residual, prefer the `P` whose implied reversal count on
  unfrozen raised frames matches the observed theta reversal count
  (prominence 0.1 rad). This stops half/double-period lock-on.

Cross-check amplitude against plan: if `wave_excursion_target` exists,
clamp `R` into `[0.8, 1.2]×target`; the ±20% amplitude *bar* itself is on
peak hand z, which the forearm residual barely moves (lateral, second
order in z) — the slerp base carries the raise, so `amp_ratio` and the
hand-z-centroid `key_event_norm` stay where the faulted clip already had
them (hello_freeze pre-repair: 1.0155 / 0.5268, both in tolerance).

## 2. Hello: regenerate inside the span

Base = current slerp boundary interpolation for **all** bones + `arm_loc`
(keeps raise/lower trend, end pose, foot planting). Then add the residual
to `RightForeArm` only:

```
P'   = P * (1 + dp)              # dp from jitter, §3, |dp| in [0.02,0.04]
R'   = R * s                     # s  from jitter, s-1 in ±[0.04,0.10]
phi' = phi + dphi                # dphi from jitter, |dphi| in [0.45,0.90] rad
base_theta[i] = axis_angle(slerp_base_quat[i], Z)
target[i]     = c0 + c1*(i-i0) + R'*sin(2πi/P' + phi')
delta[i]      = w[i] * (target[i] - base_theta[i])
q_new[i]      = q_axis(Z, delta[i]) ⊗ q_base[i]     # premultiply, as rot() does
```

Envelope `w`: 0 at frames `a-1` and `b+1` (outside span, untouched),
smoothstep ramp over `k=3` frames at each end
(`w = t*t*(3-2t)`, `t = min(1, dist_to_edge/k)`), 1 in the interior.
This guarantees boundary poses are exactly the observed unfrozen poses
(no jump manufactured at the seam) regardless of phase offset — the
offset is absorbed by the taper, not by a discontinuity. Optional
belt-and-braces waveform change: `+ 0.08*R'*sin(4πi/P' + phi')` inside
`target` (second harmonic; excursion effect <10%, reversal prominence
unaffected at these amplitudes). Keep it if calibration shows RMS margin
is thin; drop it if reversal counts wobble.

Why this breaks the freeze: max angular speed `R'*2π/P'`; even at the
guard floor `R'=0.10, P'=16` that is 0.04 rad/frame ≈ 9 mm/frame at the
hand (forearm ≈0.23 m) — 45× the verifier freeze eps (0.2 mm/frame).
Near turning points speed crosses zero for ~1 frame, never 12.
Expected reversals inside an 18f span at P≈9.3: ≥2 (theta prominence
0.1 rad), on top of unfrozen reversals — signature bar is ≥3 raised
reversals clip-wide, already met pre-repair and only helped here.

## 3. Non-identity jitter (deterministic, whitelist-derived)

Derive from plan hash + word + span + round — all whitelist inputs,
logged in the repair diff dict for the ledger:

```python
h = plan_hash + word + f":{a}-{b}:r{round}"     # hex string arithmetic,
u = [int(h[i:i+8],16)/2**32 for i in (0,8,16,24)]  # no hashlib needed
sign = +1 if u[0] < 0.5 else -1
dphi = sign * (0.45 + 0.45*u[1])        # rad, NEVER near 0
s    = 1 + (1 if u[2]<0.5 else -1) * (0.04 + 0.06*u[3])   # never near 1
dp   = (1 if u[1]<0.5 else -1) * (0.02 + 0.02*u[0])
```

Bounded-away-from-zero is the guarantee, not randomness: if the withheld
clean wave is the sinusoid the unfrozen segments extrapolate (phase error
of the §1 fit ≲0.2 rad on synthetic material; verify in calibration),
then `|dphi| ≥ 0.45` rad alone gives forearm-angle RMS distance
`√2·R·|sin(dphi/2)| ≥ 0.31·R` (≈0.11 rad at R=0.35, ≈25 mm RMS at the
hand) before `s`/`dp`/harmonic add more. Amplitude or frequency jitter
alone could coincidentally match clean; phase offset cannot, because it
is measured against the extrapolated phase, not an unknown. Costs, all
inside bars: reversal timing shifts ≤ `0.90/(2π)·P ≈ 1.3f`
(key-event tolerance ±15% of 56f ≈ ±8.4f); excursion scales by `s`
(≤±10% < ±20%); period shifts ≤4%. One adaptive rule, from measures
only: if pre-repair `amp_ratio > 1.05`, force `s < 1` (and vice versa
below 0.95) so jitter never pushes amplitude toward the bar edge; log
the flip. Same for bow/walk below.

**Scorer-only check** (clean clip never reaches repair): over span frames,
`D_rms = sqrt(mean_i max_role ||head_rep[i] - head_clean[i]||²)`
(max-role, not mean-over-roles — mean dilutes a one-hand repair by √24)
and serving-bone angular RMS `sqrt(mean_i angle(q_rep,q_clean)²)`.
Proposed frozen thresholds, calibrated on seen material only before the
fresh exam: `D_rms >= 0.010 m` **and** angular RMS `>= 0.05 rad`, plus
exact-match frame fraction = 0. Exact periodic copy scores 0/0; the
recipe above predicts ≈0.025 m / 0.11 rad for hello. Thresholds are a
protocol decision for the verifier to freeze, not a builder knob.

## 4. Walk freeze: half-frame phase-shifted periodic copy

Replace integer copy `src = i ± period` with fractional source sampling:

```
delta = ±0.5 frame        # sign from jitter u[0]; magnitude fixed
src(i) = i + period + delta   (or i - period + delta if +period leaves clip)
q[i] = slerp(pose[floor(src)], pose[ceil(src)], frac(src))   # all bones
arm_loc[i] = lerp likewise
```

Require the whole source range unfrozen and in-clip, else try the other
direction, else abstain (current code's guard, kept). Why 0.5f: interior
stance speed is unchanged (pure shift), so skate residual is unchanged
for contacts inside the span; a contact crossing the span boundary picks
up ≤0.5f × declared stance speed / fps ≈ 0.5×0.754/24 ≈ 0.016 m endpoint
error, under the 0.02 m residual bar (clean residual was 0.0031 m —
margin is real but thin; calibration must confirm, and δ=±0.4f is the
fallback if it does not). Boundary jump ≈1.5× normal frame motion,
under the 2× median bar; no envelope taper needed, and tapering walk
poses toward a near-constant base would itself create skate — do not
taper walk. Non-identity: foot RMS distance ≈0.5f of foot travel
(≈16 mm stance, more in swing), angular RMS from leg swing; plus
optional arm-swing scale `s` (§3) applied as deviation-from-neutral
slerp on `LeftArm/RightArm` only — feet, amplitude (foot y-range),
key event (foot separation) untouched. Do **not** amplitude-scale legs:
stance travel scales with it and 8% of a contact's travel ≈0.028 m
breaks the skate bar. Time-warp with zero offset at boundaries
(`delta·sin(πu)`) is the rejected alternative: it preserves seams
exactly but varies stance speed ±δπ/span ≈ ±17% mid-span, same skate
risk concentrated where contacts live. Constant half-frame shift is
the skate-safest distortion that still guarantees distance.

## 5. Bow freeze: plan-shaped pitch bump on slerp base

Bow slerp already landed non-identical (peak 46.3° vs 55° clean, ratio
0.8413) but that was luck of span placement: a span covering the peak
symmetrically caps slerp peak at boundary pitch (ratio can fall <0.8),
and an off-peak span can land near-identical. Make it deliberate:
base = slerp all bones; add pitch bump distributed over `plan
pitch_roles` (spine/chest/upper_chest/neck/head, pitch = negative local
X per `rig_map.json`):

```
pitch[i]  = -sum(axis_angle(q[role], X) for role in pitch_roles)  # deg
frac[role]= role share of pitch at max-|pitch| unfrozen frame (fallback:
            boundary-frame shares; abstain if total unfrozen pitch <5°)
peak_goal = s * plan amplitude_target        # s from §3, ratio in [0.90,1.10]
bump[i]   = max(0, peak_goal - max_base_pitch_in_span) * sin(π*u[i])**1.5
            # u = (i-(a-1))/((b+1)-(a-1)); centre shifted by jitter ±1..3f
q_new[role] = q_axis(X, -radians(bump[i]*frac[role])) ⊗ q_base[role]
```

If slerp base already reaches ≥0.9×target, `bump` ≈ 0 and non-identity
rests on `s` + centre shift applied instead as deviation-from-neutral
scale of pitch roles inside the span with the §2 envelope (w, k=3):
scale factor `s`, never 1. Either way peak ratio lands in [0.90,1.10]
(±20% bar), key event (pitch centroid ≥95% peak) shifts ≤3f ≪ ±8.4f,
end pitch and feet untouched (hips/`arm_loc` from base; no skate),
head-forward only increases with bump. Arm hang compensation: scale
`LeftArm/RightArm` X-deviation by the same bump fraction estimated from
unfrozen arm-X vs pitch ratio if calibration shows arms visibly lagging
the torso; mechanically optional, eye is UNJUDGED either way.

## 6. Repair-side self-checks (same round, faulted+plan only)

Before returning, repair verifies its own output in quat space; on
failure it adjusts **within the round** (deterministic ladder, logged),
not by spending a round: boundary step too big → `k: 3→5`; reversals
short → drop harmonic, then `|dphi|` toward 0.45; still failing →
abstain honestly rather than return a known-bad repair.

- Reversals: theta reversals inside span (prominence 0.1 rad) ≥
  `floor(span/P') - 1` (hello 18f/P9.3 → ≥1, expect 2–3); theta
  excursion in span ≥ `1.3*R'` (peak-to-peak, taper-aware).
- Freeze proxy: max run of frames with serving-bone angle step
  `< 0.002 rad` inside span ≤ 2 (verifier's 0.2 mm head eps is stricter
  in metres; this is a proxy — verifier re-measure is the real check).
- Boundary continuity: quat-angle step `a-1→a` and `b→b+1` (max over
  serving bones) ≤ 2× median unfrozen step, same bones. This is the
  quat-space twin of the protocol's ≤2× median head-displacement bar;
  verifier confirms in metres post-repair.
- Predicted bars: hello/bow amplitude ratio and key event are
  base-carried (§1/§5) — assert jitter bounds (`s`, centre shift) keep
  them inside ±20%/±15% by construction; walk assert source range
  unfrozen and `|delta| ≤ 0.5`.
- Diff dict logs: span, `P,R,phi` fitted, `dphi,s,dp` (or walk `delta`,
  bow `peak_goal`, centre shift), envelope `k`, self-check values.
  These are derived-from-faulted numbers, safe for the ledger.

Verifier/scorer then check the real bars unchanged: amplitude ±20%,
key event ±15%, freeze run <12f, boundary jump ≤2× median (metres),
jump_mean/max shuffled guards, skate/drift <0.02 m, signature +
word-specific bars, rounds ≤3, geometry hash identical, whitelist log,
plus scorer-only `D_rms`/angular-RMS non-identity (§3) per freeze cell.

## 7. Failure modes (what calibration must probe, seen material only)

1. **Span covers all raised motion** (no unfrozen wave to fit): §1 guard
   abstains. Correct behaviour; a plan-declared period+excursion would
   allow pure plan regeneration as a future, separately-protocolled mode.
2. **Fit locks onto raise/lower trend** when span is off-centre and one
   side has few raised frames: `c1` term + raised mask mitigate;
   residual guard catches the rest. Probe spans at clip thirds.
3. **Phase offset eats a reversal** at a span edge (reversal pushed into
   taper): reversal self-check + `|dphi|` ladder; clip-wide bar ≥3 has
   slack (clean hello reversals were comfortably above).
4. **Walk skate margin** (§4): δ=0.5f endpoint error 0.016 m vs 0.02 m
   bar is the thinnest margin in this recipe. Probe contact-crossing
   spans specifically; fallback δ=0.4f + arm scale for RMS.
5. **Bow bump overshoot** if base pitch inside span is underestimated
   (base is slerp of boundaries, so max base pitch is known exactly —
   overshoot only via `s`, bounded [0.90,1.10] by construction).
6. **Quat sign flips** in slerp/fractional copy: keep existing
   `dot<0` flip in `_slerp`; axis-angle unwrap theta before fitting.
7. **Jitter sign vs amplitude edge**: §3 adaptive flip uses measures
   only; without it, `s=1.10` on a 1.15-ratio clip could breach 1.20
   on bow (peak = s×target is safe, but walk/hello base-carried ratios
   are not jitter-scaled — the flip is cheap insurance, keep it).
8. **Non-identity threshold gaming**: RMS distance proves *not the
   withheld poses*, nothing about quality/acting. Eye remains UNJUDGED;
   do not let a large `D_rms` read as a better repair — bars + eye judge
   quality, RMS only vetoes restoration.

## Bottom line for builder/verifier

One wrong section, three small residuals: hello = slerp base + fitted
wave with hash phase offset; walk = periodic copy shifted half a frame;
bow = slerp base + plan-peak pitch bump. All whitelist-pure, pure
Python, one round expected, geometry untouched, non-identity guaranteed
by construction (offset bounded away from zero) and verified scorer-side
by RMS-to-clean. Freeze into a new protocol (hello wave plan fields,
freeze ≥12 alignment, RMS thresholds, δ value) **before** fresh fault
instances exist; calibrate on seen material; distinct verifier session
seals faults. Caps unchanged: PARTIAL-mechanical at best until owner eye
judges; Neve generic CC0 not her, likeness UNKNOWN, solar 1/5 UNKNOWN.
