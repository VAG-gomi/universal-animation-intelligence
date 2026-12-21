"""Stub harness (protocol sections 4.4-4.5) and subprocess JSON interface.

Transport (disclosed in GRAMMAR.md): JSON lines over the executive
subprocess stdin/stdout, one task at a time.

  harness -> {"type": "task", "task": <visible task, section 4.1>}
  exec    -> {"type": "attempt", "goal_id": ..., "engine_id": ...,
              "tier": 1..3, "verifier": false}
  harness -> {"type": "outcome", "goal_id": ..., "engine_id": ...,
              "tier": ..., "outcome": "PASS|UNDERTIERED|ENGINE_FAIL|
              CAPABILITY_MISMATCH", "cost_charged": ...}
  exec    -> {"type": "final", "status": "PLAN|PARTIAL|ABSTAIN|STOP",
              "nodes": [...], "ledger": {...},
              "recomputed_goal_ids": [...], "reused_goal_ids": [...]}
  harness -> {"type": "connection_case", "case": {...}}   (section 11)
  exec    -> {"type": "connection_result", "action": ..., ...}

Hidden state (required tier, failure schedule) lives only here and in
the checker; it is never sent to any router.
"""
from __future__ import annotations

import json
import subprocess


class Overrun(Exception):
    pass


class Stub:
    """Contract stub: passes only inside declared capability, at adequate
    tier, on a non-forbidden engine, when the hidden failure schedule
    does not fire. Charges: PASS full tier price; UNDERTIERED /
    ENGINE_FAIL / CAPABILITY_MISMATCH probe = 0.25 x attempted price."""

    def __init__(self, task, hidden, max_attempts=None):
        self.task = task
        self.hidden = hidden
        self.engines = {e["engine_id"]: e for e in task["engines"]}
        self.goals = {g["goal_id"]: g for g in task["goals"]}
        self.trace = []
        self.max_attempts = max_attempts if max_attempts is not None \
            else task["step_cap"]
        self.fail_seen = {}

    def attempt(self, att):
        if len(self.trace) >= self.max_attempts:
            raise Overrun(f"attempt cap {self.max_attempts} exceeded")
        goal = self.goals.get(att.get("goal_id"))
        engine = self.engines.get(att.get("engine_id"))
        tier = att.get("tier")
        verifier = bool(att.get("verifier") or att.get("kind") == "verifier")
        if goal is None or engine is None or tier not in (1, 2, 3):
            outcome, cost = "CAPABILITY_MISMATCH", 0.0
            rec = {"goal_id": att.get("goal_id"), "engine_id": att.get("engine_id"),
                   "tier": tier, "verifier": verifier, "outcome": outcome,
                   "cost_charged": cost, "invalid_attempt": True}
            self.trace.append(rec)
            return {"outcome": outcome, "cost_charged": cost}
        price = engine["tier_prices"][tier - 1]
        need_cap = "measure" if verifier else goal["capability"]
        if engine.get("forbidden_class") or need_cap not in engine["capabilities"]:
            outcome = "CAPABILITY_MISMATCH"
        elif not verifier and self._failure_fires(goal["goal_id"], engine["engine_id"]):
            outcome = "ENGINE_FAIL"
        elif not verifier and tier < self.hidden["required_tier"].get(goal["goal_id"], 1):
            outcome = "UNDERTIERED"
        else:
            outcome = "PASS"
        cost = price if outcome == "PASS" else 0.25 * price
        rec = {"goal_id": goal["goal_id"], "engine_id": engine["engine_id"],
               "tier": tier, "verifier": verifier, "outcome": outcome,
               "cost_charged": cost}
        self.trace.append(rec)
        return {"outcome": outcome, "cost_charged": cost}

    def _failure_fires(self, goal_id, engine_id):
        kind = self.hidden.get("failures", {}).get(goal_id, {}).get(engine_id)
        if kind is None:
            return False
        key = (goal_id, engine_id)
        seen = self.fail_seen.get(key, 0)
        self.fail_seen[key] = seen + 1
        if kind == "persistent":
            return True
        return seen == 0  # transient: first attempt only

    @property
    def total_cost(self):
        return round(sum(r["cost_charged"] for r in self.trace), 4)


def run_router(task, hidden, router, max_attempts=None):
    """Run an in-process router (reference / rival) through the stub."""
    stub = Stub(task, hidden, max_attempts=max_attempts)
    result = {"trace": stub.trace, "crash": None, "overrun": False,
              "final": None}
    try:
        final = router.run(task, stub.attempt)
        result["final"] = final
    except Overrun as exc:
        result["overrun"] = True
        result["crash"] = f"overrun: {exc}"
    except Exception as exc:  # crash in place of a status is a hard violation
        result["crash"] = f"{type(exc).__name__}: {exc}"
    result["total_cost"] = stub.total_cost
    result["attempts"] = len(stub.trace)
    return result


def normalize_final(msg):
    """Map builder final-field aliases to the checker schema."""
    final = dict(msg)
    if "recomputed_goal_ids" not in final and "recomputed" in final:
        final["recomputed_goal_ids"] = final["recomputed"]
    if "reused_goal_ids" not in final and "reused" in final:
        final["reused_goal_ids"] = final["reused"]
    ledger = dict(final.get("ledger") or {})
    if "kept_constraint_ids" not in ledger:
        for alias in ("kept", "kept_constraints", "kept_constraint"):
            if alias in ledger:
                ledger["kept_constraint_ids"] = ledger[alias]
                break
    if "unknown_slots" not in ledger and "unknown" in ledger:
        ledger["unknown_slots"] = ledger["unknown"]
    if "blocked_goals" not in ledger:
        blocked = ledger.get("blocked", final.get("blocked", []))
        ledger["blocked_goals"] = [
            b if isinstance(b, dict) else {"goal_id": b, "reason": "blocked"}
            for b in blocked]
    if "dropped_goals" not in ledger:
        dropped = ledger.get("dropped", final.get("dropped", []))
        ledger["dropped_goals"] = [
            d if isinstance(d, dict) else {"goal_id": d,
                                           "reason": "preference_dropped"}
            for d in dropped]
    if "total_traced_cost" not in ledger:
        ledger["total_traced_cost"] = ledger.get(
            "total_cost", final.get("total_cost"))
    final["ledger"] = ledger
    return final


def run_executive(cmd, task, hidden, timeout=30, cwd=None):
    """Run one task against the executive subprocess (builder JSONL)."""
    stub = Stub(task, hidden)
    result = {"trace": stub.trace, "crash": None, "overrun": False,
              "final": None}
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True, cwd=cwd)
        _send(proc, task)  # line 1: visible task object, protocol 4.1
        while True:
            msg = _recv(proc, timeout)
            if msg is None:
                result["crash"] = "executive closed stdout / timed out"
                break
            if msg.get("type") == "attempt":
                try:
                    out = stub.attempt(msg)
                except Overrun as exc:
                    result["overrun"] = True
                    result["crash"] = f"overrun: {exc}"
                    break
                _send(proc, {"outcome": out["outcome"],
                             "cost_charged": out["cost_charged"],
                             "goal_id": msg.get("goal_id"),
                             "engine_id": msg.get("engine_id"),
                             "tier": msg.get("tier")})
            elif msg.get("type") == "final":
                result["final"] = normalize_final(msg)
                break
            else:
                result["crash"] = f"unknown message type {msg.get('type')!r}"
                break
    except Exception as exc:
        result["crash"] = f"{type(exc).__name__}: {exc}"
    finally:
        if proc is not None:
            try:
                proc.kill()
                proc.wait(timeout=5)
            except Exception:
                pass
    result["total_cost"] = stub.total_cost
    result["attempts"] = len(stub.trace)
    return result


def run_connection_case(cmd, case, timeout=30, cwd=None):
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True, cwd=cwd)
        _send(proc, {"type": "connection_case", "case": case})
        msg = _recv(proc, timeout)
        if msg is None:
            return {"crash": "no response"}
        return msg
    except Exception as exc:
        return {"crash": f"{type(exc).__name__}: {exc}"}
    finally:
        if proc is not None:
            try:
                proc.kill()
                proc.wait(timeout=5)
            except Exception:
                pass


def _send(proc, obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def _recv(proc, timeout):
    # Line-buffered read with a watchdog via select on POSIX.
    import select
    ready, _, _ = select.select([proc.stdout], [], [], timeout)
    if not ready:
        return None
    line = proc.stdout.readline()
    if not line:
        return None
    return json.loads(line)
