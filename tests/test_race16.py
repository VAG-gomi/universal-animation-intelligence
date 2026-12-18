import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__),"..","src"))
import numpy as np
from uai.race16.gate import (intake, encode, reconstruct,
    audit_no_original_frames, score, verdict_template, learn, VERDICT_FIELDS)

def synth(n=12):
    frames=[]
    for i in range(n):
        f=np.full((240,240,3),255,np.float32)
        f[80:160, 60+i*4:140+i*4]=[40,40,60]; frames.append(f)
    return frames

class T(unittest.TestCase):
    def test_gate(self):
        frames=synth(); td=tempfile.mkdtemp(); uai=os.path.join(td,"t.uai")
        encode(frames,{"kind":"synthetic","fps":24,"n_frames":len(frames),"size":240},
               uai,provenance="synthetic_control")
        self.assertTrue(audit_no_original_frames(uai,frames)["pass"])
        rep,_=reconstruct(uai); self.assertEqual(len(rep),len(frames))
        s=score(frames,rep); self.assertLess(s["mae"],s["copy_first_mae"])
        with self.assertRaises(PermissionError): reconstruct(uai,original_path="x.mp4")
    def test_learning_lock(self):
        v=verdict_template()
        with self.assertRaises(PermissionError): learn(v)
        v["fields"]={f:"PASS" for f in VERDICT_FIELDS}
        self.assertIn("unlocked",learn(v))
        v["fields"]["no_loss"]="FAIL"
        with self.assertRaises(PermissionError): learn(v)
    def test_intake_reject(self):
        with self.assertRaises(ValueError): intake(__file__)
        with self.assertRaises(FileNotFoundError): intake("/nonexistent.mp4")
if __name__=="__main__": unittest.main()
