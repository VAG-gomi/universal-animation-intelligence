import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace50(unittest.TestCase):
    def test_descriptor_graph_compose(self):
        from uai.race50.run import (laban_descriptor, make_chunks,
                                    compose, graph_search,
                                    seam_ratio)
        rng = np.random.default_rng(50)
        lib = []
        for s in range(6):
            t = np.arange(61) / 60.0
            D = np.zeros((61, 48))
            D[:, 0] = (5 + s) * np.sin(np.pi * t)
            D[:, 4] = (3 + s) * np.sin(2 * np.pi * t + s)
            D[:, 8] = 2 * t * (1 - t) * (s + 1)
            lib.append(D)
        desc = laban_descriptor(lib[0])
        self.assertEqual(desc.shape, (10,))
        self.assertTrue(np.isfinite(desc).all())
        # still path: finite descriptor, hold fraction 1
        d0 = laban_descriptor(np.zeros((61, 48)))
        self.assertTrue(np.isfinite(d0).all())
        self.assertEqual(d0[9], 1.0)
        step_sd = np.concatenate(
            [np.diff(D, axis=0) for D in lib]).std(0) + 1e-9
        delta_sd = np.concatenate(lib).std(0) + 1e-9
        chunks = make_chunks(lib, step_sd)
        self.assertEqual(len(chunks), 24)
        comp = compose([0, 5, 10, 15], chunks)
        self.assertEqual(comp.shape, (61, 48))
        self.assertTrue(np.allclose(comp[0], 0.0))
        # position continuity at seams: no jump larger than
        # a few normal steps
        steps = np.linalg.norm(np.diff(comp, axis=0), axis=1)
        self.assertLess(steps.max(), 5 * np.median(steps) + 1.0)
        lib_desc = np.stack([laban_descriptor(D) for D in lib])
        seg_mu, seg_sd = lib_desc.mean(0), lib_desc.std(0) + 1e-9
        chunk_eff = np.stack([c["effort"] for c in chunks])
        delta, info = graph_search(
            chunks, lib_desc[2], seg_mu, seg_sd,
            chunk_eff.mean(0), chunk_eff.std(0) + 1e-9,
            step_sd, delta_sd, np.zeros(48))
        self.assertEqual(delta.shape, (61, 48))
        self.assertTrue(np.isfinite(delta).all())
        self.assertEqual(len(info["chunk_ids"]), 4)
        self.assertEqual(len(set(info["chunk_ids"])), 4)
        # whole-segment replay forbidden
        self.assertLess(len(set(info["source_segs"])), 4 + 1)
        self.assertFalse(len(set(info["source_segs"])) == 1)
        self.assertTrue(np.isfinite(seam_ratio(delta, step_sd)))

if __name__ == "__main__":
    unittest.main()
