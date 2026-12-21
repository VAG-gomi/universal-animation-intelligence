import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.newborn.contracts import Unknown
from uai.newborn.representation import encode_motion_data
from uai.newborn.world import (SceneState, consistency, observe,
                               predict)

def prefix(K=12, T=16):
    t = np.linspace(0, 1, T)
    path = np.zeros((T, K, 2))
    for k in range(K):
        path[:, k, 0] = (k + 2) * np.sin(np.pi * t)
        path[:, k, 1] = -(k + 1) * t
    cents = np.tile(np.array([240.0, 240.0]), (K, 1)) \
        + np.arange(K)[:, None] * 5
    return path, cents

class TestWorld(unittest.TestCase):
    def test_state_fields_and_unknowns(self):
        path, cents = prefix()
        st = observe(encode_motion_data(path, ("s", 0, 0), cents))
        self.assertEqual(st.fields["anatomy"], "UNKNOWN")
        self.assertIsInstance(st.fields["goal"], Unknown)
        self.assertIsInstance(
            st.fields["constraints"][0]["goal_distance_px"], Unknown)
        self.assertEqual(st.fields["geometry"]
                         ["positions_px"].shape, (12, 2))
    def test_serialize_corrupt(self):
        path, cents = prefix()
        st = observe(encode_motion_data(path, ("s", 0, 0), cents))
        rt = SceneState.deserialize(st.serialize())
        self.assertEqual(rt.state_hash, st.state_hash)
        self.assertIsInstance(
            SceneState.deserialize(st.serialize()[:-4] + "xxxx"),
            Unknown)
    def test_visual_ablation_identical(self):
        path, cents = prefix()
        a = observe(encode_motion_data(path, ("s", 0, 0), cents))
        b = observe(encode_motion_data(
            path, ("s", 0, 0), cents, visual={"identity": "x"}))
        self.assertEqual(a.state_hash, b.state_hash)
    def test_prediction_labelled(self):
        path, cents = prefix()
        st = observe(encode_motion_data(path, ("s", 0, 0), cents))
        cal = {h: {"w_ensemble": 0.0, "halfwidth_px": 3.0}
               for h in (1, 4, 8)}
        p = predict(st, [], cal, 4)
        self.assertEqual(p["label"], "PREDICTION_NOT_FACT")
        self.assertEqual(p["mean_disp_px"].shape, (12, 2))
    def test_shuffled_frames_inconsistent(self):
        path, cents = prefix()
        sh = path.copy(); sh[1:] = sh[[5, 2, 9, 3, 12, 7, 1, 14,
                                       4, 11, 6, 13, 8, 10, 15]]
        sh = sh - sh[0]
        self.assertEqual(consistency(encode_motion_data(
            sh, ("s", 0, 0), cents))["verdict"], "inconsistent")

if __name__ == "__main__":
    unittest.main()
