import json,os,sys,unittest
ROOT=os.path.expanduser('~/workspace/uai');sys.path.insert(0,f'{ROOT}/src')
class T(unittest.TestCase):
 def setUp(self): self.r=json.load(open(f'{ROOT}/examples/race15/results.json'))
 def test_provenance(self):
  self.assertEqual(self.r['own_demo_output_training_frames'],0)
  self.assertTrue(self.r['bars']['B1_provenance_0_own_output'])
 def test_visible_only(self):
  self.assertNotIn('l_wrist',self.r['A']['kept_joints'])
  self.assertIn('l_wrist',self.r['A']['dropped_joints'])
 def test_bars_honest(self):
  self.assertFalse(self.r['bars']['B3_primary_jepa_beats_persistence_h8_h15'])
  self.assertTrue(self.r['bars']['B7_warp_beats_copy_and_shuffled_worse_each_clip'])
 def test_demo_audit(self):
  d=open(f'{ROOT}/examples/race15/demo.html').read()
  self.assertNotIn('globalAlpha',d);self.assertNotIn('rotate(',d)
  self.assertIn('Eye',d)
 def test_grammar_fix_wave(self):
  self.assertTrue(self.r['C']['acts']['wave']['true_ge_shuffled'])
  self.assertFalse(self.r['C']['acts']['bow']['true_ge_shuffled'])
if __name__=='__main__':unittest.main()
