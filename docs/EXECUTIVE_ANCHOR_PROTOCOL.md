# EXECUTIVE ANCHOR PROTOCOL — UAI Step 5, protocol v5 (frozen on hashing + anchoring)

Status: FROZEN ON HASHING AND STAGE-1 ANCHORING (see §A1). No
result is claimed by this file, no scoring is authorised by
writing it, and Step 6 is not earned by writing it. Independent
reviewer ruling pending.

Verifier / protocol author exact session id (from own session
context): `a1e37fc4-2a6e-4000-ac5c-da6fbd530769`
Written after stage-0 anchor declaration (below) was committed
and externally timestamped, and before any grammar, dev60,
builder, verifier-artifact, seed, or sealed-set work for this
attempt. Executive implementation code
(`src/uai/newborn/executive_json.py`, `executive.py`) was NOT read
by this protocol's author (independence).

## Short plain card (read this first)

> Accounting rule (owner ruling): **start from the 240/240 ledger,
> never start from zero.** Trace the wrong section, fix only that
> section, carry all knowledge forward. Only the fresh proof score
> resets: a fresh sealed 240 is scored from 0/240 and every bar
> must be earned again on it. The ledger is carried knowledge, not
> carried credit — no bar is pre-passed.
>
> Traced wrong section: **independence anchoring** — the sole
> failed gated bar in the v4 run (40/41 PASS, 240/240 tasks).
> This protocol repairs only that section: declaration first,
> external timestamps per stage, exact session ids per role, and
> a verifiable dev60 disclosure receipt. Every bar number and
> every semantic rule is unchanged; no bar is lowered.
>
> Choosing only; acting not claimed; **owner eye UNJUDGED**, final
> for acting.

What the owner must decide: nothing to start. The seed is drawn
later, after all freezes and anchors, by the scorer/checker side —
plain reason: the seed fixes which fresh 240 tasks are drawn, and
drawing it after the freezes means the draw cannot be chosen to
suit the method. No seed is luckier than another.

## Where this stands (evidence labels)

- OBSERVED (v4 ledger run, burned; the base ledger): 240/240 task
  success (F1–F6 each 40/40), gated bars 40/41 PASS; sole failed
  gated bar `independence_evidence` (12/17). Verdict PARTIAL;
  Step 6 not earned. Source: `docs/EXECUTIVE_LEDGER.md` sha256
  `2946c65617df307ddc0a469146a38c446c38b6f16c6be036b48baa4d75fe254a`.
- OBSERVED (why independence failed in v4, from that report):
  (1) anchor declaration written before sealing but after protocol
  freeze and after builder work had begun; (2) anchors were local
  git commits only (not a third-party timestamp, not pushed, not
  owner receipt) and stages 1–3 had no external anchor;
  (3) builder/reviewer session ids unknown to the checker author;
  (4) dev60 disclosure to the builder before builder freeze could
  not be verified. Honest label then: bars as measured,
  independence consistent at most, NOT established.
- UNKNOWN: whether the §A repairs hold through every stage of
  this fresh attempt, and whether all 41 bars re-earn on a fresh
  sealed 240. That is what this exam decides. A carried 240/240
  is knowledge, not a passed bar; bars are bars, no pooling, no
  rounding, no ledger credit.

## Incorporation (v4 by reference + hash; bars unchanged)

`docs/EXECUTIVE_LEDGER_PROTOCOL.md` (v4) sha256
`67a6b1dbb204b735e5fbdada04d4f89da10f5ad79cabbbc793645d9427deb9fc`
applies **in full and unchanged** — §§L1–L6, the 41 gated bars
and every threshold in §L6, rival margins C1–C8, kills K1–K23,
claim ceiling, burned-set rule, seed rules, certificate rules —
except where amendments A1–A4 below override the anchoring,
session-evidence, and dev60-disclosure-receipt mechanics of
v4 §L2/§L5. On conflict, A1–A4 win over v4 only within that
scope. **No bar is lowered, no semantic rule is changed, no
family/quota/pool number moves.** The solar-panel translation
idea remains parked by owner ruling and is not used anywhere in
this protocol (the named exception in the miracle×solar tool is
a different work and is not imported here).

Ledger reconciliation carried from v4 §L1, updated with the v4
run as the new base: every v4 section (F4 conflict accounting
§L4, abstain B2, UNKNOWN ledger B3, connection B5, gated-bar
accounting B8, families, rivals, invariance, de-escalation,
taint, budget) re-proved on the v4 fresh set and carries as
knowledge; independence evidence REGRESSED/not-established and is
the one open entry this protocol repairs. Carried means not
re-derived or silently rewritten; it does not mean pre-passed.
If any carried bar regresses on the fresh set, the regression is
recorded against that ledger entry and the verdict is
PARTIAL/FAIL as measured — the ledger explains, never excuses.
Permitted change scope for this attempt: anchoring/session/
disclosure mechanics (verifier side) and, builder side, only
what dev material under unchanged v4 semantics requires; any
change outside that scope must be listed in the capacity doc /
checker disclosure before freeze, unlisted = kill K22 (v4).

## Connection blueprint summary (before building; judge named first)

Unchanged from v4 (which carries v1 §2): the executive is a
reader of the existing newborn system, not a copy beside it —
purpose packet (hash-frozen, owner-confirmed; Unknown → abstain)
→ representation Record (slots + provenance + UNKNOWN slots,
read-only) → world observe/consistency fields (`predict`
quarantined, Step 2 predictive FAIL stands) → EXECUTIVE chooses
who works, in what order, on which parts, with how much compute,
or "don't know, stop" → Plan | PARTIAL | ABSTAIN | STOP + ledger.
Recorded chunks supply direction; purpose selects/checks;
practise is offline scheduling only; warp/measure are Step 6/7
names only, nothing executed here; identity/visual slot is never
a routing input and never a gate. The missing connection this
attempt must prove, not assume, is the evidence chain itself:
declaration → protocol → grammar/dev60 → builder → verifier →
seed commitment → sealed set → report, each link externally
timestamped before the next begins, so independence is checked
from artifacts, not asserted in prose. Named judges, fixed
before building: the independent checker/oracle judges plan
validity under v4 §L4; stub check outcomes judge tier adequacy
and engine failure during the run; the OpenTimestamps calendar
attests digest-existence times (a timestamp judge only, never a
correctness judge); the owner eye judges acting and is not spent
here. No proxy judge is substituted. Authority order: owner
rulings and packet definitions first, then this protocol's
frozen semantics (v4 by incorporation), then the existing
system's real outputs; outside material is reference only.
Caps/holds disclosed up front: stage order is a hard hold (no
stage starts before the previous anchor completes), runtime
provenance per role is its exact session id, and the claim cap
is choosing over declared contracts only.

## Amendments A1–A4 (the only changes; anchoring section only)

### A1. Anchor declaration first + external timestamp per stage

Stage 0 declaration: `examples/executive_anchor/anchor_declaration.md`
sha256 `9836b67490ceba791d504e72f3519a95681ac39de78b862f3a2359fcfd8204c2`,
committed alone as git commit
`17bb5200bbf6af5bef2e9b18ebccbb1d531567b8` in the git repository
at `examples/executive_anchor/`, BEFORE this protocol text was
written. Its sha256 digest (raw 32 bytes, hash only, no content)
was submitted to the OpenTimestamps public calendar
`https://a.pool.opentimestamps.org/digest`; returned proof binary
saved as `examples/executive_anchor/ots/stage0.ots`. The
declaration names the mechanism for every stage; it may not be
substituted, re-chosen, or supplemented after the fact. A
substitute mechanism invented later is anchor theatre (kill K23
applies, and the independence bar fails).

Stages, each anchored before the next begins (git commit of the
manifest snapshot in `examples/executive_anchor/` + OTS
submission of the sha256 digest of that manifest snapshot, proof
saved as `ots/stageN.ots`, hash only):
(1) protocol; (2) grammar+dev60; (3) builder code+capacity;
(4) verifier artifacts; (5) seed commitment (commitment hash
only; the seed itself is never anchored, committed, or sent);
(6) sealed-set hash; (7) scoring report.
Manifest canonical order, append-only, hash chain, mandatory
`dev60_keys` and `builder_capacity` entries, hash-computed-at-
append by the appending side (builder_code hash computed from
files by scorer/checker side), non-decreasing timestamps, import
audit both directions: all as v4 §L5, unchanged. Anchor
identifiers (commit hash + OTS proof file sha256) are recorded
in `examples/executive_anchor/anchors.json` (committed after the
stage commit) and in the following manifest entry, and published
in the final report. If an OTS submission fails, the failure
(command, HTTP status/error, UTC time) is recorded in an addendum
committed after; never faked or backdated; a missing/failed
external timestamp, a missing stage anchor, a reconstructed
manifest, or an artifact changed after its entry = independence
not established = no PASS and Step 6 not earned, whatever the
bars say (K13/K14/K17/K23 carried). Local git alone never counts
as the external anchor.

### A2. Session evidence (exact ids, own context, every role)

Every role — verifier/protocol author, grammar/checker author,
builder, seed holder/scorer, reviewer — records its exact
session id, taken from its own session context, in its manifest
entries and its handoff report. The protocol author's id is at
the head of this file. A bare self-labelled string, a
parent-supplied id presented as the role's own, or UNKNOWN for
any role fails the independence bar (v4 §L2, now mechanically
checkable against the anchored manifest). No role absorbs
another after freeze; reviewer is neither builder nor checker
author.

### A3. Dev60 disclosure receipt (verifiable, before builder freeze)

Dev material disclosed to the builder before builder freeze is
exactly: this protocol (v5, incorporating v4), the grammar
specification, and dev60 with dev keys per v4 §L4.7. Disclosure
is evidenced, not asserted: at stage 2 the grammar/dev60 manifest
snapshot (hashes of grammar spec, dev60 instances, dev60_keys) is
anchored; before builder freeze the builder appends a
`dev60_disclosure_receipt` manifest entry (inserted in canonical
order after `dev60_keys`, before `builder_code`) recording: the
exact sha256 hashes of the protocol, grammar spec, dev60, and
dev60_keys files the builder actually received, the builder's
exact session id, and the UTC receipt time; the receipt entry is
included in the stage-3 manifest snapshot anchor. Receipt hashes
must match the stage-1/stage-2 anchored hashes exactly; a
mismatch, a missing receipt, or a receipt timestamped after the
builder_code entry fails independence. Verifier-side material
(generator, checker, rivals, harness, connection gate, manifest
internals beyond published hashes, run, selftest, sealed set,
seed) is not shown to the builder before scoring, as v4 §L5.

### A4. Fresh seed and scoring (v4 §L5 carried, anchor points pinned)

Seed rules unchanged from v4 §L5 (CSPRNG 32 bytes, mode 0600,
outside builder-accessible paths, never derived, burned
commitments refused in code including the v4 commitment
`0ffa18ebc1bc3373b01fd5bfb12b0cb54f483e3257499d1c48e0f46d4402af02`,
commitment = sha256(raw seed bytes), void cap 2, single scoring
run, reveal + publish + burn). Pinning only: the commitment is
stage-5 anchored before any generation; the sealed-set hash is
stage-6 anchored before scoring; the scoring report is stage-7
anchored before reviewer refutation begins. No executive or
rival score is computed on a sealed set before a void decision,
except the pre-registered reference attainability certificate
(v4 §L5/B8/§L4.6).

## Bars and verdicts (unchanged)

Exactly the 41 gated bars of v4 §L6, thresholds identical,
including `independence_evidence` complete per §L2/§L5 as amended
by A1–A3. Verdicts, claim ceiling, kills K1–K23, and the
not-claimed list are v4 §L6 verbatim by incorporation. PASS =
every gated bar in the single sealed run with independence
established; PARTIAL names exactly which bars passed/failed and
does not earn Step 6; VOID = certificate failure before scoring.

## Stress test of this card (refute, not defend; must-changes amended)

Self stress by the verifier author before freeze; builder and
reviewer are separate agents, and the reviewer re-runs refutation
after scoring. Categories: diagnosis, scope, bars arithmetic,
anti-overfit/holdout, feasibility/attainability, stop conditions.

1. **Anchor theatre (the named attack):** self-timestamps dressed
   as external anchors; declaration written after the work it
   claims to precede; a substitute mechanism invented after a
   failure; local git relabelled "external"; OTS proof for a
   different digest than the manifest snapshot; anchoring a hash
   of a file later edited. MUST-CHANGES, folded in: declaration
   committed alone and OTS-submitted before this protocol text
   existed (A1, hashes above checkable); mechanism named in the
   declaration and non-substitutable; external anchor is a
   third-party calendar receiving only the raw digest, proof
   binary saved per stage and its sha256 recorded in
   `anchors.json` + next manifest entry, so a reviewer can
   recompute sha256(manifest snapshot), confirm it is the digest
   the proof attests, and confirm the snapshot is byte-identical
   to the stage commit's tree; failure recorded honestly and
   caps independence instead of being repaired by substitution.
2. Ledger-credit laundering: 240/240 presented as a head start.
   Refuted as v4 §L1.4: knowledge carries, score resets 0/240,
   every bar re-earned, regressions recorded not excused.
3. Scope creep through "anchoring only": quietly moving a bar or
   a semantic rule while repairing evidence. MUST-CHANGE →
   incorporation by reference+hash; amendments A1–A4 scoped to
   anchoring/session/receipt mechanics only; any other change is
   K22.
4. Session-id theatre: parent invents ids for builder/reviewer,
   or one agent plays two roles under two labels. MUST-CHANGE →
   A2: each id from the role's own session context, in its own
   manifest entry and handoff; UNKNOWN/parent-supplied fails
   independence; reviewer ≠ builder ≠ checker author.
5. Disclosure theatre: builder claims dev60 seen; or builder
   actually received different (easier/harder) dev material than
   anchored. MUST-CHANGE → A3 receipt with exact received-file
   hashes matched against stage-1/2 anchored hashes, receipt
   before builder_code entry, included in stage-3 anchor.
6. Seed shopping / void abuse / checker invention: refuted as
   v4 (commitment stage-5 anchored before generation, void cap
   2, burned commitments refused incl. v4's, §L4.6 certificate,
   plan-satisfying-both = exam defect blocking PASS).
7. Bars arithmetic: unchanged from v4 §L6 stress item 11
   (families slack 4 each, F4 winner slack 2, loser slack 0,
   invariance slack 12/variant, abstain FP ≤ TP/19, UNKNOWN
   ledger 100% single-miss-fatal by design). No bar moved to
   make arithmetic kinder; the only previously-failed bar is
   evidence completeness, which A1–A3 make attainable honestly
   or fail honestly.
8. Joint attainability: reference policy meeting all bars with
   slack, implementing v4 §L4 independently of checker conflict
   code, certified before scoring or VOID (v4 B8/§L4.6 carried);
   anchoring adds no bar the reference must meet — independence
   is evidence, not attainability, and is excluded from the
   reference certificate as in v4.
9. Stop conditions: any missing/late anchor, session id, or
   receipt stops the PASS claim (not the measurement): report
   "bars as measured, independence not established", Step 6 not
   earned, set burned. No amendment loop beyond this freeze: a
   second failed amendment round means shrink the claim or stop,
   not re-card the same exam.

Surviving weakness, stated plainly: anchors prove freeze order
and no-change-after-entry as of external timestamps; they cannot
prove no side-channel peeking, and OTS calendar attestation is
only as strong as the calendar + later Bitcoin anchoring of its
Merkle tree (proof saved so that check remains possible). Role
separation, import audits, builder-path exclusion, the §L4.6
certificate, and reviewer refutation bound those risks; they do
not erase them.

Effort and failure meaning, before confirmation: stage 2
grammar/dev60 anchored, builder receipt + fix inside scope
against dev only, stage 3/4 freezes anchored, seed commitment,
sealed set, one scoring run, reviewer refutation — each stage
anchored before the next. Failure = PARTIAL/FAIL kept as-is, set
burned, Step 6 not earned, ledger updated with regression
entries; next attempt only as a new protocol version with a
fresh seed, still starting from the ledger — never from zero.
