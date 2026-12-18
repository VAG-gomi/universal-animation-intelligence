"""Stage 8 generalisation on unseen synthetic combinations.

Held-out axes: characters (descriptor profiles), styles (timing/amplitude/
hand/stylised gravity), scene contexts (gravity/wind), instruction wordings
and compound orders, fps/segment durations, and motion-trajectory families
never used in training (chirp, damped oscillation, circular, piecewise).
Novel verbs are negative probes: the keyword planner is expected to record
them as unknown and default to idle — counted as a limitation, never a pass.
No real character/style/scene generalisation is claimed; owner eye and
licensed real data remain gated.
Evidence: EXPERIMENTAL EVIDENCE (synthetic, disjoint combinations).
"""
from __future__ import annotations
import itertools, math, random
from typing import Any

from ..stage3 import motion
from .integration import CHARACTERS, SCENE_CONTEXTS, STYLES, run_pipeline

# Unseen wordings: known verbs in new templates/orders (held-out combinations)
INSTRUCTIONS: list[tuple[str, list[str]]] = [
    ("please wave gently now", ["wave"]),
    ("bow then wave", ["bow", "wave"]),
    ("reach then hide", ["reach", "shy_hide"]),
    ("wait then bow then wave", ["idle", "bow", "wave"]),
    ("hide then reach then bow", ["shy_hide", "reach", "bow"]),
    ("standing then waving", ["idle", "wave"]),
    ("bowing then reaching then hiding", ["bow", "reach", "shy_hide"]),
    ("wave while bow", ["wave"]),  # parallel segment recorded, sequential wave
]
NOVEL_VERB_PROBES = ["she dances gracefully", "he jumps over the ribbon",
                     "she spins in a circle", "he claps twice"]

def pipeline_generalization(max_cases: int = 96) -> dict[str, Any]:
    combos = list(itertools.product(sorted(CHARACTERS), sorted(STYLES),
                                    sorted(SCENE_CONTEXTS)))
    rng = random.Random(20261217)  # fixed seed, disjoint from earlier stages
    rng.shuffle(combos)
    rows = []
    for i, (character, style, context) in enumerate(combos[:max_cases]):
        instruction, expected_actions = INSTRUCTIONS[i % len(INSTRUCTIONS)]
        fps = (12, 24, 30)[i % 3]
        segment_s = (1.5, 2.0, 2.5)[i % 3]
        charge = i % 6
        r = run_pipeline(instruction, character_id=character, style=style,
                         scene_context=context, fps=fps, segment_s=segment_s,
                         charge=charge)
        got = r["stages"].get("creative", {}).get("actions")
        action_ok = got == expected_actions
        rows.append({"character": character, "style": style, "context": context,
                     "instruction": instruction, "fps": fps,
                     "segment_s": segment_s, "charge": charge,
                     "expected_actions": expected_actions, "got_actions": got,
                     "action_ok": action_ok, "pipeline_passed": r["passed"],
                     "failed_requirements": r["failed_requirements"],
                     "ok": bool(r["passed"] and action_ok)})
    def stratum(key):
        out: dict[str, dict[str, int]] = {}
        for row in rows:
            b = out.setdefault(str(row[key]), {"cases": 0, "ok": 0})
            b["cases"] += 1; b["ok"] += int(row["ok"])
        return out
    probes = []
    for text in NOVEL_VERB_PROBES:
        r = run_pipeline(text)
        probes.append({"instruction": text,
                       "got_actions": r["stages"].get("creative", {}).get("actions"),
                       "unknown_words": r["stages"].get("scene", {}).get("unknown_words"),
                       "counted_as": "limitation (novel verb not understood), not a pass"})
    failures = [r for r in rows if not r["ok"]]
    return {"cases": len(rows), "ok": sum(1 for r in rows if r["ok"]),
            "pass_rate": (sum(1 for r in rows if r["ok"]) / len(rows)) if rows else 0.0,
            "by_character": stratum("character"), "by_style": stratum("style"),
            "by_context": stratum("context"), "by_instruction": stratum("instruction"),
            "failures": failures[:20], "failure_count": len(failures),
            "novel_verb_probes": probes,
            "seed": 20261217,
            "evidence_class": "EXPERIMENTAL EVIDENCE (unseen synthetic combinations)",
            "bound": "descriptor/skeleton pipeline only; combinations are new, "
                     "components are the same; no real-world generalisation claim"}

# --- Unseen motion families (never in ridge training: sine/arc seeds 200-215)
def unseen_trajectory(family: str, seed: int, n: int = 64) -> list[tuple[float, float]]:
    rng = random.Random(seed); ph = rng.uniform(0, 6.28); amp = rng.uniform(0.3, 0.6)
    if family == "chirp":
        return [(0.02 * t, amp * math.sin(0.05 * t + 0.004 * t * t + ph))
                for t in range(n)]
    if family == "damped":
        return [(0.02 * t, amp * math.exp(-0.03 * t) * math.sin(0.35 * t + ph))
                for t in range(n)]
    if family == "circular":
        return [(amp * math.cos(0.12 * t + ph), amp * math.sin(0.12 * t + ph))
                for t in range(n)]
    if family == "piecewise_ramp":
        return [(0.01 * t if t < n // 2 else 0.01 * (n // 2) + 0.04 * (t - n // 2),
                 amp if t >= n // 3 else 0.0) for t in range(n)]
    raise ValueError(family)

UNSEEN_FAMILIES = ("chirp", "damped", "circular", "piecewise_ramp")

def motion_generalization(seeds=range(9000, 9008)) -> dict[str, Any]:
    train = [motion.trajectory(f, s) for f in ("sine", "arc")
             for s in range(200, 216)]
    model = motion.RidgePredictor().fit(train)
    results = {}
    for fam in UNSEEN_FAMILIES:
        errs = {"ridge_learned": [], "persistence": [], "linear_extrapolation": []}
        recon = []
        for seed in seeds:
            traj = unseen_trajectory(fam, seed)
            recon.append(motion._mse(motion._keyframe_recon(traj, 8), traj))
            for t in range(4, len(traj)):
                errs["ridge_learned"].append(
                    motion._mse([model.predict_one(traj[:t])], [traj[t]]))
                errs["persistence"].append(motion._mse([traj[t-1]], [traj[t]]))
                errs["linear_extrapolation"].append(motion._mse(
                    [(2 * traj[t-1][0] - traj[t-2][0],
                      2 * traj[t-1][1] - traj[t-2][1])], [traj[t]]))
        mean = {k: sum(v) / len(v) for k, v in errs.items()}
        results[fam] = {"mean_mse": mean,
                        "sparse_keyframe_recon_mse_budget8": sum(recon) / len(recon),
                        "learned_beats_both_baselines":
                            mean["ridge_learned"] < min(mean["persistence"],
                                                        mean["linear_extrapolation"])}
    return {"training": "synthetic sine/arc seeds 200-215 (Stage 3, unchanged)",
            "test": "unseen families chirp/damped/circular/piecewise_ramp, seeds 9000-9007",
            "trainable_parameters": model.parameter_count,
            "non_trainable_parameters": 0, "total_parameters": model.parameter_count,
            "imported_parameters": 0,
            "results": results,
            "evidence_class": "EXPERIMENTAL EVIDENCE (unseen synthetic families)",
            "bound": "per-family result only; losing families are kept, not tuned on"}
