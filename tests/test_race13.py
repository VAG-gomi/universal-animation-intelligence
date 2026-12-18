import json,os,sys,unittest
ROOT=os.path.expanduser('~/workspace/uai'); sys.path.insert(0,f'{ROOT}/src')
from uai.race13.simulator import simulate
class Race13(unittest.TestCase):
    def test_results_bars(self):
        r=json.load(open(f'{ROOT}/examples/race13/results.json'))
        self.assertEqual(r['bars']['B1_provenance'],'PASS')
        self.assertEqual(r['bars']['B2_jepa_beats_persistence_h8_h15_cmu'],'PASS')
        self.assertEqual(r['bars']['B5_transfer_beats_persistence_h8_h15'],'FAIL')  # kept
        self.assertTrue(all(m['provenance'] in ('actual_motion','actual_animation')
                            for m in r['manifest']))
        self.assertLessEqual(r['new_download_bytes'],20_000_000)
    def test_no_own_demo_training(self):
        src=open(f'{ROOT}/src/uai/race13/run.py').read()
        for bad in ('race8','race9','race10'): self.assertNotIn(bad,src)
    def test_simulator_invariants(self):
        states,inv=simulate()
        self.assertTrue(inv['all_pass']); self.assertEqual(inv['planted_slide_max'],0)
        self.assertGreater(inv['secondary_lag_frames'],0)
        self.assertEqual(len(states[0]['joints']),15)
        self.assertIn('occlusion_layers_back_to_front',states[0])
    def test_framing_invariant(self):
        # relative-pose features: translating all joints changes nothing
        import numpy as np
        P=np.random.default_rng(0).normal(size=(5,4,3))
        def feat(P):
            rel=P-P.mean(1,keepdims=True)
            s=np.linalg.norm(rel,axis=2).mean(1,keepdims=True)[:,:,None]
            return (rel/s).reshape(5,-1)
        self.assertTrue(np.allclose(feat(P),feat(P+np.array([10.,-5,3]))))
if __name__=='__main__': unittest.main()
