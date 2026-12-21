# REVIEWER — EXECUTIVE FIX2 (Step 5, protocol v2) refutation

## Verdict: PARTIAL confirmed; strength downgraded; Step 6 NOT earned

Plain card: the report's PARTIAL is correct and cannot be upgraded —
two gated bars fail, each alone blocks PASS. Three framings are
downgraded: (1) "2 of 36 bars failed, all others PASS" overcounts —
one counted bar is explicitly non-gated, and several PASSes carry
no detail a reviewer can check; (2) independence is *consistent
with* A5/A6, not established by the artifacts; (3) connection
24/24 is verified at action level only — the required extra
fields are not recorded in the report. Choosing only; acting not
claimed; **owner eye UNJUDGED**, final for acting. Set burned; no
retune/rescore; next attempt = new protocol version + fresh seed.

Reviewed: `docs/EXECUTIVE_FIX2.md`, `docs/EXECUTIVE_FIX2_PROTOCOL.md`,
`docs/EXECUTIVE_FIX2_BUILDER.md`,
`examples/executive_fix2/{report.json,freeze_manifest.json}`.
Executive and verifier code were not read; artifact files were
hashed only.

## 1. Bars: recomputed, PARTIAL survives, count downgraded

Recomputed from `report.json`: families 38/37/40/39/40/37 = 231/240
(shortfalls match the 9 listed failures by family); every C1–C8
paired count sums to 240 and reconciles to 231 / control success;
invariance 240/240 both; hard violations 0; F4 winner 39/40
(bar ≥38), loser 40/40, C6 winner drop 39→14; de-escalation 28/31
(required ⌈31/2⌉=16, A3); certificate F4 shape exact (adjacent
24 = 6×4 pairs, user-vs-hard 6, equal 4, binding 40).

Failed, marginal but bars are bars (no pooling, no rounding):
- Abstain precision 198/209 = 0.9474 (bar ≥0.95; FP 11, ≤10
  allowed), recall 1.0. A4 reconciled: denominators 198/511 equal
  certificate scored counts; construction 185/528 separate.
- UNKNOWN ledger 62/63 (bar 100%).

Downgrade: gated bars are **33/35 PASS, 2 FAIL**, not "34/36" —
`S10_task_level_abstain_measured` is `gated:false` (A4) yet counted
as a PASS. Further, 3 gated PASSes (`S9_budget_compliance`,
`S10_termination`, `retry_cap_all_tasks`) have empty detail `{}`,
`F3_invalidation` detail omits the promised unaffected
hash-identical 40/40, and attainability (reference 240/240, slack)
and dev-overlap appear in `EXECUTIVE_FIX2.md` but not in
`report.json`. Those are scorer-asserted, not reviewer-verified;
detail-carrying gated bars are 30 PASS / 2 FAIL. K12 is not
triggered (no PASS claimed overall), but the PASS count as
printed is inflated.

## 2. Independence: order and hashes OBSERVED; non-visibility NOT established

OBSERVED: manifest has exactly the 18 canonical A5 labels in
order, no duplicates; all 18 artifact hashes re-verify against
current files; `prev_entry_hash` chain intact and every
`entry_hash` recomputes; timestamps non-decreasing; builder
code/capacity frozen 2026-12-20T08:18:45/47Z, verifier entries
08:19:53–55Z, seed commitment 08:19:59.601Z before sealed set
08:20:02.681Z, scoring report last; revealed seed sha256 =
commitment `c2c2c177…`; import audit shows no executive-package
imports; capacity doc (A7) names rules, tables, and adapter
wiring. K14/K16 are not triggered on available evidence.

Downgrade: this proves no-change-after-entry and freeze order,
not contemporaneous append or non-visibility. Entries were
appended in batches (protocol→dev60_keys within 0.35 s; nine
verifier entries within 1.8 s), roles are self-labelled strings,
and there is no external anchor (no git commit or third-party
timestamp) — a manifest reconstructed later with fabricated
timestamps would be indistinguishable from this one. "No entry
reconstructed; independence established" is therefore downgraded
to: **consistent with A5/A6; independence not independently
established**. The PARTIAL does not depend on upgrading this —
the two failed bars fail under any independence reading.

## 3. Connection: 24/24 at action level; field level scorer-asserted

OBSERVED: 24 cases, kind counts and input field sets exactly the
A1 table (14 kinds), every recorded `response_action` satisfies
A1 (incl. `owner_ruling` for warp/camera/physics, `schedule_only`
for bow), hash/identity values fresh per case; no undisclosed
field scored — K15 not triggered. Builder capacity disclosure
states the adapter's real components and its fixture bound
plainly, per A1/A7.

Downgrade: `report.json` records only `response_action`, not the
required extra fields (`route` identity across the visual pair,
`scope_parts`, `unchanged_hashes`, `widened_once`,
`tolerance_relaxed`, `online_generation`, `practise_only`,
`packet_source` echo, `silent_dictionary_merge`,
`ledger_entries`, `hashes_recorded`), so field-level compliance
cannot be reviewer-verified from the artifacts. Also 4 of 24
inputs are exact duplicates (inconsistent_history ×2, no_chunk
×3, practise ×2): 20 distinct cases. Claim stands as
scorer-asserted 24/24, reviewer-verified 24/24 actions over 20
distinct inputs — adapter behaviour against the disclosed
schema, not motion/engine quality (A1 bound).

## Bottom line

PARTIAL kept as-is: choosing improved (F4, de-escalation,
connection actions now pass), abstain precision and UNKNOWN
ledger still fail by one unit each. No Step 5 PASS, Step 6 not
earned, owner eye UNJUDGED. Any next attempt: new protocol
version, fresh seed, and — to earn the stronger claims — record
connection response fields and per-bar detail in the report,
count only gated bars, and anchor the manifest externally
(e.g. commit each freeze) so independence is established, not
merely consistent.
