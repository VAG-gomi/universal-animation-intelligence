import hashlib, unittest
from pathlib import Path
import numpy as np
from uai.real_motion.bvh import parse_bvh, forward_kinematics, extract_positions
from uai.real_motion.run_experiment import run, JOINTS

MINI = """HIERARCHY
ROOT Hips
{
 OFFSET 0 0 0
 CHANNELS 6 Xposition Yposition Zposition Zrotation Yrotation Xrotation
 JOINT Child
 {
  OFFSET 0 10 0
  CHANNELS 3 Zrotation Yrotation Xrotation
  End Site
  {
   OFFSET 0 5 0
  }
 }
}
MOTION
Frames: 2
Frame Time: 0.0083333
0 0 0 0 0 0 0 0 0
1 2 3 90 0 0 0 0 0
"""
REAL = Path(__file__).resolve().parents[1] / "data/external/cmu/35_01.bvh"

class TestBVH(unittest.TestCase):
    def test_parse_and_fk_identity(self):
        bvh = parse_bvh(MINI)
        self.assertEqual(bvh.joint_names, ["Hips", "Child"])
        pos = forward_kinematics(bvh, 0)
        np.testing.assert_allclose(pos["Child"], [0, 10, 0], atol=1e-9)
    def test_fk_root_rotation_z90(self):
        # Zrotation=90 on root: child offset (0,10,0) -> (-10,0,0), plus root pos
        pos = forward_kinematics(parse_bvh(MINI), 1)
        np.testing.assert_allclose(pos["Hips"], [1, 2, 3], atol=1e-9)
        np.testing.assert_allclose(pos["Child"], [-9, 2, 3], atol=1e-9)
    def test_bad_motion_size_rejected(self):
        with self.assertRaises(ValueError):
            parse_bvh(MINI.replace("Frames: 2", "Frames: 3"))
    def test_missing_joint_rejected(self):
        with self.assertRaises(KeyError):
            extract_positions(parse_bvh(MINI), ["Nope"], [0])

@unittest.skipUnless(REAL.exists(), "CMU clip not downloaded")
class TestRealClip(unittest.TestCase):
    def test_provenance_hash_and_shape(self):
        raw = REAL.read_bytes()
        self.assertEqual(len(raw), 270282)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
            "91d947f840845d00054dd331cb7e5c6a0195ee56406dc43273dbdc26467bc066")
        bvh = parse_bvh(raw.decode())
        self.assertEqual((len(bvh.frames), len(bvh.joints)), (359, 31))
        self.assertAlmostEqual(bvh.fps, 120.0, places=2)
    def test_experiment_bounds_and_params(self):
        r = run(REAL)
        self.assertLess(r["extraction"]["bone_length_max_deviation_file_units"], 1e-9)
        p = r["prediction_one_step_30fps"]
        self.assertEqual(p["total_parameters"], (1 + 4 * 42) * 42)
        self.assertEqual(p["imported_parameters"], 0)
        # recorded negative result: learned does NOT beat both baselines
        self.assertFalse(p["learned_beats_both_baselines"])
        self.assertLess(p["results"]["ridge_learned"]["mse_file_units2"],
                        p["results"]["persistence"]["mse_file_units2"])
        self.assertLess(r["representation_test_segment"]["sparse_keyframe_linear"],
                        r["representation_test_segment"]["persistence_hold"])

if __name__ == "__main__":
    unittest.main()
