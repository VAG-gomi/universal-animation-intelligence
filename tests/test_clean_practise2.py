import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples", "clean_practise2"))
import run

class TestCleanPractise2(unittest.TestCase):
    def test_param_count_27(self):
        theta, gain = run.init_params()
        self.assertEqual(theta.size + gain.size, 27)
        self.assertTrue(np.allclose(theta[:,0], 0.5*np.arange(1,8)))
        self.assertTrue(np.allclose(gain, 1.0))

    def test_gradient_matches_finite_differences(self):
        rng = np.random.default_rng(3)
        F = rng.normal(0, 0.02, (4,3,17,3))
        last = rng.normal(0, 0.3, (4,17,3))
        Y = last[:,None] + rng.normal(0, 0.05, (4,7,17,3))
        gc = run.gradient_check(F, last, Y, tau=0.01)
        self.assertTrue(gc['pass_'], gc)

    def test_ablation_is_position_only(self):
        rng = np.random.default_rng(4)
        F = rng.normal(0, 0.02, (3,17,3)); last = rng.normal(0,0.3,(17,3))
        Y = last[None] + rng.normal(0,0.05,(7,17,3))
        theta, gain = run.init_params()
        L,_,_,info = run.loss_and_grad(theta,gain,F,last,Y,0.01,full=False)
        self.assertAlmostEqual(L, 400*info['Lpos'])
        L2,_,_,info2 = run.loss_and_grad(theta,gain,F,last,Y,0.01,full=True)
        self.assertAlmostEqual(L2, 400*info2['Lpos']+info2['Ldir']+info2['Lspace'])

    def test_action_key(self):
        self.assertEqual(run.action_key('A4_LookAround'), 'A04')
        self.assertEqual(run.action_key('B16_Walk'), 'B16')
        self.assertEqual(run.action_key('C03_Run'), 'C03')
        self.assertIsNone(run.action_key('MartialArtsKick'))

    def test_freeze_spacing_zero_and_net(self):
        X = np.random.default_rng(5).normal(0,0.3,(6,15,17,3))
        pred = np.repeat(X[:,7:8],7,axis=1)
        m = run.section_metrics(pred, X, tau=0.001)
        self.assertAlmostEqual(m['spacing'], 0.0)
        self.assertAlmostEqual(m['net_ratio'], 0.0)

if __name__ == '__main__':
    unittest.main()
