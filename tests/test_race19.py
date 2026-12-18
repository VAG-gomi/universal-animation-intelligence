import os, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race19.video import (intake_video, encode_v1, thought_loop,
                              write_v2, reconstruct_v2,
                              audit_no_original, verdict_template,
                              learning_unlocked, learn, VERDICT_FIELDS)


class TestRace19(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.mkdtemp()
        n, h, w = 12, 96, 80
        frames = np.zeros((n, h, w, 3), np.uint8)
        frames[:] = (30, 30, 60)
        for t in range(n):  # moving bright square = displacement
            x = 5 + t * 4
            frames[t, 30:60, x:x + 25] = (240, 200, 190)
            frames[t, 40:50, x + 5:x + 15] = (250, 150, 160)
        self.src = os.path.join(self.td, "clip.mp4")
        p = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "12",
             "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-crf", "10", self.src], input=frames.tobytes())
        assert p.returncode == 0
        self.frames, self.meta = intake_video(self.src)
        self.v1 = os.path.join(self.td, "v1.uai")
        encode_v1(self.frames, self.meta, self.v1, provenance="test")

    def tearDown(self):
        shutil.rmtree(self.td)

    def test_thought_improves_panel_and_temporal_no_original(self):
        with self.assertRaises(PermissionError):
            thought_loop(self.v1, original_path=self.src)
        loop = thought_loop(self.v1)
        scores = [loop["log"][0]["verifier"]["score"]] + [
            r["verifier_after"]["score"] for r in loop["log"][1:]]
        self.assertGreater(len(scores), 1)
        self.assertLess(scores[-1], scores[0])
        ow, oh = self.meta["orig_size"]
        orig = self.frames[:, :oh, :ow]
        self.assertLess(np.abs(orig - loop["replica_after"]).mean(),
                        np.abs(orig - loop["replica_before"]).mean())
        # displacement eye saw motion
        self.assertGreater(
            loop["st"]["displacement"]["median_spacing"], 0)

    def test_v2_npc_isolated_audit(self):
        loop = thought_loop(self.v1)
        v2 = os.path.join(self.td, "v2.uai")
        write_v2(self.v1, loop, v2)
        self.assertTrue(audit_no_original(self.v1, self.frames)["pass"])
        self.assertTrue(audit_no_original(v2, self.frames)["pass"])
        replica, manifest, _ = reconstruct_v2(v2)
        self.assertTrue(np.allclose(replica, loop["replica_after"],
                                    atol=1e-3))
        self.assertFalse(manifest["thought"]
                         ["external_intelligence_in_loop"])
        with self.assertRaises(PermissionError):
            reconstruct_v2(v2, original_path=self.src)
        iso = os.path.join(self.td, "iso"); os.makedirs(iso)
        shutil.copy(v2, os.path.join(iso, "only.uai"))
        r2, _, _ = reconstruct_v2(os.path.join(iso, "only.uai"))
        self.assertTrue(np.allclose(replica, r2, atol=1e-3))

    def test_video_learning_locked_panel_pass_not_enough(self):
        with self.assertRaises(PermissionError):
            learn()
        with self.assertRaises(PermissionError):
            learn(verdict_template())
        panel_pass = {"fields": {f: "PASS" for f in
                                 ["identity", "composition", "colour",
                                  "line", "detail", "no_loss"]}}
        self.assertFalse(learning_unlocked(panel_pass))
        with self.assertRaises(PermissionError):
            learn(panel_pass)
        video_pass = {"fields": {f: "PASS" for f in VERDICT_FIELDS}}
        self.assertTrue(learning_unlocked(video_pass))


if __name__ == "__main__":
    unittest.main()
