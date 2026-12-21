# Researcher — Sculpt Anchors Measured: Settei + Working Frames vs Settei-3D Model Sheet

Role: researcher, measurement + connection map only. **No build, no model
change, no proof claimed, no Step 7.** Likeness owner-eye UNJUDGED;
sketch approved ≠ model approved; legs/shoes INVENTED (source cropped).

Sources viewed/measured directly (2026-12-20):
- `examples/design_sketch/settei_sketch.webp` (2048×1152, sha256
  `b7243fcd…8bb3`) — front/side/back/3-4, head front/side, expression
  row (shy blush / small smile / surprised / thinking), detail panels.
- `examples/design_sketch/frames/working_01..05.png` (480×480) —
  thinking/working avatar: seated 3/4, headphones + laptop (props,
  not base design), hand to headphone, gaze down at screen.
- `examples/settei_3d/out/model_sheet.png` (1260×600) front/side/back,
  plus `SETTEI_3D.md`, `SETTEI_3D_PROTOCOL.md`,
  `REVIEWER_SETTEI_3D.md`, `RESEARCHER_SETTEI_3D.md`, settei_3d
  `metrics.json` / `manifest.json`.

## Method (so the numbers can be refuted)

Colour-mask segmentation (dark hair / skin / blush / beige / red) +
row-width profiles + connected components on each image, landmarks
checked visually on enlarged crops. All lengths normalised to
head-unit H = crown→chin **of that image**:

| Image | Crown→chin (px) | H (px) | Caveat |
|---|---|---|---|
| Settei front figure | y52→185 | ≈133 | drawn; chin ±5 px |
| Settei HEAD FRONT panel | y500→770 | ≈270 | feature ratios only |
| Working frames | y25→190 | ≈165 | seated 3/4, head tilted; face ratios only, **no standing proportions** |
| Model sheet front | y38→114 | 75.6 | from metrics: height 489 px = 6.47 H |

Mask thresholds are researcher-chosen; ±0.05 H on widths, ±0.1 H on
endpoints. Palette = median of hand-placed boxes (lighting differs:
sketch paper vs render vs working-frame shading — direction of
difference is the claim, not exact ΔE; ΔE was protocol V9, unmeasured).

## Measured anchors: settei / working vs model sheet

| Anchor | Settei (OBSERVED) | Working frames (OBSERVED) | Model sheet (OBSERVED) | Gap |
|---|---|---|---|---|
| Hair width at cheek | 125 px = **0.94 H** (dark row y150) | hair+headphones span face, back flow to desk | 98 px = **1.30 H** (y90) | **+38% too wide** — helmet read |
| Crown width | 92 px = 0.69 H (y75), rounded dome | rounded, headphone band over crown | 92 px = **1.22 H** (y60), flat top, fill 1.00 | rectangular cap, no dome taper |
| Bangs depth + gaps | crown→tips y52→120–135 = **0.51–0.62 H**, small gaps, uneven tips above eyes; HEAD FRONT same ratio | fringe to ≈y115 ≈ 0.55 H, gaps visible, tips above eyes | cap y38→67 = **0.38 H**, solid, no gaps (V4 FAIL, reviewer) | too shallow + solid |
| Face width (cheek skin) | 78 px = 0.59 H (y145) | blush field x226–285 (3/4, near cheek dominant) | 52 px = 0.69 H (y95) | width not the defect — feature scale/placement is (below) |
| Eyes | HEAD FRONT iris centres ≈93 px apart = **0.34 H**, brown, half-lidded, heavy upper lash | brown, half-lidded, gaze down/aside (thinking) | brown marks x191–229, separation ≈0.32 H, round, squeezed into y89–105 band | separation ok; lid/lash/height lost |
| Blush | front x562–629 = **0.50 H wide**, y140–161, cheeks + nose bridge, soft falloff; median **(251,198,186)** | main blush comp x212–285, y125–167 all 5 frames, median ≈(242,168,160); thinking panel on settei: weaker, finger to mouth | stripe y89–99 across whole face width, median face/blush **(190,124,112)** | too dark/saturated, stripe not field, no falloff |
| Hime side locks | ≈0.20 H wide each, tapered points ending chest y316 = **1.98 H below crown** | front lock falls past chest to desk, tapered strand ends | columns ≈28 px = **0.37 H each**, straight/untapered to y258 = **2.91 H below crown** (skirt top) | ~2× too thick, ~0.9 H too long, no taper |
| Back hair | width y300 = 1.52 H incl. separated strands (fill 0.67), strand tips ≈y400–440 ≈ 2.6–2.9 H below crown | back mass flows behind shoulder to desk, strand separation | solid column 100 px = 1.32 H, fill 1.00, single slab to skirt | strand separation absent; solid ≠ soft volume |
| Side hair depth | dark row y100 = 0.92 H | — (3/4 seated) | dark row y90 = 1.04 H solid; total depth/height 0.238 (reviewer, V10 bar ≤0.22) | deep but as slab, not clumps |
| Cardigan width | figure width y375 = 269 px = **2.02 H** incl. sleeves + hair strands | oversized, dropped shoulder, sleeves cover part of hand, ribbed cuff visible at wrist | width y280 = 220 px = **2.91 H** | **+44% too wide** — torso/sleeve mass inflated |
| Cardigan hem | y475 = 3.18 H below crown | hem at hip, plaid sliver below | y273 = 3.11 H below crown | length ok; reviewer: 0.69 H below hip joint (V5 FAIL) — hem-vs-hip, not hem-vs-crown |
| V-neck depth | chin185→V-point y260 = **0.56 H**, narrow V, skin/inner ambiguous | V to first button, skin triangle small | chin114→V-point ≈y185 = **0.93 H**, wide heart-shaped skin opening | **+66% too deep/wide** |
| Buttons | front **4** dark buttons; detail panel 4 | 2 visible above desk (rest cropped, UNKNOWN) | **3** | count drift; lock = 4 per settei front |
| Pockets / rib | patch pockets mid-torso, ribbed cuff/hem/placket bands distinct | patch pocket + rib cuff visible | pockets present but low/merged into hem mass; cuff band = darker sleeve block | placement, not presence |
| Skirt width / length | w182 px = **1.37 H**, length y486→555 = **0.52 H** (to crop; below = INVENTED) | only plaid sliver at hip — length UNKNOWN | w180 px = **2.38 H**, length y259→353 = **1.24 H** | **+74% too wide, >2× too long** vs drawn section |
| Plaid | true plaid both axes, thin red lines; red fraction in skirt box **0.4%** | sliver only | render reads chevron (reviewer: UV wrap u −2.97…3.0); red fraction in skirt box **12%** (texture 9.6%, P2 cap 8%) | pattern + red amount both wrong in render |
| Palette medians | hair (69,69,71) grey-black, blue sheen in shadow strands; cardigan **(235,211,189)** | hair (44,35,39); cardigan **(223,191,170)**; headphones match cardigan | hair **(20,19,24)** near-black flat; cardigan **(180,157,124)** dark mustard-beige | model palette systematically darker than both sources |
| Proportions | claimed 1/6.5 heads; drawn to skirt hem = 3.78 H, rest cropped/INVENTED | seated — no proportion evidence | 6.47 H total (V1 numeric PASS) | total-H pass hides distribution failure above |

Working-frame stability (all 5): blush main component present every
frame (n 611–1018 px, x212–285, y125–167), hair/cardigan masses
stable; frames differ mainly in head/hand micro-motion. They confirm
D1–D5 anchors (hair, bangs gaps, blush field, cardigan bulk/rib,
props-not-base) and the thinking expression (gaze down, hand to
headphone/mouth, blush kept) — they give **no** evidence for skirt
length, legs, shoes, back detail, or standing silhouette. Those stay
INVENTED/UNKNOWN.

## Connection map (where each anchor must connect)

```
settei (approved) + working frames (style/expression confirm)
        │  THIS HANDOFF = measurement lock (H-normalised table above)
        ▼
SCULPT VOLUMES   hair dome+clumps / face plane / cardigan shell /
                 skirt flare — widths & endpoints from table, not eyeball
        ▼
UV ALLOCATION    face = own island at feature scale; plaid tile repeat
                 locked; blush field texture w/ falloff; rib bands
        ▼
MATERIAL         palette sampled from settei/working medians above;
                 hair sheen = shadow tint, not flat near-black
        ▼
RIG + SKIN       kept mechanism (29 bones, clips) re-fit to new volumes;
                 seam smoothing at hair root / cuff / waistband
        ▼
RENDER MEASURE   same masks as this handoff on z-buffer front/side/back;
                 anchor table re-scored, unmeasured = FAIL (protocol §11)
        ▼
OWNER EYE        front / 3-4 / side / hello-peak / bow-peak. UNJUDGED.
```

Anchor → sculpt instruction, one line each: hair dome 0.69 H crown
width tapering, cheek width 0.94 H; bangs 0.55 H deep as 5–7 clumps
with real gaps; hime locks 0.20 H wide, tapered, end ≈2.0 H below
crown; face plane with eye separation 0.34 H, half-lid lash geometry,
blush field 0.50 H wide with falloff (not stripe); cardigan total
width ≈2.0 H, V depth 0.56 H, 4 buttons, pockets mid-torso, rib
bands; skirt 1.37 H wide, drawn length 0.52 H + declared INVENTED
below crop, plaid repeat with red ≤ ~1–2% in render; palette lifted
to settei/working medians.

## Ledger — wrong section traced, never zero

**Kept (carried forward, not re-proved here):** Step-5 executive PASS
240/240 (choosing only), packets, `hello = greeting wave`, abstain;
approved settei design; settei-3d mechanism gains over reel —
48→8 components, rigid 76.8%→2.0%, weight-step p95 0.667→0.222,
29-bone rig, hello/walk/bow clips genuinely in GLB (reviewer
recomputed). Prior FAILs (reel, settei-3d template) stay on ledger.

**Wrong section only: measurement-lock → sculpt/UV translation.**
The build skipped the lock this handoff now supplies: anchors were
asserted, not measured (protocol V4/V6/V8/V9/V10 unmeasured or FAIL,
silhouette IoU 0.556 < 0.75); palette hexes in manifest have no
sampling evidence and render darker than both sources; one texture
spanning the whole skin shell squeezed the face (reviewer root
cause); hair sculpted as straight columns/slab instead of tapered
clumps; cardigan/skirt widths inflated +44%/+74% in H while total
height passed 6.47 H — the numeric pass masked the distribution
failure. Weight-seam discontinuities (807 edges > 0.6, stretch max
13–33×) are the second culprit section, downstream of volumes:
re-fit after sculpt, not before.

**Not the wrong section:** executive/packets/abstain, design itself,
rig hierarchy/clip semantics, GLB container. Fixing those earns no
credit toward this FAIL. No bar retuning: a sculpt retry is a new
protocol version with this FAIL kept (cap 2 iterations already
reached under `SETTEI_3D_PROTOCOL.md`).

## Bottom line / next (owner ruling required)

Design anchors are now measured in H from settei + working frames
and the model sheet's drift is quantified per anchor (widest gaps:
skirt +74% width, V-neck +66% depth, cardigan +44%, hair +38%,
hime locks ~2× thick / 0.9 H long, blush stripe vs field, palette
too dark, plaid chevron + red 12% vs 0.4%). Recommended next section
if owner rules it: sculpt-volume + UV-allocation rebuild against
this lock, render-measured with the same masks, then seam smoothing
— in that order. Until ruled: no build, likeness UNJUDGED, not
acting, no Step 7, legs/shoes INVENTED.
