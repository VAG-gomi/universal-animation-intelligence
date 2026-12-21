import sys,os,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","src"))
import numpy as np
from uai.newborn.small_practise import Tiny,predict
class T(unittest.TestCase):
 def paths(self):
  rng=np.random.default_rng(0);out=[]
  for i in range(16):
   v=rng.normal(0,1,(12,2));p=np.stack([v*t for t in range(15)]);out.append(p)
  return out
 def test_params_dose_box(self):
  m=Tiny();m.train(self.paths(),10);self.assertEqual(m.presentations,160)
  self.assertEqual(len(m.theta),3);self.assertTrue((m.theta>=0).all())
 def test_zero_is_freeze_abstain(self):
  p=np.zeros((15,12,2));pr,ab=predict(np.zeros(3),p);self.assertTrue(ab);self.assertTrue((pr==0).all())
 def test_massed_dose(self):
  m=Tiny();m.train(self.paths(),10,mode="massed");self.assertEqual(m.presentations,160)
if __name__=="__main__":unittest.main()
