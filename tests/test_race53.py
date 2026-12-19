import json, os, unittest
ROOT=os.path.join(os.path.dirname(__file__),"..")
class T(unittest.TestCase):
    def test_results(self):
        r=json.load(open(os.path.join(ROOT,"examples/race53/results.json")))
        self.assertIn("integrated",r["mean"]); self.assertFalse(r["pass"])
        self.assertTrue(os.path.exists(os.path.join(ROOT,"examples/race53/actual_vs_integrated_vs_copy_idle_loco.mp4")))
if __name__=="__main__": unittest.main()
