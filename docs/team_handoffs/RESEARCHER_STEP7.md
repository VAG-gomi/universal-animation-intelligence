# RESEARCHER — Step 7 verification / repair recipe

Scope: owner GLB, 17 bones (`hips spine chest neck head upper/lower_arm+hand.L/R
upper/lower_leg+foot.L/R`), authored clips in `examples/owner_glb/build.py`
(hello/walk/bow, 58f @24fps = 2.42s, height H≈1.70m). Step 5 executive PASS;
`hello` = greeting wave (owner ruling); `dance`/`sit` abstain.
**No form fixes**: repair may touch clip parameters only (angles, amplitudes,
phases, timing envelopes, root bob/translation). Never mesh, weights, bone
lengths/count, rest pose, or a new authored clip to rescue a failing word.
Owner eye is the final judge; every number below is a *proposed* bar to freeze
before scoring, not a claim of acting.

## 1. Loop shape

```
word ─► purpose packet? ──no──► ABSTAIN (Unknown + reason, no clip, no render)
          │yes (frozen, hashed)
          ▼
executive plan (Step 5) ─► clip params ─► render + export tracks
          ▼
VERIFIER (independent: reads exported tracks/frames only, never pose_fn
formulas — re-deriving expectations from the generator proves nothing)
          ▼
   all bars pass ─► PASS (bounded: metrics only, eye UNJUDGED) ─► owner eye
   a bar fails ─► diagnose ONE wrong section ─► ONE knob edit ─► re-verify ALL bars
   cap hit / form fix needed / unmeasurable ─► FAIL kept or ABSTAIN (never loosen bar)
```

## 2. Purpose packet checks (before any motion is scored)

Packet = `{word, alias_of, lead_part, target_state, phases[{name,t0,t1}],
stop_condition, wrongness[], abstain_condition, bars{...}, hash}`.
Verifier rejects (abstain, not repair) if: packet missing/hash mismatch;
alias undeclared (`hello→wave` must be in the packet, not in code comments);
phases don't cover [0,1] or overlap; a bar names a bone/part not in the
17-bone rig; `wrongness` empty (a packet that cannot fail cannot verify).
Negative controls every run: `dance` and `sit` must abstain; hello clip scored
against bow packet (and vice versa) must FAIL — if swapped labels pass, the
bars measure "movement", not purpose.

## 3. Generic bars (all clips, from tracks at 24fps)

- Finite values; no frame-to-frame joint jump > 25°/frame (teleport/tear proxy);
  jerk (3rd derivative of lead-part position) reported, spikes flagged.
- Loop/rest closure: hello & bow end within 2cm / 3° of rest; walk frame 57→0
  continuous (phase wrap), since walk is cyclic, not rest-returning.
- Ground: calibrate sole offset once from rest pose (bbox z-min ≈ 0.016;
  `foot` bone head sits ≈0.124 — bone z = 0 is *not* the floor). Sole proxy
  z < floor − 1cm = penetration FAIL.
- Planted parts stay planted: in hello/bow both feet move < 2cm total;
  non-lead arm in hello moves < 5cm. (Catches whole-body drift hiding as gesture.)
- Symmetry where purpose implies it: walk L/R stride & clearance within 10%.

## 4. Per-word metrics (measure the purpose, not the parameters)

**Hello (greeting wave)** — lead `hand.R`:
- Raise: hand z exceeds head z by ≥ 0.10·H (≈17cm; current clip peaks
  1.746 vs head 1.515 ✓) and reaches it by t ≤ 0.35, returns to rest by t = 1.
- Wave: in the raised window, detrend hand lateral (x) position; count
  zero-crossings of velocity ⇒ 2–4 full oscillations, amplitude ≥ 4cm
  peak-to-peak, frequency 1.5–3.5 Hz (current: 3 cycles ≈ 2.2Hz).
  One big swing = "raise", not wave ⇒ FAIL. Oscillation while hand is down
  also FAIL (wrong phase).
- Head/chest contribution small (tilt ok, bow-like pitch > 15° = wrongness).

**Bow** — lead torso (`hips→head` vector):
- Pitch: angle of hips→head from vertical peaks 25–55°, head moves forward
  (toward −Y here) ≥ 0.10·H and drops ≥ 3cm (current: −0.237m fwd, −0.068m z).
- Shape: down-phase, **hold plateau** ≥ 0.15 of duration with pitch within
  3° of peak (a bounce-through is a nod, not a bow), return to rest.
- Wrongness: either hand rises above shoulder height (that's wave/hello
  territory); knees bend > 15° (that's sit/crouch territory — abstain words
  must not leak in); feet move.

**Walk** — lead feet, phase opposition:
- Legs anti-phase: corr(foot.L.y, foot.R.y) < −0.8; arms anti-phase to
  same-side leg: corr(hand.L.y, foot.L.y) < −0.5 (counter-swing).
- Clearance: swing foot sole rises 2–10cm above floor (current bone-head
  range 0.124–0.180 ⇒ ≈5.6cm ✓); zero clearance = dragging, >10cm = marching.
- Root bob: 2 cycles per gait cycle, amplitude 1–4cm (current ±0.9cm —
  borderline; flag, don't silently pass). No lateral root drift > 2cm.

## 5. Foot skate (the walk trap — read before implementing)

`build.py` walk is **in place**: root has z-bob only, no forward travel.
Scoring raw stance-foot horizontal speed therefore flags every stance frame —
that measures the treadmill convention, not skate. Correct method:

1. Contact detect per foot: sole-proxy z within 1.5cm of its stance minimum
   **and** vertical speed < 0.15 m/s. (Height alone mislabels swing apex
   plateaus; velocity alone mislabels mid-swing. Need both, with hysteresis:
   enter contact at the tight threshold, exit at a looser one.)
2. Implied ground speed `v = stride_length / stance_time`, stride from
   foot fore–aft range (≈0.585m here ⇒ v ≈ 0.97 m/s at 2 cycles/2.42s).
   Either add virtual root travel `p_world = p_local + v·t` forward, or
   equivalently subtract expected stance velocity `−v` in local frame.
3. Skate per contact frame = |horizontal foot velocity − expected|.
   Report mean + p95 over contact frames, and total skate distance per stance.
   Proposed bar: mean < 0.10·v, p95 < 0.25·v.
4. Expect a real finding: sinusoidal leg swing (`26°·sin`) makes stance-foot
   speed cos-shaped, not constant, so residual skate is structural, largest at
   heel-strike/toe-off. That is a *diagnosis* (swing profile wrong section),
   repairable by flattening stance-phase foot trajectory (phase-warp the leg
   swing), **not** by slowing the clip or widening the contact threshold.
   If the builder instead adds real root translation, re-derive `v` from root
   and keep the same residual formula — one definition, both conventions.

## 6. Repair iteration (ledger method, capped)

- One failure ⇒ trace the wrong section, edit **one knob**, re-run **all** bars.
  Knob map: wave count/freq → oscillation cycles/window; wave amplitude →
  lower-arm degrees; bow depth → spine+chest split (keep ratio, scale sum);
  bow hold → phase boundaries; skate → swing phase-warp; clearance → knee
  bend amplitude/phase; bob → root z amplitude. Timing knobs before amplitude
  knobs (phase errors masquerade as amplitude errors).
- Accept an edit only if the failed bar improves **and** no passing bar
  regresses (Pareto). A trade (bow deeper but feet slide) is rejected and
  logged, not averaged into a score. No single weighted total — totals hide
  exactly the wrongness the packet exists to catch.
- Caps, frozen up front: **≤3 repair iterations per clip, ≤8 total**; step
  size halves each retry on the same knob. Cap hit ⇒ FAIL kept with ledger,
  word returns to abstain-or-owner-ruling. Bars never move after first scoring;
  a bar found wrong is a new frozen packet version + full re-score, disclosed.
- Ledger per iteration: `{clip, packet_hash, bar, measured, threshold,
  knob, old, new, verdict, regressions[]}`. Seen clips are burned as proof:
  repaired clip passing its own bars = dev result; fresh proof needs a clip/
  parameter set not tuned against (or owner eye), labelled as such.

## 7. Abstain rules (first-class output, not failure of effort)

Abstain with reason when: word has no packet (`dance`, `sit` — always, until
owner rules otherwise); packet/clip hash mismatch; a bar is unmeasurable on
this rig (e.g. finger gesture — no finger bones; facial — no face bones);
repair would need a form fix or a new clip; two bars conflict irreconcilably
within caps; executive plan and packet disagree on lead part or stop.
Abstain output = `{word, Unknown, reason, packet_hash_or_null}` and **no
render** — a rendered guess beside an abstain label still teaches the eye a lie.

## 8. Builder checklist

1. Freeze packets + bars + caps (hash) before scoring; include dance/sit +
   swapped-label controls in the same run.
2. Export tracks for all 17 bones (current `metrics_raw.json` tracks only
   2–5 bones/clip — insufficient for planted-part and wrongness bars).
3. Verifier imports tracks only; grep-audit it never imports `build.py`.
4. Report per-bar measured-vs-threshold table, skate mean/p95, repair ledger,
   abstains — lead with FAIL/abstain, eye UNJUDGED until owner sees it.
