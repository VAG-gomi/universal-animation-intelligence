# RESEARCHER — Open-source / CC0 anime character for UAI body test

Date checked: 2026-12-20 (pages fetched that day). No large files downloaded.
Labels: OBSERVED = on the fetched page · INFERRED = arithmetic/reasoning ·
UNKNOWN = not established by fetched text. This is licence reading, not legal advice.

## Owner test this must serve (fixed bounds)

- Game-ready, optimised topology, facial + body rig, realtime.
- Test actions: **hello / walk / bow only. Dance / sit = abstain.**
- **Never blocky.** Likeness **UNKNOWN** — a generic character, **not** the owner's avatar.
- Eye verdict is the owner's; no candidate below is eye-judged yet.

## Bottom line

**Use Broadside2037 CC0 first — one single character, not the whole 50-pack.**
It is the only candidate that is clean CC0 1.0 (commercial, modify, redistribute,
no credit required) *and* already realtime-weight (9–14k tris, 2–3 materials).
VRoid samples and Seed-san both work technically but carry licence traps that
matter specifically for UAI (see §3–§4); neither is CC0 in its current form.

---

## 1. Broadside2037 — 50 Free 3D Anime Characters (CC0) — RECOMMENDED

- Pack page: https://broadside2037.itch.io/free-3d-anime-characters
- Publisher page: https://broadside2037.itch.io/
- Licence/credit line target: https://broadside2037.com/free-avatar-packs
- All free characters index: https://broadside2037.com/free-vrchat-avatars
- Press/facts page: https://broadside2037.com/press

### Specs (OBSERVED, pack page)

| Item | Value |
|---|---|
| Characters | 50 |
| Triangles | 9,082 to 13,933 per character |
| Bones | 67 (humanoid) |
| Expressions | 17 (blend shapes) |
| Materials | 2 or 3 per character |
| Textures | 4 per character, 1024 × 1024 |
| Formats | VRM 0.x, GLB (glTF 2.0), FBX |
| File size | 4.4 to 7.4 MB **per VRM** |
| Scale | 1 unit = 1 metre |
| Licence | CC0 1.0 (public domain) |
| Animations | **None included** |
| Tested (publisher) | Blender 4.4 (VRM via VRM add-on, GLB, FBX: skeleton/weights/textures/expressions/scale intact); Warudo + VNyan 1.7.5 webcam tracking/expressions on two named characters |
| Quest | Not tested (publisher) |
| Game engines | Publisher: GLB is plain glTF 2.0, FBX keeps textures in folder beside file; **tested in Blender only so far** |

Single-character examples (OBSERVED in search results, same family):
Massi #1589 — 9,790 tris, 17 expressions, VRM 0.x —
https://broadside2037.com/vrchat-avatars/anime-blue-hair-massi-1589 ;
Trey #7160 — 11,561 tris, 17 expressions —
https://broadside2037.com/vrchat-avatars/anime-red-hair-trey-7160

### Licence evidence (OBSERVED, quoted/paraphrased from pack + publisher pages)

- "Licence | CC0 1.0 (public domain)".
- "Can I use these in a commercial game? Yes. They are CC0 1.0 (public domain):
  sell what you make with them."
- "Do I need to credit Broadside 2037? No. Credit is welcome, never required.
  CREDIT.txt has a line ready to paste."
- Publisher page: "Every pack on this page is free and CC0 1.0 (public domain).
  Use the characters in games, videos, streams or anything else, including
  commercial work. No credit needed and no account."
- "Characters and textures made by hand by Vector Meldrew. No AI was used."
- Scope trap to respect: only the CC0-marked characters are free this way.
  Press page: 1,754 of 7,290 franchise characters are CC0; the rest carry
  holder commercial rights. **Do not grab a non-CC0 character page by mistake —
  check the Free (CC0) badge / pack membership for the exact character used.**

### Download route (itch free + single-character route)

Route A — itch pack (all 50, pick format zip):
1. Open https://broadside2037.itch.io/free-3d-anime-characters
2. Download Now (free; publisher states no account needed). If itch shows a
   pay-what-you-want prompt, choose the free / "take me to downloads" path —
   do not pay; price is not a licence condition. *(Exact itch button wording
   UNKNOWN from fetched text — the download list itself was not extracted.)*
3. Pick **one format zip only** for the test: GLB for game-engine/realtime work,
   VRM if facial-expression names must be checked as VRM presets, FBX only if a
   tool requires it (keep the `.fbm` texture folder beside each FBX).
4. Unzip; keep README.txt / CREDIT.txt with the asset as licence evidence.

Route B — single character (preferred for hello/walk/bow, smallest download):
1. Open a CC0 character page, e.g.
   https://broadside2037.com/vrchat-avatars/anime-blue-hair-massi-1589
2. Press "DOWNLOAD THIS FREE VRM" — publisher states: zip straight away,
   no sign-up, holding the `.vrm` + README with licence.
3. Note: Route B is VRM 0.x only (OBSERVED). If GLB is required, use Route A.

Sizes: per-VRM 4.4–7.4 MB OBSERVED. **Zip sizes for the 50-pack are UNKNOWN**
(not in fetched text). INFERRED uncompressed VRM total for 50 ≈ 220–370 MB —
another reason to start with one character. Do not download all three format
zips for a first test.

### Fit vs owner bounds

- Realtime/optimised: **spec-compatible** — 9–14k tris, 2–3 materials, 1024px
  textures is genuinely game-weight, unlike VRoid/Seed-san below. Topology
  *quality* (edge flow at shoulder/hip/elbow, deformation in bow/walk) is
  **UNKNOWN until inspected in Blender/engine** — publisher tested import,
  not our hello/walk/bow deformation. Do not claim "game-ready proven".
- Facial + body rig: 67-bone humanoid + 17 expression blend shapes OBSERVED.
  Expression *names* UNKNOWN from fetched text (expect VRM 0.x preset style;
  verify in file). Spring-bone presence UNKNOWN for this pack.
- Bone-count discrepancy to verify on the actual file: 50-pack says 67 bones;
  a sibling cyberpunk pack page says "69-bone humanoid skeleton, with left and
  right eye bones". Do not assume eye bones exist in the 50-pack — count joints
  in the downloaded file.
- No animations = correct for UAI: hello/walk/bow must come from UAI/executive,
  not from a canned clip. Dance/sit remain abstain.
- Never blocky / likeness: anime-styled generic characters; style is not the
  flat/blocky failure mode, but **eye UNJUDGED** and likeness UNKNOWN by design.

---

## 2. Alternative A — VRoid samples (pixiv) — usable, licence traps

- Preset A–Z conditions: https://vroid.pixiv.help/hc/en-us/articles/4402394424089-VRoidPreset-A-Z
- Studio guidelines: https://vroid.com/en/studio/guidelines
- Third-party catalogue of old CC0 samples (not primary evidence):
  https://shapeweld.com/free-vrm-models/vroid-samples

### The trap: three different VRoid licence generations, easily confused

1. **Old β / mascot samples — CC0 (OBSERVED via secondary summaries of pixiv FAQ):**
   β AvatarSample_1–4 (Sendagaya Shibu, Vivi, Vita, Victoria Rubin),
   Sendagaya Shino, Sakurada Fumiriya, hair samples. Catalogue figures:
   11 models, 14,804–39,548 tris, 13.54–20.07 MB per file (third-party,
   verify per file). Retired from Studio in v0.14.0 (2021); CC0 export was
   disabled for new samples then. Sourcing the *exact* CC0 file + its FAQ
   evidence is fiddly; a same-named newer file is **not** CC0.
2. **VRoidPreset A–Z (current Studio samples) — NOT CC0 (OBSERVED, pixiv FAQ,
   updated 2024-12-26):** "The license to these sample models is not CC0."
   Anyone may use `.vroid`/VRM for-profit or not, no credit needed, edit
   texture/parameters, redistribute edited versions, even sell edited versions
   on BOOTH — **but prohibited:** redistributing the sample/VRM labelled as
   CC0; redistributing the `.vroid`/VRM (or its image data) for a fee;
   **developing a character-creation service using data in the sample model**;
   implying pixiv endorsement; etc. Conditions "may be subject to change".
3. **Studio base/preset content — NOT CC0 (OBSERVED, guidelines, edited
   2023-12-21):** "All content provided by pixiv, including the base models
   when creating a new avatar, is not CC0." Commercial sale/use of exported
   models is broadly allowed, **but** "You cannot create an application that
   can generate or output 3D models, avatars, or items consisting of deformed
   or combined meshes and textures that were created in VRoid Studio" without
   a separate pixiv licence (personal-only use excepted; pixiv may decline).

### Why this matters for UAI specifically

UAI's direction is a machine that constructs/animates characters. Building
that on VRoid meshes risks exactly the prohibited "character creation
service / generate-or-output application" clause. A baked VRoid character in
a game is fine; a UAI that generates characters *from VRoid data* is the trap.
Broadside CC0 has no such clause. Also VRoid files are heavier (hair-driven
tri counts, many materials/spring bones; export polygon/material/bone
reduction exists but is extra work) — worse realtime starting point.

Verdict: acceptable as a **comparison/reference rig** (richer expressions,
~56–57 shapes reported for Studio 2.14 exports by a third party — verify),
**not** as UAI's foundation character. If ever used, record which generation
the file is and keep the pixiv page copy with it; never label it CC0 unless
it is a verified old-β/mascot file.

---

## 3. Alternative B — Seed-san (VirtualCast, VRM 1.0 sample) — usable, not CC0

- Sample page (mirror of VRM spec samples):
  https://nanowater.github.io/vrm-specification-ko/en/samples/Seed-san/
- Source tree: https://github.com/vrm-c/vrm-specification/tree/master/samples/Seed-san
- Direct file (from search-result text):
  https://github.com/vrm-c/vrm-specification/raw/master/samples/Seed-san/vrm/Seed-san.vrm
- Licence text: https://vrm.dev/en/licenses/1.0/index.html
- Specs source: https://www.facecam.ai/blog/what-is-a-vrm-file

### Licence (OBSERVED)

- **VRM Public License 1.0, "Seed-san model by VirtualCast, Inc." — NOT CC0.**
  (At least one GitHub issue mislabels it "CC0, ~2MB" — that is wrong on both
  counts; do not rely on it.)
- Embedded terms reported consistently: avatar use by everyone; personal and
  corporate commercial use allowed; redistribution allowed; modification +
  redistribution allowed; **credit required** ("Seed-san model by
  VirtualCast, Inc.").
- VRM 1.0 trap in general: licence lives in file metadata; missing fields
  default to restrictive (onlyAuthor, personalNonProfit, credit required,
  no redistribution, modification prohibited). Always read the actual file's
  meta, never assume from the format.

### Specs (OBSERVED, third-party viewer measurement)

| Item | Value |
|---|---|
| Format | VRM 1.0 |
| Triangles | 45,058 |
| Meshes / materials | 21 meshes, 27 materials (another tool reports 5 skinned meshes — counting method differs; verify) |
| Textures | 35, up to 1024 × 1024 |
| Expressions | 18 presets (blink/blinkLeft/blinkRight, aa/ih/ou/ee/oh, happy/angry/sad/relaxed/surprised, lookUp/Down/Left/Right) |
| Spring bones | 19 joints |
| Bones | 128 reported by an optimiser tool (verify in file) |
| File size | 10,917,800 bytes (~10.4 MiB) reported |

Verdict: excellent **VRM 1.0 reference/test fixture** (standard expressions,
spring bones), but 45k tris / 27 materials is not optimised realtime topology
without decimation/atlas work, and credit + VRM Public License obligations
follow it forever. Worse foundation than Broadside CC0 for UAI; keep only as
a parser/expression reference if needed.

---

## 4. Comparison

| | Broadside 50 (CC0) | VRoid Preset A–Z / Studio | Seed-san |
|---|---|---|---|
| Licence | **CC0 1.0** | Not CC0; custom pixiv terms | VRM Public License 1.0 |
| Commercial | Yes | Yes (baked model) | Yes, incl. corporate |
| Credit | Not required | Not required | **Required** |
| Redistribute file | Yes | Edited yes; raw-for-fee / as-CC0 **no** | Yes |
| Character-creation service from its data | No restriction (CC0) | **Prohibited / separate licence** | No such clause reported; still licence-bound |
| Tris | **9,082–13,933** | ~15k–40k (old samples); hair-dependent | 45,058 |
| Bones | 67 humanoid | UNKNOWN per file; many spring bones | ~128 reported |
| Expressions | 17 blend shapes | Richer (~56–57 shapes reported, verify) | 18 presets |
| Materials | **2–3** | Many unless reduced | 27 |
| Formats | VRM 0.x + GLB + FBX | VRM (0.x/1.0 export) | VRM 1.0 |
| Animations | None | None (sample) | None |
| Size | 4.4–7.4 MB/VRM | 13.5–20 MB (old samples) | ~10.4 MiB |

## 5. Recommended next step (one character, capped)

1. Download **one** CC0 Broadside character (Route B single VRM, or Route A
   GLB zip if engine-first). Record: character name/number, source URL, date,
   file hash, README/CREDIT kept.
2. Verify in Blender/engine before any claim: joint count + names (eye bones?
   fingers?), expression names, spring bones, tris/materials as-imported,
   scale, deformation at shoulder/hip/elbow/neck.
3. Run hello / walk / bow from UAI executive only; dance/sit abstain.
   Owner eye judges never-blocky; likeness stays UNKNOWN (generic character).
4. Only if Broadside deformation/topology fails inspection, fall back to
   Seed-san as reference fixture — not VRoid as foundation (creation-service
   clause). Report the failure section, do not restart from zero.

## Unknowns / not verified

- itch zip file names/sizes and exact free-download button wording (download
  list not extracted; no file downloaded in this research).
- Broadside expression names, spring bones, finger/eye bones, topology quality.
- VRoid per-file tris/bones/expressions for Preset A–Z (only old-sample
  catalogue figures + third-party shape counts).
- Whether Broadside GLB preserves expression blend shapes as morph targets in
  the target engine (publisher tested Blender import only).
