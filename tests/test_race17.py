import os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from PIL import Image
from uai.race17.panel import (intake, encode, reconstruct, audit_no_original,
    score, learn, verdict_template, VERDICT_FIELDS)

class TestRace17(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.mkdtemp()
        rng = np.random.default_rng(3)
        a = np.zeros((320,320,3), np.uint8); a[:] = (240,235,225)
        a[40:200,120:200] = (30,30,45); a[90:150,135:185] = (250,215,195)
        a[150:170,140:180] = (245,150,160); a[200:300,110:210] = (60,60,110)
        a = np.clip(a.astype(int)+rng.integers(-4,5,a.shape),0,255).astype(np.uint8)
        self.src = os.path.join(self.td,"panel.png")
        Image.fromarray(a).save(self.src)
    def tearDown(self): shutil.rmtree(self.td)
    def test_gate_mechanics(self):
        a, meta = intake(self.src)
        uai = os.path.join(self.td,"p.uai")
        manifest, st = encode(a, meta, uai, provenance="test")
        self.assertFalse(manifest["declared_original_stored"])
        self.assertTrue(audit_no_original(uai, a)["pass"])
        for k in ["regions","identity_anchors","pose_proxy","composition","colour","lines"]:
            self.assertIn(k, st)
        replica,_,_ = reconstruct(uai)
        sc = score(a, replica, st)
        shuffled,_,_ = reconstruct(uai, shuffle_seed=1)
        self.assertLess(sc["mae"], sc["mean_colour_baseline_mae"])
        self.assertLess(sc["mae"], float(np.abs(a-shuffled).mean()))
        with self.assertRaises(PermissionError):
            reconstruct(uai, original_path=self.src)
        # isolated reconstruction: copy .uai alone elsewhere
        iso = os.path.join(self.td,"iso"); os.makedirs(iso)
        shutil.copy(uai, os.path.join(iso,"only.uai"))
        r2,_,_ = reconstruct(os.path.join(iso,"only.uai"))
        self.assertTrue(np.allclose(replica, r2))
    def test_learning_locked(self):
        with self.assertRaises(PermissionError): learn()
        with self.assertRaises(PermissionError): learn(verdict_template())
        v = verdict_template()
        for f in VERDICT_FIELDS: v["fields"][f] = "PASS"
        self.assertIn("unlocked", learn(v))
        v["fields"]["no_loss"] = "FAIL"
        with self.assertRaises(PermissionError): learn(v)
    def test_intake_rejects(self):
        bad = os.path.join(self.td,"x.txt"); open(bad,"w").write("nope")
        with self.assertRaises(ValueError): intake(bad)
        with self.assertRaises(ValueError): intake(self.td)
        with self.assertRaises(FileNotFoundError): intake(os.path.join(self.td,"no.png"))

if __name__ == "__main__":
    unittest.main()
