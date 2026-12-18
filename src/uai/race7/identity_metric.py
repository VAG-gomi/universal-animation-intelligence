"""Race-7 Part B: small learned identity metric (logistic, LOO CV).

Protocol docs/RACE7_PROTOCOL.md sha256
8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85
pre-registered before scoring; no tuning after scoring.

Same genuine 7 / decoy 9 set and reference (owner_reference) as
race-5C/6B. Pair feature = 6 dims: race-6 v2 component distances
(masked_palette, spatial_colour_moments, edge_orientation_mask,
mask_shape, pose_proportions) computed by the race-6 code path, plus
race-5 whole-image palette distance (0.5*L1 of palette_hist) computed
by the race-5 code path. Cross-checked against the published
race-5/6 JSON component values (max abs diff reported).

Learned metric: logistic regression, genuine=1 / decoy=0, L2
lambda=1.0 fixed, 7 learned parameters (6 weights + intercept).
Evaluation: leave-one-out CV over the 16 pairs only; LOO AUROC,
margin on LOO scores (min genuine - max decoy), accuracy at 0.5.
Control: shuffled labels, seed 3, 200 permutations, full LOO each.
Claim bar (protocol): LOO AUROC > race-5 0.730 AND > shuffled 95th
percentile to say the learned metric helps ON THIS SET. Likeness
still UNKNOWN; owner eye gate; no biometric identification.

Protocol-silent implementation choices, fixed here before scoring
and recorded in the results JSON:
- L2 penalty is (lambda/2)*||w||^2 on the 6 weights only; the
  intercept is unpenalised. Optimiser: Newton iterations to
  convergence (deterministic, no seed).
- Standardisation uses train-fold mean / population std (ddof=0;
  std 0 -> 1) over observed values.
- Missing pose_proportions (pose undetected, as in race-5/6) is
  imputed with the train-fold mean of observed values, i.e. 0 after
  standardisation. No missingness indicator is added (that would
  exceed the protocol's 6 dims / 7 parameters) and no label-
  correlated constant (0 or 1 raw) is inserted.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from ..race5.identity_hand import DECOY_AVATARS, palette_hist
from ..race6.identity_hand import descriptor_v2, descriptor_v2_distance

HOME = Path.home()
ROOT = HOME / "workspace/uai"
FEATURE_NAMES = ("masked_palette", "spatial_colour_moments",
                 "edge_orientation_mask", "mask_shape",
                 "pose_proportions", "race5_whole_palette")
L2_LAMBDA = 1.0
SHUFFLE_SEED = 3
SHUFFLE_PERMUTATIONS = 200
RACE5_BASELINE = {"margin": -0.137, "auroc_all": 0.730,
                  "auroc_other_avatar": 0.500,
                  "auroc_anchor_breaking": 0.914}
RACE6_BASELINE = {"margin": -0.170, "auroc_all": 0.524,
                  "auroc_other_avatar": 0.321,
                  "auroc_anchor_breaking": 0.686}


# ---------------------------------------------------------------- features

def pair_features(ref_desc: dict, ref_palette: np.ndarray,
                  query_desc: dict,
                  query_palette: np.ndarray) -> list[float | None]:
    """6-dim pair feature, computed identically to race-6 / race-5."""
    comps = descriptor_v2_distance(ref_desc, query_desc)["components"]
    whole = float(0.5 * np.abs(ref_palette - query_palette).sum())
    return [comps["masked_palette"], comps["spatial_colour_moments"],
            comps["edge_orientation_mask"], comps["mask_shape"],
            comps["pose_proportions"], round(whole, 6)]


# ---------------------------------------------------------------- logistic

def _sigmoid(z: np.ndarray) -> np.ndarray:
    return np.where(z >= 0, 1.0 / (1.0 + np.exp(-np.abs(z))),
                    np.exp(-np.abs(z)) / (1.0 + np.exp(-np.abs(z))))


def fit_logistic(X: np.ndarray, y: np.ndarray,
                 l2: float = L2_LAMBDA) -> tuple[np.ndarray, float]:
    """Newton fit of sum NLL + (l2/2)||w||^2; intercept unpenalised."""
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, d = X.shape
    theta = np.zeros(d + 1)
    Xa = np.hstack([X, np.ones((n, 1))])
    penalty = np.diag([l2] * d + [0.0])
    for _ in range(100):
        p = _sigmoid(Xa @ theta)
        grad = Xa.T @ (p - y) + penalty @ theta
        w = np.maximum(p * (1.0 - p), 1e-12)
        hess = (Xa * w[:, None]).T @ Xa + penalty
        step = np.linalg.solve(hess, grad)
        theta = theta - step
        if np.max(np.abs(step)) < 1e-12:
            break
    return theta[:d], float(theta[d])


def standardise_train_test(X_train: np.ndarray,
                           X_test: np.ndarray
                           ) -> tuple[np.ndarray, np.ndarray,
                                      np.ndarray, np.ndarray]:
    """Standardise on train fold; NaN (missing) -> train mean -> 0."""
    X_train = np.asarray(X_train, dtype=np.float64)
    X_test = np.asarray(X_test, dtype=np.float64)
    mean = np.nanmean(X_train, axis=0)
    std = np.nanstd(X_train, axis=0)  # population, ddof=0
    std = np.where(std > 0, std, 1.0)
    train = (np.where(np.isnan(X_train), mean, X_train) - mean) / std
    test = (np.where(np.isnan(X_test), mean, X_test) - mean) / std
    return train, test, mean, std


def loo_scores(X: np.ndarray, y: np.ndarray,
               l2: float = L2_LAMBDA) -> np.ndarray:
    """Leave-one-out predicted P(genuine) for every pair."""
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    scores = np.empty(len(y))
    for i in range(len(y)):
        mask = np.ones(len(y), dtype=bool)
        mask[i] = False
        train, test, _, _ = standardise_train_test(X[mask], X[i:i + 1])
        w, b = fit_logistic(train, y[mask], l2)
        scores[i] = float(_sigmoid(test @ w + b)[0])
    return scores


def auroc_scores(genuine: list[float], decoy: list[float]) -> float | None:
    """P(genuine score > decoy score), ties 0.5. Higher = genuine."""
    if not genuine or not decoy:
        return None
    score = sum(1.0 if g > d else 0.5 if g == d else 0.0
                for g in genuine for d in decoy)
    return score / (len(genuine) * len(decoy))


def evaluate_loo(X: np.ndarray, y: np.ndarray,
                 kinds: list[str]) -> dict[str, Any]:
    scores = loo_scores(X, y)
    genuine = [float(s) for s, t in zip(scores, y) if t == 1]
    decoy = [float(s) for s, t in zip(scores, y) if t == 0]
    other = [float(s) for s, k in zip(scores, kinds)
             if k == "decoy_other_avatar"]
    anchor = [float(s) for s, k in zip(scores, kinds)
              if k == "decoy_anchor_breaking"]
    predicted = (scores >= 0.5).astype(float)
    return {
        "scores": [round(float(s), 6) for s in scores],
        "auroc_all": auroc_scores(genuine, decoy),
        "auroc_other_avatar": auroc_scores(genuine, other),
        "auroc_anchor_breaking": auroc_scores(genuine, anchor),
        "margin_min_genuine_minus_max_decoy":
            round(min(genuine) - max(decoy), 6),
        "accuracy_at_0p5": float(np.mean(predicted == y)),
        "genuine_score_min_max": [round(min(genuine), 6),
                                  round(max(genuine), 6)],
        "decoy_score_min_max": [round(min(decoy), 6),
                                round(max(decoy), 6)],
    }


def shuffled_label_control(X: np.ndarray, y: np.ndarray,
                           seed: int = SHUFFLE_SEED,
                           permutations: int = SHUFFLE_PERMUTATIONS
                           ) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    aurocs = []
    for _ in range(permutations):
        y_perm = rng.permutation(y)
        scores = loo_scores(X, y_perm)
        genuine = [float(s) for s, t in zip(scores, y_perm) if t == 1]
        decoy = [float(s) for s, t in zip(scores, y_perm) if t == 0]
        aurocs.append(auroc_scores(genuine, decoy))
    arr = np.array(aurocs, dtype=np.float64)
    return {"seed": seed, "permutations": permutations,
            "auroc_mean": round(float(arr.mean()), 6),
            "auroc_95th_percentile":
                round(float(np.percentile(arr, 95)), 6),
            "auroc_max": round(float(arr.max()), 6),
            "auroc_min": round(float(arr.min()), 6)}


# ---------------------------------------------------------------- runner

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_pairs() -> list[dict[str, Any]]:
    """Recompute the 16 pair features via the race-5/6 code paths."""
    from ..perception.run_experiment import DEFAULT_IMAGES
    from ..perception.runner import MODEL_REL, detect_pose

    pose_model = ROOT / MODEL_REL
    entries: list[dict[str, Any]] = []

    def entry(name: str, path: Path, kind: str) -> dict[str, Any]:
        e: dict[str, Any] = {"name": name, "kind": kind,
                             "path": str(path)}
        if not path.exists():
            e["error"] = "missing file, excluded (no substitute)"
            entries.append(e)
            return e
        e["sha256"] = _sha(path)
        pose = detect_pose(path, pose_model)
        e["pose_detected"] = pose["landmarks"] is not None
        img = Image.open(path)
        e["_desc"] = descriptor_v2(img, pose["landmarks"])
        e["_palette"] = palette_hist(img)
        entries.append(e)
        print(name, kind, "pose" if e["pose_detected"] else "NO POSE")
        return e

    for name, path in DEFAULT_IMAGES:  # genuine 8 incl. reference
        entry(name, path, "genuine")
    gen_dir = ROOT / "examples/race6/generated"
    for name in ("decoy_hue90", "decoy_hue180", "decoy_grayscale",
                 "decoy_swap_rb", "decoy_invert"):
        entry(name, gen_dir / f"{name}.png", "decoy_anchor_breaking")
    for i, path in enumerate(DECOY_AVATARS, 1):
        entry(f"decoy_avatar_option_{i}", path, "decoy_other_avatar")

    ref = next(e for e in entries if e["name"] == "owner_reference")
    pairs = []
    for e in entries:
        if e["name"] == "owner_reference" or "_desc" not in e:
            continue
        feats = pair_features(ref["_desc"], ref["_palette"],
                              e["_desc"], e["_palette"])
        pairs.append({"name": e["name"], "kind": e["kind"],
                      "path": e["path"], "sha256": e["sha256"],
                      "pose_detected": e["pose_detected"],
                      "label_genuine": 1 if e["kind"] == "genuine" else 0,
                      "features": dict(zip(FEATURE_NAMES, feats))})
    return pairs


def _cross_check(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    """Max |recomputed - published| vs race-6 (5 comps) / race-5 palette."""
    race6 = {e["name"]: e for e in json.loads(
        (ROOT / "examples/race6/identity_hand.json").read_text())["images"]}
    race5 = {e["name"]: e for e in json.loads(
        (ROOT / "examples/race5/identity_hand.json").read_text())["images"]}
    max_diff, checked, missing_agree = 0.0, 0, 0
    for p in pairs:
        comps6 = race6[p["name"]]["distance_to_reference"]["components"]
        for name in FEATURE_NAMES[:5]:
            published, recomputed = comps6[name], p["features"][name]
            if published is None or recomputed is None:
                missing_agree += int(published is None
                                     and recomputed is None)
                continue
            max_diff = max(max_diff, abs(published - recomputed))
            checked += 1
        published = race5[p["name"]]["distance_to_reference"][
            "components"]["palette"]
        max_diff = max(max_diff,
                       abs(published - p["features"]["race5_whole_palette"]))
        checked += 1
    return {"published_values_checked": checked,
            "missing_pose_agreements": missing_agree,
            "max_abs_diff_vs_published": round(max_diff, 9)}


def main() -> None:
    pairs = collect_pairs()
    kinds = [p["kind"] for p in pairs]
    y = np.array([p["label_genuine"] for p in pairs], dtype=np.float64)
    X = np.array([[np.nan if p["features"][name] is None
                   else p["features"][name] for name in FEATURE_NAMES]
                  for p in pairs], dtype=np.float64)
    assert len(pairs) == 16 and int(y.sum()) == 7, (len(pairs), y.sum())

    loo = evaluate_loo(X, y, kinds)
    for p, score in zip(pairs, loo["scores"]):
        p["loo_score_p_genuine"] = score
        p["loo_predicted_genuine"] = bool(score >= 0.5)
    shuffled = shuffled_label_control(X, y)

    train_all, _, mean_all, std_all = standardise_train_test(X, X)
    w_full, b_full = fit_logistic(train_all, y)
    helps = bool(loo["auroc_all"] > RACE5_BASELINE["auroc_all"]
                 and loo["auroc_all"]
                 > shuffled["auroc_95th_percentile"])

    payload = {
        "evidence_class": "EXPERIMENTAL EVIDENCE (these 16 pairs only)",
        "protocol": {"file": "docs/RACE7_PROTOCOL.md",
                     "sha256": _sha(ROOT / "docs/RACE7_PROTOCOL.md"),
                     "part": "B",
                     "pre_registered_before_scoring": True,
                     "tuning_after_scoring": False},
        "reference": "owner_reference",
        "pairs": pairs,
        "feature_names": list(FEATURE_NAMES),
        "feature_provenance": "race-6 v2 component distances (5) via "
                              "uai.race6.identity_hand + race-5 "
                              "whole-image palette distance via "
                              "uai.race5.identity_hand.palette_hist",
        "cross_check_vs_published_race5_race6": _cross_check(pairs),
        "model": {"type": "logistic regression on pair features",
                  "l2_lambda": L2_LAMBDA,
                  "penalty": "(lambda/2)*||w||^2, intercept "
                             "unpenalised (protocol-silent, fixed "
                             "before scoring)",
                  "standardisation": "train-fold mean / population "
                                     "std; missing pose imputed to "
                                     "train-fold mean (0 standardised)",
                  "learned_parameters": 7,
                  "full_data_fit_descriptive_only": {
                      "weights_standardised":
                          dict(zip(FEATURE_NAMES,
                                   [round(float(v), 6) for v in w_full])),
                      "intercept": round(b_full, 6),
                      "feature_mean_all16":
                          dict(zip(FEATURE_NAMES,
                                   [round(float(v), 6)
                                    for v in np.nanmean(X, axis=0)])),
                      "note": "fit on all 16 for description; the "
                              "claim rests on LOO only"}},
        "loo_cv": loo,
        "shuffled_label_control": shuffled,
        "baselines_published": {"race5": RACE5_BASELINE,
                                "race6": RACE6_BASELINE},
        "claim_bar": {"rule": "LOO AUROC > race-5 0.730 AND > "
                              "shuffled-label 95th percentile",
                      "learned_metric_helps_on_this_set": helps},
        "likeness": "UNKNOWN (owner eye remains identity gate; "
                    "separation/non-separation is not identity proof; "
                    "no biometric identification)",
        "bounds": [
            "Tiny set: 7 genuine vs 9 decoy pairs against one "
            "reference; LOO CV on 16 pairs has wide uncertainty and "
            "the pairs share the reference image (not independent).",
            "Anchor-breaking decoys are transforms of the reference; "
            "other-avatar decoys are 4 in-family options. No claim "
            "beyond this set.",
            "Pose component missing where pose undetected (all 5 "
            "anchor-breaking decoys, 1 other-avatar decoy in "
            "race-5/6); train-mean imputation recorded, missingness "
            "itself is not a feature.",
            "Learned weights fit these 16 pairs' feature geometry; "
            "they are not an identity descriptor for new images "
            "until tested on a fresh set under a new protocol.",
            "Imported Google pose model (Apache-2.0) for the pose "
            "component, 0 trainable-by-UAI parameters there; the 7 "
            "logistic parameters are the only learned parameters.",
            "No general/pro/likeness claim.",
        ],
    }
    out_dir = ROOT / "examples/race7"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "identity_metric.json"
    out_file.write_text(json.dumps(payload, indent=2) + "\n")
    print("wrote", out_file)
    print(json.dumps({"loo_cv": loo, "shuffled": shuffled,
                      "helps_on_this_set": helps,
                      "cross_check": payload[
                          "cross_check_vs_published_race5_race6"]},
                     indent=2))


if __name__ == "__main__":
    main()
