"""Freeze manifest (B6): append-only, canonical order, hash chain,
timestamp = append time. External anchors are recorded when present;
their absence is reported, never invented after the fact."""
import hashlib
import json
import os
import time

CANONICAL = ["protocol", "grammar", "dev60", "dev60_keys", "builder_code",
             "builder_capacity", "verifier_base_router",
             "verifier_generator", "verifier_checker", "verifier_rivals",
             "verifier_harness", "verifier_connection_gate",
             "verifier_manifest", "verifier_run", "verifier_selftest",
             "seed_commitment", "sealed_set", "scoring_report"]
# void regenerations insert seed_commitment_void1/2 before sealed_set
OPTIONAL = {"dev60_keys", "builder_capacity",
            "seed_commitment_void1", "seed_commitment_void2"}


def _order(label):
    if label.startswith("seed_commitment_void"):
        return CANONICAL.index("sealed_set") - 0.5
    return CANONICAL.index(label)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class Manifest:
    def __init__(self, path):
        self.path = path
        self.entries = []
        if os.path.exists(path):
            with open(path) as fh:
                self.entries = json.load(fh)["entries"]

    def append(self, label, role, artifact_path=None, supplied_hash=None,
               note=None):
        if label not in CANONICAL and label not in OPTIONAL:
            raise ValueError("unknown manifest label " + label)
        if any(e["label"] == label for e in self.entries):
            raise ValueError("duplicate manifest label " + label)
        if self.entries and _order(label) < _order(self.entries[-1]["label"]):
            raise ValueError("manifest order violation at " + label)
        if artifact_path is not None:
            if not os.path.exists(artifact_path):
                raise ValueError("artifact missing " + artifact_path)
            digest = sha256_file(artifact_path)
        elif supplied_hash:
            digest = supplied_hash
        else:
            raise ValueError("artifact or supplied hash required")
        prev = self.entries[-1]["entry_hash"] if self.entries else "GENESIS"
        timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if self.entries and timestamp < self.entries[-1]["timestamp"]:
            timestamp = self.entries[-1]["timestamp"]
        entry = {"label": label, "role": role, "sha256": digest,
                 "artifact": artifact_path, "timestamp": timestamp,
                 "prev_entry_hash": prev, "note": note,
                 "external_anchor": None}
        entry["entry_hash"] = hashlib.sha256(json.dumps(
            entry, sort_keys=True).encode()).hexdigest()
        self.entries.append(entry)
        self._save()
        return entry

    def _save(self):
        with open(self.path, "w") as fh:
            json.dump({"entries": self.entries}, fh, indent=2)

    def verify_chain(self):
        prev = "GENESIS"
        for entry in self.entries:
            if entry["prev_entry_hash"] != prev:
                return False
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()
                              ).hexdigest() != entry["entry_hash"]:
                return False
            prev = entry["entry_hash"]
        return True
