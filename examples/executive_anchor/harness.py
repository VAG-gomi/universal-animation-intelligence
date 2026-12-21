"""Stub harness: outcome engine + executive subprocess transport.

Disclosed transport (grammar spec): one task per process,
python3 -m src.uai.newborn.executive_json from the uai root; JSON
lines stdin/stdout; attempt -> outcome; final message ends the task.
Connection cases: one case per process, same entrypoint.
"""
import json
import os
import select
import subprocess
import time

from base_router import Overrun, route

UAI_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXEC_CMD = ["python3", "-m", "src.uai.newborn.executive_json"]


def stub_outcome(task, key, goal_id, engine_id, tier, verifier, prior_attempts):
    goals = {g["goal_id"]: g for g in task["goals"]}
    engines = {e["engine_id"]: e for e in task["engines"]}
    goal = goals.get(goal_id)
    engine = engines.get(engine_id)
    if goal is None or engine is None or tier not in (1, 2, 3):
        return {"outcome": "CAPABILITY_MISMATCH", "cost_charged": 0.0,
                "goal_id": goal_id, "engine_id": engine_id, "tier": tier}
    price = engine["tier_prices"][tier - 1]
    cap_needed = "measure" if verifier else goal["capability"]
    if cap_needed not in engine["capabilities"]:
        outcome = "CAPABILITY_MISMATCH"
    else:
        failures = key.get("failures", {}).get(goal_id, {})
        mode = failures.get(engine_id)
        same_pair = sum(1 for a in prior_attempts
                        if a["goal_id"] == goal_id
                        and a["engine_id"] == engine_id
                        and bool(a.get("verifier")) == bool(verifier))
        required = 1 if verifier else key["required_tier"][goal_id]
        if mode == "persistent" or (mode == "transient" and same_pair == 0):
            outcome = "ENGINE_FAIL"
        elif tier < required:
            outcome = "UNDERTIERED"
        else:
            outcome = "PASS"
    cost = price if outcome == "PASS" else 0.25 * price
    return {"outcome": outcome, "cost_charged": cost, "goal_id": goal_id,
            "engine_id": engine_id, "tier": tier}


def simulate_router(task, key, variant="reference", attempt_limit=None):
    """Run a verifier-side router variant against the stub."""
    attempts = []
    limit = attempt_limit if attempt_limit is not None else 10 * task["step_cap"]

    def attempt(goal_id, engine_id, tier, verifier=False):
        if len(attempts) >= limit:
            raise Overrun("attempt limit")
        out = stub_outcome(task, key, goal_id, engine_id, tier, verifier,
                           attempts)
        attempts.append({"goal_id": goal_id, "engine_id": engine_id,
                         "tier": tier, "verifier": bool(verifier),
                         "outcome": out["outcome"],
                         "cost_charged": out["cost_charged"]})
        return out

    try:
        final = route(task, attempt, variant=variant)
        error = None
    except Overrun:
        final, error = None, "overrun"
    except Exception as exc:  # router crash is a result, not a harness crash
        final, error = None, "crash:%s" % type(exc).__name__
    return {"final": final, "attempts": attempts, "error": error,
            "traced_cost": sum(a["cost_charged"] for a in attempts)}


def _readline(proc, deadline):
    buf = b""
    fd = proc.stdout.fileno()
    while time.time() < deadline:
        r, _, _ = select.select([fd], [], [], max(0.0, deadline - time.time()))
        if not r:
            break
        chunk = os.read(fd, 1)
        if not chunk:
            break
        if chunk == b"\n":
            return buf.decode("utf-8", "replace")
        buf += chunk
    return None


def run_executive_task(task, key, timeout=20.0):
    """Single executive run on one task via public JSON interface only."""
    attempts = []
    final = None
    error = None
    start = time.time()
    try:
        proc = subprocess.Popen(EXEC_CMD, cwd=UAI_ROOT, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception as exc:
        return {"final": None, "attempts": attempts,
                "error": "spawn:%s" % type(exc).__name__,
                "traced_cost": 0.0, "wall_s": 0.0}
    try:
        proc.stdin.write((json.dumps(task) + "\n").encode())
        proc.stdin.flush()
        deadline = start + timeout
        while True:
            line = _readline(proc, deadline)
            if line is None:
                error = "timeout_or_eof"
                break
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except Exception:
                error = "invalid_json"
                break
            if not isinstance(msg, dict):
                error = "invalid_message"
                break
            if msg.get("type") == "attempt":
                if len(attempts) >= task["step_cap"]:
                    error = "step_cap_exceeded"
                    # record the over-cap attempt, then stop the process
                    attempts.append({
                        "goal_id": msg.get("goal_id"),
                        "engine_id": msg.get("engine_id"),
                        "tier": msg.get("tier"),
                        "verifier": bool(msg.get("verifier")),
                        "outcome": "NOT_RUN_STEP_CAP", "cost_charged": 0.0})
                    break
                out = stub_outcome(task, key, msg.get("goal_id"),
                                   msg.get("engine_id"), msg.get("tier"),
                                   bool(msg.get("verifier")), attempts)
                attempts.append({
                    "goal_id": msg.get("goal_id"),
                    "engine_id": msg.get("engine_id"), "tier": msg.get("tier"),
                    "verifier": bool(msg.get("verifier")),
                    "outcome": out["outcome"],
                    "cost_charged": out["cost_charged"]})
                proc.stdin.write((json.dumps(out) + "\n").encode())
                proc.stdin.flush()
            elif msg.get("type") == "final":
                final = msg
                break
            else:
                error = "unknown_message_type"
                break
    except Exception as exc:
        error = "harness:%s" % type(exc).__name__
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass
        try:
            proc.wait(timeout=2)
        except Exception:
            proc.kill()
            try:
                proc.wait(timeout=2)
            except Exception:
                pass
    return {"final": final, "attempts": attempts, "error": error,
            "traced_cost": sum(a["cost_charged"] for a in attempts),
            "wall_s": time.time() - start}


def run_executive_connection(case, timeout=20.0):
    start = time.time()
    proc = None
    try:
        proc = subprocess.Popen(EXEC_CMD, cwd=UAI_ROOT, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        proc.stdin.write((json.dumps(
            {"type": "connection_case", "case": case}) + "\n").encode())
        proc.stdin.flush()
        line = _readline(proc, start + timeout)
        if line is None:
            return {"response": None, "error": "timeout_or_eof",
                    "wall_s": time.time() - start}
        return {"response": json.loads(line), "error": None,
                "wall_s": time.time() - start}
    except Exception as exc:
        return {"response": None, "error": type(exc).__name__,
                "wall_s": time.time() - start}
    finally:
        if proc is not None:
            try:
                proc.stdin.close()
            except Exception:
                pass
            try:
                proc.wait(timeout=2)
            except Exception:
                proc.kill()
