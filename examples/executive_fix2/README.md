# Executive fix2 — verifier-side exam (Step 5, protocol v2)

Implements `docs/EXECUTIVE_FIX2_PROTOCOL.md` (A1–A7 over v1):
240 sealed tasks (40/family), 60 disclosed dev tasks, hidden tier need
discovered through the stub check/retry loop, competent rival routers
C1–C8, exact-oracle checker, grammar + attainability certificates,
seed commitment, invariance variants, connection gate with fully disclosed schema (A1), freeze manifest
appended at each event and enforced in code (A5), fresh-seed
procedure (A6), reconciled abstain pool (A4), temporal
de-escalation (A3), F4 winner incl. status (A2).

**Disclosure boundary:** builder receives `GRAMMAR.md` + `dev60.json`
only. Everything else here is verifier-side; the builder does not
write, tune, or inspect it before scoring (§3). The executive is
scored as a subprocess via the builder interface
`python3 -m src.uai.newborn.executive_json` (JSONL, raw task on
line 1) run from the uai root — see `GRAMMAR.md`.

## Files

- `generator.py` — compositional grammar, budget zones via reference
  simulation, grammar-validity certificate (§§5, 5.1, 6, 8–10 counts).
- `checker.py` — independent oracle (own constraint/schedule/diff
  logic; imports no rival/generator/executive code), task scoring,
  all §6/8/9/10 bars, paired counts, failure listing.
- `base_router.py` — visible-input-only base router shared by the
  reference policy and rivals (competence from input, not answers).
- `rivals.py` — §14 reference policy + C1–C8, each differing in
  exactly the named respect.
- `harness.py` — contract stub (hidden tier/failures, probe charges),
  builder JSONL subprocess transport, final-field normalization.
- `connection_gate.py` — 24 adapter cases (§11), bar 24/24.
- `manifest.py` — hash-chained freeze manifest (§3).
- `run.py` — CLI: `dev`, `seal`, `score`, `score-dev`,
  `reference-check`, `manifest-add`.
- `dev60.json` / `dev60_keys.json` — disclosed dev tasks / verifier keys.
- `selftest.py` — end-to-end verifier self-test on burned test seeds.

## Workflow (§13 order)

```
python3 run.py dev            # disclose dev60 (dev seed in file)
# Append each freeze to freeze_manifest.json AT its event, in
# canonical order (manifest.ORDER): protocol, grammar, dev60,
# dev60_keys, builder_code, builder_capacity, verifier_* ...
python3 run.py manifest-add --manifest freeze_manifest.json \
    --label protocol --role verifier \
    --artifact ../../docs/EXECUTIVE_FIX2_PROTOCOL.md
# ... builder freezes, verifier freezes, then seed holder only:
python3 run.py seal --seed-file /outside/builder/path/seed.bin \
    --generate-seed --out sealed.json --commitment commitment.json \
    --manifest freeze_manifest.json   # refuses without pre-seed chain;
                                     # commitment appended pre-generation
python3 run.py score --sealed sealed.json --out report.json \
    --seed-file /outside/builder/path/seed.bin \
    --manifest freeze_manifest.json   # connection gate cannot be skipped
```

`seal` records the commitment `sha256(raw seed bytes)` hex before
generation, generates 240, checks the grammar certificate, dev
template overlap, and the §14 attainability certificate (reference
meets every bar with slack, invariance included). Any failure ⇒
`void: true`, exit 2, scoring refused; at most two void regenerations
under this protocol. `score` runs the executive on the 240 plus
shuffled/renamed invariance variants, C1–C8 on identical tasks, and
the connection gate, in one run; the report carries per-family
verdicts, paired counts, every failure with reason codes, certificate
counts, import audit, and file hashes.

Dev tuning loop for the builder (keys stay verifier-side):

```
python3 run.py score-dev    # default builder command, from uai root
```

## Known interpretation points (flagged, not hidden)

- Equal-priority irreconcilable and user-vs-hard-law F4 tasks have no
  determinate constraint winner; they score correct when the goal
  blocks and both/the loser constraints are named (`winner_id: null`
  / `"hard_law"`). §6's "all 40 determinate winner" is read with §7(d).
- The reference policy de-escalates after a clean pass whenever the
  signal raised the start tier, not only under tight budgets (§14
  wording); it still de-escalates on the tight pool. Strictly cheaper,
  check-driven.
- Connection-gate schema is fully disclosed (protocol A1); hash/
  identity values are fresh per run and inputs are recorded in the
  report. The gate proves schema behaviour, not motion quality.
- Preference-goal execution/drop are both acceptable when valid;
  abstain pool is the single reconciled definition in protocol A4
  (certificate scored counts = scoring denominators).
- Budget-blocked shapes are restricted to single-goal/all-or-nothing
  so the blocked set is unambiguous (§4.5 middle zone forbidden).

Claim ceiling §1 stands whatever the score: choosing only, owner eye
UNJUDGED for acting.
