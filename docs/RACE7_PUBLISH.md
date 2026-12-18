# Race-7 publish checklist (Part D, preparation only)

Protocol `docs/RACE7_PROTOCOL.md` sha256
`8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85`.
**The subagent does not publish.** Publishing (e.g. updating a Space) is a
parent action, after race-7 Parts A/B/C numbers are inserted and checked.
`examples/race7/demo.html` is static, makes no external requests, and works
from `file://`; its A/B/C sections contain final race-7 numbers.

## Parent checklist before publishing

- [ ] Insert race-7 Part A numbers into `examples/race7/demo.html` (hybrid
      arms vs ridge_direct_h / jepa_decoded at h=1/4/8/15, within-clip and
      pooled, per-clip wins, shuffled-latent control, exact parameter
      counts, fixed-bar verdicts). Remove that section's
      `RACE7_RESULTS_PENDING` marker only when real numbers are in.
- [ ] Insert race-7 Part B numbers (LOO AUROC / margin / accuracy on the
      7-vs-9 set, shuffled-label mean + 95th percentile, fixed-bar verdict).
      Keep "likeness UNKNOWN, owner eye gate" beside any pass.
- [ ] Insert race-7 Part C outcome (per-candidate licence decision,
      download size/hash/provenance or rejection reasons, detection rate
      if run). Do not embed or redistribute any downloaded sample.
- [ ] Re-check scorecard verdicts UAI-001 (Part C), UAI-004 (Part A),
      UAI-005 (Part B) in `docs/UAI_SCORECARD.md` +
      `examples/race7/scorecard.json` against the inserted numbers; update
      verdict counts in all three places (scorecard MD, JSON, demo) if any
      verdict changes. No verdict upgraded beyond its evidence; UAI-015
      stays NOT_ESTABLISHED unless Q_integrated > max(Q_individual engines)
      was actually measured under a common evaluation.
- [ ] Confirm no `RACE7_RESULTS_PENDING` placeholder remains in the demo
      before calling it the race-7 demo (a pending demo may be shown only
      labelled as pending).
- [ ] Run the full test suite and record the count; confirm
      `tests/test_race7_scorecard.py` passes (demo still has no external
      requests after edits — no `http://`, `https://`, external `src=`/
      `href=`, fonts, CDNs, or trackers).
- [ ] Verify the published page from a clean load: what a visitor sees
      first must include the bounded/not-general framing and the failures
      (JEPA short horizon, identity descriptor, hand gate), not only wins.
- [ ] Update STATUS/README/KNOWN_LIMITATIONS append-only (parent action;
      not done in this preparation) with race-7 results, test count, and
      what is NOT authorized/claimed next.
- [ ] Owner permission check: publishing is an external action — publish
      only within the scope the owner actually granted; a prepared demo is
      not itself permission to publish.

## Must NOT be claimed (in demo, Space text, or announcement)

- General UAI / general animation intelligence created, verified, or claimed.
- Pro animation, final art, or painted anatomy (fingers/face/hair/costume)
  established. Painted hand gate is 1/8 pass_bounded, 6/8 not_established;
  finger count not directly verified.
- Likeness / same-girl identity established. Identity descriptors failed to
  separate genuine from other-avatar decoys (race-5 AUROC 0.500 there,
  race-6 v2 0.321); likeness UNKNOWN, owner eye is the gate. A race-7
  Part B pass, if any, is "learned metric helps ON THIS 7-vs-9 SET" only —
  not biometric identification.
- Perception accuracy on owner images (no labelled ground truth; accuracy
  UNKNOWN), or that imported MediaPipe detection is UAI perception/training.
- JEPA/latent prediction superiority in general: short horizons lose by
  ~100x to ridge_direct_h (race-6 h1 0.982 vs 0.0072); any hybrid claim is
  exactly the fixed race-7 bars, with the shuffled-latent control shown.
- Integrated superiority (UAI-015) or that integration beats the best
  individual engine — never measured that way.
- Phone performance / fps (unmeasured), any large efficiency multiple
  (no 700x claim), language understanding beyond keyword/prototype
  mechanics, blind owner naming passed (not run).
- Hand-sample accuracy without ground truth (Part C), or redistribution
  rights for any research sample.

## Asset / licence inventory

| Asset | Licence / terms | Publish handling |
|---|---|---|
| CMU Graphics Lab mocap BVH clips (10 clips, hips-relative series derived) | Free for research; may be included in commercially sold products; **may not resell the data directly, even converted** (docs/REAL_MOTION.md). Acknowledgement requested by CMU (docs/REAL_MOTION.md): "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." | Publish derived metrics/tables only. Do NOT offer CMU BVH/series as a downloadable asset or sell/redistribute the data. Keep the acknowledgement with any published result using it. |
| MediaPipe pose/hand/face landmarkers + runtime (Google) | Apache-2.0, **imported frozen**; UAI trainable parameters 0 for these, imported parameter count not claimed. Model files: pose Lite 5,777,746 B, hand 7,819,105 B, face 3,758,596 B (hashes in examples/continuation/results.json). | Attribute as imported Google MediaPipe (Apache-2.0) wherever detection results are shown; include licence/notice if any model/runtime file is ever bundled — prefer not bundling models in the demo at all. Never present as UAI-trained. |
| Owner character images (reference, model sheet, frames, avatar/idle video) | Owner-private; provenance/licence for training or redistribution not established (docs/KNOWN_LIMITATIONS.md). | **Private: do not embed as downloadable assets**, do not upload to the Space, do not include in demo.html (no base64, no linked files). Published material may state counts/results about them (e.g. detection 8/8) without the images. Any image use needs explicit owner permission naming that use. |
| Race-7 Part C hand sample (if downloaded) | Unknown until Part C licence check; download only if licence clearly permits, <=20MB, no registration/paid gate; data gitignored. | Do not embed, redistribute, or publish the sample or derivatives beyond what its licence explicitly permits; publish only the licence decision, provenance/hash, and detection-rate result. |
| Synthetic renders / generated scenes / demo HTML / scorecard | Project-generated (0 learned parameters unless stated per experiment). | Publishable as project artifacts; keep synthetic/bounded labels attached so they are not mistaken for painted art or real data. |
| Prior failures (organ v1/v2, Stage A cap, race-5 epsilon/identity, race-6 identity v2 / JEPA short horizon) | Project record. | Keep visible/unrescored in published summary; do not silently drop or re-score after race-7. |

## After publishing (parent)

- Record where it was published, exact version/commit or file hashes,
  test count, and what a visitor sees first — in STATUS (append-only).
- If any inserted number is later found wrong, correct it in the open with
  the failure kept, per protocol; do not tune after scoring.
