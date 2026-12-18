# Race29 protocol — roadmap step1 TRACE→S_t contract, codec separate, JEPA connect check
Pre-registered before scoring. Owner agreed continue 2026-12-17.
Laws: eye=traceability only; codec/measurement separate organ, never
labelled eye understanding; machine itself, no external intelligence;
show video; failures kept, no rescue/tuning after scoring.

## Construction
Merge race11 S_t frames (actual_animation, 240px eye measurements:
fg/bbox/region-proxy centroids+areas/blush) with race24 TRACE fine48
edges/link_stats (480px, displacement/confidence/status/chains) into
contract S_t v1 per panel, 5 loops x120:
{G geometry, A appearance-proxy, P pose-proxy, M motion channels
(camera/root/articulation/deformation/secondary, UNKNOWN where not
measured), C camera, E events, provenance, confidence, unknown}
Coordinates normalised 0-1 with source scale declared. No pixel,
DCT, coefficient or residual fields anywhere (codec separation audit).

## Bars (fixed first)
B1 completeness: 5/5 clips, 120/120 panels, all contract fields,
   provenance actual_animation + panel hash present every panel.
B2 codec separation: recursive key audit finds zero pixel/dct/coeff/
   residual/replica keys; organ labels eye_traceability + not_codec.
B3 UNKNOWN honest: unknown/occluded fractions preserved >0 where
   TRACE refused; camera/articulation = UNKNOWN (not invented).
B4 falsifier: shuffled panel order feature-step mean >2x ordered
   in >=4/5 clips (contract carries time, not bag of panels).
B5 JEPA connect (adds up?): small JEPA (masked encoder, EMA target,
   VICReg anti-collapse, no decoder in training) on S_t features,
   pooled train panels 0-79/clip, test 80-119/clip, horizons 1/4/8/15.
   Pass = anti-collapse rank>2 & mean std>0.1 AND shuffled-target
   latent MSE > ordered AND decoded MSE h15 < persistence h15.
   h1/h4/h8 vs persistence/linear reported, losses kept.
   JEPA fail != contract fail; connection then NOT established.
B6 video: actual | S_t state panel mp4, 60+ frames verified ffprobe.

Step2 identity/anatomy only if B1-B4 pass (B5 separate verdict).
