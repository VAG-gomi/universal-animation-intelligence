"""MediaPipe Pose Landmarker runner (imported model, owner-permitted).

Requires the workspace venv: ~/workspace/venvs/uai (mediapipe 1.4.0,
Apache-2.0) and the Lite .task bundle in data/external/mediapipe/
(Google BlazePose GHUM 3D Lite, Apache-2.0 per upstream model card;
imported weights, NOT trained by this project, parameter count not
claimed — not calculated from the checkpoint).
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

MODEL_REL = "data/external/mediapipe/pose_landmarker_lite.task"
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/"
             "pose_landmarker/pose_landmarker_lite/float16/1/"
             "pose_landmarker_lite.task")
MODEL_SHA256 = ("59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459"
                "690d574a")


def model_provenance(model_path: Path) -> dict[str, Any]:
    data = model_path.read_bytes()
    return {
        "model": "MediaPipe Pose Landmarker Lite (BlazePose GHUM 3D)",
        "maker": "Google LLC / MediaPipe authors",
        "licence": "Apache-2.0 (framework + upstream model card)",
        "source_url": MODEL_URL,
        "file_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "sha256_matches_published": hashlib.sha256(data).hexdigest()
        == MODEL_SHA256,
        "parameters": {
            "trainable_by_uai": 0,
            "imported": "not_claimed (not calculated from checkpoint)",
            "total_claimed": None,
        },
        "scope_limit": "pose landmarks only; not identity recognition/"
                       "surveillance (model-card out-of-scope uses)",
    }


def detect_pose(image_path: Path, model_path: Path) -> dict[str, Any]:
    """Return {'landmarks': [...]|None, 'world_landmarks': [...]|None}."""
    import mediapipe as mp  # venv-only dependency, imported lazily
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision

    options = vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(
            model_asset_path=str(model_path)),
        running_mode=vision.RunningMode.IMAGE,
        num_poses=1,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5,
        output_segmentation_masks=False,
    )
    # PIL decode first: mediapipe create_from_file cannot load .webp.
    import numpy as np
    from PIL import Image as PILImage
    array = np.asarray(PILImage.open(image_path).convert("RGB"))
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=array)
    with vision.PoseLandmarker.create_from_options(options) as landmarker:
        result = landmarker.detect(image)

    def convert(poses) -> list[dict] | None:
        if not poses:
            return None
        return [{"x": lm.x, "y": lm.y, "z": lm.z,
                 "visibility": lm.visibility, "presence": lm.presence}
                for lm in poses[0]]

    return {"landmarks": convert(result.pose_landmarks),
            "world_landmarks": convert(result.pose_world_landmarks),
            "mediapipe_version": mp.__version__}
