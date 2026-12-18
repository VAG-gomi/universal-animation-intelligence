import json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
from uai.race2.core import (POSES, render_pose, score_landmarks, predict_all,
                            ema, one_euro, kalman_filter, jitter, GT_IDX)
from uai.race2.construct3d import (bvh_to_project, project_to_bvh_text,
                                   capsule_obj, bone_constancy)
from uai.real_motion.bvh import parse_bvh, forward_kinematics

ROOT=Path(__file__).resolve().parents[1]

class Race2(unittest.TestCase):
    def test_render_and_perfect_score(self):
        img=render_pose(POSES["stand"],"anime"); self.assertEqual(img.size,(512,512))
        lm=[{"x":0,"y":0}]*33
        lm=list(lm)
        from uai.race2.core import GT_NAMES
        for n,i in zip(GT_NAMES,GT_IDX):
            lm[i]={"x":POSES["stand"][n][0],"y":POSES["stand"][n][1]}
        s=score_landmarks(POSES["stand"],lm)
        self.assertTrue(s["detected"]); self.assertAlmostEqual(s["mpjpe_norm"],0)
        self.assertEqual(s["pck_0.2_torso"],1.0)
        self.assertFalse(score_landmarks(POSES["stand"],None)["detected"])

    def test_predictors_linear_series(self):
        t=np.arange(60.)[:,None]; series=np.concatenate([t,2*t],axis=1)
        mse,info=predict_all(series,36)
        self.assertLess(mse["linear"],1e-20)
        self.assertEqual(info["ridge_small_params"],2)
        self.assertLess(mse["ridge_small"],1e-3)  # ridge lambda=1 shrinkage

    def test_filters_reduce_jitter(self):
        rng=np.random.default_rng(1); gt=np.zeros((100,2)); noisy=gt+rng.normal(0,.01,gt.shape)
        self.assertLess(jitter(ema(noisy)),jitter(noisy))
        self.assertLess(jitter(one_euro(noisy)),jitter(noisy))
        self.assertLess(jitter(kalman_filter(noisy)),jitter(noisy))

    def test_3d_roundtrip(self):
        bvh=parse_bvh((ROOT/"data/external/cmu/35_01.bvh").read_text())
        proj=bvh_to_project(bvh)
        self.assertEqual(json.loads(json.dumps(proj)),proj)
        bvh2=parse_bvh(project_to_bvh_text(proj))
        self.assertLess(float(np.max(np.abs(bvh2.frames-bvh.frames))),1e-5)
        maxdev,parents=bone_constancy(bvh); self.assertLess(maxdev,1e-6)
        obj,stats=capsule_obj(forward_kinematics(bvh,30),parents)
        self.assertTrue(stats["finite"] and stats["face_indices_in_range"])
        self.assertGreater(stats["vertices"],0)

if __name__=="__main__": unittest.main()
