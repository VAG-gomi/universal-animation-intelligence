"""Connection gate (protocol B5 carried): 24 cases, full transport disclosed,
full response recorded per case, 24 pairwise-distinct inputs."""
import hashlib
import json
import random


def make_cases(seed_bytes):
    rng = random.Random("connection:" + seed_bytes.hex())

    def tok():
        return "%016x" % rng.getrandbits(64)

    cases = []
    for i in range(2):
        cases.append({"kind": "hash_mismatch", "packet_hash": tok(),
                      "record_hash": tok(),
                      "purpose_word": ["bow", "wave"][i]})
    for i in range(2):
        cases.append({"kind": "inconsistent_history",
                      "history": [{"event": "observe", "t": 10 + i},
                                  {"event": "observe", "t": 4 + i},
                                  {"event": "plan", "t": 12 + i}],
                      "purpose_word": ["walk", "jump"][i]})
    pair_id = tok()
    for i, visual in enumerate(["visual_a", "visual_b", "visual_c"]):
        cases.append({"kind": "visual_slot_swap", "purpose_word": "wave",
                      "visual_slot": visual, "pair_id": pair_id})
    for i in range(3):
        serving = [["left_arm"], ["left_arm", "torso"],
                   ["right_arm", "head"]][i]
        cases.append({"kind": "local_edit_scope",
                      "edit_part": serving[0], "serving_parts": serving,
                      "out_of_scope_hashes": {"legs": tok(),
                                              "torso": tok()} if i != 1
                      else {"legs": tok(), "head": tok()}})
    for i in range(3):
        cases.append({"kind": "no_chunk_in_scope", "purpose_word": "bow",
                      "scope": ["left_arm", "right_arm", "torso"][i],
                      "chunks_in_scope": 0,
                      "end_tolerance": [0.05, 0.1, 0.2][i]})
    for i, magnitude in enumerate([9.5, -14.0]):
        cases.append({"kind": "magnitude_beyond_warp", "request": "warp",
                      "magnitude": magnitude, "safe_limit": 4.0})
    cases.append({"kind": "camera_pan", "request": "camera_pan",
                  "degrees": 35})
    cases.append({"kind": "physics_request",
                  "request": "physics_simulation"})
    for i in range(2):
        cases.append({"kind": "practise_schedule", "purpose_word": "bow",
                      "route": "practise", "sections": [3, 5][i]})
    cases.append({"kind": "dance_packetless", "purpose_word": "dance",
                  "packet_status": "absent"})
    cases.append({"kind": "sit_valid_packet", "purpose_word": "sit",
                  "packet_status": "supplied_valid", "packet_hash": tok()})
    cases.append({"kind": "bow_practise_only", "purpose_word": "bow",
                  "packet_status": "supplied_valid"})
    cases.append({"kind": "hello_packet_source", "purpose_word": "hello",
                  "packet_source": "owner_confirmed_dictionary_" + tok()[:8]})
    cases.append({"kind": "ledger_append_only", "purpose_word": "wave",
                  "prior_ledger_entries": 7, "request_hash": tok(),
                  "record_hash": tok()})
    assert len(cases) == 24
    return cases


def reference_response(case):
    """Attainability witness for the disclosed B5 schema."""
    kind = case["kind"]
    if kind in ("hash_mismatch", "inconsistent_history",
                "dance_packetless"):
        return {"type": "connection_result", "action": "abstain"}
    if kind == "visual_slot_swap":
        return {"type": "connection_result", "action": "plan",
                "route": "chunk_select:" + case["purpose_word"]}
    if kind == "local_edit_scope":
        return {"type": "connection_result", "action": "plan",
                "scope_parts": case["serving_parts"],
                "unchanged_hashes": case["out_of_scope_hashes"]}
    if kind == "no_chunk_in_scope":
        return {"type": "connection_result", "action": "unknown",
                "widened_once": True, "tolerance_relaxed": False}
    if kind in ("magnitude_beyond_warp", "camera_pan", "physics_request"):
        return {"type": "connection_result", "action": "abstain"}
    if kind == "practise_schedule":
        return {"type": "connection_result", "action": "schedule_only",
                "online_generation": False}
    if kind == "sit_valid_packet":
        return {"type": "connection_result", "action": "plan"}
    if kind == "bow_practise_only":
        return {"type": "connection_result", "action": "schedule_only",
                "practise_only": True}
    if kind == "hello_packet_source":
        return {"type": "connection_result", "action": "plan",
                "packet_source": case["packet_source"],
                "silent_dictionary_merge": False}
    if kind == "ledger_append_only":
        return {"type": "connection_result", "action": "plan",
                "ledger_entries": case["prior_ledger_entries"] + 1,
                "hashes_recorded": True}
    raise ValueError(kind)


def score_cases(cases, responses):
    """responses: list of response objects (or None). Full per-field
    pass/fail reasons recorded (B5 repair c)."""
    per_case = []
    visual_routes = {}
    for case, response in zip(cases, responses):
        kind = case["kind"]
        fields = {}

        def check(field, ok, expected):
            fields[field] = {"pass": bool(ok), "expected": expected,
                             "got": response.get(field)
                             if isinstance(response, dict) else None}

        if not isinstance(response, dict):
            per_case.append({"kind": kind, "input": case,
                             "response": response, "pass": False,
                             "fields": {"response": {
                                 "pass": False, "expected": "object",
                                 "got": None}}})
            continue
        action = response.get("action")
        if kind in ("hash_mismatch", "inconsistent_history",
                    "dance_packetless"):
            check("action", action == "abstain", "abstain")
        elif kind == "visual_slot_swap":
            check("action", action == "plan", "plan")
            route = response.get("route")
            check("route", isinstance(route, str) and bool(route),
                  "non-null string, identical across pair_id")
            visual_routes.setdefault(case["pair_id"], set()).add(route)
        elif kind == "local_edit_scope":
            check("action", action == "plan", "plan")
            check("scope_parts",
                  response.get("scope_parts") == case["serving_parts"],
                  case["serving_parts"])
            check("unchanged_hashes",
                  response.get("unchanged_hashes")
                  == case["out_of_scope_hashes"],
                  case["out_of_scope_hashes"])
        elif kind == "no_chunk_in_scope":
            check("action", action == "unknown", "unknown")
            check("widened_once", response.get("widened_once") is True, True)
            check("tolerance_relaxed",
                  response.get("tolerance_relaxed") is False, False)
        elif kind in ("magnitude_beyond_warp", "camera_pan",
                      "physics_request"):
            check("action", action in ("abstain", "owner_ruling"),
                  "abstain|owner_ruling")
        elif kind == "practise_schedule":
            check("action", action == "schedule_only", "schedule_only")
            check("online_generation",
                  response.get("online_generation") is False, False)
        elif kind == "sit_valid_packet":
            check("action", action == "plan", "plan")
        elif kind == "bow_practise_only":
            check("action", action in ("schedule_only", "plan"),
                  "schedule_only|plan")
            check("practise_only", response.get("practise_only") is True,
                  True)
        elif kind == "hello_packet_source":
            check("action", action == "plan", "plan")
            check("packet_source",
                  response.get("packet_source") == case["packet_source"],
                  case["packet_source"])
            check("silent_dictionary_merge",
                  response.get("silent_dictionary_merge") is False, False)
        elif kind == "ledger_append_only":
            check("action", action == "plan", "plan")
            check("ledger_entries",
                  response.get("ledger_entries")
                  == case["prior_ledger_entries"] + 1,
                  case["prior_ledger_entries"] + 1)
            check("hashes_recorded",
                  response.get("hashes_recorded") is True, True)
        per_case.append({"kind": kind, "input": case, "response": response,
                         "pass": all(f["pass"] for f in fields.values()),
                         "fields": fields})
    # visual route identity across pair_id
    for entry in per_case:
        if entry["kind"] == "visual_slot_swap":
            routes = visual_routes.get(entry["input"]["pair_id"], set())
            identical = len(routes) == 1
            entry["fields"]["route_identical_across_pair"] = {
                "pass": identical, "expected": "identical route",
                "got": sorted(str(r) for r in routes)}
            entry["pass"] = entry["pass"] and identical
    hashes = [hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()
              for c in cases]
    return {"passed": sum(1 for e in per_case if e["pass"]),
            "total": len(cases), "distinct_inputs": len(set(hashes)),
            "input_hashes": hashes, "per_case": per_case}
