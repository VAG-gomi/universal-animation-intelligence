import copy, math, unittest
from uai.planner import parse_instruction
from uai.stage3 import anatomy, correction, creative, executive, identity, memory, motion, physics, temporal

class TestAnatomy(unittest.TestCase):
    def test_default_gate_passes_and_unlocks(self):
        r=anatomy.validate_anatomy(); self.assertEqual(r["error_count"],0); self.assertTrue(r["expression_unlocked"])
    def test_hidden_hand_fails(self):
        r=anatomy.validate_anatomy(hands=[anatomy.hand_pose("fist","l",visible=False),anatomy.hand_pose("open_palm","r")])
        self.assertEqual(r["anatomy_gate"],"fail"); self.assertFalse(r["expression_unlocked"])
    def test_elongated_finger_caught(self):
        h=anatomy.hand_pose("open_palm","r"); h["fingers"]["index"]["joints"][-1][1]+=0.05
        r=anatomy.validate_anatomy(hands=[anatomy.hand_pose("clutch","l"),h])
        self.assertTrue(any("elongated" in e for e in r["errors"]))
    def test_merged_fingers_caught(self):
        h=anatomy.hand_pose("open_palm","r")
        h["fingers"]["middle"]["joints"]=copy.deepcopy(h["fingers"]["index"]["joints"])
        r=anatomy.validate_anatomy(hands=[anatomy.hand_pose("clutch","l"),h])
        self.assertTrue(any("merged" in e for e in r["errors"]))
    def test_costume_drift_and_joint_limit_caught(self):
        r=anatomy.validate_anatomy({"elbow_r":999},costume={"cardigan_buttons":4,"cardigan_pockets":2,"ribbed_cuffs":2})
        self.assertGreaterEqual(r["error_count"],2)
    def test_all_presets_valid_and_sheet_noncanon(self):
        for p in anatomy.HAND_PRESETS:
            r=anatomy.validate_anatomy(hands=[anatomy.hand_pose(p,"l"),anatomy.hand_pose(p,"r")])
            self.assertEqual(r["error_count"],0,(p,r["errors"]))
        self.assertIn("legs",anatomy.construction_sheet()["non_canon"])

class TestMotion(unittest.TestCase):
    def test_representation_experiment_shape_and_control(self):
        r=motion.representation_experiment(seeds=range(100,104))
        for fam in motion.FAMILIES: self.assertIn(r["families"][fam]["winner"],
            ("sparse_keyframe","fourier","polynomial"))
        nc=r["families"]["negative_control_shuffled_sine"]
        self.assertLess(nc["fourier_mse_ordered"],nc["fourier_mse_shuffled"])
    def test_learned_exact_params_and_bounded_win(self):
        r=motion.predictor_experiment()
        self.assertEqual(r["total_parameters"],18); self.assertEqual(r["imported_parameters"],0)
        self.assertTrue(r["results"]["sine"]["learned_beats_both_baselines"])
        self.assertFalse(r["results"]["linear"]["learned_beats_both_baselines"])
        self.assertFalse(r["results"]["hold_step"]["learned_beats_both_baselines"])

class TestTemporalPhysics(unittest.TestCase):
    def test_chart_locked_frames(self):
        c=temporal.timing_chart("wave",2.0,24); self.assertEqual(c["total_frames"],48)
        self.assertEqual([b["name"] for b in c["beats"]],["anticipation","action","hold","settle"])
    def test_overlap_and_quantize(self):
        self.assertEqual(temporal.schedule_overlap([{"name":"a","start_s":0,"duration_s":2},
            {"name":"b","start_s":1.5,"duration_s":2}])[0]["overlap_s"],0.5)
        self.assertEqual(temporal.rhythm_quantize([0.26,0.74],0.5),[0.5,0.5])
    def test_projectile_bounces_and_stylised_flag(self):
        self.assertGreater(physics.projectile()["bounces"],0)
        self.assertEqual(physics.projectile(stylised_gravity_scale=0.4)["mode"],"stylised")
    def test_hair_constraints_and_squash_volume(self):
        self.assertLess(physics.hair_chain(wind=2.0)["max_segment_error"],1e-3)
        self.assertAlmostEqual(physics.squash_stretch(-0.3)["area"],1.0)
    def test_balance(self):
        self.assertTrue(physics.balance_check(0.0)["balanced"])
        self.assertFalse(physics.balance_check(0.5)["balanced"])

class TestIdentityCreative(unittest.TestCase):
    def test_separation(self): self.assertTrue(identity.separation_experiment()["separation_holds"])
    def test_compound_sequence_parallel(self):
        p=creative.parse_compound("wave then bow while reaching")
        self.assertEqual(p["actions"],["wave","bow"]); self.assertEqual(p["segments"][1]["parallel"],["reach"])
    def test_compound_scene_and_local_edit_preserves_outside(self):
        s=creative.build_compound_scene("wave then bow then shy_hide")
        self.assertEqual(s["duration_s"],6.0)
        before=[kf for kf in s["keyframes"] if kf["t"]<2.0]
        edited=creative.local_edit(s,1,"reach")
        after=[kf for kf in edited["keyframes"] if kf["t"]<2.0]
        self.assertEqual(before,after); self.assertEqual(edited["compound_actions"][1],"reach")
    def test_capacitor_self_changes_delay_leak_not_only_volume(self):
        shy=creative.capacitor_plan("miss_shy_lady",5); genki=creative.capacitor_plan("genki",5)
        self.assertNotEqual(shy["delay_ms"],genki["delay_ms"])
        self.assertNotEqual(shy["primary_leak"],genki["primary_leak"])
        self.assertTrue(shy["secondary_cap_respected"]); self.assertEqual(shy["carried_remainder"],1)

class TestCorrectionMemoryExecutive(unittest.TestCase):
    def test_correction_clamps_to_pass(self):
        s=parse_instruction("wave"); s["keyframes"][1]["angles"]["elbow_r"]=999.0
        r=correction.correct_scene(s); self.assertEqual(r["passed"],r["total"])
    def test_correction_refuses_inventing_identity(self):
        s=parse_instruction("wave"); s["character"]["identity_anchors"]=[]
        r=correction.correct_scene(s)
        self.assertTrue(any("refused" in entry for entry in r["log"]))
        self.assertLess(r["passed"],r["total"])
    def test_memory_canon_forget_recall(self):
        r=memory.memory_experiment()
        self.assertFalse(r["inferred_in_canon"]); self.assertTrue(r["heldout_correction_recalled"])
        self.assertEqual(r["anchor_strength_after_forget"],[1.0]); self.assertEqual(len(r["contradictions"]),1)
    def test_single_unverified_instruction_not_permanent(self):
        m=memory.ControlledMemory(); e=m.add("episodic","user said once","OBSERVED",verified=False)
        self.assertFalse(e["permanent"]); self.assertEqual(m.canon(),[])
    def test_executive_route_and_selective_miss(self):
        self.assertIn("anatomy",executive.route("draw_character")["modules"])
        r=executive.selective_evaluation_experiment(parse_instruction("wave"))
        rows={x["stride"]:x["planted_violation_detected"] for x in r["rows"]}
        self.assertTrue(rows[1]); self.assertFalse(rows[8])  # quality cost of selectivity, measured
    def test_cache_reuse(self):
        c=executive.ResultCache(); calls=[]
        f=lambda: calls.append(1) or 42
        self.assertEqual(c.get_or_compute("k",f),42); self.assertEqual(c.get_or_compute("k",f),42)
        self.assertEqual(len(calls),1); self.assertEqual(c.hits,1)

if __name__=="__main__": unittest.main()
