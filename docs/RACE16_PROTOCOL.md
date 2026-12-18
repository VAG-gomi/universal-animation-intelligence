# Race16 REPLICATION GATE protocol (pre-registered 2026-12-17)
Owner gate: treat UAI as TinyTunes. Owner provides a video; if full
system replicates it to his actual eyes, every pass happens, then
learning can happen. Until owner-eye pass recorded, LEARNING LOCKED.
Placeholder test on avatar idle loop is NOT the owner gate.

Bars (fixed before run):
B1 Intake: mp4/webm/gif/frames-dir -> frames+meta; unsupported/empty rejected.
B2 Representation .uai: only declared reference frame stored as image;
   no other original frame bytes/hashes inside (audit). Flow fields,
   S_t records, declared sparse quantized keyframe residuals only.
B3 NPC verifier: reconstruction from .uai alone in a directory without
   the original succeeds; reconstruct() refuses any original-path access.
B4 Placeholder replica MAE beats copy-first-frame baseline; shuffled-flow
   control replica MAE worse than true-flow replica.
B5 Learning lock: learn() raises unless owner verdict records PASS on
   identity/motion/timing/acting/secondary/world/no-loss, all of them.
B6 Demo: side-by-side original vs replica + owner-eye verdict form,
   placeholder labelled NOT OWNER GATE.
B7 Provenance: every record labelled; placeholder != owner video.
No tuning after scoring; failures kept. No general/pro/likeness claim.
