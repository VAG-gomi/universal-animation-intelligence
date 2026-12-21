# Verifier Handoff — Final Model Protocol (frozen, builds nothing)

Protocol: `~/workspace/uai/docs/FINAL_MODEL_PROTOCOL.md`.
This handoff is the short card for builder / reviewer / owner.
Verifier role only: no model was built, changed, or judged here.
**Owner eye UNJUDGED.** Nothing below is a PASS claim.

## Short plain card

> Make the sketched girl by real sculpting in live Blender
> (GUI under Xvfb) against the approved settei — or, only if
> that is proven impossible with evidence, reshape an MPFB CC0
> base to the same measurements. No reel/procedural ring-lofts,
> renamed or not. Face must be big enough to read, bangs must
> not cover the eyes, plaid red must survive into the render,
> bow must pitch ≥25° from pelvis→chest, weights must not tear
> (stretch max ≤2×). Hello/walk/bow only; dance/sit abstain
> untouched. Best possible verdict before the owner sees it:
> `PASS-practise-model-pending-owner-eye`.

## Why this protocol exists (ledger, one paragraph)

Kept: Step-5 executive PASS (choosing only), packets,
hello = greeting wave, abstain, approved settei, researcher
H-anchors, sculpt attempt's real progress (narrower skirt/
cardigan, tapered locks, bang clumps, 4 buttons, plaid texture).
Wrong section only: form-making + render evidence — formula
ring-lofts instead of a sculpt cage, per-vertex texture sampling
smearing face/plaid/V-neck away, weight soup/seams (step p95
0.381, stretch 17–20×), bow pitch 15.4°, 29 components, no
NORMALs, crashing checker. Fix that section; do not rebuild
executive/design/rig semantics to rescue it, and do not start
from zero.

## Conflict the protocol settles

Old sculpt protocol (bangs ≤0.50 H, hime tips 1.0–1.55 H) vs
researcher-measured sketch (bangs 0.51–0.62 H, hime ≈1.98 H):
following either failed the other. Protocol §1/§5 rules the
**measured sketch governs** (bangs 0.50–0.62 H with an explicit
eyes-not-covered bar F3; hime tips 1.80–2.15 H). Builder may
not cherry-pick per bar. Owner overruling the measurement =
new protocol version.

## Bars at a glance (full tables in protocol §5–§9)

- **Canon/provenance:** settei sha256 `b7243fcd…8bb3` +
  working/idle frames hashed; props 0; legs/shoes/skirt-below-
  crop INVENTED-labelled; every external asset source/licence/
  hash in manifest; MPFB route CC0-only, no VRoid preset/Mixamo/NC.
- **Route A proof:** live GUI Blender under Xvfb (not `-b`
  sculpting), settei reference planes locked in-scene, stroke
  log + before/after `.blend` hashes + overlay screenshots
  shipped. No stroke log = indistinguishable from procedural
  = FAIL. Loft/tube/ribbon/SDF/lathe final topology forbidden;
  verifier ring-loft signature test in §6.
- **Route B gate:** documented Route-A impossibility evidence
  first; one declared route per iteration; base reshaped until
  all anchors pass ("base limitation" is not an excuse).
- **Face:** height 6.0–6.9 H, jaw ≤0.62 H, chin ≤0.30 H;
  ≥5 bang clumps with gaps, tips 0.50–0.62 H; **iris occlusion
  by hair ≤15%, gap/gap-column at each eye**; eyes 0.13–0.20 H
  wide, ratio 1.4–2.6, separation 0.30–0.40 H, ≥40 px in
  ≥1024 px close-up; blush field 0.40–0.62 H with falloff,
  ΔE ≤12; palette ΔE ≤14 vs canon medians; nose geometry in
  profile ≥0.03 H.
- **Hair/body:** crown 0.60–0.80 H, cheek 0.85–1.05 H, dome
  taper; hime 0.14–0.26 H wide, taper ≤0.45, tips 1.80–2.15 H;
  back tips ≥4, range ≥0.15 H, fill ≤0.85; cardigan 1.80–2.20 H,
  V 0.45–0.68 H, exactly 4 buttons; skirt 1.20–1.60 H;
  **plaid red 0.3–3.0% in render skirt mask, both axes, no
  chevron**; silhouette IoU ≥0.75 (regions ≥0.65).
- **Mesh:** ≤12 named components, NORMALs present, 0 degenerate/
  non-manifold, face island ≥512 px effective **and** readable
  in render.
- **Rig/clips:** animations exactly hello/walk/bow; dance/sit
  0 clips, executive untouched; rigid ≤5%, median max weight
  ≥0.60, step p95 ≤0.30, stretch p99 ≤1.45 / max ≤2.0 per clip;
  hello ≥4 reversals wrist above shoulder; walk knee ≥25°,
  counter-swing ≤−0.7; **bow pelvis→chest ≥25°, foot drift
  ≤0.03 H**.
- **Evidence:** independent GLB load (not builder playback),
  per-fragment sampling (per-vertex = all render evidence
  invalid), sheet + close-ups + wireframe + weights + strips +
  turntable, manifest hashed **before** build, checker runs
  clean, no hardcoded controls.
- **Controls must FAIL:** prior sculpt GLB, rigid argmax,
  shuffled weights, bangs-over-eyes variant, plaid-red-removed/
  chevron, 15° bow, ring-loft lookalike, added dance/sit clip.

## Verdict rules

Per-bar, never pooled; one FAIL = model FAIL with culprit
section named and non-regression progress listed. Cap 2
iterations; bar/route changes need owner ruling + new protocol,
FAILs kept. **Ceiling:** `PASS-practise-model-pending-owner-eye`
is the maximum claim; likeness/acting/Step 7/final-accepted are
forbidden until the owner sees front/3-4/side/close-up/hello-
peak/bow-peak and rules. Metrics cap or fail only — they never
rescue, and sketch-approved ≠ model-approved.

## Next step (not authorised by this handoff)

Owner/parent ruling to start Route A iteration 1 under this
frozen protocol, builder manifest hashed before building.
Until then: no build, likeness UNJUDGED, not acting, no Step 7.
