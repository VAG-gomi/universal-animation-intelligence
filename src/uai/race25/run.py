"""Race25 run: learn from TRACE actual loops, generate replica from
learned model + seed panel only (no raw trace overlay), side-by-side
actual vs learned replica, deep numbers vs copy, LOCO honesty arm."""
import hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race22.learn import load_loop
from uai.race25.learn import PhaseOscillatorModel, pose_coef, LOOPS
from uai.race19.video import deep_numbers, verdict_template

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race25")
R20 = os.path.join(ROOT, "examples", "race20")
R24 = os.path.join(ROOT, "examples", "race24")
PROTOCOL = ("Race25 owner: raw trace shown, need after learning model "
 "replicate what it saw. Learn phase/oscillator per macroblock + "
 "delta sign-flip from TRACE actual loops (race20 representations + "
 "race24 TRACE summaries); generate replica from learned model + "
 "seed panel ONLY, no raw trace overlay, no external intelligence, "
 "no own-output training; side-by-side actual vs learned replica; "
 "deep numbers vs copy; seen-loop = memorized phase advance "
 "disclosed; LOCO = generalization arm FAIL kept if worse than copy.")

def write_mp4(frames, fps, path):
    h, w = frames.shape[1], frames.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=np.clip(np.round(frames), 0, 255).astype(np.uint8).tobytes())
    assert p.returncode == 0, path

def arm_numbers(actual, gen, seed):
    rng = np.random.default_rng(25)
    return {"deep_vs_actual": deep_numbers(actual, gen),
            "copy_seed_mae": round(float(np.abs(
                actual - seed.astype(float)).mean()), 4),
            "shuffled_gen_mae": round(float(np.abs(
                actual - gen[rng.permutation(len(gen))]).mean()), 4)}

def main():
    os.makedirs(OUT, exist_ok=True)
    panels_all, P_all, hashes, traces = {}, {}, {}, {}
    for n in LOOPS:
        uai = os.path.join(R20, f"{n}_v3_budget1.uai")
        hashes[n] = hashlib.sha256(open(uai, "rb").read()).hexdigest()
        panels, _F, _m = load_loop(uai)
        panels_all[n] = panels; P_all[n] = pose_coef(panels)
        tj = os.path.join(R24, f"trace_{n}_fine48.json")
        if os.path.exists(tj):
            traces[n] = json.load(open(tj))["summary"]
        print(n, panels.shape, flush=True)
    res = {"protocol": PROTOCOL,
           "protocol_sha256": hashlib.sha256(PROTOCOL.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "own_output_training": False,
           "raw_trace_overlay_in_replica": False,
           "seed_only": True,
           "training_material": "race20 .uai representations of actual "
           "loops + race24 TRACE summaries; sha256 below",
           "representation_sha256": hashes,
           "trace_summaries": traces}
    # ---- seen-loop replication: train all 5, seed idle panel 2 only
    model = PhaseOscillatorModel(P_all, traces)
    seed = panels_all["idle"][2]; actual = panels_all["idle"][3:63].astype(float)
    res["seen_loop"] = {"train_loops": LOOPS, "params": model.params,
                        "seed": "idle panel 2 only", "horizon": 60,
                        "bound": "memorized phase-trajectory advance; "
                                 "not novel acting"}
    gen_main = None
    for mode in ("phase", "oscillator"):
        gen, info = model.generate(seed, 60, mode)
        res["seen_loop"][mode] = {**info, **arm_numbers(actual, gen, seed)}
        print("seen", mode, info, res["seen_loop"][mode]["deep_vs_actual"],
              "copy", res["seen_loop"][mode]["copy_seed_mae"], flush=True)
        if mode == "phase":
            gen_main = gen
    write_mp4(np.concatenate([actual, gen_main], axis=2), 24,
              os.path.join(OUT, "actual_vs_learned_replica_idle.mp4"))
    mid = 30
    Image.fromarray(np.clip(np.round(np.concatenate(
        [actual[mid], gen_main[mid]], axis=1)), 0, 255).astype(np.uint8)
        ).save(os.path.join(OUT, "actual_vs_learned_replica_idle_mid.png"))
    # ---- LOCO generalization: held loop never trained, seed panel 10
    res["loco"] = {}
    for held in LOOPS:
        train = {n: P_all[n] for n in LOOPS if n != held}
        m = PhaseOscillatorModel(train, traces)
        seed = panels_all[held][10]
        actual = panels_all[held][11:71].astype(float)
        entry = {"params": m.params, "seed": f"{held} panel 10 only"}
        for mode in ("phase", "oscillator"):
            gen, info = m.generate(seed, 60, mode)
            entry[mode] = {**info, **arm_numbers(actual, gen, seed)}
        res["loco"][held] = entry
        print("loco", held,
              entry["phase"]["deep_vs_actual"]["mae"],
              entry["oscillator"]["deep_vs_actual"]["mae"],
              "copy", entry["phase"]["copy_seed_mae"],
              entry["phase"]["identified_loop"],
              entry["phase"]["identified_phase"], flush=True)
    form = verdict_template("race25_learned_replica_idle")
    form["notes"] = ("owner eyes judge learned replica (seed panel only, "
                     "no trace overlay); seen-loop memorized phase "
                     "advance disclosed; LOCO in results.json")
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"),
              indent=1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print("DONE")

if __name__ == "__main__":
    main()
