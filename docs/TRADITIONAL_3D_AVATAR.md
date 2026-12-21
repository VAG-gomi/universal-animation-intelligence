# Traditional 3D Avatar — Sculta + BoneDry (Rust, small for agents)

Short plain card:
> Owner was right: previous model was flat layered masks, not
> traditional 3D. Found the Rust repo: Sculta (model) + BoneDry
> (rig/animate), same author, small headless binaries.
> Built generic no-identity 3D avatar: 16 watertight parts,
> real depth/volume, front/side/back different.
> Hello arm raises+waves, walk legs swing, bow torso bends.
> Rigid parts, not skin-weighted; face blank, likeness UNKNOWN,
> eye UNJUDGED, not acting proven.

## Repo found (verified 2026-12-20, GitHub API + releases run here)
- Sculta https://github.com/wrong-nebula/sculta — GPL-3.0,
  repo 31,160 KB, Rust ~3.68 MB source, release v0.4.7 Linux
  musl archive 3,865,786 B, binary 4.0 MB. Parametric 3D
  modelling, booleans, preview render, GLB/OBJ export.
  NOT full Blender: no rigging/animation/sculpting/.blend/bpy.
- BoneDry https://github.com/wrong-nebula/bonedry — MIT,
  repo 16,758 KB, release v0.2.0 Linux archive 1,235,257 B,
  binary 2.6 MB. Rigging, joints, skinning, procedural
  animation, GLB/PNG export, CLI/MCP.
- Also: jolteon (MIT renderer), hullyeah (MIT/Apache mesh
  conditioning), anomalyco/baku (GPL, real Blender 5.3 wrapped,
  ~343 MB — not small), bearcraft-studios/blendercraft (GPL,
  literal Rust rewrite, early .blend reader only).
Detail: docs/team_handoffs/SEARCHER_RUST_BLENDER.md
Licence bound: Sculta GPL used as external tool only, no code
copied into UAI; BoneDry MIT external tool. Binaries not kept
in workspace (removed after run; sha256 in report history:
sculta archive 6372c368…, bonedry bfde84eb…).

## Ledger trace (never zero)
Kept: Step-5 executive PASS, packets, hello=greeting-wave,
abstain dance/sit. Wrong section only: representation —
2D masks → traditional XYZ mesh + joint armature + perspective.
Protocol frozen before build: TRADITIONAL_3D_AVATAR_PROTOCOL.md
Conflicts flagged: forever-2D read as internal-3D/render-2D
scoped lift (owner asked 3D perspective); identity geometry
invented side/back → generic no-identity Track A, likeness
UNKNOWN. Owner eye final.

## Built + measured (independent GLB verifier, render_verify.py)
- avatar.sculta → Sculta eval 8 ms, 16 parts all watertight,
  consistent winding, 0 degenerate/NaN. avatar.glb/obj/quad PNG.
- BBox 0.690 × 1.655 × 0.374 m (depth/height 0.226, protocol
  M1 ≥0.18 PASS). 2,400 tris. Total part volume 0.121 m³,
  every part >0 (M2 PASS).
- Yaw renders: side/front width 0.558 (M4 0.35–0.85 PASS),
  front-side IoU 0.537 (≤0.85 PASS), front-back IoU 0.954
  (protocol ≤0.90 FAIL — silhouette similar, hair/face differ
  in colour not outline). Honest FAIL kept on that sub-bar.
- BoneDry rig_from_parts: 16 links, 15 joints (torso hinge at
  waist, head, shoulders, elbows, hips + fixed). Clips 61
  frames/2 s: hello_wave, bow, walk. GLB 32 animation channels.
- Serving excursion (verifier recomputed from GLB):
  hello hand_r 0.898 m path 2.105 m; walk shoe_l 0.602 m;
  bow head 0.387 m, head y 1.470→1.316. Freeze fraction 0.
- BoneDry biped_rig skinning probe also ran: 16 links/15
  joints, walk_cycle GLB+PNG (blue generic, not our avatar).
- Lint honestly kept: swept interpenetration at rest
  (skirt/legs, hair/skirt, neck/head overlapping parts),
  loop-closure drift hello hand 0.041 m. Red HIT in BoneDry
  contact sheets is that lint, not render failure.
- Not met: skin weights on avatar (rigid parts, M9/R3 blend
  bars NOT ESTABLISHED), recorded-section keyframe tracing
  (procedural actuate, not mocap sections), dance/sit abstain
  carried from executive not retested here, likeness UNKNOWN.

## Files
examples/traditional_3d/avatar.sculta, rig_hello/bow/walk.bd,
render_verify.py, out/avatar.glb, out/hello|walk|bow.glb,
out/traditional_3d_hello_walk_bow.mp4,
out/turntable_front_side_back.png, out/avatar_quad.png,
out/verify_results.json

## Next honest section
Skin-weight the avatar mesh (BoneDry skeleton+bind_skin on a
single merged mesh, or biped_rig proportions dressed), fix
rest overlaps, then owner eye on video. Do not claim acting.

## Reviewer verdict (independent, refutation-first)
PARTIAL; FAIL vs frozen PASS-practise-3D. Downgrades kept:
0 skins/JOINTS/WEIGHTS in avatar clips (rigid mannequin, flat
children, no bone hierarchy in artifact), no recorded-section
tracing/controls, walk arms frozen/no root bob/no knees,
hello hand + bow head visual detachment, interpenetration
240/240/234 lint errors across clips, painter renderer not
z-buffer, builder-session verifier = construction demo,
protocol substitution (external tools vs frozen crate) = new
protocol not pass, forever-2D lift awaits owner confirmation.
Stands: true XYZ volume, side width 0.558, joint rotation,
hello/walk/bow directions recomputed exactly.
Full: docs/team_handoffs/REVIEWER_TRADITIONAL_3D.md
