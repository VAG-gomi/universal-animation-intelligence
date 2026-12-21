# Reel Character Avatar — design workflow applied

Short plain card:
> Went to animation reel makers' workflow: model sheet →
> silhouette/proportions → topology loops → rig + skin weights
> → pose test → animator timing (anticipation, arcs,
> follow-through) → reel.
> Avatar now has her anchors: straight bangs, waist-long black
> hair, brown eyes, blush, oversized beige V-cardigan with
> buttons/pockets, plaid skirt. One skinned mesh, 21 bones,
> smooth weights — no rigid parts.
> Hello/walk/bow with anticipation, hair/skirt lag, arm
> counter-swing, knee bend, root bob. 30fps reel.
> Still low-poly procedural, likeness UNKNOWN, owner eye
> UNJUDGED, not acting proven. Protocol bars not all met
> (painter render not z-buffer, interpenetration unmeasured,
> anchor ΔE/IoU unmeasured) — FAIL vs frozen protocol kept
> unless reviewer rules otherwise.

## Ledger trace
Kept: executive PASS, packets, hello=greeting-wave, abstain.
Wrong section only: character design/deformation/animation
quality. Research: team_handoffs/RESEARCHER_REEL_CHARACTER.md
Protocol frozen first: REEL_CHARACTER_PROTOCOL.md
Verifier: team_handoffs/VERIFIER_REEL_CHARACTER.md

## Built
examples/reel_character/build.py — parametric mesh 4,925
verts / 8,880 tris, vertex-colour plaid, face features as
geometry, 21-bone hierarchy (pelvis→spine→chest→neck→head,
arms, legs, hair chains, skirt), smooth skin weights
(sum=1.0, 22% verts multi-bone, joint bands blended),
GLB with skin + JOINTS_0/WEIGHTS_0 + hello/walk/bow clips
(42 channels each), model sheet turnaround, silhouette,
pose sheet, 6s 30fps reel video.

Metrics: out/metrics.json. Edge stretch p99 ≤1.04 all poses.
Hand path hello 3.27m, shoe walk 3.61m, head bow 0.71m
(freeze=0 control).

## Honest bounds
- Procedural low-poly, not sculpted/retopologised by hand;
  topology is parametric rings, not animator edge-loop craft.
- Side/back/legs/shoes INVENTED (reference cropped waist-up).
- Painter renderer, not z-buffer (protocol render-proof FAIL).
- Interpenetration, ΔE anchors, silhouette IoU vs reference:
  NOT MEASURED. Likeness UNKNOWN, eye UNJUDGED.
- Animation hand-keyframed procedurally, no recorded-section
  credit. Walk treadmill (no root travel).
