"""Step 2 world model: servant scene-state tracker over notebook.

S_t derived read-only from a causal prefix Record (frames <= t).
Predictions are labelled guesses with px uncertainty, never
fact, never written back into the Record. Purpose decides
nothing here; identity/visual slot touches nothing.
Anatomy/likeness/camera-motion UNKNOWN; camera = declared
fixed 2D panel assumption only.
"""
import hashlib, json
import numpy as np
from .contracts import Unknown, ensures, requires
from .representation import COORD_FRAME, Record

SAFE_WARP_PX = 24.0
PANEL = 480.0
EVENT_VOCAB = ("hold_start", "hold_end", "peak_excursion",
               "direction_reversal", "arrival_at_goal",
               "constraint_violation")
DEPENDENCY_GRAPH = {
    "single_object_swap": "fields naming that object, relative "
        "offsets naming it, its events/constraints/uncertainty/"
        "prediction only",
    "goal_swap": "goal, goal_distance, arrival fields only",
    "visual_swap": "nothing",
}


def _vel(path):
    """Backward-difference velocity px/frame, causal. (T,K,2)"""
    v = np.zeros_like(path)
    if len(path) > 1:
        v[1:] = path[1:] - path[:-1]
        v[0] = v[1]
    return v


def _events(path, vel, goal_disp, lead):
    """Frozen event definitions on prefix only."""
    ev = []
    speed = np.linalg.norm(vel, axis=2)          # (T,K)
    disp_norm = np.linalg.norm(path, axis=2)
    T, K = speed.shape
    for k in range(K):
        hold = speed[:, k] < 0.05
        for t in range(1, T):
            if hold[t] and not hold[t - 1]:
                ev.append(("hold_start", k, t))
            if not hold[t] and hold[t - 1]:
                ev.append(("hold_end", k, t))
        if T >= 3:
            pk = int(np.argmax(disp_norm[:, k]))
            if 0 < pk < T - 1 and disp_norm[pk, k] >= 3.0:
                ev.append(("peak_excursion", k, pk))
            # reversal: velocity dot flips sign, both speeds real
            for t in range(2, T):
                if speed[t, k] >= 0.3 and speed[t - 2, k] >= 0.3 \
                        and float(vel[t, k] @ vel[t - 2, k]) < 0:
                    ev.append(("direction_reversal", k, t))
                    break
        if np.linalg.norm(path[-1, k]) > SAFE_WARP_PX:
            ev.append(("constraint_violation", k, T - 1))
    if goal_disp is not None and lead is not None:
        d = np.linalg.norm(path[:, lead] - np.array(goal_disp),
                           axis=1)
        hit = np.where(d <= 6.0)[0]
        if len(hit):
            ev.append(("arrival_at_goal", int(lead), int(hit[0])))
    return sorted(ev, key=lambda e: (e[2], e[1], e[0]))


class SceneState:
    """Explicit S_t. fields dict; Unknown preserved per field."""
    __slots__ = ("fields", "record_hash", "key", "t_index",
                 "_hash")

    def __init__(self, fields, record_hash, key, t_index):
        object.__setattr__(self, "fields", fields)
        object.__setattr__(self, "record_hash", record_hash)
        object.__setattr__(self, "key", tuple(key))
        object.__setattr__(self, "t_index", int(t_index))
        object.__setattr__(self, "_hash", self._compute())

    def __setattr__(self, k, v):
        raise AttributeError("SceneState frozen")

    def _payload(self):
        def enc(v):
            if isinstance(v, Unknown):
                return {"unknown": v.reason}
            if isinstance(v, np.ndarray):
                return {"arr": v.tolist(), "shape": list(v.shape)}
            if isinstance(v, dict):
                return {str(k): enc(x) for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [enc(x) for x in v]
            if isinstance(v, (np.floating, np.integer)):
                return float(v)
            return v
        # record_hash is provenance metadata, excluded from state
        # hash so visual-slot ablation is bit-identical (B9)
        return {"fields": enc(self.fields),
                "key": list(self.key), "t_index": self.t_index}

    def _compute(self):
        return hashlib.sha256(json.dumps(
            self._payload(), sort_keys=True).encode()).hexdigest()

    @property
    def state_hash(self):
        return self._hash

    def serialize(self):
        body = json.dumps(self._payload(), sort_keys=True)
        return json.dumps({"hash": self._hash, "body": body,
                           "record_hash": self.record_hash},
                          sort_keys=True)

    @staticmethod
    def deserialize(text):
        try:
            outer = json.loads(text)
            body, h = outer["body"], outer["hash"]
            if hashlib.sha256(body.encode()).hexdigest() != h:
                return Unknown("corrupted state: body hash")
            p = json.loads(body)

            def dec(v):
                if isinstance(v, dict) and "unknown" in v:
                    return Unknown(v["unknown"])
                if isinstance(v, dict) and "arr" in v:
                    return np.array(v["arr"], dtype=np.float64)
                if isinstance(v, dict):
                    return {k: dec(x) for k, x in v.items()}
                return v
            st = SceneState(dec(p["fields"]), outer["record_hash"],
                            tuple(p["key"]), p["t_index"])
            if st.state_hash != h:
                return Unknown("corrupted state: hash mismatch")
            return st
        except Exception as e:
            return Unknown(f"corrupted state bytes: {type(e).__name__}")


def observe(prefix):
    """requires causal prefix Record; ensures explicit S_t.

    Visual/audio slots are never read (identity never gates).
    """
    requires(isinstance(prefix, Record), "observe needs Record")
    slots = prefix.slots
    motion = slots["motion"]
    if isinstance(motion, Unknown):
        fields = {name: Unknown("motion slot unknown: " + motion.reason)
                  for name in ("objects", "geometry", "poses",
                               "motion", "events", "constraints",
                               "uncertainty")}
        fields["camera"] = _camera(prefix)
        fields["goal"] = _goal(slots)
        fields["provenance"] = {k: "motion slot Unknown"
                                for k in fields}
        return SceneState(fields, prefix.record_hash, prefix.key,
                          -1)
    path = np.array(motion["path"], dtype=np.float64)
    requires(path.ndim == 3 and path.shape[2] == 2, "path (T,K,2)")
    T, K = path.shape[0], path.shape[1]
    temporal = slots["temporal"]
    dt = float(temporal["dt_s"]) if not isinstance(
        temporal, Unknown) else None
    vel = _vel(path)
    disp_t = path[-1]
    spatial = slots["spatial"]
    if isinstance(spatial, Unknown):
        geometry = Unknown("spatial slot unknown: " + spatial.reason)
        positions = None
    else:
        cents = np.array(spatial, dtype=np.float64)
        positions = cents + disp_t
        rel = positions[:, None, :] - positions[None, :, :]
        geometry = {"positions_px": positions,
                    "centroids_px": cents,
                    "relative_offsets_px": rel}
    angle_scale = motion.get("angle_scale")
    poses = []
    for k in range(K):
        poses.append({
            "position_px": (positions[k] if positions is not None
                            else Unknown("spatial unknown")),
            "disp_px": disp_t[k],
            "angle_scale": (np.array(angle_scale)[-1, k]
                            if angle_scale is not None else
                            Unknown("angle/scale not in record")),
        })
    goal = _goal(slots)
    goal_disp = goal["target_disp"] if isinstance(goal, dict) \
        and "target_disp" in goal else None
    lead = goal["lead_part"] if isinstance(goal, dict) else None
    # semantic slot from representation holds word/hash/lead only;
    # target_disp present only if scorer attached full packet info
    speed = np.linalg.norm(vel[-1], axis=1)
    jerk = np.linalg.norm(vel[-1] - vel[-2], axis=1) if T > 1 \
        else np.zeros(K)
    uncertainty = 1.0 + 2.0 * jerk + 0.5 * speed   # px, declared
    constraints = []
    for k in range(K):
        c = {"safe_warp_ok": bool(np.linalg.norm(disp_t[k])
                                  <= SAFE_WARP_PX),
             "disp_norm_px": float(np.linalg.norm(disp_t[k]))}
        if positions is not None:
            c["panel_bounds_ok"] = bool(
                np.all(positions[k] >= 0)
                and np.all(positions[k] <= PANEL))
        else:
            c["panel_bounds_ok"] = Unknown("spatial unknown")
        if goal_disp is not None and k == lead:
            c["goal_distance_px"] = float(np.linalg.norm(
                disp_t[k] - np.array(goal_disp)))
        elif goal_disp is None:
            c["goal_distance_px"] = Unknown("no goal packet")
        constraints.append(c)
    fields = {
        "objects": list(range(K)),
        "geometry": geometry,
        "poses": poses,
        "motion": {"velocity_px_frame": vel[-1],
                   "velocity_px_s": (vel[-1] / dt if dt
                                     else Unknown("dt unknown")),
                   "speed_px_frame": speed,
                   "disp_px": disp_t,
                   "history_disp_px": path,
                   "dt_s": dt if dt else Unknown("temporal unknown")},
        "camera": _camera(prefix),
        "events": _events(path, vel, goal_disp, lead),
        "constraints": constraints,
        "uncertainty_px": uncertainty,
        "goal": goal,
        "anatomy": "UNKNOWN",
        "likeness": "UNKNOWN",
        "provenance": {
            "objects": "motion slot K screen clusters",
            "geometry": "spatial centroids + motion disp_t",
            "poses": "spatial+motion; angle_scale iff in record",
            "motion": "backward difference, causal; dt declared",
            "camera": "declared fixed panel assumption",
            "events": "frozen definitions on prefix",
            "constraints": "declared panel/safe-warp/goal rules",
            "uncertainty_px": "1 + 2*jerk + 0.5*speed px",
            "goal": "semantic slot or Unknown",
        },
    }
    st = SceneState(fields, prefix.record_hash, prefix.key, T - 1)
    ensures(bool(st.state_hash), "state hash-bound")
    return st


def _camera(prefix):
    if prefix.coord_frame != COORD_FRAME:
        return Unknown("coord frame mismatch")
    return {"frame": COORD_FRAME, "panel_px": [480, 480],
            "motion": Unknown("camera motion not measured; "
                              "fixed panel is assumption")}


def _goal(slots):
    sem = slots["semantic"]
    if isinstance(sem, Unknown):
        return Unknown("no purpose packet: " + sem.reason)
    g = {"word": sem.get("word"), "packet_hash":
         sem.get("packet_hash"), "lead_part": sem.get("lead_part")}
    if "target_disp" in sem:
        g["target_disp"] = list(sem["target_disp"])
    return g


def consistency(prefix):
    """Semantic inconsistency verdict on prefix history.

    Detects: non-monotonic timestamps, path not starting at own
    start, velocity jerk spikes (shuffled frames), part jumps.
    Clean smooth motion must not flag (thresholds declared).
    """
    requires(isinstance(prefix, Record), "consistency needs Record")
    motion = prefix.slots["motion"]
    if isinstance(motion, Unknown):
        return {"verdict": "unknown", "field": "motion",
                "distance": None}
    path = np.array(motion["path"], dtype=np.float64)
    temporal = prefix.slots["temporal"]
    if not isinstance(temporal, Unknown):
        ts = temporal.get("timestamps_s", [])
        if any(ts[i] <= ts[i - 1] for i in range(1, len(ts))):
            return {"verdict": "inconsistent", "field": "temporal",
                    "distance": float(max(
                        ts[i - 1] - ts[i] for i in range(1, len(ts))))}
    if np.linalg.norm(path[0]) > 1e-9:
        return {"verdict": "inconsistent", "field": "motion.start",
                "distance": float(np.linalg.norm(path[0]))}
    vel = _vel(path)
    jerk = np.linalg.norm(vel[1:] - vel[:-1], axis=2)  # (T-1,K)
    speed = np.linalg.norm(vel, axis=2)
    # shuffled frames: jerk large relative to typical speed
    med_speed = float(np.median(speed)) + 0.05
    ratio = jerk / med_speed
    # declared rule: many large jerks (shuffled frames) or one
    # extreme jerk spike; smooth clean motion has neither
    if len(ratio) and ((float((jerk > 2.0).mean()) > 0.05)
                       or (float(ratio.max()) > 3.0
                           and float(jerk.max()) > 6.0)):
        t, k = np.unravel_index(int(np.argmax(ratio)), ratio.shape)
        return {"verdict": "inconsistent",
                "field": f"motion.object_{int(k)}",
                "distance": float(jerk.max())}
    return {"verdict": "ok", "field": None,
            "distance": float(jerk.max()) if len(jerk) else 0.0}


def predict(state, library_windows, calibration, horizon):
    """Labelled prediction of disp at t+h, per object.

    library_windows: list of (prefix_path (Tp,K,2),
    future_disp_by_h dict h->(K,2)) recorded material only.
    calibration: {h: {"w_ensemble": w, "halfwidth_px": hw}}
    fitted on calibration material only, frozen before scoring.
    """
    requires(isinstance(state, SceneState), "predict needs state")
    requires(horizon in (1, 4, 8), "horizon in {1,4,8}")
    hist = state.fields["motion"]
    if isinstance(hist, Unknown):
        return Unknown("motion unknown: cannot predict")
    path = np.array(hist["history_disp_px"], dtype=np.float64)
    T, K = path.shape[0], path.shape[1]
    vel = _vel(path)
    v_recent = vel[-3:].mean(0) if T >= 3 else vel[-1]
    tau = 4.0
    damped = path[-1] + v_recent * tau * (1 - np.exp(-horizon / tau))
    cal = calibration[horizon]
    w = float(cal["w_ensemble"])
    ensemble = np.array(damped, copy=True)
    abstain = np.zeros(K, dtype=bool)
    if w > 0:
        if not library_windows:
            return Unknown("ensemble weight >0 but library empty")
        for k in range(K):
            dists, futs = [], []
            for lp, fut in library_windows:
                if lp.shape[0] != T or horizon not in fut:
                    continue
                d = float(np.sqrt(np.mean(
                    (lp[:, k] - path[:, k]) ** 2)))
                dists.append(d)
                futs.append(fut[horizon][k])
            if not dists:
                abstain[k] = True
                continue
            dists = np.array(dists); futs = np.array(futs)
            idx = np.argsort(dists)[:8]
            weights = np.exp(-dists[idx] ** 2 / (2 * 2.0 ** 2))
            if weights.sum() <= 1e-12:
                abstain[k] = True
                continue
            ensemble[k] = (weights[:, None] * futs[idx]).sum(0) \
                / weights.sum()
    mean_disp = (1 - w) * damped + w * ensemble
    speed = np.linalg.norm(vel[-1], axis=1)
    scale = 0.75 + np.minimum(speed, 2.0) / 2.0
    halfwidth = np.minimum(24.0, float(cal["halfwidth_px"]) * scale)
    out = {"label": "PREDICTION_NOT_FACT",
           "horizon_frames": int(horizon),
           "based_on_t": int(state.t_index),
           "level": 0.80,
           "mean_disp_px": mean_disp,
           "interval_halfwidth_px": halfwidth,
           "abstain": abstain,
           "method": "damped-CV + per-part recorded-continuation "
                     f"ensemble, w={w}"}
    ensures(out["label"] == "PREDICTION_NOT_FACT",
            "prediction labelled not fact")
    return out
