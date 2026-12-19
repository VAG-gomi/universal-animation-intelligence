# Newborn UAI From Zero — Rattle Contract Design

Owner 2026-12-19: design everything by Rattle, the language
built by Anthropic; start again from zero. This document uses
Rattle's contract idea only. No toolchain downloaded or built;
that needs separate owner approval (see Resource bound).

## Short card

> She is a newborn. One core: PURPOSE.
> Every part signs a contract: requires = what it needs first,
> ensures = what it promises after.
> Proof checks code obeys its contract. It never proves acting.
> Owner eye still decides acting. First lesson: reach the mark.
> Swap goal, destination must swap — or purpose is decoration.

## Rattle: real vs cosmetic (files/docs read, not built)

Real:
- Rust-like systems language; functions carry `requires {P}`
  (every verified caller must prove P, no runtime check) and
  `ensures {Q}` (Q holds if function returns), written as
  propositions in AnTT, a dependent-type proof assistant.
- `#[total]` = no panic + terminates (no IO);
  `#[never_panics]`, no attribute (may panic/loop, no UB),
  `#[unconfined]` (any IO) are weaker levels.
- `x.old` / `x.new` / `x.now` state in contracts; ghost/spec
  definitions live in `specs/`, proofs in `proofs/`, code in
  `src/` — promise readable without reading implementation.
- Proof obligations over MIR, verified backend toward x86-64
  Linux executable; overflow/index/divide create obligations.

Cosmetic / bound headline ("proved down to the bytes"):
- Research preview, not maintained, not accepting
  contributions, not security audited, known holes in both
  Rattle and AnTT, possibly more; not for production.
- Source→MIR frontend trusted, no surface semantics yet:
  proof chain starts at MIR, not typed code.
- AnTT itself unverified; shipped `rattle` binary unverified.
- Proofs end at x86/Linux model; model↔hardware match tested,
  not proved. Verified program can still abort (stack/heap).
- Most stdlib proven safe, few functional contracts yet.
  `--unproved` builds guarantee nothing.

Resource bound: bootstrap 32 GiB memory, ~4–6 hours on
12 cores, x86-64 Linux + AVX2 only, ~10 GB disk, Bazel/rustup.
Our VM: 6 GiB — cannot bootstrap here. Using the contract
discipline in design/Python now costs nothing; adopting the
toolchain is a separate owner decision with that price named.

## What proof can and cannot do for UAI

Proven (if contracts written + AnTT checks, later):
- No component runs without its preconditions: e.g. warp
  cannot be called with out-of-range part or unlabelled chunk.
- Invariants hold every call: identity observer never gates
  (no write path), purpose packet frozen before generation
  (hash field immutable), abstain returned outside library,
  chunk start/end states match packet, no own-output training
  (training input type excludes generated frames).
- Termination/no-panic of chooser and renderer (`#[total]`
  where true); ledger append-only (`new = old ++ [entry]`).

Tested only, never proven:
- That purpose packet means dance/hello/bow to a human.
- Direction, timing, melt, likeness, acting, fear/trust as
  felt states. These are empirical + owner-eye claims.
- That recorded chunks exist reaching a target (library
  sparsity). Contract forces UNKNOWN/abstain, not success.
- Spec correctness itself: a proved program can faithfully
  implement a wrong purpose. Owner confirms packet meaning
  in plain English before generation — that is the spec gate.

Rule: contracts guard connections; experiments + owner eye
guard meaning. Confusing the two was races51–53 disease in
new clothes.

## Contract design from zero

Types (ghost state in specs/, never runtime cost):
`BodyState` (rig part positions, anatomy UNKNOWN),
`Purpose {word, start, target, avoid, lead/serving/forbidden,
timing, stop, wrongness, owner_test}` or `UNKNOWN`,
`Chunk {start, end, path, purpose_label, source_loop}`,
`Cost` (fear), `Reliability` (trust), `Ledger`.

```text
author_purpose(word, body) -> Purpose | UNKNOWN   #[total]
  requires { word_confirmed_by_owner }
  ensures  { result = UNKNOWN  OR
             result.target is a BodyState relation
             AND result.frozen_before_generation }

choose_chunk(purpose, library) -> Chunk | UNKNOWN #[total]
  requires { purpose != UNKNOWN }
  ensures  { result = UNKNOWN  OR
             result.start ~= purpose.start
             AND result.end serves purpose.target
             AND result.purpose_label = purpose.word }

warp(body, chunk) -> Frames
  requires { chunk within safe_warp_range body }
  ensures  { frames use only body.own_pixels
             AND identity_observer(frames) reported_not_gated }

reach_mark(start, target) -> EndState | UNKNOWN    #[total]
  requires { target inside reachable body space }
  ensures  { result = UNKNOWN OR
             dist(result, target) < dist(result, other_target) }

fear_cost(path, avoid) -> Cost                     #[total]
  ensures  { avoid intersects path -> cost high }
  // ablation contract: removing cost must change choice,
  // else component deleted (tested, not proved)

trust_weight(cue, history) -> Reliability          #[total]
  ensures  { result in [0,1] AND ledger.new = ledger.old ++ [cue] }

act(purpose) -> Frames | UNKNOWN
  requires { stage_gate passed for purpose.stage }
  ensures  { result = UNKNOWN OR owner_blind_test scheduled }
  // acting success is NOT in ensures: owner eye decides
```

Stage gates as contracts: stage n+1 functions `requires`
stage n pass record in ledger. Fear/trust functions do not
exist before purpose stage passes — compiler-enforced order,
not convention. That is Rattle's real gift to this project:
our laws (identity never gate, frozen packet, abstain,
no own-output training, stage order) become uncallable
violations instead of doc promises Muse can forget.

## First lesson: reach the mark

One part, same start, two targets. Packet frozen/hashed,
owner confirms meaning. Controls shuffled/no-goal/copy;
dance/jump abstain probes. Pass: correct target ≥75–80%,
endpoint error <50% of copy, shuffled ≈50%, melt/identity
in bound, owner blind goal-ID above chance, both abstains.
Contract proves chooser/warp obeyed packet; test proves
packet caused destination. Swap goal → destination swaps,
or purpose decoration, stop, add nothing.

## Bounds

Step3 unseen FAIL stands; likeness/anatomy UNKNOWN; Q1–Q4
unanswered; library sparse (5 loops). Rattle toolchain
adoption, acting-data download, capture: each separate
owner approval. Design-from-zero ≠ delete history: old
races archived as falsifiers, servants kept per
NEWBORN_UAI_DESIGN.md.
