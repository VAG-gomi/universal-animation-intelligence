"""Race27 run: double neural networking. Helper MLP trained on
rebuild/replica error data assists main (race26 full-detail) replica.
Ablation main vs main+helper vs shuffled-error helper vs copy.
Video actual | main | main+helper."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race25.learn import LOOPS
from uai.race26.learn import (choose_k, var_frac, delta_weights,
                              generate, diagnostics)
from uai.race27.learn import (HelperMLP, block_features, block_targets,
                              apply_helper)
from uai.race19.video import deep_numbers, verdict_template

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race27")
R26 = os.path.join(ROOT, "examples", "race26")
PROTOCOL = ("Race27 owner: double neural networking, one learns from "
 "rebuild data then helps main network. Main = race26 full-detail "
 "phase autoencoder (linear, declared), helper trained separately "
 "for main K=320 (error exists) and K=480 (race26 criterion K, "
 "error tiny) so helper gain vs main strength is visible, no "
 "cherry-pick. "
 "Helper = MLP (own numpy training) trained only on rebuild error "
 "data (main reconstruction vs actual residual per 8x8 block: "
 "dRGB + detail gain), training panels exclude test horizon "
 "idle3..62 (other 4 loops + idle63..119). Test idle seed panel2 "
 "horizon60. Ablation main vs main+helper vs shuffled-error helper "
 "control vs copy. No external intelligence, no own-output "
 "training beyond declared rebuild-error teaching signal from "
 "actual-loop representation panels. Seen-loop/LOCO bounds stand.")


def write_mp4(frames, fps, path):
    h, w = frames.shape[1], frames.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=np.clip(np.round(frames), 0, 255).astype(np.uint8).tobytes())
    assert p.returncode == 0, path


def arm(actual, gen, seed):
    rng = np.random.default_rng(27)
    return {"deep_vs_actual": deep_numbers(actual, gen),
            "copy_seed_mae": round(float(np.abs(
                actual - seed.astype(float)).mean()), 4),
            "shuffled_gen_mae": round(float(np.abs(
                actual - gen[rng.permutation(len(gen))]).mean()), 4),
            "breaking_diagnostics": diagnostics(actual, gen)}


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    panels_all, hashes = {}, {}
    for n in LOOPS:
        pc = os.path.join(R26, f"cache_panels_{n}.npy")
        panels_all[n] = np.load(pc)
        hashes[n] = hashlib.sha256(
            open(os.path.join(ROOT, "examples", "race20",
                              f"{n}_v3_budget1.uai"), "rb").read()
            ).hexdigest()
    z = np.load(os.path.join(R26, "gram_eig_cache.npz"))
    evals, U = z["evals"], z["U"]
    blocks, means = [], {}
    for n in LOOPS:
        p = panels_all[n].astype(np.float32)
        means[n] = p.mean(0)
        blocks.append((p - means[n][None]).reshape(len(p), -1))
    seed = panels_all["idle"][2]
    actual = panels_all["idle"][3:63].astype(float)
    idle_off = LOOPS.index("idle") * 120
    phases = np.arange(3, 63)
    per_k = {}
    video_gens = {}
    for k_main in (320, 480):
        print("K", k_main, "var_frac", round(var_frac(evals, k_main), 4),
              round(time.time() - t0, 1), flush=True)
        Uk = U[:, :k_main]
        P = (Uk @ Uk.T).astype(np.float32)
        # stream per loop: recon -> helper features/targets, never
        # materialize all recon/train panels (OOM bound, 6GB cap)
        Xs, Ys = [], []
        for li, n in enumerate(LOOPS):
            Wm = P[li * 120:(li + 1) * 120]
            rec = np.zeros((120, 480 * 480 * 3), np.float32)
            off = 0
            for b in blocks:
                rec += Wm[:, off:off + len(b)] @ b
                off += len(b)
            recon = means[n][None] + rec.reshape(120, 480, 480, 3)
            del rec
            idx = list(range(63, 120)) if n == "idle" else list(range(120))
            Xl, _ = block_features(recon[idx], np.array(idx))
            Yl = block_targets(recon[idx],
                               panels_all[n][idx].astype(np.float32))
            Xs.append(Xl.reshape(-1, Xl.shape[3]))
            Ys.append(Yl.reshape(-1, 4))
            del recon, Xl, Yl
            print("K", k_main, "helper data", n,
                  round(time.time() - t0, 1), flush=True)
        Xf = np.concatenate(Xs); Yf = np.concatenate(Ys)
        del Xs, Ys
        mu, sd = Xf.mean(0), Xf.std(0) + 1e-6
        Xn = ((Xf - mu) / sd).astype(np.float32)
        helper = HelperMLP(Xn.shape[1])
        hist = helper.fit(Xn, Yf)
        rng = np.random.default_rng(27)
        helper_shuf = HelperMLP(Xn.shape[1])
        hist_shuf = helper_shuf.fit(Xn, Yf[rng.permutation(len(Yf))])
        del Xn, Xf, Yf
        print("K", k_main, "helper losses", hist, hist_shuf,
              round(time.time() - t0, 1), flush=True)
        W = delta_weights(U, k_main, idle_off + 2,
                          [idle_off + 3 + h for h in range(60)])
        gen_main = generate(seed, W, blocks, (480, 480, 3))
        class StdHelper:
            def __init__(self, h): self.h = h
            def predict(self, Xq):
                return self.h.predict(((Xq - mu) / sd).astype(np.float32))
        gen_help = apply_helper(gen_main, phases, StdHelper(helper))
        gen_shuf = apply_helper(gen_main, phases, StdHelper(helper_shuf))
        entry = {"K": k_main, "K_var_frac": round(var_frac(evals, k_main), 4),
                 "helper_params": helper.params_count,
                 "helper_train_loss_history": hist,
                 "shuffled_control_loss_history": hist_shuf}
        for name, gen in (("main_alone", gen_main),
                          ("main_plus_helper", gen_help),
                          ("main_plus_shuffled_helper", gen_shuf)):
            entry[name] = arm(actual, gen, seed)
            print("K", k_main, name,
                  entry[name]["deep_vs_actual"]["mae"],
                  entry[name]["deep_vs_actual"]["spacing_replica_median"],
                  entry[name]["breaking_diagnostics"],
                  round(time.time() - t0, 1), flush=True)
        per_k[f"K_{k_main}"] = entry
        if k_main == 320:
            video_gens = {"main": gen_main, "help": gen_help}
    gen_main, gen_help = video_gens["main"], video_gens["help"]
    res = {"protocol": PROTOCOL,
           "protocol_sha256": hashlib.sha256(PROTOCOL.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "main_network": "race26 full-detail phase autoencoder "
           "(linear PCA subspace, declared not deep NN)",
           "per_K_ablation": per_k,
           "video_shows": "actual | main K320 | main+helper K320",
           "helper_network": {
               "type": "MLP 1 hidden layer tanh, own numpy Adam",
               "hidden": 128, "input_features_per_block": 19,
               "output_per_block": "dRGB residual + detail-gain log",
               "trained_on": "rebuild error data only: main "
               "reconstruction vs actual residual per 8x8 block; "
               "537 panels (other 4 loops + idle63..119); test "
               "horizon idle3..62 excluded"},
           "representation_sha256": hashes,
           "seed": "idle panel 2 only", "horizon": 60,
           "bound": "seen-loop memorized main subspace; helper "
           "re-weights detail main contains, cannot invent detail "
           "or novel acting; LOCO FAIL stands"}
    write_mp4(np.concatenate([actual, gen_main, gen_help], axis=2), 24,
              os.path.join(OUT, "actual_vs_main_vs_helper_idle.mp4"))
    mid = 30
    Image.fromarray(np.clip(np.round(np.concatenate(
        [actual[mid], gen_main[mid], gen_help[mid]], axis=1)),
        0, 255).astype(np.uint8)).save(
        os.path.join(OUT, "actual_vs_main_vs_helper_idle_mid.png"))
    form = verdict_template("race27_double_network_idle")
    form["notes"] = ("owner eyes judge main+helper learned replica; "
                     "ablation in results.json; bounds disclosed")
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"),
              indent=1)
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print("DONE", res["runtime_s"])


if __name__ == "__main__":
    main()
