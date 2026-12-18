"""Stage 3.8 Controlled memory (Stage 4 mechanism, tested separately here).

Provenance labels; INFERRED never canon; single instruction never permanent;
anchors absolute under forgetting; contradictions surfaced, not averaged.
"""
from __future__ import annotations
from typing import Any
LABELS=("OWNER-RULED","OBSERVED","INFERRED","REJECTED")

class ControlledMemory:
    def __init__(self): self.entries=[]; self._seq=0
    def add(self, kind: str, content: str, label: str, verified: bool=False,
            confidence: float=0.5) -> dict[str,Any]:
        if label not in LABELS: raise ValueError(label)
        if kind not in ("episodic","emotional","creative_decision","correction","anchor"):
            raise ValueError(kind)
        self._seq+=1
        e={"seq":self._seq,"kind":kind,"content":content,"label":label,
           "verified":verified,"confidence":confidence,
           "permanent": bool(verified and label in ("OWNER-RULED","OBSERVED")),
           "strength":1.0}
        self.entries.append(e); return e
    def canon(self): return [e for e in self.entries if e["permanent"] and e["label"]!="REJECTED"]
    def contradictions(self):
        out=[]
        for i,a in enumerate(self.entries):
            for b in self.entries[i+1:]:
                if a["kind"]==b["kind"] and a["content"].split(":")[0]==b["content"].split(":")[0] \
                   and a["content"]!=b["content"]:
                    out.append({"a":a["seq"],"b":b["seq"],"kind":a["kind"],
                                "resolution":"surface for owner ruling; never average"})
        return out
    def forget(self, decay: float=0.5):
        """Detail decays; anchors + owner-ruled permanent entries do not."""
        for e in self.entries:
            if e["kind"]!="anchor" and not e["permanent"]: e["strength"]*=decay
        return self
    def recall_corrections(self, context: str) -> list[dict[str,Any]]:
        return [e for e in self.canon() if e["kind"]=="correction"
                and any(w in e["content"] for w in context.lower().split())]

def memory_experiment() -> dict[str,Any]:
    m=ControlledMemory()
    m.add("anchor","identity: long black hair, beige cardigan","OWNER-RULED",verified=True,confidence=1.0)
    m.add("correction","hands: exactly five readable fingers, hidden hands do not count",
          "OWNER-RULED",verified=True,confidence=1.0)
    m.add("episodic","scene: hears name, startles","OBSERVED",verified=True)
    m.add("creative_decision","guess: she likes loud parties","INFERRED",verified=False)
    m.add("episodic","scene: hears name, ignores it","INFERRED")
    m.forget(0.5)
    recalled=m.recall_corrections("draw hands for a new scene")  # held-out context wording
    return {"canon_count":len(m.canon()),"inferred_in_canon":
            any(e["label"]=="INFERRED" for e in m.canon()),
            "anchor_strength_after_forget":[e["strength"] for e in m.entries if e["kind"]=="anchor"],
            "heldout_correction_recalled":len(recalled)==1,
            "contradictions":m.contradictions(),
            "evidence_class":"EXPERIMENTAL EVIDENCE (synthetic store test)",
            "bound":"store mechanics only; human-like memory not claimed"}
