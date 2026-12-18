# Pre-registered protocol (2026-12-17, before scoring this round)
No tuning after scoring. Failures kept.
1. Upper-body mode: landmarks 0-22 only (legs 23-32 excluded as
   hallucinated on waist-up crops). Same ratio/symmetry/elbow bounds as
   full-body landmarks.py; in-frame >=21/23; upper core visibility
   (shoulders/elbows/wrists) mean >=0.5; exactly 2 wrists vis>=0.3.
   Bar reported as pass_bounded count /8 character images, controls 0/2.
   This does NOT rescue prior full-body 0/8.
2. Hand/face landmarker: only if Apache-2.0 same runtime and <15MB each.
   Hand bar: hands detected count, 21 landmarks/hand, finger segment
   ratios plausible; face: 478 landmarks, no identity claim.
3. Video mode: avatar idle mp4, VIDEO running mode, sampled frames,
   detection rate, wrist trajectory continuity (max jump), no ground truth.
4. Cross-subject CMU: >=3 subjects walk clips same terms, chronological
   split each, ridge vs persistence vs linear, no tuning after scoring.
5. Motion transfer: CMU directions onto UAI target bone lengths;
   bone-length deviation <1e-9, direction cosine >0.999.
6. Local edit: modify wrist segment only; outside frames bit-identical.
7. Long consistency: 10x loop CMU + avatar descriptor variance;
   seam jump reported, not hidden.
