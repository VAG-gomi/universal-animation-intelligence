import os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from PIL import Image
from uai.race17.panel import intake, audit_no_original, learn, verdict_template
from uai.race18.thought import (encode_v1, thought_loop, write_v2,
                                reconstruct_v2, verifier_score, _load_v1)

class TestRace18(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.mkdtemp()
        rng = np.random.default_rng(7)
        a = np.zeros((240, 200, 3), np.uint8); a[:] = (235, 230, 220)
        a[30:180, 60:150] = (40, 50, 90); a[60:110, 85:130] = (250, 215, 195)
        a[110:130, 80:135] = (245, 150, 160)
        a = np.clip(a.astype(int) + rng.integers(-6, 7, a.shape),
                    0, 255).astype(np.uint8)
        # fine detail the coarse base will blur
        a[::3, ::3] = (20, 20, 20)
        self.src = os.path.join(self.td, "panel.png")
        Image.fromarray(a).save(self.src)
        arr, meta = intake(self.src, size=None)
        self.arr, self.meta = arr, meta
        self.v1 = os.path.join(self.td, "v1.uai")
        encode_v1(arr, meta, self.v1, provenance="test")

    def tearDown(self):
        shutil.rmtree(self.td)

    def test_thought_loop_improves_without_original(self):
        with self.assertRaises(PermissionError):
            thought_loop(self.v1, original_path=self.src)
        loop = thought_loop(self.v1)
        scores = [loop["log"][0]["verifier"]["score"]] + [
            r["verifier_after"]["score"] for r in loop["log"][1:]]
        self.assertGreater(len(scores), 1)
        self.assertLess(scores[-1], scores[0])  # verifier mismatch fell
        # doubt direction: first tranche energy above overall mean
        _, _, _, _, _, _, energy = _load_v1(self.v1)
        first = loop["log"][1]
        self.assertGreater(first["doubt_mean_selected_energy"],
                           float(energy.mean()))
        # replica moved closer to original (scored outside loop only)
        ow, oh = self.meta["orig_size"]
        orig = self.arr[:oh, :ow]
        mae_b = np.abs(orig - loop["replica_before"]).mean()
        mae_a = np.abs(orig - loop["replica_after"]).mean()
        self.assertLess(mae_a, mae_b)

    def test_v2_npc_reconstruct_and_audit(self):
        loop = thought_loop(self.v1)
        v2 = os.path.join(self.td, "v2.uai")
        write_v2(self.v1, loop, v2)
        self.assertTrue(audit_no_original(self.v1, self.arr)["pass"])
        self.assertTrue(audit_no_original(v2, self.arr)["pass"])
        replica, manifest, _ = reconstruct_v2(v2)
        self.assertTrue(np.allclose(replica, loop["replica_after"],
                                    atol=1e-4))
        self.assertFalse(manifest["thought"]
                         ["external_intelligence_in_loop"])
        with self.assertRaises(PermissionError):
            reconstruct_v2(v2, original_path=self.src)
        # isolated: v2 alone in another dir still reconstructs
        iso = os.path.join(self.td, "iso"); os.makedirs(iso)
        shutil.copy(v2, os.path.join(iso, "only.uai"))
        r2, _, _ = reconstruct_v2(os.path.join(iso, "only.uai"))
        self.assertTrue(np.allclose(replica, r2))

    def test_learning_locked(self):
        with self.assertRaises(PermissionError):
            learn()
        with self.assertRaises(PermissionError):
            learn(verdict_template())

if __name__ == "__main__":
    unittest.main()
