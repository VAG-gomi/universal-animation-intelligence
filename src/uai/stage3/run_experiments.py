"""Run all Stage 3 experiments; write JSON evidence. Usage:
PYTHONPATH=src python3 -m uai.stage3.run_experiments --out examples/stage3"""
from __future__ import annotations
import argparse, json
from pathlib import Path
from ..planner import parse_instruction
from . import anatomy, correction, creative, executive, identity, memory, motion, physics, temporal

def run_all() -> dict:
    scene=creative.build_compound_scene("wave then bow then shy_hide")
    broken=parse_instruction("wave"); broken["keyframes"][1]["angles"]["elbow_r"]=999.0
    return {
     "evidence_status":"Stage 3 modules IMPLEMENTATION + synthetic EXPERIMENTAL EVIDENCE; UAI NOT claimed",
     "anatomy":{"construction_sheet":anatomy.construction_sheet(),
                "gate_default_pose":anatomy.validate_anatomy(),
                "gate_hidden_hand":anatomy.validate_anatomy(hands=[anatomy.hand_pose("fist","l",visible=False),anatomy.hand_pose("open_palm","r")])},
     "motion_representation":motion.representation_experiment(),
     "motion_predictor_learned":motion.predictor_experiment(),
     "temporal":{"chart":temporal.timing_chart("wave"),
                 "overlap":temporal.schedule_overlap([{"name":"wave","start_s":0,"duration_s":2},{"name":"bow","start_s":1.5,"duration_s":2}])},
     "physics":{"projectile_bounces":physics.projectile()["bounces"],
                "stylised_mode":physics.projectile(stylised_gravity_scale=0.4)["mode"],
                "hair_max_segment_error":physics.hair_chain(wind=2.0)["max_segment_error"],
                "squash":physics.squash_stretch(-0.3)},
     "identity":identity.separation_experiment(),
     "creative":{"compound":creative.parse_compound("wave then bow while reaching"),
                 "capacitor_shy_charge5":creative.capacitor_plan("miss_shy_lady",5),
                 "capacitor_genki_charge5":creative.capacitor_plan("genki",5)},
     "correction":{"broken_wave_passed_after":correction.correct_scene(broken)["passed"],
                   "total":correction.correct_scene(broken)["total"],
                   "log":correction.correct_scene(broken)["log"]},
     "memory":memory.memory_experiment(),
     "executive":{"route":executive.route("animate_action"),
                  "selective":executive.selective_evaluation_experiment(parse_instruction("wave"))},
    }

def main(argv=None):
    p=argparse.ArgumentParser(); p.add_argument("--out",default="examples/stage3"); a=p.parse_args(argv)
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    data=run_all(); (out/"stage3_results.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    print(json.dumps({"written":str(out/"stage3_results.json"),
        "anatomy_gate":data["anatomy"]["gate_default_pose"]["anatomy_gate"],
        "identity_separation":data["identity"]["separation_holds"],
        "learned_params":data["motion_predictor_learned"]["total_parameters"],
        "learned_beats_both":{k:v["learned_beats_both_baselines"] for k,v in data["motion_predictor_learned"]["results"].items()},
        "representation_winners":{k:v["winner"] for k,v in data["motion_representation"]["families"].items() if "winner" in v},
        "correction":f"{data['correction']['broken_wave_passed_after']}/{data['correction']['total']}"},indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
