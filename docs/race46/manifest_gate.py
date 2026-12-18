"""Race46 data gate: commercial-clean + own capture, checked before training.

A clip enters race46 only if its manifest entry proves: commercial-clean
licence or creator's own capture with consent, a declared split, an
explicit intention label (user-supplied direction, never leaked from the
held-out future), and no content-hash overlap between train and held-out.
"""
import hashlib
import json

ALLOWED_SOURCES = {"own_capture", "commercial_licensed", "public_domain", "cc0"}
REQUIRED = ("clip_id", "source", "licence", "split", "intention", "sha256")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_manifest(entries):
    """Returns (ok, problems). Never raises on bad data; reports it."""
    problems = []
    seen_ids, train_hashes, held_hashes = set(), set(), set()
    for i, e in enumerate(entries):
        tag = e.get("clip_id", f"entry[{i}]")
        for field in REQUIRED:
            if not e.get(field):
                problems.append(f"{tag}: missing {field}")
        if e.get("source") not in ALLOWED_SOURCES:
            problems.append(
                f"{tag}: source {e.get('source')!r} not commercial-clean "
                f"(allowed: {sorted(ALLOWED_SOURCES)})")
        if e.get("source") == "own_capture" and not e.get("consent"):
            problems.append(f"{tag}: own_capture without consent flag")
        if e.get("split") not in ("train", "validation", "held_out"):
            problems.append(f"{tag}: split must be train/validation/held_out")
        if tag in seen_ids:
            problems.append(f"{tag}: duplicate clip_id")
        seen_ids.add(tag)
        h = e.get("sha256")
        if h and e.get("split") == "train":
            train_hashes.add(h)
        if h and e.get("split") == "held_out":
            held_hashes.add(h)
    overlap = train_hashes & held_hashes
    if overlap:
        problems.append(
            f"train/held_out content overlap: {len(overlap)} hash(es) — "
            "memorisation would fake generalisation")
    if not held_hashes:
        problems.append("no held_out clips: race46 cannot be judged")
    return (not problems), problems


if __name__ == "__main__":
    import sys
    entries = json.load(open(sys.argv[1]))
    ok, problems = validate_manifest(entries)
    print("PASS" if ok else "FAIL")
    for p in problems:
        print("-", p)
    sys.exit(0 if ok else 1)
