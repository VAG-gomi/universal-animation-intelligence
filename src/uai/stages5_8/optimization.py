"""Stage 7 computational optimisation against a measured baseline.

Quality law: an optimisation counts only if its output quality is identical
to the baseline on clean AND planted-error inputs. Speed/memory are measured
on this CPU with repeated runs (median); no speedup is assumed or extrapolated
to other hardware, and no 700x-style claim is made.
Optimisations implemented:
 1. One-pass evaluator summary (joint limits + bone constancy + continuity +
    timing in a single frame loop, precomputed limits/bones).
 2. Validated-result cache keyed by canonical scene+frames hash (reuse only
    after full evaluation; cache hit returns identical findings).
 3. Screening stride + mandatory full verification (quality preserved by
    construction; screening alone is reported as detection-losing, per
    Stage-3 law).
Evidence: EXPERIMENTAL EVIDENCE (this machine, synthetic scenes).
"""
from __future__ import annotations
import copy, hashlib, json, math, statistics, time, tracemalloc
from typing import Any, Callable

from ..curves import sample_keyframes
from ..evaluate import BONE_LENGTH_TOLERANCE, MAX_JOINT_DELTA_DEG, evaluate
from ..planner import BONES, JOINT_LIMITS, parse_instruction

def evaluator_summary(findings: list[dict[str, Any]]) -> dict[str, Any]:
    return {"passed": sum(1 for f in findings if f["status"] == "pass"),
            "total": len(findings),
            "failed": sorted(f["requirement"] for f in findings
                             if f["status"] == "fail")}

def fast_evaluate_summary(scene: dict[str, Any],
                          frames: list[dict[str, Any]]) -> dict[str, Any]:
    """One-pass equivalent of the frame-level checks in evaluate().

    Covers joint_limits_respected, bone_lengths_constant, motion_continuity,
    timing_monotonic, exactly_two_wrist_endpoints. Schema/identity/coverage
    checks are scene-level and unchanged (run by caller once). Equivalence is
    tested against evaluate() on clean and planted inputs.
    """
    raw = ((scene.get("constraints") or {}).get("joint_limits")) or {}
    limits = dict(JOINT_LIMITS)
    for joint, bounds in raw.items():
        if joint in limits and isinstance(bounds, (list, tuple)) and len(bounds) == 2:
            limits[joint] = (float(bounds[0]), float(bounds[1]))
    joint_violations = 0
    max_bone_dev = 0.0
    max_delta = 0.0
    wrist_ok = bool(frames)
    monotonic = True
    prev_angles: dict[str, float] | None = None
    prev_t: float | None = None
    for frame in frames:
        angles = frame.get("angles") or {}
        for joint, deg in angles.items():
            lim = limits.get(joint)
            if lim is not None and (deg < lim[0] or deg > lim[1]):
                joint_violations += 1
        positions = frame.get("positions") or {}
        if "wrist_l" not in positions or "wrist_r" not in positions:
            wrist_ok = False
        for parent, child, length, _rest in BONES:
            p, c = positions.get(parent), positions.get(child)
            if p is not None and c is not None:
                dev = abs(math.hypot(c[0] - p[0], c[1] - p[1]) - length)
                if dev > max_bone_dev:
                    max_bone_dev = dev
        if prev_angles is not None:
            for joint in set(prev_angles) | set(angles):
                d = abs(float(angles.get(joint, 0.0))
                        - float(prev_angles.get(joint, 0.0)))
                if d > max_delta:
                    max_delta = d
        t = frame.get("t")
        if prev_t is not None and not (isinstance(t, (int, float)) and t > prev_t):
            monotonic = False
        prev_angles, prev_t = angles, t
    duration = scene.get("duration_s")
    spans = bool(frames) and frames[0].get("t") == 0 and (
        not isinstance(duration, (int, float))
        or abs(frames[-1].get("t", -1) - duration) < 1e-9)
    checks = {
        "joint_limits_respected": joint_violations == 0,
        "bone_lengths_constant": max_bone_dev <= BONE_LENGTH_TOLERANCE,
        "motion_continuity": max_delta <= MAX_JOINT_DELTA_DEG,
        "exactly_two_wrist_endpoints": wrist_ok,
        "timing_monotonic": monotonic and spans,
    }
    return {"checks": checks,
            "joint_violations": joint_violations,
            "max_bone_deviation": max_bone_dev,
            "max_delta_deg": max_delta,
            "failed": sorted(k for k, ok in checks.items() if not ok)}

class EvaluationCache:
    """Reuse only fully validated evaluations; key = canonical content hash."""
    def __init__(self) -> None:
        self._cache: dict[str, list[dict[str, Any]]] = {}
        self.hits = 0; self.misses = 0
    @staticmethod
    def _key(scene, frames) -> str:
        blob = json.dumps({"scene": scene, "frames": frames},
                          sort_keys=True, default=str).encode()
        return hashlib.sha256(blob).hexdigest()
    def evaluate(self, scene, frames):
        key = self._key(scene, frames)
        if key in self._cache:
            self.hits += 1
            return copy.deepcopy(self._cache[key])
        self.misses += 1
        findings = evaluate(scene, frames)
        self._cache[key] = copy.deepcopy(findings)
        return findings


class SceneEvaluationCache:
    """Cache sampled frames + findings keyed by canonical *scene* hash.

    Deterministic pipeline: identical scene -> identical frames/findings.
    Keying on the small scene (not the large frame list) is what makes reuse
    cheaper than recomputation; frame-hash keying was measured slower than
    evaluating and is retained above as a negative result.
    """
    def __init__(self) -> None:
        self._cache: dict[str, tuple[list, list]] = {}
        self.hits = 0; self.misses = 0
    @staticmethod
    def _key(scene) -> str:
        blob = json.dumps(scene, sort_keys=True, default=str).encode()
        return hashlib.sha256(blob).hexdigest()
    def run(self, scene):
        key = self._key(scene)
        if key in self._cache:
            self.hits += 1
            # Read-only contract: cached frames/findings are shared, caller
            # must not mutate (deepcopy was measured slower than recompute).
            return self._cache[key]
        self.misses += 1
        frames = sample_keyframes(scene["keyframes"], scene["fps"],
                                  scene["duration_s"])
        findings = evaluate(scene, frames)
        self._cache[key] = (frames, findings)
        return frames, findings

def _bench(fn: Callable[[], Any], repeats: int = 30) -> dict[str, Any]:
    times = []
    tracemalloc.start()
    for _ in range(repeats):
        start = time.perf_counter(); fn()
        times.append((time.perf_counter() - start) * 1000.0)
    _current, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    return {"repeats": repeats, "median_ms": statistics.median(times),
            "min_ms": min(times), "peak_traced_bytes": peak}

def _workload():
    scene = parse_instruction("wave then bow", character_id="miss_shy_lady",
                              identity_anchors=["anchor"])
    from ..stage3.creative import build_compound_scene
    scene = build_compound_scene("wave then bow")
    scene["character"] = {"id": "miss_shy_lady", "identity_anchors": ["anchor"]}
    frames = sample_keyframes(scene["keyframes"], scene["fps"],
                              scene["duration_s"])
    planted = copy.deepcopy(frames)
    planted[len(planted) // 2 + 1]["angles"]["elbow_r"] = 999.0
    return scene, frames, planted

def optimization_experiment(repeats: int = 30) -> dict[str, Any]:
    scene, frames, planted = _workload()
    # Quality equivalence first (clean + planted), speed second.
    base_clean = evaluator_summary(evaluate(scene, frames))
    base_planted = evaluator_summary(evaluate(scene, planted))
    frame_reqs = {"joint_limits_respected", "bone_lengths_constant",
                  "motion_continuity", "exactly_two_wrist_endpoints",
                  "timing_monotonic"}
    fast_clean = fast_evaluate_summary(scene, frames)
    fast_planted = fast_evaluate_summary(scene, planted)
    equivalence = {
        "clean_failed_match": fast_clean["failed"] ==
            sorted(set(base_clean["failed"]) & frame_reqs),
        "planted_failed_match": fast_planted["failed"] ==
            sorted(set(base_planted["failed"]) & frame_reqs),
        "planted_detected_by_both": "joint_limits_respected" in fast_planted["failed"]
            and "joint_limits_respected" in base_planted["failed"],
    }
    cache = EvaluationCache()
    first = cache.evaluate(scene, frames); second = cache.evaluate(scene, frames)
    scene_cache = SceneEvaluationCache()
    sf1, sfind1 = scene_cache.run(scene); sf2, sfind2 = scene_cache.run(scene)
    cache_quality = {"frame_hash_cache_identical": first == second,
                     "scene_cache_identical": sf1 == sf2 and sfind1 == sfind2,
                     "scene_cache_hits": scene_cache.hits,
                     "scene_cache_misses": scene_cache.misses}
    # Screening quality: stride-4 alone misses the planted single frame;
    # screening + full verification preserves quality (Stage-3 law).
    stride = 4
    screen_failed = evaluator_summary(evaluate(scene, planted[::stride]))["failed"]
    full_failed = base_planted["failed"]
    screening = {"stride": stride,
                 "screening_alone_failed": screen_failed,
                 "screening_alone_misses_planted":
                     "joint_limits_respected" not in screen_failed,
                 "full_verification_failed": full_failed,
                 "law": "screening is triage only; full check before any pass claim"}
    bench = {
        "baseline_evaluate": _bench(lambda: evaluate(scene, frames), repeats),
        "fast_summary": _bench(lambda: fast_evaluate_summary(scene, frames), repeats),
        "frame_hash_cache_hit": _bench(lambda: cache.evaluate(scene, frames), repeats),
        "scene_cache_hit": _bench(lambda: scene_cache.run(scene), repeats),
        "sample_plus_evaluate": _bench(
            lambda: evaluate(scene, sample_keyframes(
                scene["keyframes"], scene["fps"], scene["duration_s"])), repeats),
        "sample_keyframes": _bench(
            lambda: sample_keyframes(scene["keyframes"], scene["fps"],
                                     scene["duration_s"]), repeats),
    }
    base_ms = bench["baseline_evaluate"]["median_ms"]
    for name in ("fast_summary", "frame_hash_cache_hit"):
        bench[name]["speedup_vs_baseline_median"] = (
            base_ms / bench[name]["median_ms"] if bench[name]["median_ms"] else None)
    bench["scene_cache_hit"]["speedup_vs_sample_plus_evaluate_median"] = (
        bench["sample_plus_evaluate"]["median_ms"]
        / bench["scene_cache_hit"]["median_ms"])
    return {"workload": {"frames": len(frames), "duration_s": scene["duration_s"],
                         "fps": scene["fps"]},
            "quality_equivalence": equivalence,
            "cache_quality": cache_quality,
            "screening": screening,
            "benchmarks": bench,
            "evidence_class": "EXPERIMENTAL EVIDENCE (this CPU, synthetic scene)",
            "bound": "timings are machine- and load-dependent medians; "
                     "quality equivalence is the claim, speedup is observed "
                     "locally only; no general or 700x claim"}
