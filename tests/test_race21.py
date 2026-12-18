import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from uai.race21.learn import (LOOPS, owner_verdict, require_unlocked,
    features, fit_grammar, rollout, generate_sequence)
from uai.race19.video import verdict_template

def synth(n=40, phase=0.0):
    t = np.arange(n)
    panels = []
    for i in t:
        regs = {}
        for j, name in enumerate(
                ["hair", "blush", "cardigan", "skirt", "skin"]):
            regs[name] = {"centroid_norm": [
                0.5 + 0.02 * np.sin(i / 5 + phase + j),
                0.4 + 0.01 * np.cos(i / 6 + phase)], "frac": 0.1}
        panels.append({"regions": regs, "mean_rgb": [90, 70, 60],
                       "edge_frac": 0.08, "t": int(i)})
    st = {"panels": panels, "displacement": {
        "spacing_mae_per_transition": [2.0 + np.sin(i / 4)
                                       for i in range(n - 1)]}}
    return features(st)

class TestRace21(unittest.TestCase):
    def test_owner_pass_unlocks_and_unjudged_refused(self):
        verdicts = {n: owner_verdict(n) for n in LOOPS}
        self.assertTrue(require_unlocked(verdicts))
        bad = {n: verdict_template(n) for n in LOOPS}
        with self.assertRaises(PermissionError):
            require_unlocked(bad)

    def test_loco_grammar_shapes_and_exclusion(self):
        data = {n: synth(phase=i) for i, n in enumerate(LOOPS)}
        train = {n: data[n] for n in LOOPS if n != "idle"}
        model = fit_grammar(train)
        self.assertEqual(model["n_train_transitions"], 4 * 37)
        pred, sp = rollout(model, *data["idle"], 2, 8)
        self.assertEqual(pred.shape, (8, 19)); self.assertEqual(len(sp), 8)

    def test_generation_machine_only_deterministic(self):
        seed = np.zeros((64, 64, 3), np.float32); seed[:] = (40, 40, 60)
        seed[20:44, 20:44] = (220, 180, 160)
        X, _ = synth()
        gen, log = generate_sequence(seed, X[3:6], X[2])
        gen2, _ = generate_sequence(seed, X[3:6], X[2])
        self.assertEqual(gen.shape, (3, 64, 64, 3))
        self.assertTrue(np.allclose(gen, gen2)); self.assertEqual(len(log), 3)

if __name__ == "__main__":
    unittest.main()
