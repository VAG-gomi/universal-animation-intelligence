"""Command-line entry point.

Usage:
    python -m uai.cli "she waves" --out examples/out

Writes scene.json, project.json, contact_sheet.svg, evaluation.json and
prediction.json into the output directory. Deterministic baseline only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .curves import sample_keyframes
from .evaluate import evaluate
from .model import validate_scene
from .planner import parse_instruction
from .predict import run_experiment
from .render import export_project, render_svg


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uai",
        description="Deterministic UAI prototype: instruction -> scene, "
        "contact sheet, evaluation, prediction experiment.",
    )
    parser.add_argument("instruction", help='e.g. "she waves"')
    parser.add_argument("--out", default="out", help="output directory")
    parser.add_argument("--duration", type=float, default=None,
                        help="override duration in seconds")
    parser.add_argument("--fps", type=int, default=24, help="frames per second")
    parser.add_argument("--seed", type=int, default=0,
                        help="seed for the prediction experiment")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    scene = parse_instruction(
        args.instruction, duration_s=args.duration, fps=args.fps
    )
    errors = validate_scene(scene)
    if errors:
        for error in errors:
            print(f"invalid scene: {error}")
        return 1

    frames = sample_keyframes(scene["keyframes"], scene["fps"], scene["duration_s"])
    findings = evaluate(scene, frames)
    prediction = run_experiment(seed=args.seed)

    (out / "scene.json").write_text(json.dumps(scene, indent=2) + "\n", encoding="utf-8")
    export_project(scene, frames, out / "project.json")
    render_svg(frames, out / "contact_sheet.svg")
    (out / "evaluation.json").write_text(
        json.dumps(findings, indent=2) + "\n", encoding="utf-8"
    )
    (out / "prediction.json").write_text(
        json.dumps(prediction, indent=2) + "\n", encoding="utf-8"
    )

    passed = sum(1 for f in findings if f["status"] == "pass")
    print(f"action: {scene['action']} (matched_keyword={scene['matched_keyword']!r}, "
          f"unknown_words={scene['unknown_words']})")
    print(f"frames: {len(frames)} at {scene['fps']} fps over {scene['duration_s']}s")
    print(f"evaluation: {passed}/{len(findings)} checks passed")
    for finding in findings:
        if finding["status"] != "pass":
            print(f"  FAIL {finding['requirement']}: {finding['failure']}")
    print(f"prediction (synthetic, seed={args.seed}): "
          f"persistence_mse={prediction['persistence_mse']:.6g}, "
          f"linear_extrapolation_mse={prediction['linear_extrapolation_mse']:.6g}")
    for name in ("scene.json", "project.json", "contact_sheet.svg",
                 "evaluation.json", "prediction.json"):
        print(f"wrote {out / name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
