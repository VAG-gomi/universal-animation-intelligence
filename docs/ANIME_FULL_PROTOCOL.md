# ANIME FULL PROTOCOL — FROZEN (verifier, 2026-12-20)

Status: bars frozen BEFORE build. No building/scoring in this document.
No retune, rescore, or bar amendment after seeing renders; a changed bar
is a new protocol version, frozen before a new build. Failure is kept
and diagnosed ledger-style. Metrics alone ≠ PASS: owner eye likeness
against the settei is the final bar and is `UNJUDGED` until the owner
rules. No acting claim beyond `hello` / `walk` / `bow`; `dance` / `sit`
must ABSTAIN.

Method: miracle×solar condition (5 fixed cells, threshold 5, rival
drain, decay, direction-gate veto) + `ledger_trace_fix` (trace the
wrong section, never start from zero).

## 0. Ledger balance — what is kept, what is the wrong section

- Reference (owner-approved): `examples/design_sketch/settei_sketch.webp`
  sha256 `b7243fcd…bb3`.
- Best ledger / failed baseline (start here, not from zero):
  `examples/anime_toon/out/anime_toon.blend`
  sha256 `1e7dc927…9827`. FAIL kept (`ANIME_TOON.md`).
- Kept, do not rebuild: executive PASS / packets, `hello` = greeting
  wave, `dance`/`sit` abstain logic, rig action directions, toon
  material + outline approach, authored textures (not sketch
  photo-plane), 4 buttons / 2 pockets / V-neck construction.
- Wrong sections ONLY (the fix scope):
  1. proportions / chin — head ratio measured 5.36 vs bar 6.5;
  2. hair form — slab silhouette + strand texture, not shaped hair;
  3. plaid scale / pleats — plaid repeat too small;
  4. deformation — `bow` collapse, `hello` skirt tear;
  5. walk evidence — walk strip frames identical.
- Fix only those sections. Any change to rig logic, action set, or
  abstain logic = auto-FAIL regardless of looks. Up/down re-check after
  the fix: proportions → deformation (C4) and garment fit (C3);
  hair form → cross-view consistency (C5); plaid → skirt deformation
  in strips (C4). Passing sections are re-checked, not assumed.
- Fresh proof: prior renders are burned as proof (usable only as the
  sham control, §4). Knowledge/code/diagnosis carry forward; only the
  proof score resets. New `.blend` + new renders, new hashes.

## 1. Evidence the builder must hand to the verifier

One submitted evidence set per cycle. Same neutral background, lighting,
stated T/A-pose, uncropped, each ≥1024 px tall:

- Views: front (orthographic), side, back, 3/4, head-front close-up.
- Strips: `hello`, `walk`, `bow` — start/mid/end frames, same camera,
  frame numbers stated; plus `dance`/`sit` ABSTAIN evidence (explicit
  output, no movement substituted).
- New `.blend`, changed-files list, builder measurements table for §3
  (a claim to be checked, not evidence), sha256 of the `.blend` and of
  every render/strip frame.
- Verifier reads no builder code; renders + counts + hashes only, and
  re-measures every number on the renders. Builder and verifier
  measurements must agree within the stated tolerance or the bar is
  UNKNOWN, not PASS.
- Sketch used as photo-plane / front texture = auto-FAIL (features
  must survive side/back/3/4).

## 2. Miracle×solar condition — 5 cells, threshold 5

Fixed 5-cell signature, declared here before scoring. Each cell is a
distinct evidence view; identical views do not double-charge.

| Cell | Evidence view | Headline metric |
|---|---|---|
| C1 | Proportions geometry (front ortho) | head ratio vs 6.5 |
| C2 | Hair form (front/side/back silhouette) | shaped tips, no slab |
| C3 | Plaid + garment scale (front/back) | plaid repeats across skirt |
| C4 | Deformation (hello/walk/bow strips) | bow integrity, walk displacement |
| C5 | Cross-view identity + toon style (4 views + close-up) | features survive rotation |

- Charge: a cell charges exactly 1 only if ALL its bars in §3 PASS
  with measured numbers/counts. Any FAIL or UNKNOWN bar = charge 0.
  Partial credit does not exist.
- Rival drain: each cell names its rival explanation (§3). If the
  rival trigger is observed, that cell drains to 0 even if other bars
  in it look right (e.g. texture painted over slab form).
- Decay: evidence not tied to the new `.blend` hash decays to 0 —
  reused prior renders, reused/duplicated strip frames, or renders
  predating the submitted build charge nothing.
- Direction gate (veto, not a point): if any headline metric moves
  the wrong way vs the anime_toon baseline (head ratio farther from
  6.5 than 5.36 was, fewer hair tips, smaller plaid repeat, worse bow
  collapse ratio, walk displacement still ~0), the gate vetoes
  overall PASS regardless of total charge.
- Threshold 5: at 5/5, STOP — freeze the evidence set and hashes,
  verify independently (§4 controls first), then owner eye. Below 5
  the verdict is FAIL (any measured bar failed) or UNKNOWN (evidence
  missing/unmeasurable); both are counted, neither is a partial PASS.
  No resubmitting tweaked renders inside the same cycle to hunt for 5;
  the next attempt is a new ledger cycle under this same freeze.

## 3. Bars per cell (all measurable, all must pass to charge)

Measurement convention: pixel landmarks on the submitted renders;
head height = crown of skull → chin tip (hair volume excluded);
total height = crown of skull → sole. State landmarks with each number.

### C1 — Proportions

| Bar | PASS |
|---|---|
| Head ratio | total height ÷ head height = 6.5 ± 0.3 (prior FAIL: 5.36) |
| Head width | 0.62–0.78 × head height |
| Chin | small pointed chin: face width at 90% of head height ≤ 0.35 × max face width; no realistic jaw |
| Eyes | each eye width ≥ 0.16 × face width; upper lid covers 20–45% of iris; brown iris, thick upper lash |
| Cardigan | oversized: hem at hip, torso width ≥ 1.25 × waist width, sleeves cover part of hand |
| Skirt | visible below cardigan hem by ≥ 0.4 × head height; hem above knee |

Rival drain: ratio achieved by cropping, camera tilt, or hair-volume
landmarks instead of skull landmarks → C1 = 0.

### C2 — Hair form (slab fix)

- Length: back tips at/below cardigan hem (waist+); front side-locks
  reach chest or below; side locks frame the face with a visible
  outline gap from the cheeks.
- Not a slab: ≥ 5 distinct separated tips along the bottom hair edge
  in BOTH front and back views; bottom-edge vertical span (highest to
  lowest tip) ≥ 0.25 × head height — no straight horizontal slab edge.
- Taper: hair silhouette width at tip level ≤ 0.75 × width at shoulder
  level (front); hair width at cheek level 1.05–1.35 × face width.
- Volume, not plane: side view hair depth at shoulder level
  ≥ 0.35 × head height.
- Bangs: ≥ 3 small gaps/notches (front + head close-up).
- Surface: black/blue-black flat colour, exactly one flat highlight
  band per side, ≤ 3 luminance bands; photoreal strand texture or
  strand-line coverage over the hair mass = FAIL.

Rival drain: strand texture / painted lines simulating shape over an
unchanged slab silhouette → C2 = 0.

### C3 — Plaid + garment scale (small-plaid fix)

- Plaid repeat scale: 3–5 full repeats across the front skirt width
  and 2–4 full repeats over the visible skirt height (prior FAIL:
  repeat too small = repeats above range).
- Plaid structure: blue-grey/white with thin red line; lines in both
  directions — ≥ 3 vertical bands and ≥ 2 horizontal bands visible
  front AND back.
- Pleats: ≥ 6 visible pleat fold lines front, ≥ 6 back.
- Cardigan: beige, V-neck, ≥ 4 dark centre buttons, exactly 2 patch
  pockets, ribbed hem + cuffs visible front and 3/4.
- No headphones/laptop (not base design).

Rival drain: plaid legible only in close-up / texture file but not at
full-body render scale → C3 = 0 (judged on the body views).

### C4 — Deformation (bow collapse / walk identical fix)

- Walk displacement: ankle/foot landmark moves ≥ 2% of image height
  start→mid AND mid→end, legs in opposite phase at mid; changed-pixel
  fraction ≥ 1% for start→mid and for mid→end. Identical or
  near-identical frames (the prior FAIL) = C4 FAIL, and duplicated
  frame hashes decay the whole strip to no evidence.
- Bow integrity: shoulder–hip line angle changes ≥ 25° start→mid
  (a real bow), while head silhouette area at mid ≥ 65% of start
  (foreshortening allowed, collapse is not) and no limb/neck width at
  mid pinches below 70% of its start width.
- Hello: wrist/hand landmark displacement ≥ 5% of image height
  start→mid, greeting-wave direction as baseline.
- No tear: 0 visible mesh gaps/splits in any strip frame (incl. the
  prior `hello` skirt tear); skirt/cardigan silhouette does not
  swallow or clip through the legs in any frame.
- Plaid under deformation: plaid repeat width in mid frames within
  ±30% of start (perspective allowed, smearing is not).
- `dance`/`sit`: explicit ABSTAIN output evidenced; any substituted
  movement = auto-FAIL.

Rival drain: displacement produced by camera move / whole-image shift
instead of body movement → C4 = 0 (background landmarks must be fixed).

### C5 — Cross-view identity + toon style

- Identity counted in front and 3/4: large half-lidded brown eyes,
  pink blush across both cheeks, flat pale skin, minimal nose/mouth
  marks — no realistic lips, nostrils, or modelled nose bridge
  dominating the close-up.
- Consistency: hair length/tips, cardigan hem/buttons/pockets, skirt
  hem/plaid/pleats agree across front/side/back/3/4; no front-only
  painted detail.
- Outline: dark contour on silhouette, hair, cardigan, skirt in all
  4 body views.
- Cel shading: ≤ 3 flat luminance bands per material region (skin,
  hair, cardigan; plaid/blush pattern excluded). Smooth gradient,
  photoreal specular, or soft realistic shadowing = FAIL. Knit shown
  only by ribbing lines at hem/cuffs.

Rival drain: identity present front-only and absent/wrong in side,
back, or 3/4 (photo-plane signature) → C5 = 0 and auto-FAIL per §1.

## 4. Controls — run before scoring the new set

- Sham A (prior FAIL): the anime_toon evidence set, scored under this
  protocol, must total < 5 (expected: C1, C2, C3, C4 fail). If it
  reaches 5, the checker/protocol is the wrong section — STOP, do not
  score the new set, ledger-trace the protocol first.
- Sham B (photo-plane): front view only / settei-as-texture must fail
  C5 (and cannot charge C2). If it charges, STOP as above.
- Ablation: removing side+back views must make C2/C5 UNKNOWN, and
  removing strips must make C4 UNKNOWN — never PASS on less evidence.
  Each cell must earn its place; a cell that charges without its
  evidence view is decoration and the protocol is wrong.
- Controls are verifier-side checks of the protocol, run on burned /
  synthetic material; they never count toward the builder's charge.

## 5. Verdict

Per bar: PASS / FAIL / UNKNOWN with the measured number or count.
Per cell: charge 0/1, rival drain applied or not, gate direction vs
baseline. Total charge /5 stated plainly.

- 5/5 + gate clear + controls behaved ⇒ metrics PASS, evidence frozen
  by hash, verdict = PROVISIONAL awaiting owner eye. Overall PASS
  only when the owner approves likeness against the settei; until
  then owner eye = `UNJUDGED` and no likeness/acting claim is made.
- < 5 or gate veto ⇒ FAIL (or UNKNOWN where evidence is missing),
  kept as-is. Next fix ledger-traces the wrong cell/section only,
  starting from this ledger — knowledge carries forward, proof score
  resets, bars do not move.
