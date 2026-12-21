"""Hash-chained freeze manifest, appended AT each freeze event (v2 A5).

Enforced in code: append-only; caller supplies no timestamp/hash
(timestamp=now UTC, hash computed from the file now); labels follow
canonical order, each at most once; timestamps non-decreasing.
Reconstruction at scoring time is refused / fails verification.
"""
from __future__ import annotations
import hashlib, json, os
from datetime import datetime, timezone

ORDER = ["protocol", "grammar", "dev60", "dev60_keys",
         "builder_code", "builder_capacity",
         "verifier_base_router", "verifier_generator", "verifier_checker",
         "verifier_rivals", "verifier_harness", "verifier_connection_gate",
         "verifier_manifest", "verifier_run", "verifier_selftest",
         "seed_commitment", "seed_commitment_void1", "seed_commitment_void2",
         "sealed_set", "scoring_report"]
ROLES = {"protocol": "verifier", "grammar": "verifier", "dev60": "verifier",
         "dev60_keys": "verifier", "builder_code": "builder",
         "builder_capacity": "builder", "sealed_set": "verifier",
         "scoring_report": "verifier"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _entry_hash(entry):
    body = {k: v for k, v in entry.items() if k != "entry_hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def load(manifest_path):
    if not os.path.exists(manifest_path):
        return []
    with open(manifest_path) as fh:
        return json.load(fh)


def append_entry(manifest_path, label, role, artifact_path):
    if label not in ORDER:
        raise ValueError(f"unknown freeze label {label!r}")
    expected = ROLES.get(label)
    if label.startswith("seed_commitment"):
        expected = "seed_holder"
    elif label.startswith("verifier_"):
        expected = "verifier"
    if expected and role != expected:
        raise ValueError(f"label {label} requires role {expected}, got {role}")
    if not artifact_path or not os.path.isfile(artifact_path):
        raise ValueError(f"artifact must exist at freeze time: {artifact_path}")
    entries = load(manifest_path)
    ok, msg = verify_entries(entries)
    if not ok:
        raise ValueError(f"existing manifest invalid, refusing append: {msg}")
    labels = [e["label"] for e in entries]
    if label in labels:
        raise ValueError(f"duplicate freeze label {label}; a changed "
                         "artifact is a new protocol version")
    if entries and ORDER.index(label) < max(ORDER.index(x) for x in labels):
        raise ValueError(f"freeze label {label} out of canonical order; "
                         "append at each event, do not reconstruct")
    entry = {"index": len(entries) + 1, "label": label, "role": role,
             "timestamp_utc": datetime.now(timezone.utc).isoformat(),
             "artifact": artifact_path,
             "artifact_sha256": sha256_file(artifact_path),
             "prev_entry_hash": entries[-1]["entry_hash"] if entries else None}
    entry["entry_hash"] = _entry_hash(entry)
    entries.append(entry)
    with open(manifest_path, "w") as fh:
        json.dump(entries, fh, indent=2)
    return entry


def verify_entries(entries):
    prev, prev_ts, seen, last = None, None, set(), -1
    for entry in entries:
        if entry["label"] not in ORDER:
            return False, f"entry {entry.get('index')}: unknown label"
        if entry["label"] in seen:
            return False, f"entry {entry['index']}: duplicate label"
        seen.add(entry["label"])
        if ORDER.index(entry["label"]) < last:
            return False, f"entry {entry['index']}: out of canonical order"
        last = ORDER.index(entry["label"])
        if prev_ts and entry["timestamp_utc"] < prev_ts:
            return False, f"entry {entry['index']}: timestamp backwards"
        prev_ts = entry["timestamp_utc"]
        if entry["prev_entry_hash"] != prev:
            return False, f"entry {entry['index']}: prev hash mismatch"
        if entry["entry_hash"] != _entry_hash(entry):
            return False, f"entry {entry['index']}: entry hash mismatch"
        prev = entry["entry_hash"]
    return True, f"{len(entries)} entries, chain intact, order canonical"


def verify_chain(manifest_path):
    return verify_entries(load(manifest_path))


def require_labels(manifest_path, labels):
    entries = load(manifest_path)
    ok, msg = verify_entries(entries)
    if not ok:
        raise ValueError(f"manifest invalid: {msg}")
    missing = [x for x in labels if x not in {e["label"] for e in entries}]
    if missing:
        raise ValueError(f"manifest missing freeze entries {missing}")
    return entries
