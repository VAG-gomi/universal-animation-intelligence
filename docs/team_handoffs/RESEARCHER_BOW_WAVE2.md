# Researcher — bow/wave round 2 new material search (2026-12-20)

Owner bounds honoured: search without seeing him, Q1 clean licensed,
Q2 smallest clean subsets, no NC, no Mixamo, no owner capture.
Selector NOT run. Prior burned/held taken as given (CMU 111_02/113_02
bow 1 cluster, 111_37/113_27 wave, 141_16 wave hello, ACCAD D7/D8
burned, 100STYLE Waving_FW held).

## Short plain summary

> **No new clean bow person exists in the sources searched. Plainly:
> bow stays 1 clean cluster.** New material found is wave + greeting:
> one provisional new standing-wave person (CMU 143), handshake
> greetings from 3 new people, an idle-wave variant from the same
> 100STYLE actor, and CC0 hand-authored greeting/salute/nod (not
> mocap, not people). One dance clip contains a shallow bow phase
> but it is walking/dancing, not a bow example to pool.

Downloaded smallest subsets only: 13 clips, 6,019,457 bytes, raw local
`examples/bow_wave2/raw/`, manifest `examples/bow_wave2/manifest.json`
(sha256 per clip), licence texts `raw/licences/`.
**⚠ `.gitignore` does NOT cover `examples/bow_wave2/raw/`** (checked
2026-12-20; it covers `data/external/`, `examples/bow_wave/*.mp4|*.npz`
only). Raw CMU must never be committed/redistributed (no-resale term).
Recommended line, not added (write scope): `examples/bow_wave2/raw/`.

## 1. What was downloaded (measured, FK via existing BVH parser)

| Clip | Label | Cluster | New person? | Measured |
|---|---|---|---|---|
| CMU `143_25` "Waving" | wave_standing | cmu143 | **provisional yes** | 5.5 s, root travel 0.01 (standing), both wrists above shoulder (+0.27/+0.29 h), pitch max 13° |
| 100STYLE `Waving_ID` | wave_idle | 100style_actor1 | no (same actor as Waving_FW) | 27.4 s idle, wrist ≈ shoulder height |
| CMU `106_26` "Dance – walk, bow, turn, walk backward" | bow_compound_dance | cmu106_141_unknown | **no** | pitch max 37° bow phase, root travel 1.47 — compound, trim-or-foil only |
| CMU `18_01/18_02` | greeting_handshake_walk | cmu18A | **yes** | 2 reps, 2.5 s each |
| CMU `19_01/19_02` | greeting_handshake_walk | cmu19B | **yes** (partner of 18) | 2 reps, 2.5 s each |
| CMU `79_06` "hand shake" | greeting_handshake_standing | cmu79 | **yes** | 4.9 s standing, root travel 0.01 |
| CMU `141_23` "Shake Hands" | greeting_handshake_walk | cmu141 | no (known cluster, new clip) | 2.1 s, walking |
| CMU `13_26` "direct traffic, wave" | wave_traffic_foil | cmu13 | yes, foil only | 25.2 s, wrist +0.32 — wave form, NOT greeting |
| Mesh2Motion greeting/salute/head-nod GLB | hand_authored | none | no person | 4.92 s / 4.37 s / 0.79 s, CC0 |

Cluster honesty: CMU warns "the same person may appear under more than
one subject number", so cmu143 is a *provisional* new cluster (distinct
session, identity vs 141/106 UNKNOWN). Handshake is a greeting form,
not bow, not wave, and not hello evidence — hello := greeting wave
stays a dictionary merge. Salute/nod likewise foils/reference.

**Duplicate trap found:** mirror `141_26` (official label "Curtsey")
is byte-identical to `106_26` (sha256 `27732e0f…`), same pattern as
prior `106_16`==`141_16`. Downloaded, verified, deleted; recorded in
manifest. Consequence: 106/141 files overlap in the mirror, so 106
clips cannot be counted as a new person, and 141_26 must never be
used as a curtsey foil. Mirror paths are zero-padded (`data/018/…`).

## 2. Licence verification (primary pages, archived in raw/licences/)

- **CMU** (mocap.cs.cmu.edu homepage, read 2026-12-20): "free for all
  uses… You may include this data in commercially-sold products, but
  you may not resell this data directly, even in converted form";
  acknowledgement mocap.cs.cmu.edu / NSF EIA-0196217; "don't crawl".
  Conditional bound from CLEAN_DATA.md travels. BVH via Bruce Hahne
  conversion mirror una-dinosauria/cmu-mocap, named trials only.
  Trial labels verified on official subject/keyword pages: 143_25
  Waving, shake keyword page (18/19/79/141), 13 traffic wave.
  106_26 label is from the BVH-conversion motions list only (official
  106 description is just "clean") — weaker provenance, flagged.
  Note keyword trap: CMU "wave" search misses "Waving" (143_25);
  bow keyword returns only 111/113 (+79_86 shooting bow-and-arrow,
  false friend).
- **100STYLE** (ianxmason.com/100style, read 2026-12-20): CC BY 4.0,
  credit "The 100STYLE Dataset - Ian Mason"; "The actor is the same
  for all styles." Waving_ID via individual-file link on that page.
  Other Waving variants (BW/SW/TR1…) exist, same actor — not
  downloaded (smallest subset; ID is the standing form).
- **Mesh2Motion** (GitHub repo + LICENSE-CC0.MD, commit
  `342da149…`): art assets/animations CC0, code MIT. Hand-keyed, not
  mocap. Site says "some human animations from Quaternius" and the
  manifest gives no per-clip origin, so greeting/salute/head-nod
  origin is UNKNOWN; salute's source path claims `motion-capture/`,
  unverified. No human bow-greeting clip exists in its manifest
  ("bow" = archery: bow-pull/release; fox play-bow). Form reference
  only, never a person cluster, never pooled with mocap.
- **Quaternius**: NOT downloaded. Licence conflict — pack pages/itch
  say CC0, site licence page now shows "Quaternius Asset License
  v1.0" (2026-08-28) barring redistribution of the assets themselves.
  UAL2 has WAVE (hand-authored), UAL1 bow = archery. Same quarantine
  logic as AIST: unresolved conflict + hand-authored bound.
- **ACCAD other subjects**: no new bow/wave. Filename audit of zips on
  disk: Female1 (81) and Male1 (69) have zero bow/wave/greet/shake/
  salute/nod clips; Male2 (149) only burned D7/D8 (+Victory/Taunt).
  Remaining bundles (Break Dancer, Dance Motion, Performance 1–6,
  Female1 Gestures) are c3d/txt, unlabelled for bow/wave — not
  downloaded. CC BY 3.0 licence already archived prior round.
- **Other CC-BY/CC0 checked, none fills bow**: GRACE (CC BY article,
  video only, bowing = locomotion manner, not skeletal); EMOKINE
  (CC BY 4.0, 1 dancer, emotional dance choreographies, no bow/wave
  labels); PHS Motion Library (CC BY-NC-SA — out); DGU-HAU (paper
  CC BY, dataset licence not established — out); KIT database
  (re-imports CMU clips, same people); Eyes Japan (CC BY-NC — out).
  Excluded NC list from task stands (Bandai/SFU/AMASS/BML/NTU/
  Kinetics/BEAT/AIST/Mixamo not touched).

## 3. Honest cluster count after round 2

- **Bow (clean, still→bow→still): still 1 cluster** (cmu111_113,
  burned-adjacent round-1 material) + burned ACCAD Male2 transition
  + new 106_26 compound bow phase (identity overlapping cmu141,
  shallow 37°, dancing). **No new bow cluster. Unseen-person bow
  exam remains impossible from clean data found.**
- **Wave standing: +1 provisional cluster** (cmu143) → cmu111_113,
  cmu141 (walking hello-wave), cmu143, 100STYLE actor (FW+ID).
- **Greeting handshake: 3 new clusters** (cmu18A, cmu19B, cmu79)
  + cmu141 clip. Useful as greeting foil / possible future packet,
  only if owner rules a handshake packet — not assumed here.
- Foils: cmu13 traffic wave (new), Mesh2Motion salute/nod (authored).

## 4. Bounds / next

Material only: no selector run, no training, no acting claim,
likeness UNKNOWN, owner UNJUDGED. Phase-label before any section
cutting (106_26 and handshake-walk clips pool locomotion; Waving_ID
is 27 s of idle). Do not pool hand-authored GLB with mocap; do not
count sections/reps/styles as people. Before any commit/push, add
the `.gitignore` line above and verify raw/ is excluded. Filling bow
still needs a clean source not found in two rounds, or an owner
ruling (capture is currently ruled out: "search without letting you
see me") — gap stays open and named.

## Sources

- CMU homepage/terms + same-person warning: https://mocap.cs.cmu.edu/
- CMU subject 143 (143_25 Waving): http://mocap.cs.cmu.edu/search.php?subjectnumber=143
- CMU shake keyword (18/19/79/141): https://mocap.cs.cmu.edu/search.php?motion=shake&subjectnumber=
- CMU wave keyword (13/14 traffic, 111/113/141): https://mocap.cs.cmu.edu/search.php?motion=wave&subjectnumber=%25
- CMU subjects list (106/141/142/143/144): https://mocap.cs.cmu.edu/subjects.php
- BVH conversion motions list (106_26 label): https://sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-motionbuilder-friendly-bvh-conversion-release-of-cmus-motion-capture-database/bvh-conversion-release-motions-list
- 100STYLE primary page (CC BY 4.0, one actor, Waving_ID link): https://www.ianxmason.com/100style/
- ACCAD bundles + CC BY 3.0: https://accad.osu.edu/research/motion-lab/mocap-system-and-data
- Mesh2Motion repo (CC0 animations): https://github.com/Mesh2Motion/mesh2motion-app
- Local: `docs/HELLO_BOW_WAVE_DATA.md`, `docs/CLEAN_DATA.md`,
  `examples/bow_wave2/manifest.json`, `examples/bow_wave2/raw/licences/`
