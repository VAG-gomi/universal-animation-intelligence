"""Rattle-style contracts enforced by types/tests (no toolchain).

requires = caller must establish before call (violation raises
ContractViolation, never silently repaired).
ensures  = promise checked before return.
Proof here is runtime/type enforcement, NOT AnTT proof and
never proof of acting. Owner eye decides acting.
"""
import hashlib, json
from dataclasses import dataclass, field
from functools import wraps
import numpy as np


class ContractViolation(AssertionError):
    pass


def requires(cond, msg):
    if not cond:
        raise ContractViolation(f"requires violated: {msg}")


def ensures(cond, msg):
    if not cond:
        raise ContractViolation(f"ensures violated: {msg}")


@dataclass(frozen=True)
class Unknown:
    """First-class abstention. Never a confident invention."""
    reason: str

    def __post_init__(self):
        requires(bool(self.reason), "Unknown needs a reason")


@dataclass(frozen=True)
class PurposePacket:
    """One core: PURPOSE. Frozen before generation (hash-bound).

    word: owner word / lesson word; target_disp: (dx, dy) px the
    lead part must arrive at; lead_part: rig part index (anatomy
    UNKNOWN); timing_steps; stop/wrongness in plain words.
    """
    word: str
    lead_part: int
    target_disp: tuple
    timing_steps: int
    stop: str
    wrongness: str
    owner_test: str
    confirmed_by_owner: bool
    packet_hash: str = field(default="", compare=False)

    def __post_init__(self):
        requires(bool(self.word), "purpose needs a word")
        requires(self.lead_part >= 0, "lead_part >= 0")
        requires(len(self.target_disp) == 2, "target_disp is (dx,dy)")
        requires(np.linalg.norm(self.target_disp) > 0,
                 "purpose target is not zero (that is freeze)")
        requires(self.timing_steps > 0, "timing_steps > 0")
        requires(bool(self.stop) and bool(self.wrongness),
                 "stop + wrongness in plain words")
        h = hashlib.sha256(json.dumps(
            [self.word, self.lead_part, list(self.target_disp),
             self.timing_steps, self.stop, self.wrongness],
            sort_keys=True).encode()).hexdigest()
        if self.packet_hash:
            ensures(self.packet_hash == h, "packet frozen: hash match")
        object.__setattr__(self, "packet_hash", h)
        object.__setattr__(self, "target_disp",
                           tuple(float(v) for v in self.target_disp))


@dataclass(frozen=True)
class Chunk:
    """Real recorded movement piece. Purpose selects; chunk
    supplies direction/timing/excursion. Never invented."""
    source_loop: str
    anchor: int
    start_t: int
    path: np.ndarray          # (T, K, 2) displacement vs chunk start
    end_label: str            # computed end-state descriptor
    part_centroids: np.ndarray = None  # (K,2) source start centroids

    def __post_init__(self):
        requires(self.path.ndim == 3 and self.path.shape[2] == 2,
                 "chunk path (T,K,2)")
        requires(self.path.shape[0] >= 2, "chunk has duration")
        ensures(np.allclose(self.path[0], 0.0),
                "chunk starts at its own start state")
        object.__setattr__(self, "path",
                           np.array(self.path, dtype=np.float64))
        self.path.setflags(write=False)

    @property
    def end_disp(self):
        return self.path[-1]           # (K,2)

    @property
    def max_disp(self):
        return float(np.linalg.norm(self.path, axis=2).max())


@dataclass(frozen=True)
class Ledger:
    """Append-only notebook. new = old ++ [entry], by type."""
    entries: tuple = ()

    def append(self, entry):
        new = Ledger(self.entries + (entry,))
        ensures(new.entries[:-1] == self.entries
                and new.entries[-1] == entry,
                "ledger append-only")
        return new
