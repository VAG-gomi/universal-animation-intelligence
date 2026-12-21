# Step 6 Construction v0 — FAIL kept (practise), connection built

> Plain card: the missing connection now exists — word → your
> packet → executive plan → recorded mocap section → her own
> pixels warped on screen, with wrong / shuffled / freeze beside
> it and dance/sit abstaining. Direction and spacing-shape are
> strong on pixels (cosine 0.95–1.00), but movement amplitude
> measured on pixels is smaller than recorded (wave/bow) and
> part-boundary tear is above bar, so **every answered word
> FAILS the joint direction+spacing+melt bar — FAIL kept**.
> All material is practise/burned labelled, 0 fresh clusters;
> bow is MATERIAL-INSUFFICIENT for any fresh claim. Your blind
> eye is UNJUDGED and final for acting/melt; likeness UNKNOWN.
> This is not acting proof and does not earn Step 7.

Video (local, gitignored, CMU-derived):
`examples/construction_step6/construction_step6_grid_blind.mp4`
(960×1440, 10fps, 36.5s: plain card → labelled grid
hello/wave/walk/bow/dance/sit × true|wrong|shuffled|freeze,
looped twice → 9 blind clips). Numbers:
`examples/construction_step6/results.json`. Blind key:
`blind_key.json` — do not open before judging.

## What was built (smallest honest connection)

`src/uai/newborn/construction.py` + `examples/construction_step6/run.py`:

1. **Owner packets** (confirmed, hash-frozen in results): bow
   torso bends/head down/return; wave hand up side-to-side;
   walk legs alternate + travels; hello = greeting wave (alias,
   same chunk as wave, zero extra credit); dance/sit no packet →
   abstain, zero movement frames.
2. **Executive plan**: `route_task` nodes
   purpose_packet → select_section → adapt_joint_rig →
   warp_own_pixels → measure_screen, with packet hash and
   **chunk hash** carried in the plan (the traced Step-5
   connection gap: plan previously discarded the chunk).
3. **Selector**: labelled practise clips only, T=30 frames
   @15fps, stride 3, packet-predicate score (wave wrist
   lateral excursion + direction changes + raised wrist; bow
   head down+return; walk ankle alternation + root travel).
4. **Frozen adapter**: fixed **48 px per height unit**, cap
   **24px**, **no per-chunk scaling** — sections over cap at
   that scale are ineligible; none eligible would abstain.
   Wave frontal plane (lateral, −y), bow/walk sagittal
   (forward, −y) from the section's median shoulder line;
   walk adds recorded root travel. Joint→rig-part map by
   declared nominal screen anchors (table in results.json);
   rig parts are screen clusters, anatomy UNKNOWN.
5. **Warp**: existing `warp_servant`, seed = idle panel
   anchor 0 frame 2, her own pixels only, identity reported
   never gated (`identity_gate_applied: false`).
6. **Measurer**: Farneback flow on rendered pixels, median over
   primary serving-part cells (wave wrist region part 0; bow
   head part 4; walk ankle parts 7/9/11); intended path used
   only for comparison. Melt approx from warp-field grid
   (foldover, area distortion fg cells, tear fg–fg neighbour
   pairs). Bars = protocol §5 D/S/M, per word, never pooled,
   n=1 practise trial per word.

Seed bounds, plainly: the panel is **waist-up — no legs are
visible**, so walk shows lower-region sway + travel, not legs.
The seed hand is not raised; wave applies the recorded
raise/side-side displacement to the right-side part region.
"Hand up" position on screen is NOT established.

## Numbers (true arm vs protocol bars)

| word | section (burned/practise) | eligible/candidates | step-cosine ≥0.70 | excursion ratio 0.70–1.30 | spacing ratio 0.80–1.25 | spacing corr ≥0.70 | freeze ≤0.20 | foldover =0 | tear p95 ≤8px | joint |
|---|---|---|---|---|---|---|---|---|---|---|
| hello (=wave) | CMU 141_16 @0 | 102/104 | 0.955 ✓ | 0.596 ✗ | 0.580 ✗ | 0.966 ✓ | 0.000 ✓ | 0 ✓ | 8.86 ✗ | FAIL |
| wave | CMU 141_16 @0 | 102/104 | 0.955 ✓ | 0.596 ✗ | 0.580 ✗ | 0.966 ✓ | 0.000 ✓ | 0 ✓ | 8.86 ✗ | FAIL |
| walk | 100STYLE Neutral_FW @15 | 3/91 | 0.951 ✓ | 1.274 ✓ | 1.276 ✗ | 0.991 ✓ | 0.000 ✓ | 0 ✓ | 7.53 ✓ | FAIL |
| bow | CMU 113_02 @9 | 12/21 | 1.000 ✓ | 0.787 ✓ | 0.792 ✗ | 0.998 ✓ | 0.000 ✓ | 0 ✓ | 8.30 ✗ | FAIL |
| dance | — | — | abstain, 0 frames ✓ | | | | | | | abstain |
| sit | — | — | abstain, 0 frames ✓ | | | | | | | abstain |

Semantic signs measured on pixels: bow head region down
14.7px then return 15.3px, lowest frame 14 (recorded 18.4/19.4px,
frame 14); wave wrist region lateral excursion 4.3px with
direction changes (recorded lateral excursion 6.1px); walk
measured travel +13.4px x (recorded root travel 10.0px at scale,
ankle alternation corr −0.89 in the recorded section).
Background flow median 0.0px, area distortion p95 ≤0.17,
max displacement ≤21.9px — all inside bars.

Controls (measured vs true intended; joint D+S+M fails for
every control, as required): wrong-word cosine wave −0.26,
bow −0.30, walk **0.82** (caveat: wave chunk also moves the
lower region +x, so walk wrong-word direction alone does not
separate; its excursion/spacing/corr fail). Shuffled-time
cosine 0.05–0.17, spacing ratio 1.87–9.71. Freeze spacing
ratio 0.00, freeze fraction 0.52–0.93, melt clean — melt bars
alone cannot pass a trial.

## Ledger trace (wrong section, never from zero)

Carried forward: Step-5 executive PASS (choosing only),
warp endpoint bound, bow/wave + direction selector FAILs,
burned material. Traced wrong sections now, in order:
(a) **amplitude attenuation** — pixel-measured serving motion
is 0.58–0.79× recorded for wave/bow (bilinear grid smoothing
+ Farneback underestimation + coarse 15×15/K=12 rig are
candidate causes, not separated here); (b) **tear at part
boundaries** 8.3–8.9px vs 8px bar (finer local flow is the
named later work in the engineering order); (c) **material/
form** — walk cap admits only 3/91 windows (early slow start;
full-speed travel exceeds 24px at fixed scale), bow 0 fresh
clusters, seed panel waist-up with hand down. Executive and
selector direction are not the wrong section on this evidence;
do not rebuild them to rescue amplitude. Fixes need a new
protocol/fresh material for any fresh claim; this practise
result is burned for tuning-to-pass.

## Owner eye (owed, burden-capped)

Blind cut is in the video after the grid: 9 clips
(true/shuffled/freeze × wave/walk/bow, shuffled, unlabelled).
Per clip only: which word (hello/wave, walk, bow, don't
know), melt yes/no, freeze yes/no. One sitting, stop any
time, stop is final. Mechanical FAIL already stands; eye
judges acting/melt only and can cap further, never rescue
the bars. Key hash in results.json; key in `blind_key.json`.

## Licences / provenance

CMU mocap conditional free-use no-resale (141_16, 113_02;
data from mocap.cs.cmu.edu, NSF EIA-0196217) — derived video
local/gitignored, never redistributed. 100STYLE CC BY 4.0
(Ian Mason) for Neutral_FW. Avatar panels: owner's own.
Capacity: 4 packets, 7 labelled clips, 0 trained weights.
Grep audit of construction path: no paint/generate/direction-
invent/identity-gate capability (results.json).

Run: `PYTHONPATH=src ~/workspace/venvs/uai/bin/python
examples/construction_step6/run.py` (~100s).

**NOT ESTABLISHED:** acting, likeness/anatomy (UNKNOWN),
fresh/generalised movement, hello as intention, dance/sit
movement, legs on screen, hand-up position on screen,
Step 7. Step-3 unseen-acting FAIL stands.
