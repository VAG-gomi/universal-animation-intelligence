import json, unittest
from pathlib import Path
ROOT=Path.home()/"workspace/uai"
class T(unittest.TestCase):
 def test_bars(self):
  r=json.load(open(ROOT/"examples/race29/results.json"))
  self.assertTrue(r["step1_contract_pass"])
  self.assertTrue(all(r["bars"].values()))
 def test_contract(self):
  c=json.load(open(ROOT/"examples/race29/S_t_idle.json"))
  self.assertEqual(len(c["panels"]),120); self.assertTrue(c["not_codec"])
  self.assertEqual(c["panels"][0]["M"]["camera"],"UNKNOWN")
if __name__=="__main__": unittest.main()
