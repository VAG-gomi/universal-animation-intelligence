"""Step 1 representation foundation: HUAR-lite shared notebook.

Explicit slots, not one embedding. Coordinates/timing/part
identity stay readable. Unknown slot = abstention with reason,
never invented filler. No purpose decision, no pixel
generation here. Anatomy UNKNOWN by schema constant.
Identity/visual slot is observer data, never a gate.
"""
import hashlib, json
import numpy as np
from .contracts import Chunk, Unknown, ensures, requires

COORD_FRAME = "screen_px_480_y_down"
ANATOMY = "UNKNOWN"
SLOTS = ("semantic", "visual", "spatial", "motion",
         "temporal", "production", "audio")


class Record:
    """Frozen hybrid record R_t. slots: name -> value|Unknown.
    provenance: name -> source string. key=(clip,anchor,t)."""
    __slots__ = ("key", "slots", "provenance", "coord_frame",
                 "anatomy", "_hash")

    def __init__(self, key, slots, provenance):
        requires(len(key) == 3, "key (clip,anchor,t_start)")
        requires(set(slots) == set(SLOTS), "all 7 slots present")
        requires(set(provenance) == set(SLOTS),
                 "provenance per slot")
        for name, v in slots.items():
            requires(isinstance(v, Unknown) or v is not None,
                     f"slot {name} value or Unknown, never None")
        object.__setattr__(self, "key", tuple(key))
        object.__setattr__(self, "slots", dict(slots))
        object.__setattr__(self, "provenance", dict(provenance))
        object.__setattr__(self, "coord_frame", COORD_FRAME)
        object.__setattr__(self, "anatomy", ANATOMY)
        object.__setattr__(self, "_hash", self._compute_hash())

    def __setattr__(self, k, v):
        raise AttributeError("Record frozen")

    def _payload(self):
        def enc(v):
            if isinstance(v, Unknown):
                return {"unknown": v.reason}
            if isinstance(v, np.ndarray):
                return {"arr": v.tolist(), "shape": list(v.shape)}
            if isinstance(v, dict):
                return {k: enc(x) for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [enc(x) for x in v]
            return v
        return {"key": list(self.key), "coord_frame": COORD_FRAME,
                "anatomy": ANATOMY,
                "slots": {k: enc(v) for k, v in self.slots.items()},
                "provenance": self.provenance}

    def _compute_hash(self):
        return hashlib.sha256(json.dumps(
            self._payload(), sort_keys=True).encode()).hexdigest()

    @property
    def record_hash(self):
        return self._hash

    def serialize(self):
        body = json.dumps(self._payload(), sort_keys=True)
        return json.dumps({"hash": self._hash, "body": body},
                          sort_keys=True)

    @staticmethod
    def deserialize(text):
        """Corrupted bytes -> Unknown, never partial decode."""
        try:
            outer = json.loads(text)
            body, h = outer["body"], outer["hash"]
            p = json.loads(body)
            if hashlib.sha256(body.encode()).hexdigest() != h:
                return Unknown("corrupted record: body hash")
            if p.get("coord_frame") != COORD_FRAME or \
                    p.get("anatomy") != ANATOMY:
                return Unknown("corrupted record: frame/anatomy")
            # verify payload hash matches recomputed record hash
            def dec(v):
                if isinstance(v, dict) and "unknown" in v:
                    return Unknown(v["unknown"])
                if isinstance(v, dict) and "arr" in v:
                    return np.array(v["arr"], dtype=np.float64)
                if isinstance(v, dict):
                    return {k: dec(x) for k, x in v.items()}
                return v
            slots = {k: dec(v) for k, v in p["slots"].items()}
            rec = Record(tuple(p["key"]), slots, p["provenance"])
            if rec.record_hash != h:
                return Unknown("corrupted record: hash mismatch")
            return rec
        except Exception as e:
            return Unknown(f"corrupted record bytes: {type(e).__name__}")


def _slots(path, centroids, dt, purpose, visual, angle_scale,
           source):
    path = np.array(path, dtype=np.float64)
    requires(path.ndim == 3 and path.shape[2] == 2, "path (T,K,2)")
    requires(dt > 0, "dt > 0 declared, never normalised away")
    T, K = path.shape[0], path.shape[1]
    motion = {"path": path}
    if angle_scale is not None:  # rig angle/log-scale preserved
        motion["angle_scale"] = np.array(angle_scale, np.float64)
    slots = {
        "semantic": ({"word": purpose.word,
                      "packet_hash": purpose.packet_hash,
                      "lead_part": purpose.lead_part}
                     if purpose is not None else
                     Unknown("no purpose packet attached")),
        "visual": (visual if visual is not None else
                   Unknown("no visual descriptor supplied")),
        "spatial": (np.array(centroids, np.float64)
                    if centroids is not None else
                    Unknown("no part centroids supplied")),
        "motion": motion,
        "temporal": {"dt_s": float(dt), "T": int(T),
                     "duration_s": float(dt * (T - 1)),
                     "timestamps_s": [float(dt * i)
                                      for i in range(T)]},
        "production": {"keyframes": [0, int(T - 1)],
                       "editable": True,
                       "end_disp": path[-1]},
        "audio": Unknown("audio absent in newborn library"),
    }
    prov = {s: source for s in SLOTS}
    prov["audio"] = "absent: explicit UNKNOWN slot"
    return slots, prov


def encode_motion_data(path, key, centroids=None, dt=1/12,
                       purpose=None, visual=None, angle_scale=None):
    slots, prov = _slots(path, centroids, dt, purpose, visual,
                         angle_scale, "motion-data array")
    return Record(key, slots, prov)


def encode_chunk(chunk, dt=1/12, purpose=None, visual=None,
                 angle_scale=None):
    """Recorded Chunk object -> same record family."""
    requires(isinstance(chunk, Chunk), "encode_chunk needs Chunk")
    slots, prov = _slots(chunk.path, chunk.part_centroids, dt,
                         purpose, visual, angle_scale,
                         f"recorded chunk {chunk.source_loop}")
    return Record((chunk.source_loop, chunk.anchor,
                   chunk.start_t), slots, prov)


def decode_explicit(rec):
    requires(isinstance(rec, Record), "decode needs Record")
    return dict(rec.slots)


def decode_chunk(rec):
    """Motion+spatial slots back to Chunk (parity check)."""
    m = rec.slots["motion"]
    requires(not isinstance(m, Unknown), "motion slot present")
    cents = rec.slots["spatial"]
    return Chunk(rec.key[0], rec.key[1], rec.key[2], m["path"],
                 "decoded", None if isinstance(cents, Unknown)
                 else cents)


def compare(a, b):
    """Per-slot distances; motion and purpose verdicts separate.
    Two unknowns are NOT agreement."""
    out = {}
    ma, mb = a.slots["motion"]["path"], b.slots["motion"]["path"]
    out["motion_dist"] = (float(np.linalg.norm(ma - mb))
                          if ma.shape == mb.shape else float("inf"))
    out["motion_equivalent"] = bool(out["motion_dist"] <= 1e-9)
    sa, sb = a.slots["semantic"], b.slots["semantic"]
    if isinstance(sa, Unknown) or isinstance(sb, Unknown):
        out["purpose_equivalent"] = None  # unknown, not agreement
    else:
        out["purpose_equivalent"] = bool(
            sa["packet_hash"] == sb["packet_hash"])
    ta, tb = a.slots["temporal"], b.slots["temporal"]
    out["temporal_dist"] = abs(ta["duration_s"] - tb["duration_s"]) \
        + abs(ta["dt_s"] - tb["dt_s"])
    out["temporal_equivalent"] = bool(out["temporal_dist"] <= 1e-12)
    return out
