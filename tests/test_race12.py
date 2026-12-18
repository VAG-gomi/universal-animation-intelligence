import json, os, sys, unittest
sys.path.insert(0, os.path.expanduser('~/workspace/uai/src'))
ROOT=os.path.expanduser('~/workspace/uai')
class T(unittest.TestCase):
    def test_provenance(self):
        r=json.load(open(f'{ROOT}/examples/race12/results.json'))
        self.assertEqual(r['provenance_audit'],{'frames':600,'actual':600,'own_demo_frames':0})
        self.assertTrue(all(m['provenance']=='actual_animation' for m in r['manifest']))
    def test_no_own_demo_in_code(self):
        for f in ['learn.py','learn_delta.py','simulator.py']:
            s=open(f'{ROOT}/src/uai/race12/{f}').read()
            for bad in ['race8','race9','race10']: self.assertNotIn(bad,s)
    def test_shuffled_worse(self):
        r=json.load(open(f'{ROOT}/examples/race12/results.json')); self.assertTrue(r['bars']['B3_shuffled_worse_h4'])
    def test_simulator_invariants(self):
        s=json.load(open(f'{ROOT}/examples/race12/simulator_hears_name.json'))
        inv=s['invariants']; self.assertEqual(inv['planted_slide_max'],0.0)
        self.assertTrue(inv['com_in_support_or_step']); self.assertGreater(inv['secondary_lag_frames']['lag'],0)
        self.assertTrue(inv['spacing_not_constant']); self.assertEqual(len(s['states']),120)
    def test_intention_unknown(self):
        r=json.load(open(f'{ROOT}/examples/race12/results.json'))
        self.assertTrue(all(v['proposal']=='UNKNOWN' for v in r['intention']['details'].values()))
if __name__=='__main__': unittest.main()
