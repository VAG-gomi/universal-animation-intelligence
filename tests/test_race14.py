import json, os, sys, unittest
ROOT = os.path.expanduser('~/workspace/uai'); sys.path.insert(0, f'{ROOT}/src')
from uai.race14.simulator3 import simulate, Camera, SEGMENTS
from uai.race14.evaluator import evaluate, _series_features
import numpy as np

class Race14BC(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.states, cls.inv, cls.meta = simulate(
            prior={'hold_frac': 0.04, 'vel_scale': 0.5})

    def test_b7_invariants(self):
        inv = self.inv
        self.assertTrue(inv['all_pass'], inv)
        self.assertEqual(inv['planted_slide_max'], 0.0)
        self.assertTrue(inv['com_in_support_or_step'])
        self.assertTrue(inv['joint_limits_ok'])
        self.assertTrue(inv['ground_contact_ok'])
        self.assertTrue(inv['occlusion_depth_consistent'])
        self.assertTrue(inv['camera_projection_finite'])
        self.assertGreater(inv['camera_in_frame_fraction'], 0.9)
        self.assertGreater(inv['walk_root_translation_m'], 0.5)
        self.assertGreater(inv['bow_pitch_max_deg'], 30)
        self.assertEqual(set(inv['acts_present']),
                         {'hears', 'wave', 'bow', 'walk', 'reach'})

    def test_cup_only_on_grasp_contact(self):
        g = self.inv['grasp_frame']; self.assertIsNotNone(g)
        self.assertLess(self.inv['grasp_wrist_cup_dist'], 0.04)
        home = self.states[0]['objects']['cup']['pos']
        for s in self.states[:g]:
            self.assertEqual(s['objects']['cup']['pos'], home)
            self.assertEqual(s['objects']['cup']['state'], 'on_table')
        self.assertNotEqual(self.states[-1]['objects']['cup']['pos'], home)
        self.assertEqual(self.states[-1]['objects']['cup']['state'], 'lifted')
        # door/table never contacted -> never change state
        self.assertTrue(all(s['objects']['door']['state'] == 'closed'
                            for s in self.states))

    def test_camera_projection_depth(self):
        cam = Camera()
        near = cam.project([0, 1, 1.0]); far = cam.project([0, 1, -1.0])
        self.assertLess(near['depth'], far['depth'])
        self.assertTrue(near['in_frame'] and far['in_frame'])
        for s in self.states[::60]:
            occ = s['camera']['occlusion_back_to_front']
            depths = [s['camera']['entity_projection'][e]['depth']
                      for e in occ]
            self.assertEqual(depths, sorted(depths, reverse=True))

    def test_evaluator_actual_only_and_b8(self):
        ev = evaluate(self.states, ROOT)
        self.assertFalse(ev['grammar_sources']['own_demo_output_used'])
        for src in ('cmu', 'avatar'):
            for m in ev['grammar_sources'][src]['manifest']:
                self.assertIn(m['provenance'],
                              ('actual_motion', 'actual_animation'))
        self.assertGreater(ev['grammar_sources']['cmu']['windows'], 0)
        self.assertGreater(ev['grammar_sources']['avatar']['windows'], 0)
        # B8 bar: mean true > mean shuffled (per-act losses kept in report)
        self.assertTrue(ev['B8_true_gt_shuffled_mean'],
                        (ev['true_mean_score'], ev['shuffled_mean_score']))

    def test_grammar_features_shuffle_sensitive(self):
        t = np.linspace(0, 1, 180)
        X = np.stack([np.sin(2 * np.pi * t), t], axis=1)
        f = _series_features(X, np.sin(2 * np.pi * t - 0.3), 60)
        rng = np.random.default_rng(0); perm = rng.permutation(180)
        fs = _series_features(X[perm], np.sin(2 * np.pi * t - 0.3)[perm], 60)
        self.assertGreater(f['speed_autocorr1'], fs['speed_autocorr1'])
        self.assertLess(f['log_jerk_ratio'], fs['log_jerk_ratio'])

    def test_results_file_bars(self):
        r = json.load(open(f'{ROOT}/examples/race14/results_bc.json'))
        self.assertEqual(r['bars']['B7_simulator_invariants'], 'PASS')
        self.assertEqual(r['bars']['B8_true_gt_shuffled_mean'], 'PASS')
        self.assertTrue(r['protocol_sha256'].startswith('64bd8c19'))

if __name__ == '__main__':
    unittest.main()
