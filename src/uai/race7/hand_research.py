"""Race-7 Part C: photorealistic hand sample research (primary sources).

Protocol docs/RACE7_PROTOCOL.md sha256
8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85
pre-registered before scoring. Research only from primary sources;
download ONLY if licence clearly permits research use, sample
<=20MB, no registration/paid gate; otherwise record the rejection
reason per candidate and download nothing. If downloaded: hand
landmarker detection rate + gate, provenance/hash recorded, data
gitignored (data/external/), not redistributed. No accuracy claim
without ground truth.

Outcome (2026-12-17, primary pages fetched same day): only the
FreiHAND dataset page's 8 example RGB images qualify as a small
sample -- terms on that page: research purposes only, commercial
use prohibited, cite the paper; no registration; HEAD sizes total
~0.71MB. The full FreiHAND archives (3.7GB / 724MB) exceed the cap
and were NOT downloaded. Example images carry no numeric landmark
ground truth (keypoint/shape overlays only), so detection rate and
gate plausibility are reported and landmark accuracy is UNKNOWN.
Citation required by the terms: Zimmermann et al., FreiHAND, ICCV
2019 (see docs/RACE7BC.md).
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any

from ..race5.identity_hand import detect_hands, evaluate_hand, evaluate_hands
from ..race6.identity_hand import evaluate_hand_v2

HOME = Path.home()
ROOT = HOME / "workspace/uai"
MAX_SAMPLE_BYTES = 20 * 1024 * 1024
FREIHAND_PAGE = ("https://lmb.informatik.uni-freiburg.de/resources/"
                 "datasets/FreihandDataset.en.html")
FREIHAND_EXAMPLES = [f"{n:03d}_rgb.png"
                     for n in (1, 6, 10, 12, 18, 20, 25, 28)]
FREIHAND_BASE = ("https://lmb.informatik.uni-freiburg.de/resources/"
                 "datasets/FreiHAND/")

CANDIDATES: list[dict[str, Any]] = [
    {"name": "FreiHAND",
     "primary_source": FREIHAND_PAGE,
     "content": "130240 training (4x32560) + 3960 evaluation RGB "
                "224x224, 21 3D keypoints, mask, shape (full set)",
     "licence_primary_text": "provided for research purposes only "
                             "and without any warranty. Any "
                             "commercial use is prohibited. If you "
                             "use the dataset or parts of it in your "
                             "research, you must cite the respective "
                             "paper",
     "download_gate": "none seen on primary page (direct links)",
     "sizes_primary": "full v2 3.7GB; evaluation+annotations "
                      "724MB; 8 example RGB PNGs on the page, HEAD "
                      "total 712821 bytes",
     "decision": "download_example_sample_only",
     "reason": "full archives exceed 20MB cap; the page's example "
               "RGB images are parts of the dataset under the same "
               "research-only terms, <=20MB, no registration. "
               "Research use only, cite Zimmermann et al. ICCV "
               "2019, no redistribution, gitignored."},
    {"name": "HaGRID (HaGRIDv2)",
     "primary_source": "https://github.com/hukenovs/hagrid",
     "content": "1086158 FullHD RGB, gesture classes, hand boxes, "
                "MediaPipe-auto-annotated landmarks",
     "licence_primary_text": "licensed under a variant of Creative "
                             "Commons Attribution-ShareAlike 4.0; "
                             "specific licence is a PDF in repo "
                             "(license/en_us.pdf), text not verified "
                             "here",
     "download_gate": "none seen (direct archive links)",
     "sizes_primary": "full 1.5TB; 512px version 119.4GB; smallest "
                      "per-gesture archive no_gesture 493.9MB",
     "decision": "reject_no_download",
     "reason": "smallest offered archive 493.9MB > 20MB cap and "
               "the licence is a 'variant' whose specific terms "
               "were not verified from the primary PDF; not "
               "clearly permitted at sample size."},
    {"name": "InterHand2.6M",
     "primary_source": "https://mks0601.github.io/InterHand2.6M/",
     "content": "2.59M real RGB frames, single + interacting "
                "hands, 3D joint GT",
     "licence_primary_text": "no licence/terms section on the "
                             "official page as fetched",
     "download_gate": "direct S3/Drive links",
     "sizes_primary": "images 80GB (5fps), 365GB (30fps)",
     "decision": "reject_no_download",
     "reason": "size >> 20MB cap and licence not stated on the "
               "primary page, so not clearly permitted."},
    {"name": "HO3D (HO-3D v2/v3)",
     "primary_source": "https://github.com/shreyashampali/ho3d",
     "content": "103462 annotated RGB(-D) hand-object images (v3), "
                "3D hand/object pose",
     "licence_primary_text": "academic research only, free to "
                             "researchers from educational or "
                             "research institutes for non-commercial "
                             "purposes; not redistribute/modificate/"
                             "commercial use; cite",
     "download_gate": "OneDrive full-dataset links; no small "
                      "sample offered",
     "sizes_primary": "full dataset only; no <=20MB sample on "
                      "primary page",
     "decision": "reject_no_download",
     "reason": "no small sample; full download exceeds cap and "
               "terms restrict to educational/research institutes "
               "(eligibility not established for this project)."},
    {"name": "RHD (Rendered Handpose Dataset)",
     "primary_source": "https://github.com/lmb-freiburg/hand3d",
     "content": "synthetic rendered hand images with 2D/3D "
                "keypoints (41k train / 2.7k eval per literature)",
     "licence_primary_text": "repo code GPL-2.0; dataset licence "
                             "not stated on the primary repo page "
                             "as fetched",
     "download_gate": "direct dataset link from repo",
     "sizes_primary": "full dataset; no small sample verified",
     "decision": "reject_no_download",
     "reason": "synthetic renders, not photorealistic samples; "
               "dataset licence not clearly stated on primary "
               "source."},
    {"name": "NYU hand pose dataset",
     "primary_source": "primary dataset page not located in this "
                       "search (Tompson et al. 2014)",
     "content": "72757 train / 8252 test RGB-D Kinect frames, "
                "36 joints (literature)",
     "licence_primary_text": "not established from a primary "
                             "source in this research",
     "download_gate": "not established from primary source",
     "sizes_primary": "full dataset only",
     "decision": "reject_no_download",
     "reason": "licence/gate not established from primary source; "
               "depth-centric Kinect data, no small photorealistic "
               "RGB sample verified."},
    {"name": "MediaPipe sample images",
     "primary_source": "https://developers.google.com/edge/"
                       "mediapipe/solutions/vision/hand_landmarker",
     "content": "hand landmarker task, code samples, model bundle",
     "licence_primary_text": "code samples Apache-2.0 / page CC "
                             "BY 4.0; no sample hand image with a "
                             "clear image licence located on "
                             "primary pages",
     "download_gate": "none for code/model",
     "sizes_primary": "model bundle already local (race-5/6)",
     "decision": "reject_no_download",
     "reason": "no photorealistic sample image whose image "
               "licence is clearly stated on a primary source; "
               "code/model licence does not cover sample photos."},
]


def check_sample_cap(sizes: list[int],
                     cap: int = MAX_SAMPLE_BYTES) -> bool:
    return sum(sizes) <= cap and all(s > 0 for s in sizes)


def download_freihand_examples(dest: Path) -> list[dict[str, Any]]:
    """HEAD-check total size against the cap, then download."""
    urls = [FREIHAND_BASE + name for name in FREIHAND_EXAMPLES]
    sizes = []
    for url in urls:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=30) as resp:
            sizes.append(int(resp.headers["Content-Length"]))
    if not check_sample_cap(sizes):
        raise RuntimeError(f"sample {sum(sizes)} bytes exceeds cap "
                           f"{MAX_SAMPLE_BYTES}; downloading nothing")
    dest.mkdir(parents=True, exist_ok=True)
    records = []
    for url, name, size in zip(urls, FREIHAND_EXAMPLES, sizes):
        path = dest / name
        with urllib.request.urlopen(url, timeout=60) as resp:
            data = resp.read()
        if len(data) != size:
            raise RuntimeError(f"{name}: got {len(data)} bytes, "
                               f"HEAD said {size}")
        path.write_bytes(data)
        records.append({"file": name, "url": url, "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(),
                        "local_path": str(path)})
        print(name, len(data), records[-1]["sha256"][:12])
    return records


def gate_summary(per_image: list[dict[str, Any]]) -> dict[str, Any]:
    detected = sum(1 for r in per_image if r["hands_detected"] >= 1)
    per_hand = [h for r in per_image for h in r["per_hand_gate_v2"]]
    return {"images": len(per_image),
            "images_with_hand_detected": detected,
            "detection_rate": f"{detected}/{len(per_image)}",
            "hands_total": sum(r["hands_detected"] for r in per_image),
            "per_hand_gate_v2_verdicts": {
                v: sum(1 for h in per_hand if h["verdict"] == v)
                for v in ("pass_bounded", "fail")},
            "landmark_accuracy": "UNKNOWN (no numeric GT for "
                                 "example images; overlays only)"}


def main() -> None:
    dest = ROOT / "data/external/race7_hands/freihand_examples"
    records = download_freihand_examples(dest)
    hand_model = ROOT / "data/external/mediapipe/hand_landmarker.task"
    per_image = []
    for rec in records:
        hands = detect_hands(Path(rec["local_path"]), hand_model)
        image_gate = evaluate_hands(hands)
        entry = {**rec,
                 "hands_detected": len(hands),
                 "detected_handedness": [h["handedness"] for h in hands],
                 "handedness_scores": [h.get("handedness_score")
                                       for h in hands],
                 "per_hand_gate_race5": [evaluate_hand(h)
                                         for h in hands],
                 "per_hand_gate_v2": [evaluate_hand_v2(h)
                                      for h in hands],
                 "image_gate_race5_expected_2_hands": {
                     "verdict": image_gate["verdict"],
                     "bound": "race-5 image gate expects 2 opposite "
                              "hands (avatar frames); FreiHAND "
                              "examples show 1 hand, so "
                              "not_established there is a protocol "
                              "mismatch, not a hand defect. "
                              "Per-hand gate is the applicable one."}}
        per_image.append(entry)
        print(rec["file"], "hands", len(hands),
              entry["detected_handedness"],
              [h["verdict"] for h in entry["per_hand_gate_v2"]],
              [h["failed"] for h in entry["per_hand_gate_v2"]])

    gitignore = (ROOT / ".gitignore").read_text()
    payload = {
        "evidence_class": "EXPERIMENTAL EVIDENCE (8 example images "
                          "only) + primary-source licence research",
        "protocol": {"file": "docs/RACE7_PROTOCOL.md",
                     "sha256": hashlib.sha256(
                         (ROOT / "docs/RACE7_PROTOCOL.md")
                         .read_bytes()).hexdigest(),
                     "part": "C",
                     "pre_registered_before_scoring": True,
                     "tuning_after_scoring": False},
        "candidates": CANDIDATES,
        "downloaded": {
            "source": "FreiHAND dataset page example RGB images",
            "primary_source": FREIHAND_PAGE,
            "licence": "research purposes only; commercial use "
                       "prohibited; cite Zimmermann et al., "
                       "FreiHAND, ICCV 2019",
            "files": records,
            "total_bytes": sum(r["bytes"] for r in records),
            "cap_bytes": MAX_SAMPLE_BYTES,
            "registration_or_paid_gate": "none",
            "storage": "data/external/race7_hands/freihand_examples/",
            "gitignore_covers_data_external":
                "data/external/" in gitignore,
            "redistributed": False},
        "detection_and_gate": gate_summary(per_image),
        "per_image": per_image,
        "bounds": [
            "Example images are page illustrations (parts of the "
            "dataset), not a labelled sample pack: no numeric "
            "landmark GT, landmark accuracy UNKNOWN, no accuracy "
            "claim.",
            "8 images, 1 hand each expected by construction of the "
            "examples; detection rate is descriptive for these "
            "images only, not a detector benchmark.",
            "Per-hand gate = race-5 criteria a-g + race-6 chirality "
            "h; chirality was validated on synthetic convention "
            "only, so a chirality failure on a real photo may be "
            "palm-vs-back ambiguity, not anatomy failure.",
            "FreiHAND hands are real hands against composited "
            "backgrounds (green-screen post-processing per primary "
            "page); transfer to painted avatar hands NOT "
            "ESTABLISHED.",
            "Licence bound: research use only, no commercial use, "
            "no redistribution; data stays gitignored. If the "
            "project's use stops being research, delete the sample.",
            "Imported Google hand landmarker (Apache-2.0), 0 "
            "trainable-by-UAI parameters. No general/pro claim.",
        ],
    }
    out_dir = ROOT / "examples/race7"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "hand_research.json"
    out_file.write_text(json.dumps(payload, indent=2) + "\n")
    print("wrote", out_file)
    print(json.dumps(payload["detection_and_gate"], indent=2))
    print("total_bytes", payload["downloaded"]["total_bytes"],
          "gitignore", payload["downloaded"]
          ["gitignore_covers_data_external"])


if __name__ == "__main__":
    main()
