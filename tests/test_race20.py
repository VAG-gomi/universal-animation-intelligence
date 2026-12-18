import os, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race19.video import (intake_video, encode_v1, thought_loop,
                              write_v2, verdict_template, learn)
from uai.race20.compact import write_v3_compact, reconstruct_v3

class TestRace20(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.mkdtemp()
        n, h, w = 12, 96, 80
        frames = np.zeros((n, h, w, 3), np.uint8); frames[:] = (30, 30, 60)
        for t in range(n):
            x = 5 + t * 4
            frames[t, 30:60, x:x+25] = (240, 200, 190)
        self.src = os.path.join(self.td, "clip.mp4")
        p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
            "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "12", "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "10",
            self.src], input=frames.tobytes())
        assert p.returncode == 0
        self.frames, self.meta = intake_video(self.src)
        self.v1 = os.path.join(self.td, "v1.uai")
        encode_v1(self.frames, self.meta, self.v1, provenance="test")
        self.loop = thought_loop(self.v1)

    def tearDown(self):
        shutil.rmtree(self.td)

    def test_compact_lossless_identical_and_smaller(self):
        v2 = os.path.join(self.td, "v2.uai")
        man2 = write_v2(self.v1, self.loop, v2)
        v3 = os.path.join(self.td, "v3.uai")
        man3 = write_v3_compact(self.v1, self.loop, v3, budget_drop=0)
        rep, m, _ = reconstruct_v3(v3)
        self.assertTrue(np.allclose(rep, self.loop["replica_after"],
                                    atol=1e-3))
        self.assertTrue(m["compact"]["lossless_vs_v2"])
        self.assertLess(man3["uai_bytes"], man2["uai_bytes"])

    def test_budget_arm_declared_and_refusal_and_lock(self):
        v3 = os.path.join(self.td, "v3b.uai")
        man3 = write_v3_compact(self.v1, self.loop, v3, budget_drop=1)
        self.assertFalse(man3["compact"]["lossless_vs_v2"])
        with self.assertRaises(PermissionError):
            reconstruct_v3(v3, original_path=self.src)
        with self.assertRaises(PermissionError):
            learn(verdict_template("test"))

if __name__ == "__main__":
    unittest.main()
