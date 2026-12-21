# SEARCHER — "full Blender in Rust, small enough for agents"

Date checked: 2026-12-20 (GitHub API via `gh`, plus web search).
Method: metadata only. No repo was cloned, built, installed, or run.
Owner claim (2026-12-20): "go GitHub there is repo full blender in rust small for agents".

## Verdict — exact claim

**FOUND as a claim, NOT FOUND as a true full Blender.**

The repo behind the owner's description is almost certainly **Sculta**
(originally named **Forma**):

- https://github.com/wrong-nebula/sculta

Evidence: created 2026-12-02; the launch post the same day said
"I rewrote Blender to 1.1mb in Rust (800x smaller) 77x faster, 100x lighter
(ram), saves up to 15.5x tokens. Made by agents, for agents. Open source,
skill.md included!" (quoted in secondary coverage, URLs in Sources).
Renamed Forma → Sculta around 2026-12-07; the old name redirects.

But "full Blender" is exaggerated — including by the project's own current
description: "A 1.2 MB pure-Rust 3D modeling engine for AI agents, an
independent alternative to headless Blender: B-rep modeling, CLI, and MCP
server". It covers one slice of Blender (scripted parametric mesh modelling,
booleans, preview render, export). Independent coverage checked 2026-12-14/16
agrees: no sculpting, no Cycles/EEVEE rendering, no rigging, no animation,
no `.blend` reading, no `bpy` Python API. Rigging/animation/rendering are
separate companion repos by the same author (BoneDry, Jolteon, Hullyeah).

Two other distinct things also match parts of the words, and must not be
confused with Sculta:

1. **Baku** — real, full Blender 5.3, headless, for agents, Rust CLI/MCP —
   but it *links/wraps Blender itself*, it is not a Rust rewrite and it is
   not small (Linux release archive 342,579,648 bytes ≈ 343 MB).
2. **BlenderCraft** — literally described "Blender, rewritten in Rust", same
   `.blend` files and Python API as the goal, based on Blender 5.3.1 — but
   "early days": it only reads `.blend` files (2.80–5.3) and draws their
   meshes in solid view. Created 2026-12-17, 5 stars. Not agent-first, not
   usable as a Blender replacement today.

## Ranked candidates

Ranking criterion: usefulness for UAI (model → rig/armature → animate →
render, driven by an agent, small, buildable/runnable in this Linux VM),
not star count alone.

### 1. wrong-nebula/sculta — the exact claim; modelling slice only
- URL: https://github.com/wrong-nebula/sculta
- Licence: GPL-3.0 (GitHub API); README: GPL-3.0-or-later. Note: secondary
  coverage says it launched MIT, changed to GPL-3.0 within hours, and a
  relicence issue to MIT OR Apache-2.0 was later opened — current state is GPL.
- Repo size (GitHub API `size`): 31,160 KB. Stars: 33,660. Forks: 2,573.
  Open issues: 306. Created: 2026-12-02T18:09:07Z.
- Last commit: `bdf85539a2b4`, 2026-12-14T15:12:09Z,
  "Document issues-only contributions and remove pull request instructions".
  Latest release v0.4.7, 2026-12-14; Linux x86_64 musl archive
  `sculta-linux-x86_64-musl.tar.gz` = 3,865,786 bytes.
- Language: Rust 3,675,482 bytes (≈82k lines at a rough 45 bytes/line —
  ESTIMATE, not counted), plus Python 1,215,284 / TypeScript / JavaScript
  (benchmarks, npm/WASM packaging).
- Features: 3D modelling YES (polyhedral/B-rep-style, primitives, booleans/
  CSG, bevel, shell, subdivision, loft, sweep, patterns, semantic
  edge/face selectors, watertight/manifold checks, transactional snapshots);
  mesh editing YES (parametric pipe language `Sculta-Pipe`, not GUI vertex
  editing); rendering PARTIAL (built-in zero-GPU studio preview PNG + SVG
  blueprint, not Cycles/EEVEE/PBR); rigging/armature NO; animation NO;
  sculpting NO; `.blend` read NO (export only by calling a locally installed
  Blender, per secondary coverage); export GLB/STL/3MF/STEP(faceted)/OBJ.
- Agent-friendliness: HIGH by design — CLI, MCP server (4 tools:
  eval/inspect/tx/export per coverage), WASM/npm package, SKILL.md /
  AGENTS.md / llms.txt, compact text observations, GBNF constrained decoding.
- Buildability here: GOOD in principle. x86_64 Linux prebuilt musl archive
  exists; npm/WASM route needs only Node (present in VM). `cargo`/`rustc`
  are NOT currently installed in this VM, so a source build first needs a
  Rust toolchain install (not done in this search). Small workspace; no GPU
  needed. Claimed ~1.7 MB native binary is disputed by reviewers who
  measured ~3.4–4.1 MB — still tiny either way.
- Risk: 18 days old, headline benchmarks are the author's own, token/size
  claims were challenged in its own issue tracker, GPL licence matters if
  code is ever embedded/copied into UAI (using it as an external tool is a
  different question — needs an owner ruling, not assumed here).

### 2. The same author's companion stack — together, the closest thing to "small Blender for agents"
Sculta (model) + Hullyeah (clean) + BoneDry (rig/animate) + Jolteon (render).
Each is a separate small pure-Rust headless CLI/MCP/WASM engine; together
they cover the pipeline Sculta alone does not. This is the most relevant
finding for UAI's rig/animation need — especially BoneDry.

#### 2a. wrong-nebula/bonedry — rigging & animation
- URL: https://github.com/wrong-nebula/bonedry
- Licence: MIT. Repo size: 16,758 KB. Stars: 186. Forks: 29.
  Created: 2026-12-04T20:06:18Z.
- Last commit: `d9e347466d24`, 2026-12-14T15:12:49Z. Release v0.2.0
  2026-12-10; Linux x86_64 archive 1,235,257 bytes.
- Language: Rust 2,295,992 bytes (≈51k lines, rough estimate).
- Features (README claims, NOT verified by us): headless 3D+2D rigging,
  kinematics/IK, skinning, XPBD cloth & hair, procedural animation,
  ragdoll, facial animation, glTF/GLB export, zero-GPU contact-sheet render.
  Modelling NO (takes existing models); full rendering NO.
- Agent-friendliness: HIGH — CLI, 4-tool MCP, WASM/npm, declarative
  `BoneDry-Pipe`, stdin/stdout GLB streaming, `--json`.
- Buildability: GOOD in principle (prebuilt Linux x86_64; npm/WASM; cargo
  build needs toolchain install). MIT licence is the friendliest here.

#### 2b. wrong-nebula/jolteon — rendering
- URL: https://github.com/wrong-nebula/jolteon
- Licence: MIT. Repo size: 15,771 KB. Stars: 285. Forks: 32.
  Created: 2026-12-04T09:38:19Z.
- Last commit: `211fdc43be42`, 2026-12-10T16:38:55Z. No release assets
  returned by the API in this check.
- Language: Rust 1,508,446 bytes (≈34k lines, rough estimate), plus
  Python/Metal/JS.
- Features (README claims): pure-Rust zero-dependency headless renderer,
  CPU path tracing + real-time tiers, optional Metal/Vulkan GPU, reads
  `.blend`/glTF/OBJ/STL, EXR/Cryptomatte export. Modelling/rigging NO.
- Agent-friendliness: HIGH — CLI, MCP, SKILL.md, scene language, render
  self-check/oracle claims.
- Buildability: GOOD in principle for CPU tier (cargo toolchain needed);
  GPU tier irrelevant in this VM.

#### 2c. wrong-nebula/hullyeah — mesh conditioning
- URL: https://github.com/wrong-nebula/hullyeah
- Licence: GitHub API says NOASSERTION, but its LICENSE file says
  dual-licensed MIT or Apache-2.0. Repo size: 6,564 KB. Stars: 122.
  Forks: 17. Created: 2026-12-03T17:25:32Z.
- Last commit: `da43dee73d5c`, 2026-12-09T06:39:12Z. Release v0.4.0
  2026-12-04; Linux x86_64 archive 1,351,558 bytes.
- Language: Rust 1,092,634 bytes (≈24k lines, rough estimate).
- Features (README claims): mesh repair/conditioning, QEM decimation,
  UV atlas, LOD, convex collision hulls, glTF/USDZ/MJCF/URDF export.
  Modelling/rigging/animation/rendering NO (conditioning only).
- Agent-friendliness: HIGH — CLI, MCP, npm/WASM, stdin/stdout streaming.

### 3. anomalyco/baku — full Blender capability, headless for agents, NOT small, NOT a rewrite
- URL: https://github.com/anomalyco/baku
- Licence: GPL-3.0-or-later (LICENSE file: "Baku links directly against
  Blender 5.3 in-process via libbaku.so… entire Baku codebase is licensed
  under GPL-3.0-or-later"). GitHub API licence field: NOASSERTION.
- Repo size: 22,262 KB. Stars: 1,242. Forks: 68. Open issues: 26.
  Created: 2026-12-08T14:52:28Z. Default branch: `dev`.
- Last commit: `cfa0a35d80a2`, 2026-12-20T04:51:30Z (actively developed).
  Release v0.7.5 2026-12-18; Linux x64 archive
  `baku-0.7.5-linux-x64.tar.zst` = 342,579,648 bytes (≈343 MB compressed).
- Language: Rust 25,191,482 bytes (≈560k lines rough estimate — may include
  generated/binding code; not counted), plus JavaScript/WGSL/C++.
- Features: because it is Blender 5.3 inside, in principle modelling,
  mesh editing, rigging/armature, animation, and rendering (EEVEE/Workbench/
  Cycles lanes) are all reachable — through a confined JavaScript dialect
  (Psychoscript) mapping the `bpy` API instead of Python, with snapshots/
  rollback. Exact API coverage is UNKNOWN from metadata alone.
- Agent-friendliness: HIGH — warm headless daemon, `ba` CLI, MCP server,
  agent skill, self-describing guide.
- Buildability here: use prebuilt only, if ever. Source build links Blender
  and is very likely heavy for a 6 GiB VM (UNKNOWN, not attempted); the
  prebuilt is ~343 MB compressed and Blender-class RAM at runtime. This is
  "Blender, agent-shaped", the opposite of the small-binary claim.
- Risk: 12 days old, GPL, large download, runtime weight in this VM unknown.

### 4. bearcraft-studios/blendercraft — literal Rust rewrite, too early to use
- URL: https://github.com/bearcraft-studios/blendercraft
- Description: "Blender, rewritten in Rust". README: "BlenderCraft is
  Blender rewritten in Rust: the free and open source 3D creation suite,
  with the same behaviour, the same .blend files and the same Python API
  for add-ons. Based on Blender 5.3.1." Status: "Early days: it reads
  .blend files from Blender 2.80 to 5.3 and draws their meshes in the
  solid view." Commands: `view`, `info`, `render --out view.png`, `bench`.
- Licence: GPL-3.0 (README: GPL Version 3 or later). Repo size: 12,371 KB.
  Stars: 5. Forks: 0. Created: 2026-12-17T14:25:59Z.
- Last commit: `ef50eefcdbef`, 2026-12-20T06:21:36Z,
  "perf(blenkernel): time a file's poses and a deformed mesh per frame,
  after checking them against the original's" — so pose/deformed-mesh
  evaluation is being worked on, but no modelling/rigging/animation
  editing is claimed in the README.
- Language: Rust 10,906,601 bytes (≈242k lines, rough estimate).
- Features today: `.blend` reading + solid-view mesh drawing + a render
  command of unknown fidelity. Modelling/rigging/animation editing:
  NOT ESTABLISHED / not claimed. Agent-friendliness: LOW (no MCP/CLI-agent
  surface claimed; GUI view command).
- Buildability: UNKNOWN, likely heavy — a ~242k-line-estimate Rust
  workspace `cargo run --release` in a 6 GiB VM with no Rust toolchain
  installed; not attempted.

### 5. igun997/rblender — real Blender on a remote machine (not Rust, not a rewrite)
- URL: https://github.com/igun997/rblender
- Licence: MIT. Repo size: 44,507 KB. Stars: 1. Created: 2026-11-14.
  Last commit: `ca65a2c26f92`, 2026-11-25T12:20:10Z.
- Language: Python main (297,150 bytes), Rust only 32,660 bytes.
- Features: installs/runs real Blender 4.5 LTS headless on a remote sandbox
  (instabox/Daytona/SSH) and runs `bpy` scripts — so full modelling/
  rigging/animation/rendering, but remote, account/login-dependent, and
  nothing to do with a small Rust binary. Listed only to close the search.

## Feature matrix (README/API claims; ✓ = claimed, ~ = partial, ✗ = no/not claimed, ? = unknown)

| Repo | Modelling | Mesh edit | Rig/armature | Animation | Rendering | .blend | CLI/MCP agent | Small |
|---|---|---|---|---|---|---|---|---|
| sculta | ✓ parametric | ✓ pipe DSL | ✗ | ✗ | ~ preview PNG | ✗ read | ✓✓ | ✓ ~MB |
| bonedry | ✗ | ~ skin/cloth | ✓ | ✓ procedural | ~ contact sheet | ? | ✓✓ | ✓ ~MB |
| jolteon | ✗ | ✗ | ✗ | ~ turntable | ✓ CPU path trace | ✓ read (claim) | ✓✓ | ✓ ~MB |
| hullyeah | ✗ | ✓ conditioning | ✗ | ✗ | ✗ | ? | ✓✓ | ✓ ~MB |
| baku | ✓ via Blender | ✓ via Blender | ✓ via Blender | ✓ via Blender | ✓ via Blender | ✓ | ✓✓ | ✗ ~343 MB |
| blendercraft | ✗ today | ✗ today | ? poses timed | ? | ~ unknown | ✓ read/draw | ✗ | ? |
| rblender | ✓ remote Blender | ✓ | ✓ | ✓ | ✓ | ✓ | ~ skill | ✗ remote |

## Buildability in this VM (observed 2026-12-20)
- Arch x86_64 Linux; Node/npx present; `cargo`/`rustc` NOT installed;
  ~108 GB disk free. Task states 6 GiB RAM class.
- Sculta/BoneDry/Jolteon/Hullyeah: prebuilt Linux x86_64 archives and/or
  npm/WASM exist, so no build is required to try them; a cargo release
  build of each small workspace should fit 6 GiB once a toolchain exists
  (INFERRED from size/zero-dep claims, not tested).
- Baku: prebuilt exists but is ~343 MB compressed and Blender-weight at
  runtime; source build not advisable here (UNKNOWN, not attempted).
- BlenderCraft: source-only, large Rust workspace; build cost UNKNOWN.

## What this means for UAI (recommendation, not a ruling)
- If the owner meant the viral repo: it is Sculta, and the honest scope is
  agent-driven parametric modelling only. It does not rig or animate an
  avatar by itself.
- For UAI's actual gap (rig/armature + animation on a model, agent-driven,
  small): **BoneDry (MIT)** is the single most relevant candidate, with
  Sculta/Hullyeah/Jolteon as its sibling pipeline. All claims are README
  claims from repos ≤18 days old and are UNVERIFIED by us — a bounded
  hands-on test (prebuilt binary, one known model, owner's eye) would be
  the next step, only on owner order.
- If full real Blender semantics are required headless: Baku is that, at
  Blender size/weight and GPL. BlenderCraft is a watch-list item only.
- Licence caution: Sculta/Baku/BlenderCraft are GPL-3.0(-or-later);
  BoneDry/Jolteon MIT; Hullyeah MIT OR Apache-2.0. Copying/embedding GPL
  code into UAI would need an explicit owner ruling; running a tool
  externally is a separate question.

## Sources (URLs copied exactly from tool results)
- https://github.com/wrong-nebula/sculta
- https://github.com/wrong-nebula/bonedry
- https://github.com/wrong-nebula/jolteon
- https://github.com/wrong-nebula/hullyeah
- https://github.com/anomalyco/baku
- https://github.com/bearcraft-studios/blendercraft
- https://github.com/igun997/rblender
- https://stringers.io/en/github/gh_wrong-nebula__sculta.html
- https://launchkudos.com/news/sculta-rust-headless-blender-alternative-ai-agents
- https://dev.to/ididmyown/baku-a-headless-blender-that-ai-agents-drive-through-mcp-4f2k
- https://blog.jorgeturbica.dev/en/repo-of-the-day-forma-a-1-7-mb-headless-blender-in-rust-built-for-ai-agents

Metadata (size/stars/licence/languages/last commit/releases) from the
GitHub API via `gh` on 2026-12-20; feature claims from each repo's README
via the GitHub API the same day. LOC figures are rough estimates from
language byte counts (bytes ÷ 45), labelled as such, not counted lines.
Nothing was cloned, downloaded, installed, or executed.
