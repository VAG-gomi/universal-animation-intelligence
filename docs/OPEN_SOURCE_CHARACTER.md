# Open-Source Game-Ready Character — Neve #1833 (Broadside2037, CC0)

Protocol: `OPEN_SOURCE_CHARACTER_PROTOCOL.md`
sha256 `59cc50c7e47e823b79aa248e8452b9c2902a4845ba8126bcf4b695a67044039b`
(frozen before builder results). Researcher:
`team_handoffs/RESEARCHER_OPEN_SOURCE_CHARACTER.md`.

**Verdict: solar 1/5 charged after reviewer refutation (builder 2/5)
→ UNKNOWN, FAIL kept vs frozen protocol. No veto. Owner eye
UNJUDGED, likeness UNKNOWN — generic character, NOT her, not acting.**

Short plain card:
> Owner was right: a full game-ready character exists open-source.
> Downloaded Neve #1833, CC0 verified in zip + VRM meta.
> 9,101 tris, 69 skin joints, clavicles+fingers+eye bones,
> 16 measurable facial morphs, rigid weights only 38%.
> Hello/walk/bow authored on her rig, all move readable, smooth
> not blocky. Dance/sit abstain.
> Cells lost on strict bars: 5 degenerate tris + non-manifold shells,
> neck-zone rigid 71%, shuffled controls pass order-blind measurer,
> no GPU for realtime fps. Form-making section is solved by download;
> measurer/topology-strictness sections are the wrong accounts.

## Skipped / deviations first

1. **VRM single character, not GLB 50-pack.** itch download POST
   returned `action: expected "accept_nda"` / `invalid token`;
   single-character route `broadside2037.com/api/vrm/1833?download=1`
   worked, no sign-up. VRM 0.x is glTF 2.0 binary; Blender imported
   it directly. Protocol candidate said GLB — deviation declared;
   same publisher/character family, exact file hashed below.
2. **Realtime fps UNKNOWN:** no GPU in VM (`/dev/dri` absent).
   Per protocol Cell 5 = 0; no software fps dressed as game fps.
3. Iteration 1 clips rendered from back, walk arms up, bow backward;
   iteration 2 fixed only signs/camera (ledger). Runtime restart
   killed Blender mid-iteration-2; reinstalled from cached debs,
   clips completed via `clips.py`. Max 2 iterations reached.
4. Step 7 on owner GLB superseded by owner ruling (download instead);
   this agent did not stop the other agent's Step 7 work — parent to
   close/redirect it.

## Provenance / licence (Cell 1 evidence)

- Source: https://broadside2037.com/vrchat-avatars/anime-blue-hair-neve-1833
  and pack https://broadside2037.itch.io/free-3d-anime-characters
- Author as shown: Vector Meldrew · Broadside (VRM meta);
  README: Matt Mason and Vector Meldrew.
- Archive `Neve-Broadside-1833.zip` 4,602,545 B
  sha256 `bf6bb282cbd06cdabb5eae8c05f8293e75da471342e691ffcf496624ebedd8a2`
- `Neve-Broadside-1833.vrm` 4,601,884 B, sha256 in `out/metrics.json`.
- In-zip README: "Licence: CC0 1.0. This character is in the public
  domain: use it for anything, no permission or payment needed."
- VRM meta: `licenseName: CC0`, allowedUserName Everyone,
  commercialUssageName Allow, otherLicenseUrl CC0 1.0.
  Game use + modification + redistribution permitted. No contradiction.

## Measured (metrics.py, from binary; build.py/analyze.py in Blender 4.0.2)

- Mesh: 9,101 tris (claim 9,082–13,933 ✓), 5,915 unique verts,
  1 mesh / 3 primitives, 3 materials, 4 textures 1024×1024,
  height 1.729 m, upright T-pose facing +Y in Blender.
- Topology: 0 isolated, 0 NaN, normals unit; **5 degenerate tris**,
  **2,609 non-manifold edges** (hair/clothing shells, single mesh so
  body-shell separation unproven) → Cell 1 strict bars FAIL.
- Rig: **69 skin joints** (claim 67 — claim mismatch, more),
  54 humanoid bones incl. clavicles L/R, eye bones, toes,
  5 fingers ×2 hands ×4 joints each. 0 animations shipped.
- Weights: 0 unweighted, sum dev 4.5e-8, ≤4 influences,
  **rigid 37.97% overall** (owner GLB was 98.5%); zones shoulder/
  elbow/ankle 0%, wrist 8%, hip 27%, knee 29%, **neck/head 71.4%**
  (bar ≤60) → Cell 2 FAIL on neck zone only.
- Bends (edge-stretch p95 all ≤1.009, bar 2.5): elbow120 max 2.11,
  knee120 1.54, shoulder overhead 3.27, hip90 6.98 (max-edge outliers,
  p95 1.0), neck60, wrist60, ankle40, spine40, forearm twist90 —
  renders in `out/bend_*.png`, no collapse visible.
- Face: 17 groups named a/e/i/o/u, Blink, Blink_L/R, Angry, Sorrow,
  Joy, Happy(fun), Look R/L/Down/Up, Neutral. Neutral empty struck →
  **16 measurable**, moved verts (>1mm) 185–900, max disp
  0.010–0.036 m (≥0.1% height ✓). Eyes/brows/mouth coverage via
  Blink/Angry/Sorrow/Joy + visemes. Face renders `out/face_sheet.png`.
  → Cell 3 charges 1.
- Clips authored in-test on this rig (58 frames, 2.42 s @24fps each):
  hello hand z max 1.80 m, 9 reversals ✓; walk foot corr −0.983,
  foot range 0.893 m, bob 0.019 m ✓; bow head forward 0.259 m,
  drop 0.070 m, hold 1.12 s ✓. → Cell 4 charges 1.
  Foot-skate: in-place cycle, not measured — bound to render.
- Controls: freeze FAILs all ✓, wrong-word FAILs all ✓,
  **shuffled PASSes all** under order-blind measurer (reversals even
  rise 9→34) → Cell 5 = 0, measurer is wrong section.
  Diagnostic only: max frame jump real 0.168/0.130/0.029 m vs
  shuffled 0.891/0.941/0.268 m — a smoothness bar would separate
  them, but it was not pre-declared, so no retroactive charge.
- Abstain: dance/sit/unknown 0 frames, actions = hello/walk/bow only.

## Solar cells

| Cell | Charged | Why |
|---|---|---|
| 1 Licence+mesh | 0 | Licence ✓, tris/materials/textures ✓; 5 degenerate + non-manifold body-shell unproven |
| 2 Rig+deform | 0 | Rig/weights/bends ✓; neck-zone rigid 71.4% > 60% |
| 3 Face | 1 | 16 measurable morphs, coverage, renders |
| 4 Clips | 0 (reviewer) | Builder proxies pass; protocol bars (knee/arm-swing/pitch angles, skate, seam) unmeasured, bob is authored formula |
| 5 Controls+abstain+fps | 0 | Shuffled passes measurer; fps UNKNOWN no GPU |

**1/5 → UNKNOWN** (reviewer: `team_handoffs/REVIEWER_OPEN_SOURCE_CHARACTER.md`). No blocky veto (smooth volumes, hoodie/trousers/
trainers, anime face), no identity claim, no rights issue, abstain kept.

## Ledger trace

Balanced: Step 5 executive PASS, hello=greeting wave, abstain,
permanent left sketch (identity, untouched), packets.
Wrong section was **form-making** — solved by downloading a real
game-ready character instead of procedural sculpting, as owner said.
Remaining wrong sections: measurer order-blindness, strict topology
bars vs shell construction, neck-zone weight definition (hair/face
rigid-by-design not pre-declared), realtime hardware absence.
Next: owner eye on Neve form/motion; if accepted as generic base,
new protocol version with smoothness measurer + shell-aware topology
+ GPU/engine fps; only then retexture/reshape toward sketch under
separate ruling — never claim she is her.
