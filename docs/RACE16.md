# Race16 REPLICATION GATE harness (2026-12-17)
Owner law: treat UAI as TinyTunes. Owner provides a video; if full
system replicates it to his actual eyes, every pass happens, then
learning can happen. Protocol RACE16_PROTOCOL.md sha c54ce98b.

Built src/uai/race16/gate.py: intake mp4/webm/gif/frames-dir (ffmpeg/
PIL), eye S_t extraction (race11 regions/spacing), .uai representation
(zip: manifest, declared reference.png frame0 only, st.json, block-flow
fields, declared sparse quantized residual blocks), reconstruction
from .uai only (NPC verifier refuses original_path, isolated-dir test),
audit no stored original frames beyond reference, scorer MAE/PSNR vs
copy-first + shuffled-flow control, owner verdict form
identity/motion/timing/acting/secondary/world/no_loss, learn() locked
until all PASS. Demo examples/race16/demo.html side-by-side + form.

Placeholder ONLY (avatar idle 120f, NOT owner gate): .uai 934,020B,
2,290 residual blocks, replica MAE 13.16 vs copy 17.92, PSNR 18.65dB,
shuffled 28.20. Bars B1-B7 PASS as harness mechanics.
Honest bound: replica quality crude (block16 flow, residual-heavy,
MAE high) - numbers do NOT pass owner eye; no-loss not established.
Owner gate NOT RUN: awaiting owner-provided video + owner actual eyes.
Learning LOCKED. Tests race16 3 OK. No general/pro/likeness claim.
