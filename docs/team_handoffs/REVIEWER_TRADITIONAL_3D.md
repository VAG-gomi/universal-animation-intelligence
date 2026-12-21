# Reviewer — Traditional 3D Avatar (independent, refutation-first)

**Verdict: PARTIAL** (real 3D rigid-part mannequin + readable procedural
hello/walk/bow directions). **FAIL vs frozen protocol
PASS-practise-3D**: §3 requires armature + skin weights + LBS +
recorded-section keyframes; none present on the avatar. Not acting,
likeness UNKNOWN, eye UNJUDGED — as the builder doc itself states.
No `video/turntable` dir exists; judged `out/traditional_3d_hello_walk_bow.mp4`
(1440×520, 60 frames, 2 s) + `out/turntable_front_side_back.png`.

## Recomputed from GLB (render_verify Scene functions, own checks)
- avatar.glb: 16 named parts, 2,400 tris, bbox 0.690×1.655×0.374 m,
  depth/height 0.226 (M1 ≥0.18 ✓), depth/width 0.543 (≥0.35 ✓),
  0 degenerate (min area 2.6e-5), 0 NaN, every part signed volume >0,
  total 0.121 m³ (M2 threshold 0.02·h³=0.091 ✓, but overlapping parts
  double-count), 0 open/non-manifold edges per part (watertight ✓,
  matches sculta_eval.json; eval 7.84 ms ≈ "8 ms" ✓).
- Yaw masks reproduced exactly: side/front 0.558 ✓, front-side IoU
  0.537 ✓, front-back IoU 0.954 ✗ (>0.90, builder kept FAIL honestly).
- Clips reproduced exactly: hello hand_r excursion 0.898 m/path 2.105,
  walk shoe_l 0.602, bow head 0.387 (y 1.470→1.316, z→0.370),
  freeze 0, 32 channels, 61 keys/2 s. Loop drift hello hand 0.040 m.
- Extra: walk shoes z-correlation −1.0 (true opposite phase, ±28°
  hips), hello hand x sign-changes 3, bow torso+head pitch present.
  Non-serving parts ~0 excursion in hello/walk ✓.

## Downgrades / refuted or unestablished claims
1. **Rigid mannequin, not traditional skinned avatar.** hello/walk/bow
   GLBs: 0 skins, attributes only POSITION+NORMAL (no JOINTS_0/
   WEIGHTS_0), all 16 parts flat children of `avatar` root with baked
   per-part TRS animation — no bone hierarchy in the artifact.
   Protocol §3.2/3.3, M9, R1–R3: FAIL/NOT ESTABLISHED (builder admits
   skin weights missing; title "traditional 3D avatar" still overclaims
   vs §3 definition). biped_walk.glb does have 1 skin + JOINTS/WEIGHTS
   but is a different blue generic body — zero credit to avatar.
2. **Movement correct only as direction, not protocol bars.** No
   recorded-section tracing (procedural actuate), no direction-cosine/
   excursion/spacing vs recorded, no controls (freeze/shuffle/wrong-
   word/flattened/weights/camera), T=61 keys not T=30, dance/sit not
   retested. Walk violates semantics: arms frozen (counter-swing 0),
   root bob/travel 0, single-piece legs (no knee/shin/foot bones —
   rig has 15 joints but legs are one cylinder + fixed shoe; no
   spine/chest/neck hierarchy as §3.2 lists). Hello shoulder −145°
   raises arm but video frames show hand sphere visibly detached from
   forearm; bow late frames show head/hair separating from torso.
3. **Interpenetration understated.** Builder: "swept interpenetration
   at rest". Actual lint: 240/240/234 SWEPT_INTERPENETRATION errors
   (hello/walk/bow) across the clips + loop-closure errors. Painter's-
   algorithm renderer (not z-buffer, abs() shading) adds fringe/
   sorting artifacts at torso–skirt; render is verifier-made, not
   BoneDry/Sculta perspective proof (M5–M8 unmeasured).
4. **"Independent verifier" downgraded.** render_verify.py is separate
   code from Sculta/BoneDry and GLB numbers reproduce, but it is
   builder-session code; protocol §7: builder checker alone =
   construction demo. This review is the independent recomputation.
5. **Repo licence/size: mostly corroborated, partly unverifiable.**
   SEARCHER_RUST_BLENDER.md supports Sculta GPL-3.0, 31,160 KB,
   archive 3,865,786 B; BoneDry MIT, 16,758 KB. Not in any artifact:
   Rust ~3.68 MB source, binary 4.0/2.6 MB, archive sha256 prefixes —
   binaries deleted, so UNVERIFIED here. "No code copied" is false in
   letter: `tools/*_spec.txt` (15.8 KB) are copied tool spec texts
   (BoneDry MIT fine; sculta_spec.txt is GPL-tool output — flag for
   licence hygiene before any public sync). External-tool use itself
   is a sound GPL bound. Avatar geometry is 16 primitives
   (box/cyl/cone/sphere) authored in avatar.sculta — generic,
   no textures/images in GLB (M10 ✓), colours evoke reference only.
6. **Protocol deviation without re-freeze.** Protocol froze a small
   Rust crate + scene JSON + recorded keyframes; build substituted
   external Sculta+BoneDry + procedural clips. Reasonable engineering,
   but per protocol that is a new protocol, not a pass; forever-2D
   scoped-lift reading also still awaits owner confirmation (§0).

## What genuinely stands
Owner diagnosis answered: this is true XYZ volume (front/side/back/
top differ, side width 0.56× front), joint-anchored rigid rotation
(not 2D mask translation), hello raises+oscillates, walk legs swing
opposite-phase, bow bends torso+head — all recomputed, FAILs kept
visible. Next honest section as builder states: skin-weight the
avatar (single merged mesh + bind_skin), fix overlaps/detachments,
arm counter-swing + root bob, then owner eye. Do not claim acting,
likeness, Step 7, or PASS-practise-3D.
