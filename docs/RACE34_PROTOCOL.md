# Race34 protocol — connected drive fix (pre-registered before scoring)
Owner ruling: identity anchor/evaluator constant; drive from TRACE
phase + S_t + capacitor + physical secondary into spacing-preserving
channel. LOCO: each of 5 avatar loops held out once, seed context
panels 0-2 only, generate 3..62. Train = other 4 loops only.
No external intelligence, no own-output training, identity NEVER in
dynamics state (race31 disaster), seed panel pixels = identity anchor.

Channel: full macroblock delta-coef (30x30x45), NO PC projection
(audit: PC-K48 dropped oracle spacing ratio .45-.65 to .12-.23).
Gen panel = seed panel + delta_panel(cumulative drive delta).

Organs (all connected in FULL):
1. TRACE phase drive: retrieve train segment (loop,start<=59) whose
   motion signature matches seed: normalised delta-coef velocity cos
   + S_t signature (M.spacing, root dx/dy, region centroid velocities,
   blush area slope; seed from held S_t panels 0-2 only, train stats
   standardise). Drive = that segment's real cumulative delta
   trajectory (spacing-preserving by construction, wrong acting
   possible — measured, not hidden).
2. S_t envelope: drive increments scaled by clip(seed spacing /
   retrieved-segment spacing, 0.5, 2.0).
3. Capacitor: charge rate from seed blush slope + spacing; envelope
   0.45 leak rising sigmoid to 1.0 release at charge-dependent time,
   applied to cumulative delta. Internal pressure != expression.
4. Physical secondary: spring (k=.08,c=.18) lag state in hair/skirt
   macroblock bands (from seed S_t region centroids), secondary =
   0.5*(spring - drive) masked, added to cumulative delta.
5. Identity evaluator: race30 descriptor_v2 distance of each gen
   panel vs seed panel; if >0.20, cumulative delta scaled x0.9
   (max 3) that frame. Anchor constant, evaluator only.

Arms: copy, full, no_trace (mean train delta trajectory, no
retrieval), no_st (coef-cos retrieval only, no S_t signature/envelope),
no_capacitor (envelope=1), no_physical, no_identity_eval (measure
only), shuffled_drive (drive increments time-permuted, seed 34).

Bars (mean 5 folds): B1 full MAE < copy; B2 spacing median ratio
>=0.5 (not paused); B3 spacing corr >0.5; B4 identity mean descriptor
dist full <=0.20 AND full <= no_identity_eval; B5 full MAE <
shuffled_drive AND full spacing ratio > no_trace.
Step3 PASS = B1+B2+B3. Failures kept, no tuning after scoring,
owner verdict UNJUDGED, likeness UNKNOWN.
