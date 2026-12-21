# Representation Step 1 Protocol (pre-registered)

Frozen before scoring. Verifier bars: team_handoffs/
VERIFIER_REPRESENTATION_STEP1.md. Researcher map:
RESEARCHER_REPRESENTATION_STEP1.md.

Scope smallest executable: HUAR-lite record, explicit slots
semantic/visual/spatial/motion/temporal/production/audio,
per-slot provenance, Unknown abstention, anatomy UNKNOWN,
coord frame declared screen_px_480_y_down. No embedding
(slot UNKNOWN, claim bounded explicit-slot foundation).
No purpose decision, no pixel generation in step-1 code.

Material: 16 asymmetric synthetic trajectories (diagnostic),
encoded as motion-data array and as recorded Chunk object;
real-format chunk objects for parity. Independent video
extraction equivalence NOT scored here (deferred, named).

Bars (all must pass):
B1 roundtrip exact explicit slots, float err <=1e-9,
   second roundtrip hash identical, corrupted -> Unknown.
B2 coords/timing preserved: endpoint/excursion exact,
   dt/duration exact, absolute centroids preserved.
B3 cross-format motion slot distance == 0 (same motion,
   two formats); duplicate control equivalent 100%.
B4 controls detected by type 100%: frame shuffle, reversal,
   part permutation, xy swap, 2x time-scale (temporal slot),
   purpose swap (purpose not equivalent, motion may be).
B5 unknown slots: audio/visual/semantic absent -> Unknown
   with reason, 0 confident fills, other slots decode.
B6 choose_chunk parity: decoded chunk decision identical
   to original chunk decision on fixed library/packet.
B7 identity ablation: visual slot corrupted/unknown ->
   motion verdict bit-identical (observer never gates).

Kill: any exact-slot loss, silent unknown fill, control
undetected, decision change. Claim ceiling: notebook
integrity + format equivalence on frozen set only. Not
understanding/world/acting/likeness; step3 FAIL stands.
