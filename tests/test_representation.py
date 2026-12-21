import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.newborn.contracts import Chunk, Unknown
from uai.newborn.core import author_purpose
from uai.newborn.representation import (Record, compare,
    decode_chunk, encode_chunk, encode_motion_data)


def path():
    rng = np.random.default_rng(3)
    p = np.cumsum(rng.normal(0, 1, (16, 12, 2)), axis=0)
    return p - p[0]


class TestRepresentation(unittest.TestCase):
    def test_roundtrip_and_corrupt(self):
        a = encode_motion_data(path(), ("s", 0, 0),
                               np.zeros((12, 2)))
        r = Record.deserialize(a.serialize())
        self.assertEqual(r.record_hash, a.record_hash)
        self.assertIsInstance(
            Record.deserialize(a.serialize()[:-5] + "zzzzz"),
            Unknown)

    def test_unknown_slots_not_filled(self):
        a = encode_motion_data(path(), ("s", 0, 0))
        self.assertIsInstance(a.slots["audio"], Unknown)
        self.assertIsInstance(a.slots["semantic"], Unknown)
        self.assertEqual(a.anatomy, "UNKNOWN")

    def test_controls_detected(self):
        p = path(); a = encode_motion_data(p, ("s", 0, 0))
        rev = encode_motion_data(p[::-1] - p[-1], ("s", 0, 0))
        self.assertFalse(compare(a, rev)["motion_equivalent"])
        self.assertTrue(compare(a, a)["motion_equivalent"])

    def test_purpose_separate_from_motion(self):
        p = path()
        up = author_purpose("reach_up", 0, confirmed_by_owner=True)
        dn = author_purpose("reach_down", 0,
                            confirmed_by_owner=True)
        c = compare(encode_motion_data(p, ("s", 0, 0), purpose=up),
                    encode_motion_data(p, ("s", 0, 0), purpose=dn))
        self.assertTrue(c["motion_equivalent"])
        self.assertFalse(c["purpose_equivalent"])

    def test_chunk_parity_decode(self):
        p = path(); cents = np.ones((12, 2)) * 100
        ch = Chunk("idle", 0, 3, p, "x", cents)
        back = decode_chunk(encode_chunk(ch))
        self.assertTrue(np.allclose(back.path, p))
        self.assertTrue(np.allclose(back.part_centroids, cents))


if __name__ == "__main__":
    unittest.main()
