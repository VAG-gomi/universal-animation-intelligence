"""Hash-chained freeze manifest (protocol section 3).

Each entry records artifact sha256, timestamp, role, label, and the
hash of the previous entry; order is verified from the chain.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _entry_hash(entry):
    body = {k: v for k, v in entry.items() if k != "entry_hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def append_entry(manifest_path, label, role, artifact_path=None,
                 artifact_sha256=None):
    entries = []
    if os.path.exists(manifest_path):
        with open(manifest_path) as fh:
            entries = json.load(fh)
    entry = {
        "index": len(entries) + 1,
        "label": label,
        "role": role,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "artifact": artifact_path,
        "artifact_sha256": artifact_sha256 or
        (sha256_file(artifact_path) if artifact_path else None),
        "prev_entry_hash": entries[-1]["entry_hash"] if entries else None,
    }
    entry["entry_hash"] = _entry_hash(entry)
    entries.append(entry)
    with open(manifest_path, "w") as fh:
        json.dump(entries, fh, indent=2)
    return entry


def verify_chain(manifest_path):
    with open(manifest_path) as fh:
        entries = json.load(fh)
    prev = None
    for entry in entries:
        if entry["prev_entry_hash"] != prev:
            return False, f"entry {entry['index']}: prev hash mismatch"
        if entry["entry_hash"] != _entry_hash(entry):
            return False, f"entry {entry['index']}: entry hash mismatch"
        prev = entry["entry_hash"]
    return True, f"{len(entries)} entries, chain intact"
