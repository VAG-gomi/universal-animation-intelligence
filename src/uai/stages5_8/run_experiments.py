"""Run Stages 5-8 experiments and write results JSON."""
from __future__ import annotations
import argparse, json
from pathlib import Path

from .contracts import contract_registry
from .evaluation_harness import correction_experiment, run_planted_error_suite
from .generalization import motion_generalization, pipeline_generalization
from .integration import cross_module_failure_experiment
from .optimization import optimization_experiment

def run_all() -> dict:
    return {
        "stage5_contracts": contract_registry(),
        "stage5_cross_module_failures": cross_module_failure_experiment(),
        "stage6_planted_errors": run_planted_error_suite(),
        "stage6_correction": correction_experiment(),
        "stage7_optimization": optimization_experiment(repeats=10),
        "stage8_pipeline_generalization": pipeline_generalization(max_cases=48),
        "stage8_motion_generalization": motion_generalization(),
        "claim_bound": "Synthetic descriptor/skeleton evidence only. UAI general "
                       "animation intelligence NOT created/claimed; no likeness, "
                       "painted anatomy, pro animation, or real-data claim. "
                       "Gated: real datasets/pretrained/paid/large downloads "
                       "require owner permission (licence/cost).",
    }

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="uai.stages5_8.run_experiments")
    parser.add_argument("--out", default="examples/stages5_8")
    args = parser.parse_args(argv)
    results = run_all()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    path = out / "results.json"
    path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    s5 = results["stage5_cross_module_failures"]
    s6 = results["stage6_planted_errors"]
    s8 = results["stage8_pipeline_generalization"]
    print(f"stage5 clean_passed={s5['clean_passed']} "
          f"all_faults_detected={s5['all_faults_detected']}")
    print(f"stage6 planted {s6['detected']}/{s6['planted']} "
          f"false_positives={s6['false_positives']}")
    print(f"stage8 pipeline {s8['ok']}/{s8['cases']} ok, "
          f"failures={s8['failure_count']}")
    print(f"wrote {path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
