"""Freeze manifest + anchoring + independence evidence (protocol v5).

V5 format (authoritative, as anchored stages 0-3): top-level
protocol/canonical_order/hash_chain_rule/append_only/entries/
chain_head; each entry name/stage/artifact/sha256/role/session_id/
timestamp_utc/prev_anchor_commit/prev_ots_proof_sha256/
prev_entry_hash/entry_hash, where
entry_hash = sha256(prev_entry_hash_hex_ascii + canonical_json(
entry_without_entry_hash, sort_keys, separators=(',',':'))),
genesis prev = 64 zeros. Append-only, canonical order,
non-decreasing timestamps, hash computed at append by the
appending side (builder_code hash computed from files by the
scorer/checker side, hash only, code not read).

Anchoring (v5 A1, declared stage 0, never substituted): per stage,
git commit of the manifest snapshot in this directory, then POST
of the raw 32-byte sha256 digest of that snapshot (hash only, no
content) to https://a.pool.opentimestamps.org/digest, proof saved
ots/stageN.ots, anchor ids recorded in anchors.json committed
after. A failed OTS submission is recorded honestly, never faked
or replaced by another mechanism; it caps independence.

Independence (v5 A1-A3, no bar lowered): complete only if every
stage through sealed_set (stage 6, the scoring-time bar; stage 7
scoring-report anchor + reviewer follow scoring and are checked
separately before any final PASS claim stands) is anchored in
order with OTS proofs present and hash-matching, the dev60
disclosure receipt precedes builder_code with received hashes
matching the anchored protocol/grammar/dev60/dev60_keys hashes,
artifact hashes match files, import audits pass both directions,
and session ids are present and pairwise distinct per role
(protocol author, grammar/checker author, builder, seed
holder/scorer, and reviewer when supplied). Anchors prove freeze
order/no-change-after-entry; they do not prove no side-channel
peeking.
"""
import ast
import hashlib
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request

CANONICAL = ["anchor_declaration", "protocol", "grammar", "dev60",
             "dev60_keys", "dev60_disclosure_receipt",
             "builder_code", "builder_capacity",
             "verifier_base_router", "verifier_generator",
             "verifier_checker", "verifier_rivals", "verifier_harness",
             "verifier_connection_gate", "verifier_manifest",
             "verifier_run", "verifier_selftest", "seed_commitment",
             "sealed_set", "scoring_report"]
OPTIONAL = {"seed_commitment_void1", "seed_commitment_void2"}
HASH_CHAIN_RULE = ("entry_hash = sha256(prev_entry_hash_hex_ascii + "
                   "canonical_json(entry_without_entry_hash, "
                   "sort_keys, separators=(',',':'))); genesis "
                   "prev = 64 zeros")
OTS_CALENDAR = "https://a.pool.opentimestamps.org/digest"
VERIFIER_LABELS = [label for label in CANONICAL
                   if label.startswith("verifier_")]
VERIFIER_FILES = {
    "verifier_base_router": "base_router.py",
    "verifier_generator": "generator.py",
    "verifier_checker": "checker.py",
    "verifier_rivals": "rivals.py",
    "verifier_harness": "harness.py",
    "verifier_connection_gate": "connection_gate.py",
    "verifier_manifest": "manifest.py",
    "verifier_run": "run.py",
    "verifier_selftest": "selftest.py",
}
ARTIFACT_FILES = {
    "anchor_declaration": "anchor_declaration.md",
    "protocol": "EXECUTIVE_ANCHOR_PROTOCOL.md",
    "grammar": "GRAMMAR.md",
    "dev60": "dev60.json",
    "dev60_keys": "dev60_keys.json",
    "builder_capacity": "builder_capacity.md",
    "sealed_set": "sealed.json",
    "scoring_report": "report.json",
}
ARTIFACT_FILES.update(VERIFIER_FILES)
_UUID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def _order(label):
    if label in OPTIONAL:
        return CANONICAL.index("sealed_set") - 0.5
    return CANONICAL.index(label)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def entry_hash(prev_entry_hash, entry_without_entry_hash):
    payload = prev_entry_hash + json.dumps(
        entry_without_entry_hash, sort_keys=True,
        separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def verify_entries(entries):
    """Hash chain + canonical order + non-decreasing timestamps."""
    prev = "0" * 64
    last_order = -1
    last_ts = ""
    seen = set()
    for entry in entries:
        name = entry.get("name")
        if name in seen or (name not in CANONICAL
                            and name not in OPTIONAL):
            return False
        seen.add(name)
        if _order(name) < last_order:
            return False
        last_order = _order(name)
        ts = entry.get("timestamp_utc", "")
        if ts < last_ts:
            return False
        last_ts = ts
        if entry.get("prev_entry_hash") != prev:
            return False
        body = {k: v for k, v in entry.items() if k != "entry_hash"}
        if entry_hash(prev, body) != entry.get("entry_hash"):
            return False
        prev = entry["entry_hash"]
    return True


class Manifest:
    """V5 append-only hash-chained freeze manifest."""

    def __init__(self, path):
        self.path = path
        self.data = {
            "protocol": "EXECUTIVE_ANCHOR_PROTOCOL v5",
            "canonical_order": list(CANONICAL),
            "hash_chain_rule": HASH_CHAIN_RULE,
            "append_only": True,
            "entries": [],
            "chain_head": "0" * 64,
        }
        if os.path.exists(path):
            with open(path) as fh:
                self.data = json.load(fh)
        self.entries = self.data["entries"]

    def get(self, name):
        for entry in self.entries:
            if entry["name"] == name:
                return entry
        return None

    def append(self, name, stage, role, session_id, artifact=None,
               artifact_path=None, supplied_hash=None,
               prev_anchor_commit=None, prev_ots_proof_sha256=None,
               extra=None):
        if name not in CANONICAL and name not in OPTIONAL:
            raise ValueError("unknown manifest label " + name)
        if self.get(name) is not None:
            raise ValueError("duplicate manifest label " + name)
        if self.entries and _order(name) < _order(
                self.entries[-1]["name"]):
            raise ValueError("manifest order violation at " + name)
        if not session_id or not _UUID.match(session_id):
            raise ValueError("exact session_id (uuid) required for "
                             + name)
        if artifact_path is not None:
            if not os.path.exists(artifact_path):
                raise ValueError("artifact missing " + artifact_path)
            digest = sha256_file(artifact_path)
            artifact = artifact or os.path.basename(artifact_path)
        elif supplied_hash:
            digest = supplied_hash
        else:
            raise ValueError("artifact_path or supplied_hash required")
        if stage >= 1 and not (prev_anchor_commit
                               and prev_ots_proof_sha256):
            raise ValueError("prev anchor pointers required stage>=1")
        timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if self.entries and timestamp < self.entries[-1].get(
                "timestamp_utc", ""):
            timestamp = self.entries[-1]["timestamp_utc"]
        prev = (self.entries[-1]["entry_hash"] if self.entries
                else "0" * 64)
        entry = {
            "name": name, "stage": stage, "artifact": artifact,
            "sha256": digest, "role": role, "session_id": session_id,
            "timestamp_utc": timestamp,
            "anchor_commit": None,
            "anchor_commit_note": (
                "stage-%d commit containing this manifest snapshot; "
                "recorded in anchors.json committed after (a commit "
                "cannot contain its own hash)" % stage),
            "ots_proof": "ots/stage%d.ots" % stage,
            "ots_proof_sha256": None,
            "ots_note": (
                "sha256 digest of this freeze_manifest.json snapshot "
                "submitted to OTS calendar after stage-%d commit; "
                "proof hash recorded in anchors.json committed after"
                % stage),
            "prev_anchor_commit": prev_anchor_commit,
            "prev_ots_proof_sha256": prev_ots_proof_sha256,
        }
        if extra:
            entry.update(extra)
        entry["prev_entry_hash"] = prev
        entry["entry_hash"] = entry_hash(prev, entry)
        self.entries.append(entry)
        self.data["chain_head"] = entry["entry_hash"]
        self._save()
        return entry

    def _save(self):
        self.data["entries"] = self.entries
        with open(self.path, "w") as fh:
            json.dump(self.data, fh, indent=2)
            fh.write("\n")

    def verify_chain(self):
        return (verify_entries(self.entries)
                and self.data.get("chain_head") == (
                    self.entries[-1]["entry_hash"] if self.entries
                    else "0" * 64))

    def snapshot_sha256(self):
        return sha256_file(self.path)


def git_anchor(directory, stage_label, files, author_name,
               author_email):
    """Commit `files` (relative to directory) as a stage snapshot.
    Returns commit hash; raises on failure (never invented)."""
    for name in files:
        subprocess.run(["git", "-C", directory, "add", name],
                       check=True, capture_output=True, timeout=60)
    subprocess.run(
        ["git", "-C", directory,
         "-c", "user.name=" + author_name,
         "-c", "user.email=" + author_email,
         "commit", "-q", "-m", stage_label],
        check=True, capture_output=True, timeout=60)
    out = subprocess.run(["git", "-C", directory, "rev-parse", "HEAD"],
                         check=True, capture_output=True, timeout=30,
                         text=True)
    return out.stdout.strip()


def ots_submit(digest_hex, proof_path):
    """POST raw 32-byte digest to the declared OTS calendar (hash
    only). On success saves proof binary; on failure returns the
    honest failure record and saves nothing."""
    record = {"ots_calendar": OTS_CALENDAR,
              "ots_digest_submitted": digest_hex,
              "ots_submitted_utc": time.strftime(
                  "%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    req = urllib.request.Request(
        OTS_CALENDAR, data=bytes.fromhex(digest_hex), method="POST",
        headers={"Content-Type": "application/octet-stream",
                 "Accept": "application/vnd.opentimestamps.v1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read()
            record["ots_http_status"] = resp.status
    except urllib.error.HTTPError as exc:
        record.update({"ots_http_status": exc.code,
                       "ots_error": "HTTPError %s" % exc.code,
                       "ots_proof": None, "ots_proof_sha256": None})
        return record
    except Exception as exc:  # recorded, never faked/substituted
        record.update({"ots_http_status": None,
                       "ots_error": "%s: %s" % (type(exc).__name__, exc),
                       "ots_proof": None, "ots_proof_sha256": None})
        return record
    os.makedirs(os.path.dirname(proof_path), exist_ok=True)
    with open(proof_path, "wb") as fh:
        fh.write(body)
    record.update({"ots_proof_bytes": len(body),
                   "ots_proof_sha256": hashlib.sha256(body).hexdigest()})
    return record


def record_anchor(anchors_path, stage_record):
    """Insert/replace a stage record in anchors.json."""
    with open(anchors_path) as fh:
        anchors = json.load(fh)
    anchors["recorded_utc"] = time.strftime(
        "%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    stages = [s for s in anchors.get("stages", [])
              if s.get("stage") != stage_record["stage"]]
    stages.append(stage_record)
    anchors["stages"] = sorted(stages, key=lambda s: s["stage"])
    with open(anchors_path, "w") as fh:
        json.dump(anchors, fh, indent=2)
        fh.write("\n")
    return anchors


def anchor_stage(directory, manifest, stage, stage_label, files,
                 author_name, author_email, role, session_id,
                 prev_anchor_commit, prev_ots_proof_sha256,
                 extra_record=None):
    """Commit manifest snapshot, OTS-submit its digest, record in
    anchors.json and commit that. Returns (stage_record,
    anchors_commit). OTS failure is recorded in the stage record."""
    commit = git_anchor(directory, stage_label, files, author_name,
                        author_email)
    snapshot = manifest.snapshot_sha256()
    proof_rel = "ots/stage%d.ots" % stage
    ots = ots_submit(snapshot, os.path.join(directory, proof_rel))
    record = {
        "stage": stage, "name": stage_label,
        "manifest_snapshot": "freeze_manifest.json",
        "manifest_snapshot_sha256": snapshot,
        "manifest_chain_head": manifest.data["chain_head"],
        "anchor_commit": commit,
        "commit_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                    time.gmtime()),
        "role": role, "session_id": session_id,
        "prev_anchor_commit": prev_anchor_commit,
        "prev_ots_proof_sha256": prev_ots_proof_sha256,
        "ots_proof": proof_rel if ots.get("ots_proof_sha256") else None,
    }
    record.update(ots)
    if extra_record:
        record.update(extra_record)
    anchors_path = os.path.join(directory, "anchors.json")
    record_anchor(anchors_path, record)
    anchor_files = ["anchors.json"]
    if record["ots_proof"]:
        anchor_files.append(proof_rel)
    anchors_commit = git_anchor(
        directory,
        "stage%d anchor ids: anchors.json + stage%d OTS proof "
        "(manifest digest %s...)" % (stage, stage, snapshot[:8]),
        anchor_files, author_name, author_email)
    return record, anchors_commit


def import_names_only(path):
    """AST-extract imported module names only. Used for the builder
    direction so no builder code is read or displayed by the
    checker author; only the import-name list is returned."""
    with open(path, "rb") as fh:
        tree = ast.parse(fh.read(), filename=os.path.basename(path))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.add(node.module)
    return sorted(names)


def builder_import_audit(uai_root, builder_entry):
    """Builder direction: hashes match the anchored builder_code
    entry (hash only) and no builder file imports a verifier-side
    module. Import names only are extracted; code is not read."""
    verifier_modules = {os.path.splitext(f)[0]
                        for f in VERIFIER_FILES.values()}
    files = {}
    imports = {}
    bad = {}
    for rel, expected in sorted(builder_entry.get("files", {}).items()):
        path = os.path.join(uai_root, rel)
        files[rel] = sha256_file(path) if os.path.exists(path) else None
        try:
            names = import_names_only(path)
        except Exception as exc:
            names = []
            bad[rel] = ["unparseable: %s" % type(exc).__name__]
        imports[rel] = names
        hits = [n for n in names
                if n.split(".")[0] in verifier_modules
                or "executive_anchor" in n
                or "executive_ledger" in n]
        if hits:
            bad[rel] = hits
    hashes_match = files == builder_entry.get("files", {})
    combined = canonical_sha256(files)
    return {
        "method": "sha256 hash-only vs anchored builder_code entry + "
                  "AST import-names-only extraction (builder code "
                  "not read/displayed by checker author)",
        "files": files, "hashes_match_entry": hashes_match,
        "combined_sha256": combined,
        "combined_matches_entry": combined == builder_entry.get("sha256"),
        "imports_by_file": imports,
        "verifier_module_imports": bad,
        "pass": bool(hashes_match and combined
                     == builder_entry.get("sha256") and not bad),
    }


def verifier_import_audit(directory):
    """Verifier direction: no verifier file imports the executive /
    builder package."""
    imports = {}
    bad = {}
    for label, filename in sorted(VERIFIER_FILES.items()):
        names = import_names_only(os.path.join(directory, filename))
        imports[filename] = names
        hits = [n for n in names
                if n == "src" or n.startswith("src.")
                or "newborn" in n or "executive" in n]
        if hits:
            bad[filename] = hits
    return {"imports_by_file": imports,
            "executive_package_imports": bad,
            "pass": not bad}


def _stage_record(anchors, stage):
    for record in anchors.get("stages", []):
        if record.get("stage") == stage:
            return record
    return None


def evaluate_independence(entries, anchors, directory, uai_root,
                          builder_code_unchanged=None,
                          reviewer_session_id=None,
                          through_stage=6):
    """Count independence evidence items (v5 A1-A3).

    established=True only if every item passes. Items requiring
    stages after `through_stage` (seed/sealed at stage 4 freeze,
    reviewer/stage-7 after scoring) count as not present until
    they exist, so a partial freeze never reads as complete."""
    by_name = {e["name"]: e for e in entries}
    names = [e["name"] for e in entries]

    def present(name):
        return name in by_name

    def before(a, b):
        return present(a) and present(b) and names.index(a) < names.index(b)

    receipt = by_name.get("dev60_disclosure_receipt", {})
    received = receipt.get("received_hashes", {})
    receipt_hashes_match = all(
        received.get(key) == by_name.get(entry, {}).get("sha256")
        for key, entry in (("protocol", "protocol"),
                           ("grammar", "grammar"),
                           ("dev60", "dev60"),
                           ("dev60_keys", "dev60_keys")))
    # Artifact hashes match files on disk (plain-file artifacts).
    artifact_mismatches = {}
    for name, filename in ARTIFACT_FILES.items():
        if name in by_name:
            path = os.path.join(directory, filename)
            actual = sha256_file(path) if os.path.exists(path) else None
            if actual != by_name[name].get("sha256"):
                artifact_mismatches[name] = actual
    builder_entry = by_name.get("builder_code", {})
    builder_audit = (builder_import_audit(uai_root, builder_entry)
                     if builder_entry else {"pass": False})
    verifier_audit = verifier_import_audit(directory)
    # Stage anchors 0..through_stage, in order, OTS proofs present.
    stage_records = [_stage_record(anchors, s)
                     for s in range(through_stage + 1)]
    anchors_in_order = all(stage_records)
    ots_ok = bool(stage_records) and all(stage_records)
    prev_pointers_ok = True
    git_order_ok = True
    if anchors_in_order:
        for stage, record in enumerate(stage_records):
            if not record.get("anchor_commit"):
                anchors_in_order = False
            proof = record.get("ots_proof")
            proof_path = (os.path.join(directory, proof)
                          if proof else None)
            if (record.get("ots_http_status") != 200 or not proof_path
                    or not os.path.exists(proof_path)
                    or sha256_file(proof_path)
                    != record.get("ots_proof_sha256")):
                ots_ok = False
            if stage >= 1:
                if record.get("manifest_snapshot_sha256") != \
                        record.get("ots_digest_submitted"):
                    ots_ok = False
                prev = stage_records[stage - 1]
                # anchors.json prev pointers, where recorded, must
                # match; the OTS-anchored manifest entries below
                # are the authoritative pointer check (stage-1
                # anchors record omitted the fields, its protocol
                # manifest entry carries them).
                if record.get("prev_anchor_commit") is not None and \
                        record.get("prev_anchor_commit") != \
                        prev.get("anchor_commit"):
                    prev_pointers_ok = False
                if record.get("prev_ots_proof_sha256") is not None \
                        and record.get("prev_ots_proof_sha256") != \
                        prev.get("ots_proof_sha256"):
                    prev_pointers_ok = False
            # Manifest entries of this stage point at the prev anchor.
            if stage >= 1:
                prev = stage_records[stage - 1]
                for entry in entries:
                    if entry.get("stage") == stage and (
                            entry.get("prev_anchor_commit")
                            != prev.get("anchor_commit")
                            or entry.get("prev_ots_proof_sha256")
                            != prev.get("ots_proof_sha256")):
                        prev_pointers_ok = False
        # Anchor commits exist in git history in stage order.
        if os.path.isdir(os.path.join(directory, ".git")):
            for earlier, later in zip(stage_records,
                                      stage_records[1:]):
                proc = subprocess.run(
                    ["git", "-C", directory, "merge-base",
                     "--is-ancestor", earlier["anchor_commit"],
                     later["anchor_commit"]],
                    capture_output=True, timeout=30)
                if proc.returncode != 0:
                    git_order_ok = False
        else:
            git_order_ok = False
    # Session ids per role, pairwise distinct.
    role_sessions = {
        "protocol_author": by_name.get("protocol", {}).get("session_id"),
        "grammar_checker_author":
            by_name.get("grammar", {}).get("session_id"),
        "builder": builder_entry.get("session_id"),
        "seed_holder_scorer":
            by_name.get("seed_commitment", {}).get("session_id"),
    }
    if reviewer_session_id is not None:
        role_sessions["reviewer"] = reviewer_session_id
    required_roles = ["protocol_author", "grammar_checker_author",
                      "builder"]
    if through_stage >= 5:
        required_roles.append("seed_holder_scorer")
    sessions_present = all(
        role_sessions.get(r) and _UUID.match(role_sessions[r])
        for r in required_roles)
    session_values = [v for v in role_sessions.values() if v]
    sessions_distinct = bool(
        sessions_present
        and len(session_values) == len(set(session_values))
        and (reviewer_session_id is None
             or _UUID.match(reviewer_session_id or "")))
    items = {
        "anchor_declaration_first_before_protocol":
            bool(names) and names[0] == "anchor_declaration"
            and before("anchor_declaration", "protocol"),
        "protocol_artifact_hashed": present("protocol"),
        "grammar_artifact_present": present("grammar"),
        "dev60_artifact_present": present("dev60"),
        "dev60_keys_artifact_present": present("dev60_keys"),
        "dev60_disclosure_receipt_before_builder_code":
            before("dev60_disclosure_receipt", "builder_code"),
        "dev60_receipt_received_hashes_match_anchored":
            bool(receipt) and receipt_hashes_match,
        "builder_code_hash_computed_from_files":
            bool(builder_entry.get("files"))
            and builder_audit.get("hashes_match_entry", False),
        "builder_capacity_hashed": present("builder_capacity"),
        "builder_code_unchanged_during_scoring":
            builder_code_unchanged is True,
        "verifier_artifacts_hashed_before_seed":
            all(present(label) for label in VERIFIER_LABELS)
            and (not present("seed_commitment") or all(
                before(label, "seed_commitment")
                for label in VERIFIER_LABELS)),
        "seed_commitment_before_sealed_set":
            before("seed_commitment", "sealed_set"),
        "sealed_set_hashed_before_scoring": present("sealed_set"),
        "manifest_canonical_order_chain_timestamps":
            verify_entries(entries),
        "artifact_hashes_match_files": not artifact_mismatches,
        "stage_anchors_0_to_%d_in_order" % through_stage:
            bool(anchors_in_order),
        "stage_anchor_commits_in_git_history_in_order": git_order_ok,
        "ots_proofs_present_hash_match_http200": bool(ots_ok),
        "prev_anchor_pointers_match": prev_pointers_ok,
        "verifier_import_audit_no_executive": verifier_audit["pass"],
        "builder_import_audit_no_verifier": builder_audit["pass"],
        "role_session_ids_present": sessions_present,
        "role_session_ids_pairwise_distinct": sessions_distinct,
    }
    established = all(items.values())
    return {
        "established": established,
        "items_present": sum(1 for v in items.values() if v),
        "items_required": len(items),
        "detail": {
            "items": items,
            "through_stage": through_stage,
            "manifest_labels": names,
            "role_sessions": role_sessions,
            "stage_anchor_commits": [
                r.get("anchor_commit") if r else None
                for r in stage_records],
            "ots_proof_sha256": [
                r.get("ots_proof_sha256") if r else None
                for r in stage_records],
            "artifact_mismatches": artifact_mismatches,
            "builder_import_audit": builder_audit,
            "verifier_import_audit": verifier_audit,
            "limits": [
                "Anchors prove freeze order and no-change-after-"
                "entry as of the OpenTimestamps calendar "
                "attestations; they do not prove no side-channel "
                "peeking. Role separation, import audits, "
                "builder-path exclusion, and reviewer refutation "
                "bound that risk; they do not erase it.",
                "Stage-7 scoring-report anchor and reviewer "
                "session/refutation follow scoring and must be "
                "checked before a final PASS claim stands; a "
                "missing/late anchor, session id, or receipt at "
                "any stage caps independence and PASS.",
                "Builder direction audit is hash-only plus "
                "import-names-only extraction; builder code was "
                "not read by the checker author.",
                ("Independence established through stage %d."
                 % through_stage) if established else
                "Independence NOT established: items above show "
                "exactly what is missing; PASS is capped "
                "regardless of bars.",
            ],
        },
    }
