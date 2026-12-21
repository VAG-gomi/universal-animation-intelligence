# Representation Step 1 — started, PASS bounded

Engineering order: AI_ENGINEERING_ORDER.md step 1.
Protocol REPRESENTATION_STEP1_PROTOCOL.md sha 64b5c92a,
frozen before scoring. Team: verifier bars + researcher
connection map (team_handoffs/*_REPRESENTATION_STEP1.md),
builder implementation, reviewer recompute separate.

Built src/uai/newborn/representation.py: HUAR-lite Record,
7 explicit slots semantic/visual/spatial/motion/temporal/
production/audio, per-slot provenance, Unknown abstention,
coord frame screen_px_480_y_down, anatomy UNKNOWN constant,
hash-bound serialize/deserialize (corrupt -> Unknown),
compare with motion/purpose verdicts separate, decode_chunk
parity. No embedding (bounded explicit-slot foundation),
no purpose decision, no pixel generation in step-1 code.

Results examples/representation_step1/results.json, n=16
asymmetric synthetic trajectories:
- B1 roundtrip exact, hash stable, corrupt->Unknown PASS
- B2 coords/timing preserved, max float err 0.0 PASS
- B3 cross-format motion equivalent 16/16, duplicate 16/16
- B4 controls detected 16/16 each: shuffle, reversal,
  permute, xy_swap, time_scale, purpose_swap
- B5 unknown slots abstain, other slots decode PASS
- B6 choose_chunk parity decoded vs original PASS
- B7 identity/visual ablation never gates PASS
Tests: test_representation 5 OK, test_newborn 8 OK
(uai venv). pass=true.

Claim ceiling: notebook integrity + format equivalence on
frozen synthetic set only. Independent video-extraction
equivalence NOT established (same motion encoded two
formats; verifier trap T1 named, deferred to step 2/3
material). Not understanding, world model, agency, acting,
newborn learning, likeness. Anatomy UNKNOWN, step3 unseen
FAIL stands, Q1-Q4 unanswered, owner verdict UNJUDGED
(no owner eye spent on representation internals).
Next: step 2 world model only after reviewer verdict;
no organ added to rescue.

Reviewer DOWNGRADE (REVIEWER_REPRESENTATION_STEP1.md):
B3 same-array trap T1 (shared constructor, not video-derived
equivalence), B6 vacuous (decoded chunk chosen 0/16), B4/B7
trivial/code-inspection, validation holes named. Deserialize
body-hash/frame enforcement bug fixed after review, rerun
pass unchanged, tests 5 OK. Exact ceiling: explicit 7-slot
record round-trips exactly on 16 synthetic trajectories,
exact comparator detects large controls, absent slots
abstain. Before step2 builds on equivalence: independent
extraction arm or owner re-scope, B6 redesign, encoder
validation, Unknown-safe compare. Step1 gate NOT fully
earned as equivalence foundation.
