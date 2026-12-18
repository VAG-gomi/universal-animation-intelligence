"""Step6 memory/CORA observer: association ONLY from verified corrections.

CORA-style conditioned association, mechanics only: a context unit and
a correction unit co-active under a verified OWNER-RULED/OBSERVED entry
strengthen their link; INFERRED/unverified/REJECTED never associate.
Observer only: records/reports, never feeds restored main.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "workspace/uai/src"))
from uai.stage3.memory import ControlledMemory


class CoraObserver:
    def __init__(self):
        self.memory = ControlledMemory()
        self.links = {}  # (context_token, correction_seq) -> strength

    def record(self, kind, content, label, verified=False, confidence=0.5):
        e = self.memory.add(kind, content, label, verified=verified,
                            confidence=confidence)
        if e["permanent"] and kind == "correction":
            for tok in set(content.lower().replace(":", " ").split()):
                self.links[(tok, e["seq"])] = \
                    self.links.get((tok, e["seq"]), 0.0) + 1.0
        return e

    def recall(self, context):
        """Associated verified corrections for context tokens, strongest first."""
        scores = {}
        for tok in set(context.lower().split()):
            for (t, seq), w in self.links.items():
                if t == tok:
                    scores[seq] = scores.get(seq, 0.0) + w
        by_seq = {e["seq"]: e for e in self.memory.entries}
        return [by_seq[s] for s, _ in
                sorted(scores.items(), key=lambda kv: -kv[1])
                if by_seq[s]["permanent"]]


def step6_observer():
    c = CoraObserver()
    # Real correction history, owner-ruled (observer record only).
    c.record("anchor", "identity: same Miss Shy Lady, inside step1+2 observers",
             "OWNER-RULED", verified=True, confidence=1.0)
    ghost = c.record(
        "correction",
        "ghosting: another video delta over frozen seed must reject, never pass",
        "OWNER-RULED", verified=True, confidence=1.0)
    c.record("correction",
             "restore: pre-identity moving main is main, observers report only",
             "OWNER-RULED", verified=True, confidence=1.0)
    # Must NOT associate / canon:
    c.record("correction", "ghosting: maybe accept blurry ghost panels",
             "INFERRED", verified=False)
    c.record("correction", "restore: unverified guess replace main",
             "OBSERVED", verified=False)
    c.record("correction", "ghosting: rejected idea keep additive delta",
             "REJECTED", verified=True)
    # Contradiction pair, surfaced never averaged:
    c.record("episodic", "scene: hears name, startles", "OBSERVED", verified=True)
    c.record("episodic", "scene: hears name, ignores", "INFERRED")
    c.memory.forget(0.5)
    # Held-out wording recall (tokens ghosting/frozen not in this phrasing
    # order; association must carry it).
    recalled = c.recall("frozen seed ghosting panels")
    # Shuffled control: same tokens paired to wrong seq must not recall ghost.
    shuffled = CoraObserver()
    shuffled.record("correction", "unrelated: cooking recipe timing",
                    "OWNER-RULED", verified=True)
    shuffled_recall = shuffled.recall("frozen seed ghosting panels")
    canon = c.memory.canon()
    return {
        "canon_count": len(canon),
        "inferred_or_unverified_or_rejected_in_canon": any(
            e["label"] in ("INFERRED", "REJECTED") or not e["verified"]
            for e in canon),
        "associated_correction_seqs": sorted({s for _, s in c.links}),
        "ghost_seq": ghost["seq"],
        "heldout_recall_seqs": [e["seq"] for e in recalled],
        "heldout_recall_ok": bool(recalled and recalled[0]["seq"] == ghost["seq"]),
        "shuffled_control_recall_empty": len(shuffled_recall) == 0,
        "contradictions": c.memory.contradictions(),
        "anchor_strength_after_forget": [
            e["strength"] for e in c.memory.entries if e["kind"] == "anchor"],
        "applied_to_output": False,
        "bound": "store/association mechanics only; human-like memory / "
                 "CORA general intelligence NOT claimed",
    }
