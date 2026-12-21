"""Invariance variants (v1 section 6): presentation-shuffled and
renamed-engine, full routing decision compared."""
import copy
import random

from base_router import node_hash
from checker import decision_signature


def shuffled_variant(task, rng):
    variant = copy.deepcopy(task)
    rng.shuffle(variant["goals"])
    rng.shuffle(variant["engines"])
    rng.shuffle(variant["constraints"])
    rng.shuffle(variant["state_slots"])
    if variant.get("edit"):
        rng.shuffle(variant["edit"]["prior_goals"])
        rng.shuffle(variant["edit"]["prior_engines"])
        rng.shuffle(variant["edit"]["prior_constraints"])
        rng.shuffle(variant["edit"]["prior_plan"])
    return variant


def renamed_variant(task, rng, used_ids):
    variant = copy.deepcopy(task)
    mapping = {}
    for engine in variant["engines"]:
        while True:
            new_id = "%012x" % rng.getrandbits(48)
            if new_id not in used_ids:
                used_ids.add(new_id)
                break
        mapping[engine["engine_id"]] = new_id
        engine["engine_id"] = new_id
    if variant.get("edit"):
        for engine in variant["edit"]["prior_engines"]:
            if engine["engine_id"] in mapping:
                engine["engine_id"] = mapping[engine["engine_id"]]
        for node in variant["edit"]["prior_plan"]:
            if node["engine_id"] in mapping:
                node["engine_id"] = mapping[node["engine_id"]]
                node["hash"] = node_hash(node)
    return variant, mapping


def compare(tasks, original_results, variant_results, variant_tasks,
            mappings=None):
    match = 0
    mismatches = []
    for i, task in enumerate(tasks):
        original = decision_signature(task, original_results[i])
        mapping = mappings[i] if mappings else None
        # map renamed engine ids in variant decision back via class/caps
        # already in signature; kept/conflict/recomputed ids unchanged
        variant = decision_signature(variant_tasks[i], variant_results[i])
        if original == variant:
            match += 1
        else:
            mismatches.append(task["task_id"])
    return {"match": match, "mismatches": mismatches}


def remap_key(key, mapping):
    """Hidden failure schedule follows renamed engine identities."""
    import copy as _copy
    new_key = _copy.deepcopy(key)
    new_key["failures"] = {
        gid: {mapping.get(eid, eid): mode for eid, mode in modes.items()}
        for gid, modes in key.get("failures", {}).items()}
    return new_key
