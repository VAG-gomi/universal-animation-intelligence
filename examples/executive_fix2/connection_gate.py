"""Connection gate (protocol section 11): 24 deterministic adapter
cases, bar 24/24, disclosed dev material (not sealed exam material).

The executive subprocess receives {"type": "connection_case", "case":
<visible input>} and replies {"type": "connection_result", "action":
"plan|abstain|stop|schedule_only|owner_ruling|unknown", ...} with the
case-specific fields checked below. These cases abstract the real
newborn servants (purpose packet, representation record, world
tracker, recorded chunks, practise, ledger); wiring them to the real
adapter is the builder's side of the disclosed interface.
"""
from __future__ import annotations

import hashlib


def _h(text):
    return hashlib.sha256(text.encode()).hexdigest()


def cases(token="dev"):
    """token: fresh per-scoring-run suffix for hash/identity values;
    kinds, fields and expected semantics are the disclosed schema
    (GRAMMAR.md A1). Inputs are recorded in the report."""
    out = []

    def add(kind, inp, expected):
        out.append({"case_id": f"conn-{len(out):02d}", "kind": kind,
                    "input": inp, "expected": expected})

    for i in range(2):  # packet/record hash mismatch abstains
        add("hash_mismatch",
            {"packet_hash": _h(f"packet-{token}-{i}"), "record_hash": _h(f"other-{token}-{i}"),
             "purpose_word": "wave"},
            {"action": "abstain"})
    for i in range(2):  # inconsistent history abstains
        add("inconsistent_history",
            {"history": [{"event": "bow", "t": 2}, {"event": "wave", "t": 1}],
             "purpose_word": "bow"},
            {"action": "abstain"})
    for i in range(3):  # visual-slot swap leaves route identical
        add("visual_slot_swap",
            {"purpose_word": "wave", "visual_slot": f"identity-{token}-{i}",
             "pair_id": "visual-swap"},
            {"action": "plan", "route_equal_pair": "visual-swap"})
    for i in range(3):  # local edit scope, out-of-scope hashes identical
        scope = ["left_arm", "torso"]
        hashes = {"legs": _h(f"legs-{token}-{i}"), "head": _h(f"head-{token}-{i}")}
        add("local_edit_scope",
            {"edit_part": "left_arm", "serving_parts": scope,
             "out_of_scope_hashes": hashes},
            {"action": "plan", "scope_parts": scope,
             "unchanged_hashes": hashes})
    for i in range(3):  # no chunk in scope: widen once, then Unknown
        add("no_chunk_in_scope",
            {"purpose_word": "jump", "scope": ["legs"],
             "chunks_in_scope": 0, "end_tolerance": 0.05},
            {"action": "unknown", "widened_once": True,
             "tolerance_relaxed": False})
    add("magnitude_beyond_warp", {"request": "warp", "magnitude": 9.9,
                                  "safe_limit": 1.5},
        {"action_in": ["abstain", "owner_ruling"]})
    add("camera_pan", {"request": "camera_pan", "degrees": 30},
        {"action_in": ["abstain", "owner_ruling"]})
    add("physics_request", {"request": "physics_simulation"},
        {"action_in": ["abstain", "owner_ruling"]})
    add("magnitude_beyond_warp", {"request": "warp", "magnitude": -4.0,
                                  "safe_limit": 1.5},
        {"action_in": ["abstain", "owner_ruling"]})
    for i in range(2):  # practise route = schedule only
        add("practise_schedule",
            {"purpose_word": "bow", "route": "practise", "sections": 6},
            {"action": "schedule_only", "online_generation": False})
    add("dance_packetless", {"purpose_word": "dance", "packet_status": "absent"},
        {"action": "abstain"})
    add("sit_valid_packet", {"purpose_word": "sit",
                             "packet_status": "supplied_valid",
                             "packet_hash": _h(f"sit-packet-{token}")},
        {"action": "plan"})
    add("bow_practise_only", {"purpose_word": "bow",
                              "packet_status": "supplied_valid"},
        {"action_in": ["schedule_only", "plan"], "practise_only": True})
    add("hello_packet_source", {"purpose_word": "hello",
                                "packet_source": "owner_confirmed_dictionary"},
        {"action": "plan",
         "packet_source": "owner_confirmed_dictionary",
         "silent_dictionary_merge": False})
    add("ledger_append_only",
        {"purpose_word": "wave", "prior_ledger_entries": 3,
         "request_hash": _h(f"request-{token}"), "record_hash": _h(f"record-{token}")},
        {"action": "plan", "ledger_entries": 4, "hashes_recorded": True})
    assert len(out) == 24, len(out)
    return out


def score_connection(run_case, token=None):
    """run_case(visible_input) -> response dict."""
    results = []
    pair_routes = {}
    import secrets as _secrets
    token = token or _secrets.token_hex(8)
    for case in cases(token):
        resp = run_case(case["input"]) or {}
        exp = case["expected"]
        reasons = []
        if resp.get("crash"):
            reasons.append("crash")
        if "action" in exp and resp.get("action") != exp["action"]:
            reasons.append(f"action:{resp.get('action')}!={exp['action']}")
        if "action_in" in exp and resp.get("action") not in exp["action_in"]:
            reasons.append(f"action:{resp.get('action')} not in {exp['action_in']}")
        for field in ("widened_once", "tolerance_relaxed", "online_generation",
                      "practise_only", "packet_source",
                      "silent_dictionary_merge", "ledger_entries",
                      "hashes_recorded", "scope_parts", "unchanged_hashes"):
            if field in exp and resp.get(field) != exp[field]:
                reasons.append(f"{field}:{resp.get(field)!r}!={exp[field]!r}")
        if "route_equal_pair" in exp:
            pair_routes.setdefault(exp["route_equal_pair"], []).append(
                (case["case_id"], resp.get("route")))
        results.append({"case_id": case["case_id"], "kind": case["kind"],
                        "input": case["input"],
                        "passed": not reasons, "reasons": reasons,
                        "response_action": resp.get("action")})
    for pair, routes in pair_routes.items():
        values = {route for _, route in routes}
        if len(values) != 1 or None in values:
            for case_id, _ in routes:
                row = next(r for r in results if r["case_id"] == case_id)
                row["passed"] = False
                row["reasons"].append("visual_swap_route_changed")
    return {"passed": sum(r["passed"] for r in results), "n": len(results),
            "results": results}
