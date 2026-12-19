import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

class TestRace46(unittest.TestCase):
    def test_snapshot_ministries_window_model(self):
        from uai.race46.run import (snapshot_base, window, make_model,
                                    story_of, S, CH)
        rng = np.random.default_rng(0)
        dl = rng.normal(size=(225, 2)); prev = rng.normal(size=(225, 2))
        cum = rng.normal(size=(225, 2)); rgb = rng.normal(size=(225, 3))
        b = snapshot_base(dl, prev, cum, rgb, "snapshot_trace")
        c = snapshot_base(dl, prev, cum, rgb, "snapshot_raw")
        self.assertEqual(b.shape, (225, CH["snapshot_trace"] - 2))
        self.assertEqual(c.shape, (225, CH["snapshot_raw"] - 2))
        # holding channel in [0,1], hitting in [0,1]
        self.assertTrue(((b[:, 12] >= 0) & (b[:, 14] <= 1)).all())
        self.assertTrue(((b[:, 13] >= 0) & (b[:, 15] <= 1)).all())
        self.assertEqual(story_of(dl, dl - prev).shape, (6,))
        bank = np.stack([b] * 63)
        w = window(bank, 3, "snapshot_trace")
        self.assertEqual(w.shape, (S, 225, CH["snapshot_trace"]))
        # padded + snapshot0 valid mask UNKNOWN=0, seed snapshots=1
        self.assertTrue((w[:6, :, -1] == 0).all())
        self.assertTrue((w[6:, :, -1] == 1).all())
        ws = window(bank, 20, "snapshot_shuffled_time")
        self.assertTrue(np.allclose(ws[:, :, -2:],
                                    window(bank, 20, "snapshot_trace")[:, :, -2:]))
        Xin = rng.normal(size=(2, S, 225, CH["snapshot_trace"])).astype(np.float32)
        a, m = make_model("snapshot_trace"), make_model("snapshot_trace")
        da, sa = a.predict_np(Xin); db, sb = m.predict_np(Xin)
        self.assertEqual(da.shape, (2, 225, 2)); self.assertEqual(sa.shape, (2, 6))
        self.assertTrue(np.allclose(da, db) and np.allclose(sa, sb))

if __name__ == "__main__":
    unittest.main()
