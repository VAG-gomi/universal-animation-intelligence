import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.newborn.contracts import (Chunk, ContractViolation, Ledger,
                                   PurposePacket, Unknown)
from uai.newborn.core import author_purpose, choose_chunk, warp_servant


def chunk(end_lead, T=16, K=12):
    path = np.zeros((T, K, 2))
    path[:, 0] = np.linspace(0, 1, T)[:, None] * np.array(end_lead)
    return Chunk("idle", 0, 3, path, "test")


class TestNewborn(unittest.TestCase):
    def test_packet_frozen_hash(self):
        p = author_purpose("reach_up", 0, confirmed_by_owner=True)
        self.assertIsInstance(p, PurposePacket)
        self.assertTrue(p.packet_hash)
        with self.assertRaises(Exception):
            p.word = "reach_down"  # frozen type

    def test_unconfirmed_word_rejected(self):
        with self.assertRaises(ContractViolation):
            author_purpose("reach_up", 0, confirmed_by_owner=False)

    def test_outside_library_abstains(self):
        for w in ("dance", "jump", "hello", "bow"):
            self.assertIsInstance(
                author_purpose(w, 0, confirmed_by_owner=True), Unknown)

    def test_choose_serves_target_or_abstains(self):
        p = author_purpose("reach_up", 0, confirmed_by_owner=True)
        lib = [chunk((0, -11)), chunk((0, 12)), chunk((12, 0))]
        got = choose_chunk(p, lib)
        self.assertIsInstance(got, Chunk)
        self.assertLess(np.linalg.norm(
            got.end_disp[0] - np.array(p.target_disp)), 6.0)
        self.assertIsInstance(choose_chunk(p, [chunk((0, 12))]),
                              Unknown)

    def test_choose_requires_packet(self):
        with self.assertRaises(ContractViolation):
            choose_chunk(Unknown("x"), [chunk((0, -12))])

    def test_warp_safe_range_and_identity_not_gated(self):
        seed = np.zeros((480, 480, 3), np.uint8)
        lab = np.zeros(225, int); fg = np.ones(225, bool)
        frames, rep = warp_servant(seed, lab, fg, chunk((0, -12)))
        self.assertEqual(frames.shape, (16, 480, 480, 3))
        self.assertFalse(rep["identity_gate_applied"])
        with self.assertRaises(ContractViolation):
            warp_servant(seed, lab, fg, chunk((0, -40)))

    def test_ledger_append_only(self):
        led = Ledger().append("a").append("b")
        self.assertEqual(led.entries, ("a", "b"))

    def test_zero_target_purpose_rejected(self):
        with self.assertRaises(ContractViolation):
            PurposePacket("x", 0, (0.0, 0.0), 16, "s", "w", "t", True)


if __name__ == "__main__":
    unittest.main()
