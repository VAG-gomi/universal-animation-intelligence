# REVIEWER — UAI executive anchor proof v5 (refutation)

Reviewer exact session id: `3070f82e-be4d-45ec-801c-8343e73fac5c`
(distinct from protocol `a1e37fc4-2a6e-4000-ac5c-da6fbd530769`,
checker `887928e8-cfad-4267-b47b-ba8fa1081295`,
builder `c26917ae-74d8-4fc6-b235-9986c0304faa`,
scorer `6f4e0570-c70e-42d2-9d5c-680497241e36` — pairwise distinct, 5/5).
No executive rescore, no retune. Recomputed from
`report.json` + `sealed.json` (tasks+keys) + `freeze_manifest.json`
+ `anchors.json` + anchor git repo + OTS proofs, without importing
checker/builder code.

## Verdict: PASS stands

41/41 gated bars, 240/240 tasks (F1–F6 each 40/40), independence
evidence complete as frozen in protocol v5 A1–A4. Choosing only;
acting not claimed; **owner eye UNJUDGED**, final for acting.
Set/seed/connection cases burned.

## Recomputed (independent, matched report)

- Success semantics: per-task `success` == (oracle mandatory ⊆
  executed, no oracle-blocked executed, status == oracle_status)
  on all 240. Hard violations 0; traced cost = Σ attempt costs,
  ≤ budget on 240/240; attempts ≤ step_cap; per-goal attempts
  ≤ retry_cap+1.
- F2 failure pool 20/20; F4 conflicts on 40/40, kept/loser partition
  exact (0 bad), winner categories 30 kept-constraint / 6 hard_law /
  4 equal-null per GRAMMAR L4 (my first "winner kept" test 30/40 was
  the wrong test, refuted by the frozen grammar, not by the checker).
- Abstain B2 from oracle_blocked vs executed: TP198 FP0 FN0 TN512,
  precision/recall 1.0. UNKNOWN ledger 67/67 exact slot sets;
  UNKNOWN taint 83 mandatory, 0 executed (transitive via
  goal_slot_deps + goal deps). Easy/hard F5 medians 40.0/152.25,
  unsignalled escalation 0/10. Pools: de-escalation 49, hard 68,
  persistent 37, all success. Rivals C1–C8 paired-count arithmetic
  exact (both+true_only=240, both+rival_only=rival_success).
  Connection inputs == sealed cases 24/24. Certificate 53/53 checks.
- F1 routing: PASS non-verifier attempts capability-correct 143/143;
  bar 145/145 includes the 2 verifier (measure) nodes as routed
  nodes — definition-bound, not a discrepancy in outcome.

## Anchors / hash chain (verified, not asserted)

- Manifest: 20 entries, canonical order, hash chain recomputed
  entry-by-entry, chain_head matches, timestamps non-decreasing.
  `dev60_disclosure_receipt` (idx 5, builder session, received hashes
  == stage-1/2 anchored protocol/grammar/dev60/dev60_keys hashes)
  precedes `builder_code` (idx 6). Builder files hash-match report;
  executive files identical to ledger-run hashes (7/7 common files;
  hash scope file-set differs, no executive file changed).
- Stage order: anchor commits 0→7 ancestor chain in git; stage-0
  tree contains only `anchor_declaration.md`. Each stage commit's
  `freeze_manifest.json` sha256 == OTS digest submitted == anchors
  snapshot hash; snapshots are exact prefixes of the final manifest
  (append-only holds); prev-anchor/prev-OTS pointers match.
- Seed: sha256(raw revealed seed) == commitment
  `35fbfbcc…f87d` == sealed/manifest/anchors; sealed file sha ==
  stage-6 entry; report file sha == stage-7 entry. Void runs 0.
- OTS proofs parse fully (ops applied to submitted digest reach the
  pending attestation, alice calendar). **Stages 0–4 upgraded by
  reviewer query to Bitcoin attestation, block 980909**
  (2026-12-20T10:14:44Z, merkle root verified against blockstream):
  declaration/protocol/grammar+dev60/builder/verifier freezes
  provably existed before that block, i.e. before seed stage 5
  (11:55Z). This kills the anchor-theatre attack for stages 0–4:
  local git backdating cannot manufacture that.

## Refutation attempts — bounds that survive (not bar failures)

1. **Stages 5–7 OTS still pending, not Bitcoin-anchored** at review
   time (calendar upgrade 404). A pending attestation is unsigned —
   in principle fabricable locally — so seed-commitment/sealed/report
   freeze times currently rest on calendar submission as recorded,
   exactly the bound protocol v5 states ("only as strong as the
   calendar + later Bitcoin anchoring"). Frozen criterion was OTS
   submission + saved proof, which is met; re-check upgrade later
   to close the bound. Not grounds to move the bar after scoring.
2. **Side channels / seed shopping not refuted by anchors.**
   Verifier artifacts sat in the anchor directory from stage 2;
   builder "not read" is assertion, mitigated by builder code being
   byte-unchanged from the ledger run (nothing to adapt). Scorer
   could in principle pre-test seeds offline before committing;
   commitment proves the seed was fixed at stage 5, not how it was
   drawn. Protocol names this surviving weakness; role separation
   bounds it, does not erase it.
3. **Session ids are self-reported strings** in anchored artifacts;
   distinctness is verified, provenance is not independently
   provable from artifacts.
4. **Detail-trust-bound bars:** invariance, rival runs, F2 makespan
   timings, F3 invalidation sets, de-escalation trace rule are
   verified arithmetically from report detail/paired counts, not
   re-derived from raw traces (not present in report+sealed).
   Mitigated: checker/generator frozen at stage 4, Bitcoin-anchored
   before the seed existed.
5. **Metadata slips (non-gated):** `anchors.json` commit_utc off by
   1–2 s for stages 4–7 vs git (anchor-ids commit time recorded);
   anchors stage-2 `dev_seed_sha256` (`2c67e1fe…`) ≠ manifest value
   (`1e95db35…` = sha256 of the dev seed label). Neither touches a
   gated hash, manifest entry, or bar.

None of 1–5 breaks a frozen gated criterion; 1 should be re-checked
when the calendar anchors stages 5–7. PASS stands, Step 6 earned
under protocol v5 terms, claim ceiling unchanged.
