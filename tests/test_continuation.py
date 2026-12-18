import unittest, numpy as np
from uai.continuation.core import evaluate_upper_body, hand_evaluate, transfer_motion, local_edit
def lm():
    pts=[{"x":0.5,"y":0.1,"z":0,"visibility":0.9} for _ in range(33)]
    coords={11:(0.4,0.3),12:(0.6,0.3),13:(0.35,0.5),14:(0.65,0.5),15:(0.4,0.65),16:(0.6,0.65)}
    for i,(x,y) in coords.items(): pts[i]={"x":x,"y":y,"z":0,"visibility":0.9}
    for i in range(23,33): pts[i]={"x":0.5,"y":1.5,"z":0,"visibility":0.1}  # hallucinated legs excluded
    return pts
class T(unittest.TestCase):
    def test_upper_ignores_legs(self): self.assertEqual(evaluate_upper_body(lm())["anatomy_gate"],"pass_bounded")
    def test_upper_none(self): self.assertFalse(evaluate_upper_body(None)["pose_detected"])
    def test_hand(self):
        h=[{"x":i*0.01,"y":i*0.01} for i in range(21)]
        self.assertTrue(hand_evaluate([h])[0]["chains_positive"])
    def test_transfer(self):
        pos=np.random.RandomState(0).randn(10,4,3); pos[:,0]=0
        out,dev,cos=transfer_motion(pos,[-1,0,1,1],[0,2,1,1.5])
        self.assertLess(dev,1e-9); self.assertGreater(cos,0.999)
    def test_local_edit(self):
        s=np.zeros((10,3,3)); out,info=local_edit(s,1,3,6,[1,0,0])
        self.assertTrue(info["outside_frames_bit_identical"]); self.assertTrue(info["other_joints_bit_identical"])
if __name__=="__main__": unittest.main()
