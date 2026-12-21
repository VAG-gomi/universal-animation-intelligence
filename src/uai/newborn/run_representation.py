"""Step1 scored run per REPRESENTATION_STEP1_PROTOCOL.md."""
import hashlib, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.newborn.contracts import Chunk, Unknown
from uai.newborn.core import author_purpose, choose_chunk
from uai.newborn.representation import (Record, compare,
    decode_chunk, decode_explicit, encode_chunk, encode_motion_data)
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "representation_step1")

def traj(rng, T=16, K=12):
    # asymmetric: distinct parts, direction, excursion-return
    t = np.linspace(0, 1, T)[:, None]
    path = np.zeros((T, K, 2))
    for k in range(K):
        amp = rng.uniform(2, 14); ph = rng.uniform(0, 3)
        path[:, k, 0] = amp * np.sin(ph + 2.2 * t[:, 0]) * t[:, 0]
        path[:, k, 1] = -amp * 0.7 * t[:, 0] ** 1.5 + k * 0.13 * t[:, 0]
    path -= path[0]
    cents = rng.uniform(40, 440, (K, 2))
    return path, cents

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    proto = open(os.path.join(ROOT, "docs",
                 "REPRESENTATION_STEP1_PROTOCOL.md")).read()
    rng = np.random.default_rng(7)
    pkt = author_purpose("reach_up", 0, confirmed_by_owner=True)
    pkt2 = author_purpose("reach_down", 0, confirmed_by_owner=True)
    n = 16; rt_exact = rt_hash = corrupt = cross = dup = 0
    controls = {k: 0 for k in ("shuffle", "reversal", "permute",
                               "xy_swap", "time_scale",
                               "purpose_swap")}
    unknown_ok = identity_ok = parity = 0
    max_float_err = 0.0
    for i in range(n):
        path, cents = traj(rng)
        a = encode_motion_data(path, ("synth", 0, i), cents,
                               purpose=pkt)
        ch = Chunk("synth", 0, i, path, "synth", cents)
        b = encode_chunk(ch, purpose=pkt)
        # B3 cross-format + duplicate
        cross += compare(a, b)["motion_equivalent"]
        dup += compare(a, a)["motion_equivalent"]
        # B1 roundtrip
        s = a.serialize(); r = Record.deserialize(s)
        if isinstance(r, Record):
            err = float(np.abs(r.slots["motion"]["path"]
                               - path).max())
            max_float_err = max(max_float_err, err)
            rt_exact += err <= 1e-9 and \
                r.slots["temporal"] == a.slots["temporal"] and \
                r.slots["semantic"] == a.slots["semantic"]
            rt_hash += Record.deserialize(r.serialize()).record_hash \
                == a.record_hash
        corrupt += isinstance(Record.deserialize(s[:-8] + "xxxx"),
                              Unknown)
        # B4 controls
        sh = path.copy(); sh[1:-1] = sh[rng.permutation(
            np.arange(1, 15))]
        controls["shuffle"] += not compare(a, encode_motion_data(
            sh, ("s", 0, i), cents, purpose=pkt))["motion_equivalent"]
        controls["reversal"] += not compare(a, encode_motion_data(
            path[::-1] - path[-1], ("s", 0, i), cents,
            purpose=pkt))["motion_equivalent"]
        controls["permute"] += not compare(a, encode_motion_data(
            path[:, rng.permutation(12)], ("s", 0, i), cents,
            purpose=pkt))["motion_equivalent"]
        controls["xy_swap"] += not compare(a, encode_motion_data(
            path[:, :, ::-1], ("s", 0, i), cents,
            purpose=pkt))["motion_equivalent"]
        ts = encode_motion_data(path, ("s", 0, i), cents, dt=2/12,
                                purpose=pkt)
        controls["time_scale"] += not compare(a, ts)[
            "temporal_equivalent"]
        ps = compare(a, encode_motion_data(path, ("s", 0, i),
                     cents, purpose=pkt2))
        controls["purpose_swap"] += ps["purpose_equivalent"] is False
        # B5 unknowns
        u = encode_motion_data(path, ("s", 0, i))
        unknown_ok += isinstance(u.slots["audio"], Unknown) and \
            isinstance(u.slots["visual"], Unknown) and \
            isinstance(u.slots["semantic"], Unknown) and \
            not isinstance(decode_explicit(u)["motion"], Unknown)
        # B7 identity/visual ablation never gates motion verdict
        v = encode_motion_data(path, ("s", 0, i), cents,
                               purpose=pkt,
                               visual={"identity": "corrupted"})
        identity_ok += compare(a, b)["motion_equivalent"] == \
            compare(v, b)["motion_equivalent"]
        # B6 choose_chunk parity on fixed library
        lib = [Chunk("synth", 0, j, traj(np.random.default_rng(
            100 + j))[0], "x", cents) for j in range(6)] + [ch]
        d1 = choose_chunk(pkt, lib)
        lib2 = lib[:-1] + [decode_chunk(b)]
        d2 = choose_chunk(pkt, lib2)
        parity += (type(d1) is type(d2)) and (
            isinstance(d1, Unknown) or
            np.allclose(d1.path, d2.path))
    bars = {
        "B1_roundtrip_exact": rt_exact == n and rt_hash == n
                              and corrupt == n,
        "B2_coords_timing_preserved": max_float_err <= 1e-9,
        "B3_cross_format_equivalent": cross == n and dup == n,
        "B4_controls_detected_all_types":
            all(v == n for v in controls.values()),
        "B5_unknown_slots_abstain": unknown_ok == n,
        "B6_choose_chunk_parity": parity == n,
        "B7_identity_never_gates": identity_ok == n,
    }
    res = {"protocol_sha256": hashlib.sha256(
               proto.encode()).hexdigest(),
           "n": n, "max_float_err": max_float_err,
           "controls_detected": controls, "bars": bars,
           "pass": bool(all(bars.values())),
           "claim_ceiling": "notebook integrity + format "
               "equivalence on frozen synthetic set only; "
               "independent video extraction NOT established; "
               "not understanding/world/acting; step3 FAIL",
           "owner_verdict": "UNJUDGED", "likeness": "UNKNOWN",
           "anatomy": "UNKNOWN", "runtime_s": round(time.time()-t0, 2)}
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
