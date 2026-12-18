import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from uai.race8.engine import (ACTS, LIMITS, Springs, channels_at,
                              foot_targets, ik_2bone, pose_vector, skeleton)
from uai.race8.evaluate import run

class TestRace8(unittest.TestCase):
    def test_acts_exist(self):
        self.assertEqual(set(ACTS), {"idle", "hears_name", "shy_wave",
                                     "bow", "walk", "turn"})
    def test_joint_limits(self):
        for act, spec in ACTS.items():
            for f in range(spec["frames"]):
                p = channels_at(act, f)
                for ch, (lo, hi) in LIMITS.items():
                    self.assertTrue(lo <= p[ch] <= hi, (act, f, ch, p[ch]))
    def test_every_frame_new_pose(self):
        for act, spec in ACTS.items():
            vecs = [pose_vector(act, f) for f in range(spec["frames"])]
            diffs = [math.dist(a, b) for a, b in zip(vecs, vecs[1:])]
            self.assertGreaterEqual(
                sum(d > 1e-4 for d in diffs) / len(diffs), 0.97, act)
            self.assertTrue(all(d > 0 for d in diffs), act)  # never identical
    def test_ik_exact_and_clamp(self):
        _, _, err = ik_2bone((0, 0), (60, 80), 94, 90, 1)
        self.assertLess(err, 1e-6)
        _, end, _ = ik_2bone((0, 0), (500, 0), 94, 90, 1)
        self.assertAlmostEqual(math.hypot(*end), 184, places=6)
    def test_walk_foot_contact(self):
        from uai.race8.engine import GAIT
        for f in range(240):
            a, b = foot_targets(f), foot_targets(f + 1)
            for s in "lr":
                if a[s][2] and b[s][2]:
                    self.assertLess(abs((b[s][0] - a[s][0]) + GAIT["ground_speed"]), 0.5)
    def test_hair_lag_and_springs_move(self):
        sp = Springs()
        early = sp.simulate("hears_name", 36)["hair"][3][-1]
        late = sp.simulate("hears_name", 90)["hair"][3][-1]
        self.assertGreater(math.dist(early, late), 6)
        skirt = sp.simulate("bow", 100)["skirt"]
        self.assertTrue(all(math.isfinite(c) for q in skirt for c in q))
    def test_face_channels(self):
        self.assertLessEqual(min(channels_at("idle", f)["eye_open"]
                                 for f in range(240)), 0.15)
        self.assertGreaterEqual(max(channels_at("hears_name", f)["blush"]
                                    for f in range(210)), 0.65)
    def test_skeleton_finite_all_frames(self):
        for act, spec in ACTS.items():
            for f in range(0, spec["frames"], 7):
                sk = skeleton(act, f)
                for k, v in sk.items():
                    if isinstance(v, tuple):
                        self.assertTrue(all(math.isfinite(c) for c in v), (act, f, k))
    def test_demo_no_crossfade_no_images(self):
        path = os.path.join(os.path.dirname(__file__), "..",
                            "examples", "race8", "demo.html")
        html = open(path).read()
        self.assertNotIn("globalAlpha", html)
        self.assertNotIn("<img", html)
        for token in ("Silhouette", "Skeleton overlay", "fps",
                      "contact sheet", "timing chart"):
            self.assertIn(token, html)
    def test_bars_except_silhouette(self):
        r = run()
        for k, b in r["bars"].items():
            if k.startswith("4_"):
                self.assertFalse(b["pass"])  # kept FAIL, see RACE8.md
                self.assertGreater(b["min_pair"], 0.02)
            else:
                self.assertTrue(b["pass"], k)

if __name__ == "__main__":
    unittest.main()
