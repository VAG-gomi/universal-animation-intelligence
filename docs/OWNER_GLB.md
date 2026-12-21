# Owner GLB test — builder report

Source: `workspace/user/files/anime_cardigan_character_rigged_0_7yz3.glb`,
3,538,480 B, sha256 `be66c5cf…49db`, glTF 2.0, generator
"Sketch-to-GLB procedural character build". Protocol frozen first:
`OWNER_GLB_PROTOCOL.md`. Ledger: Step 5 PASS / hello=greeting wave /
dance-sit abstain carried; only the form-making section tested, never zero.

## Deviations led first
1. **Axis wrong in file:** positions/joints stored Z-up inside glTF (spec is
   Y-up), so Blender and standard glTF viewers lay her down along -Y.
   Test rotated the armature -90° about X to stand her upright; mesh unedited.
   Fix belongs in the exporter, not in every consumer.
2. **No animations in file** (0 clips). Hello/walk/bow below are authored in
   this test by posing her bones — they prove the rig can be driven, not that
   clips shipped.
3. Clip frames rendered Workbench FLAT/TEXTURE (Eevee ~7 s/frame); stills Eevee.
4. Walk is in-place: foot skate claim bound to rendered cycle only.

## Rig
17 bones: hips, spine, chest, neck, head, upper/lower arm + hand L/R,
upper/lower leg + foot L/R. 1 mesh, 7 primitives, 25,170 verts, 48,976 tris.
Weights sum exactly 1.0, 0 unweighted — but **98.5% of verts are rigid
(max weight >0.99)**, only 1.5% multi-bone, median max weight 1.0.
Deformation is therefore rigid-part rotation with hard seams at joints;
no smooth skin bending. Dominant-bone map is anatomically sane
(hair/eyes→head, plaid→hips, cardigan→spine/chest/arms, shoes→feet).

## Textures
7 embedded 512×512 PNGs (skin, hair, cardigan, plaid, shoe, eye, detail),
all present and readable front/side/back. Plaid reads pale blue-grey with
thin vertical lines incl. a faint red line; horizontal banding dominates.
Face: brown eyes, small mouth, brows — **no blush, eyes open not half-lidded**.
Hair dark blue-black with strand texture, bangs with gaps, side locks,
back hair to waist/hips. Cardigan beige, V opening and pockets present in
geometry (visible untextured), 5 buttons.

## Form vs permanent left sketch + 2D ladder
Smooth anime form, **not slab/blocky** (untextured control confirms rounded
volumes, pleated skirt geometry, hair mass). Height 1.697 m upright,
width 1.132 m (arms out), depth 0.336 m.
Differences: legs much longer/thinner than ladder (GLB skirt hem at
0.735 m = 43% of height above ground; permanent sketch hem 4.03u of 5.93u
total = 32% above ground), sleeves are large cones, hands small, shoes white rounded
blobs (ladder: dark shoes), skirt paler/longer, head smaller share,
no blush, eyes not half-lidded/shy. Identity anchors present as nouns;
proportions/face grammar differ. Likeness UNKNOWN, owner eye UNJUDGED.

## Motion (authored test clips, 58 frames / 2.42 s each @24 fps)
- **Hello:** R arm raises (hand z 1.055→1.747 m), wave oscillation,
  9 hand-x reversals, settles back to rest. Readable greeting wave.
- **Walk:** 2 in-place cycles, feet opposite phase (y corr -0.95),
  knee bend authored, arms counter-swing (hand vs same-side foot corr -0.946),
  root bob 0.0175 m. Legs cross/read clearly; arms stay out in rest spread.
- **Bow:** spine 16° + chest 20° + neck 8° + head 6° pitch, hold t 0.35–0.60,
  head forward 0.237 m, drop 0.068 m, clean return. Shallow bow; arms rigid.
- **Dance/sit:** no clips authored or present — abstain kept.

## Builder solar self-count (reviewer refutes)
1 Rig: bones/weights/deformation work, but rigid weights + axis deviation —
   builder counts 0 under all-bars rule if smooth deformation required.
2 Textures: present/readable; plaid red faint, blush absent — 0 if every
   anchor surface must read.
3 Form non-blocky: smooth, not slab; proportions vs ladder differ — 0/1 borderline.
4 Motion: hello/walk/bow readable with numbers — 1 candidate.
5 Abstain+controls: no dance/sit, rest/posed + textured/untextured controls
   done; blocky negative control not run — 0 under strict rule.
Builder estimate: **1–2/5 → UNKNOWN**, no veto for blocky (form is smooth),
axis deviation is a file defect, not identity hallucination.
Not acting. Next wrong section: exporter axis + smooth skin weights +
proportions/face (blush, half-lidded, leg length, shoe colour), then owner eye.
