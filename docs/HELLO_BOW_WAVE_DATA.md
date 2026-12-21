# Hello / bow / wave clean material — no owner capture (2026-12-19)

Owner: "You can search without letting you see me". Q1 clean licensed,
Q2 download smallest clean subsets. No NC, no Mixamo, no owner capture.
Team: verifier `team_handoffs/VERIFIER_HELLO_BOW_WAVE.md`, researcher
`team_handoffs/RESEARCHER_HELLO_BOW_WAVE.md`, reviewer
`team_handoffs/REVIEWER_HELLO_BOW_WAVE.md`.

## Short plain card
> Found without seeing you: real bow + wave-hello clips, clean licence.
> Hello is not separate movement — clip is "Wave Hello", so hello stays
> don't-know, wave is the movement. Bow from only 1 clean person + 1
> martial bow already on disk. Thin material, not acting yet.

## Downloaded smallest clean (raw local only, gitignored)
CMU conditional free-use (include in commercial products, may NOT resell
data even converted; acknowledgement mocap.cs.cmu.edu, NSF EIA-0196217),
via Bruce Hahne BVH mirror una-dinosauria/cmu-mocap, 6 files ~1.7 MB:
141_16 Wave Hello, 106_16 wave hello, 111_02 Bow, 113_02 Bow,
113_27 Wave, 111_37 Wave. Hashes `examples/hello_bow_wave/SHA256SUMS.txt`.
**106_16 is byte-identical to 141_16** (same sha256) — duplicate excluded.
ACCAD Male2 D7_WalkToBow / D8_BowToReady already on disk (CC BY 3.0),
burned in step4 exam, labelled burned, never fresh.

Excluded NC/research: Bandai Namco (exact hello/bow/wave but CC BY-NC),
SFU, AMASS/SMPL, BML, NTU, Kinetics video, EgoBody, BEAT, TalkSHOW,
Trinity/GENEA, ZEGGS, HumanML3D data. Quaternius CC0 WAVE hand-authored
not downloaded (not mocap; bow = archery).

## Sections prepared (no training)
`examples/hello_bow_wave/prepare.py` → manifest + sections_material.npz
(gitignored, never redistribute converted CMU). Canonical 17 joints,
15fps, W=15 non-overlapping: 7 clips, 24 sections.
bow 2 clips/7 sections/1 person-cluster (111 pregnant + 113 post-pregnant
likely same woman); wave 2/5/1 cluster; wave_hello 1/2/1 cluster;
bow_transition ACCAD 2/10/1 cluster burned.

## Bounds
Hello ABSTAIN stands (intention, not motor form). Bow unseen-person exam
NOT possible from clean data found (1 cluster + burned ACCAD). Wave thin.
Material only, no training, no acting claim, likeness UNKNOWN, owner
UNJUDGED. Next: practise/selector on bow+wave with cluster-honest bars,
or owner rules hello:=greeting-wave merge.
