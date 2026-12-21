"""Freeze manifest (L5): append-only, canonical order, hash chain,
timestamp = append time, external anchor identifier recorded in the
following entry. Anchor mechanism is declared in
anchor_declaration.md before sealing; anchors are local git commits
containing the manifest snapshot (bound stated in the declaration
and report: not a third-party timestamp, declared after protocol
and builder work had begun, so independence is not established)."""
import hashlib
import json
import os
import subprocess
import time

CANONICAL = ["anchor_declaration", "protocol", "grammar", "dev60",
             "dev60_keys", "builder_code", "builder_capacity",
             "verifier_base_router", "verifier_generator",
             "verifier_checker", "verifier_rivals", "verifier_harness",
             "verifier_connection_gate", "verifier_manifest",
             "verifier_run", "verifier_selftest", "seed_commitment",
             "sealed_set", "scoring_report"]
OPTIONAL = {"seed_commitment_void1", "seed_commitment_void2"}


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
               note=None, external_anchor=None):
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
                 "external_anchor": external_anchor}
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


def git_anchor(directory, stage):
    """Commit the current freeze_manifest.json + anchor declaration
    snapshot to the local git repository in directory. Returns the
    commit hash, or None on failure (recorded, never invented)."""
    try:
        if not os.path.isdir(os.path.join(directory, ".git")):
            subprocess.run(["git", "init", "-q", directory],
                           check=True, capture_output=True, timeout=30)
        for name in ("freeze_manifest.json", "anchor_declaration.md"):
            path = os.path.join(directory, name)
            if os.path.exists(path):
                subprocess.run(["git", "-C", directory, "add", name],
                               check=True, capture_output=True, timeout=30)
        subprocess.run(
            ["git", "-C", directory,
             "-c", "user.name=executive-ledger-scorer",
             "-c", "user.email=scorer@localhost",
             "commit", "-q", "--allow-empty",
             "-m", "executive ledger anchor: " + stage],
            check=True, capture_output=True, timeout=30)
        out = subprocess.run(["git", "-C", directory, "rev-parse", "HEAD"],
                             check=True, capture_output=True, timeout=30,
                             text=True)
        return out.stdout.strip()
    except Exception:
        return None
