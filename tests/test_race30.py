import json, unittest
from pathlib import Path
ROOT=Path.home()/"workspace/uai"
class T(unittest.TestCase):
 def test_bars(self):
  r=json.load(open(ROOT/"examples/race30/results.json"))
  self.assertTrue(all(r["bars"].values())); self.assertGreaterEqual(r["auroc"],0.9)
 def test_hand_detect(self):
  r=json.load(open(ROOT/"examples/race30/hand_detect.json"))
  self.assertIn("UNKNOWN",r["bound"])
if __name__=="__main__": unittest.main()
