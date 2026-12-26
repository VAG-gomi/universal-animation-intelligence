#!/usr/bin/env python3
"""Stage 1 MotionBricks CPU falsifier for the UAI servant adapter.

One capped manual GitHub Actions test of this repository's planned servant
adapter. Downloads only the pinned files named below, runs degenerate
synthetic inputs, maps SOMA output names to canon17 positions, and writes a
public-safe ledger. It does not test standing pose, purpose, hello, walk,
identity, acting, chaining, phone speed, or owner-eye quality.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PINNED_COMMIT = "54fc563aeaaf819a753d72cc9fdc6713989cdd43"
MODEL_PATH = "motionbricks/assets/onnx/soma/mmm_v6_soma_fp16.onnx"
MODEL_BYTES = 380_327_058
MODEL_SHA256 = "6c9f78e23decbda8e1cfd1b0cc96980ea4b24b3ca2c808d03b058f48f82fc9ef"
MODEL_POINTER_BLOB = "3d087b291e100a1b3990ad0bec86844822181f77"

# path -> (git blob sha1, exact bytes or None when only blob identity is frozen)
SMALL_FILES = {
    "motionbricks/assets/onnx/soma/soma_n1.json": (
        "0c3273df2e750fdc2b48f1a4946888c233c94437", 2061),
    "motionbricks/assets/onnx/LICENSE.md": (
        "6b4344cc391a184564be0e9be387bc40de091c5f", 547),
    "LICENSE": ("f6083b8e8a68bc9274a066ef2989f28225b6c5fc", None),
    "docs/soma_model.md": ("58ada3d21be6b305a2101fa4b7cd87940c126b3f", 21565),
    "docs/onnx_inference.md": ("727c03e2c5d655cf47f49516f6a45350d6448bc6", 8766),
}
NOTICE_PATHS = [
    "NOTICE", "NOTICE.txt",
    "motionbricks/assets/onnx/NOTICE",
    "motionbricks/assets/onnx/NOTICE.txt",
    "motionbricks/assets/onnx/soma/NOTICE",
    "motionbricks/assets/onnx/soma/NOTICE.txt",
]
LICENCE_PDF_URL = (
    "https://www.nvidia.com/content/dam/en-zz/Solutions/license-agreements/"
    "enterprise-services/nvidia-open-model-agreement-2026-04-02.pdf"
)
LICENCE_PDF_BYTES = 66_814
LICENCE_PDF_SHA256 = "679cc672f7c10322db9426b1e0f4b1dc48148438e3c9e9133228ab13c00ec13c"
ATTRIBUTION = "Licensed by NVIDIA Corporation under the NVIDIA Open Model Agreement."

REQUIREMENTS = """\
onnxruntime==1.32.0 --hash=sha256:99e1074c4b2197accd5073052a465361be17b89c093b8ffb6e6bd8f986c52df8
numpy==2.5.5 --hash=sha256:704d819265e5d1064d932968e9ee85fff2103ccc78c05b878c06943ba27b8507
flatbuffers==26.12.11 --hash=sha256:d66fbef33012bcb895eed8254f91ced8c3d5ef4ed6019ae3fe96195edd53e6b3
packaging==26.4 --hash=sha256:81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2
protobuf==7.37.1 --hash=sha256:bd78ca54d30a0569dafd4230d20891906145c06a98343e83bf71b186fca81417
"""
WHEEL_FILES = {
    "onnxruntime-1.32.0-cp312-cp312-manylinux_2_28_x86_64.whl": 27_780_211,
    "numpy-2.5.5-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl": 15_720_599,
    "flatbuffers-26.12.11-py3-none-any.whl": None,   # displayed 31.0 kB; hash frozen
    "packaging-26.4-py3-none-any.whl": 140_049,
    "protobuf-7.37.1-cp310-abi3-manylinux2014_x86_64.whl": None,  # displayed 360.7 kB
}

MIB = 1024 * 1024
CAP_MODEL = 400 * MIB
CAP_WHEELS = 60 * MIB
CAP_DOCS = 10 * MIB
CAP_TOTAL = 470 * MIB
BAR_MEDIAN_MS = 500.0
BAR_MAX_MS = 2000.0
BAR_LOAD_S = 120.0
BAR_PEAK_RSS_KIB = 6 * 1024 * 1024
SEED = 20261225

SOMA_JOINTS = [
    "Hips", "Spine1", "Spine2", "Chest", "Neck1", "Neck2", "Head", "Jaw",
    "LeftEye", "RightEye", "LeftShoulder", "LeftArm", "LeftForeArm",
    "LeftHand", "LeftHandThumbEnd", "LeftHandMiddleEnd", "RightShoulder",
    "RightArm", "RightForeArm", "RightHand", "RightHandThumbEnd",
    "RightHandMiddleEnd", "LeftLeg", "LeftShin", "LeftFoot", "LeftToeBase",
    "RightLeg", "RightShin", "RightFoot", "RightToeBase",
]
CANON17 = [
    "hips", "spine", "chest", "neck", "head", "l_shoulder", "l_elbow",
    "l_wrist", "r_shoulder", "r_elbow", "r_wrist", "l_hip", "l_knee",
    "l_ankle", "r_hip", "r_knee", "r_ankle",
]
CANON_FROM_SOMA = {
    "hips": "Hips", "spine": "Spine1", "chest": "Chest", "neck": "Neck1",
    "head": "Head", "l_shoulder": "LeftArm", "l_elbow": "LeftForeArm",
    "l_wrist": "LeftHand", "r_shoulder": "RightArm",
    "r_elbow": "RightForeArm", "r_wrist": "RightHand",
    "l_hip": "LeftLeg", "l_knee": "LeftShin", "l_ankle": "LeftFoot",
    "r_hip": "RightLeg", "r_knee": "RightShin", "r_ankle": "RightFoot",
}
DROPPED_SOMA = [j for j in SOMA_JOINTS if j not in CANON_FROM_SOMA.values()]

OUTDIR = Path(os.environ.get("STAGE1_OUTDIR", "stage1-output"))
WORKDIR = Path(os.environ.get("STAGE1_WORKDIR", "stage1-work"))
LEDGER: dict = {
    "schema": "uai-servant-stage1-ledger-v1",
    "verdict": "FAIL",
    "reasons": [],
    "attribution": ATTRIBUTION,
    "pinned_commit": PINNED_COMMIT,
    "model": {"path": MODEL_PATH, "bytes": MODEL_BYTES, "sha256": MODEL_SHA256,
              "pointer_blob": MODEL_POINTER_BLOB},
    "asserted_by_construction": {"sample_files_downloaded": 0, "gpu_used": False, "money_spent": 0},
    "eye": "UNJUDGED/unspent",
    "motionbricks_quality": "NOT_MEASURED",
    "adapter_semantics": "UNTESTED (shape/finite/complete only)",
    "gate_refusal": "UNTESTED",
}
REASONS: list[str] = LEDGER["reasons"]


def fail(reason: str) -> None:
    if reason not in REASONS:
        REASONS.append(reason)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def net_rx_bytes() -> int | None:
    try:
        total = 0
        for line in Path("/proc/net/dev").read_text().splitlines()[2:]:
            name, rest = line.split(":", 1)
            if name.strip() == "lo":
                continue
            total += int(rest.split()[0])
        return total
    except Exception:
        return None


def proc_status_kib(key: str) -> int | None:
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith(key + ":"):
                return int(line.split()[1])
    except Exception:
        pass
    return None


def cgroup_peak() -> int | None:
    for p in ("/sys/fs/cgroup/memory.peak", "/sys/fs/cgroup/memory/memory.max_usage_in_bytes"):
        try:
            return int(Path(p).read_text().strip())
        except Exception:
            continue
    return None


DEADLINE = time.monotonic() + 17 * 60  # inside 20-min job timeout
ALLOWED_HOSTS = {"raw.githubusercontent.com", "media.githubusercontent.com",
                 "www.nvidia.com", "pypi.org", "files.pythonhosted.org"}


def remaining_timeout(cap: float) -> float:
    left = DEADLINE - time.monotonic()
    if left <= 5:
        raise RuntimeError("global 17-minute deadline exceeded")
    return min(cap, left)


class _HostGuard(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host = urllib.parse.urlparse(newurl).hostname or ""
        if host not in ALLOWED_HOSTS and not host.endswith(".githubusercontent.com"):
            raise RuntimeError(f"redirect host not allowlisted: {host}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_HostGuard)


def fetch(url: str, dest: Path, max_bytes: int) -> bytes:
    """Stream to disk with incremental hash; returns bytes only for small
    files (model caller uses size/hash from disk, data discarded)."""
    host = urllib.parse.urlparse(url).hostname or ""
    if host not in ALLOWED_HOSTS and not host.endswith(".githubusercontent.com"):
        raise RuntimeError(f"host not allowlisted: {host}")
    req = urllib.request.Request(url, headers={"User-Agent": "uai-stage1-probe"})
    dest.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with _OPENER.open(req, timeout=remaining_timeout(120)) as resp, open(dest, "wb") as fh:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise RuntimeError(f"download exceeds cap: {url}")
            fh.write(chunk)
    return dest.read_bytes() if total <= 2 * MIB else b""


def head_status(url: str) -> int:
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "uai-stage1-probe"})
    try:
        with _OPENER.open(req, timeout=remaining_timeout(30)) as resp:
            return int(resp.status)
    except urllib.error.HTTPError as exc:
        return int(exc.code)


def raw_url(path: str) -> str:
    return f"https://raw.githubusercontent.com/NVlabs/motionbricks/{PINNED_COMMIT}/{path}"


def download_phase() -> dict:
    """Exact allowlist only. No clone, no samples, no G1, no FP32."""
    info: dict = {"files": {}, "notice_status": {}}
    rx0 = net_rx_bytes()
    rx_docs0 = rx0

    # Docs/licences/small files first: identity before the big model pull.
    docs_bytes = 0
    for path, (blob, size) in SMALL_FILES.items():
        data = fetch(raw_url(path), WORKDIR / path, CAP_DOCS - docs_bytes)
        docs_bytes += len(data)
        got_blob = git_blob_sha1(data)
        info["files"][path] = {"bytes": len(data), "git_blob": got_blob,
                               "sha256": sha256_bytes(data)}
        if got_blob != blob:
            fail(f"blob mismatch {path}")
        if size is not None and len(data) != size:
            fail(f"size mismatch {path}: {len(data)} != {size}")
    pdf = fetch(LICENCE_PDF_URL, WORKDIR / "nvidia-open-model-agreement.pdf", CAP_DOCS - docs_bytes)
    docs_bytes += len(pdf)
    info["licence_pdf"] = {"bytes": len(pdf), "sha256": sha256_bytes(pdf),
                           "version": "March 9, 2026",
                           "release_date_provenance": "URL/filename (2026-04-02), absent in PDF text"}
    if len(pdf) != LICENCE_PDF_BYTES or sha256_bytes(pdf) != LICENCE_PDF_SHA256:
        fail("licence PDF identity mismatch")
    for path in NOTICE_PATHS:
        status = head_status(raw_url(path))
        info["notice_status"][path] = status
        if status != 404:
            fail(f"NOTICE check not 404: {path} -> {status} (re-rule before proceeding)")
    # Pointer identity: raw model path returns the 134-byte LFS pointer.
    pointer = fetch(raw_url(MODEL_PATH), WORKDIR / "model_pointer.txt",
                    CAP_DOCS - docs_bytes)
    docs_bytes += len(pointer)
    info["model_pointer"] = {"bytes": len(pointer), "git_blob": git_blob_sha1(pointer)}
    if git_blob_sha1(pointer) != MODEL_POINTER_BLOB:
        fail("model LFS pointer blob mismatch")
    if MODEL_SHA256.encode() not in pointer or str(MODEL_BYTES).encode() not in pointer:
        fail("model LFS pointer oid/size mismatch")
    if docs_bytes > CAP_DOCS:
        fail(f"docs bytes {docs_bytes} > cap {CAP_DOCS}")
    info["docs_artefact_bytes"] = docs_bytes
    rx_docs1 = net_rx_bytes()
    info["docs_network_rx_delta"] = None if None in (rx_docs0, rx_docs1) else rx_docs1 - rx_docs0
    if info["docs_network_rx_delta"] is None or info["docs_network_rx_delta"] > CAP_DOCS:
        fail("docs network delta unknown or over cap")

    # Verify soma_n1.json interface identity before model download.
    soma = json.loads((WORKDIR / "motionbricks/assets/onnx/soma/soma_n1.json").read_text())
    info["soma_joint_names"] = soma.get("joint_names")
    if soma.get("joint_names") != SOMA_JOINTS:
        fail("soma_n1 joint_names mismatch frozen SOMA30")
    if soma.get("opset") != 17 or soma.get("sample_rate") != 30:
        fail("soma_n1 opset/sample_rate mismatch")
    lic = (WORKDIR / "motionbricks/assets/onnx/LICENSE.md").read_text()
    if ATTRIBUTION not in lic:
        fail("ONNX LICENSE.md attribution sentence missing")

    # Wheels: pip download with frozen hashes, then offline install.
    req_file = WORKDIR / "requirements.txt"
    req_file.write_text(REQUIREMENTS)
    wheelhouse = WORKDIR / "wheelhouse"
    wheelhouse.mkdir(parents=True, exist_ok=True)
    rx_w0 = net_rx_bytes()
    dl = subprocess.run(
        [sys.executable, "-m", "pip", "download", "--index-url", "https://pypi.org/simple",
         "--only-binary=:all:", "--require-hashes", "--no-deps", "--no-cache-dir",
         "-d", str(wheelhouse), "-r", str(req_file)],
        capture_output=True, text=True, timeout=remaining_timeout(300))
    info["pip_download_returncode"] = dl.returncode
    if dl.returncode != 0:
        fail("pip download failed")
        info["pip_download_stderr_tail"] = dl.stderr[-2000:]
    wheels = {p.name: p.stat().st_size for p in sorted(wheelhouse.glob("*.whl"))}
    info["wheels"] = wheels
    if set(wheels) != set(WHEEL_FILES):
        fail(f"wheel set mismatch: {sorted(wheels)}")
    for name, size in WHEEL_FILES.items():
        if size is not None and wheels.get(name) != size:
            fail(f"wheel size mismatch {name}")
    wheel_bytes = sum(wheels.values())
    info["wheel_artefact_bytes"] = wheel_bytes
    rx_w1 = net_rx_bytes()
    info["wheel_network_rx_delta"] = None if None in (rx_w0, rx_w1) else rx_w1 - rx_w0
    if wheel_bytes > CAP_WHEELS:
        fail("wheel artefact bytes over cap")
    if info["wheel_network_rx_delta"] is None or info["wheel_network_rx_delta"] > CAP_WHEELS:
        fail("wheel network delta unknown or over cap")

    venv = WORKDIR / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True, timeout=remaining_timeout(120))
    venv_py = venv / "bin" / "python"
    inst = subprocess.run(
        [str(venv_py), "-m", "pip", "install", "--no-index",
         "--find-links", str(wheelhouse), "--require-hashes", "--no-deps",
         "--no-cache-dir", "-r", str(req_file)],
        capture_output=True, text=True, timeout=remaining_timeout(300))
    info["pip_install_returncode"] = inst.returncode
    if inst.returncode != 0:
        fail("pip install failed")
        info["pip_install_stderr_tail"] = inst.stderr[-2000:]
    check = subprocess.run([str(venv_py), "-m", "pip", "check"],
                           capture_output=True, text=True, timeout=remaining_timeout(60))
    info["pip_check_returncode"] = check.returncode
    if check.returncode != 0:
        fail("pip check failed")

    # Model last, only if identity phase clean so far.
    if REASONS:
        fail("model download skipped: earlier identity/cap failure")
        info["model_downloaded"] = False
        rx1 = net_rx_bytes()
        info["total_network_rx_delta"] = None if None in (rx0, rx1) else rx1 - rx0
        info["total_artefact_bytes"] = docs_bytes + wheel_bytes
        info["workdir_disk_bytes"] = sum(
            p.stat().st_size for p in WORKDIR.rglob("*") if p.is_file())
        return info
    rx_m0 = net_rx_bytes()
    model_dest = WORKDIR / MODEL_PATH
    fetch(
        f"https://media.githubusercontent.com/media/NVlabs/motionbricks/{PINNED_COMMIT}/{MODEL_PATH}",
        model_dest, CAP_MODEL)
    data_len = model_dest.stat().st_size
    _h = hashlib.sha256()
    with open(model_dest, "rb") as _fh:
        for _chunk in iter(lambda: _fh.read(1024 * 1024), b""):
            _h.update(_chunk)
    data_sha = _h.hexdigest()
    rx_m1 = net_rx_bytes()
    info["model_downloaded"] = True
    info["model_artefact_bytes"] = data_len
    info["model_sha256_got"] = data_sha
    info["model_network_rx_delta"] = None if None in (rx_m0, rx_m1) else rx_m1 - rx_m0
    if data_len != MODEL_BYTES or data_sha != MODEL_SHA256:
        fail("model size/sha256 mismatch (LFS oid)")
    if info["model_network_rx_delta"] is None or info["model_network_rx_delta"] > CAP_MODEL:
        fail("model network delta unknown or over cap")

    rx1 = net_rx_bytes()
    info["total_network_rx_delta"] = None if None in (rx0, rx1) else rx1 - rx0
    info["total_artefact_bytes"] = docs_bytes + wheel_bytes + data_len
    if info["total_network_rx_delta"] is None or info["total_network_rx_delta"] > CAP_TOTAL:
        fail("total network delta unknown or over 470 MiB cap")
    if info["total_artefact_bytes"] > CAP_TOTAL:
        fail("total artefact bytes over 470 MiB cap")
    disk = sum(p.stat().st_size for p in WORKDIR.rglob("*") if p.is_file())
    info["workdir_disk_bytes"] = disk
    if disk > 2 * 1024 * MIB:
        fail("workdir disk over 2 GiB cap")
    return info


def build_inputs(np, family: str) -> dict:
    """Degenerate synthetic inputs. Identity rotations, zero joint offsets."""
    slots = 8
    global_root = np.zeros((1, slots, 5), dtype=np.float32)
    global_root[0, :, 1] = 1.0   # root height 1 m
    global_root[0, :, 3] = 1.0   # heading cos
    local_root = np.zeros((1, slots, 4), dtype=np.float32)
    local_root[0, :, 3] = 1.0
    local_poses = np.zeros((1, slots, 267), dtype=np.float32)
    for j in range(30):  # identity 6D rotation per joint
        base = 87 + j * 6
        local_poses[0, :, base + 0] = 1.0
        local_poses[0, :, base + 4] = 1.0
    has_global = np.zeros((1, slots), dtype=np.int32)
    has_local = np.zeros((1, slots), dtype=np.int32)
    has_poses = np.zeros((1, slots), dtype=np.int32)
    has_global[0, :5] = 1   # context 0-3 + one target slot 4
    has_local[0, :5] = 1
    has_poses[0, :5] = 1
    allowed = np.zeros((1, 11), dtype=np.int32)
    if family == "A":
        allowed[0, :] = 1                    # token counts 6..16 all allowed
    elif family == "B":
        global_root[0, 4, 0] = 0.5           # target displaced +0.5 m in X
        allowed[0, 5] = 1                    # only 11 tokens allowed
    else:
        raise ValueError(family)
    return {
        "global_root_values": global_root,
        "has_global_root_values": has_global,
        "local_root_values": local_root,
        "has_local_root_values": has_local,
        "local_poses": local_poses,
        "has_local_poses": has_poses,
        "allowed_pred_num_tokens": allowed,
    }


def input_hashes(inputs: dict) -> dict:
    out = {}
    for name, arr in inputs.items():
        h = hashlib.sha256()
        h.update(str(arr.shape).encode())
        h.update(str(arr.dtype).encode())
        h.update(arr.tobytes())
        out[name] = h.hexdigest()
    return out


def decode_canon17(np, pred) -> tuple:
    """pred [1,64,366] -> canon17 positions [frames,17,3], trimmed 3+3.

    Layout: root pos+heading 5, child positions 29*3, rotations 30*6,
    velocities 30*3, contacts 4. Child positions are taken as centred on
    root ground position (input convention); semantics UNTESTED.
    """
    frames = pred[0]
    root = frames[:, 0:3]
    child = frames[:, 5:5 + 87].reshape(-1, 29, 3)
    soma_pos = {}
    soma_pos["Hips"] = root
    for i, name in enumerate(SOMA_JOINTS[1:]):
        pos = child[:, i, :].copy()
        pos[:, 0] += root[:, 0]
        pos[:, 2] += root[:, 2]
        soma_pos[name] = pos
    canon = np.stack([soma_pos[CANON_FROM_SOMA[c]] for c in CANON17], axis=1)
    return canon, soma_pos


def mean_step(np, seq) -> float:
    if len(seq) < 2:
        return float("nan")
    return float(np.linalg.norm(np.diff(seq, axis=0), axis=2).mean())


def sham_diagnostics(np, canon) -> dict:
    """Diagnostic observations only; no gate refusal is claimed or barred."""
    rng = np.random.default_rng(SEED)
    clean = mean_step(np, canon)
    reversed_seq = canon[::-1]
    blocks = [canon[i:i + 6] for i in range(0, len(canon), 6)]
    order = rng.permutation(len(blocks))
    shuffled = np.concatenate([blocks[i] for i in order], axis=0)
    morph = 0.5 * canon + 0.5 * canon.mean(axis=0, keepdims=True)
    idx = np.clip((np.arange(len(canon)) * 1.1).astype(int), 0, len(canon) - 1)
    warped = canon[idx]
    return {
        "seed": SEED,
        "note": "diagnostic only, no independent information (transforms of clean mean-step); gate refusal UNTESTED; reversal mean-step "
                "blindness is expected (property gate FAIL reversal 7/7)",
        "clean_mean_step_m": clean,
        "reversed_mean_step_m": mean_step(np, reversed_seq),
        "block_shuffle6_mean_step_m": mean_step(np, shuffled),
        "block_shuffle_order": [int(x) for x in order],
        "morph0.5_mean_step_m": mean_step(np, morph),
        "warp1.1_mean_step_m": mean_step(np, warped),
    }


def run_probe() -> dict:
    info: dict = {}
    venv_py = WORKDIR / "venv" / "bin" / "python"
    # Re-exec inside the venv so numpy/onnxruntime are the pinned wheels.
    if os.environ.get("STAGE1_IN_VENV") != "1":
        env = dict(os.environ, STAGE1_IN_VENV="1")
        proc = subprocess.run([str(venv_py), __file__, "--in-venv"],
                              env=env, timeout=remaining_timeout(900))
        return {"reexec_returncode": proc.returncode, "delegated": True}

    import numpy as np
    import onnxruntime as ort

    info["numpy_version"] = np.__version__
    info["onnxruntime_version"] = ort.__version__
    info["available_providers"] = ort.get_available_providers()
    if np.__version__ != "2.5.5" or ort.__version__ != "1.32.0":
        fail("pinned wheel version mismatch at import")

    model_path = str(WORKDIR / MODEL_PATH)

    def make_session():
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 4
        opts.inter_op_num_threads = 1
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
        return ort.InferenceSession(model_path, opts,
                                    providers=["CPUExecutionProvider"])

    t0 = time.perf_counter()
    session = make_session()
    info["load_seconds"] = time.perf_counter() - t0
    info["session_providers"] = session.get_providers()
    if info["session_providers"] != ["CPUExecutionProvider"]:
        fail(f"providers not exactly CPU: {info['session_providers']}")
    if info["load_seconds"] > BAR_LOAD_S:
        fail("session load over 120 s")
    info["model_inputs"] = [
        {"name": i.name, "shape": [str(s) for s in i.shape], "type": i.type}
        for i in session.get_inputs()]
    info["model_outputs"] = [
        {"name": o.name, "shape": [str(s) for s in o.shape], "type": o.type}
        for o in session.get_outputs()]

    inputs_a = build_inputs(np, "A")
    inputs_b = build_inputs(np, "B")
    info["input_hashes"] = {"A": input_hashes(inputs_a), "B": input_hashes(inputs_b)}

    timings: dict[str, list[float]] = {"warmup": [], "A": [], "B": []}
    results: dict[str, dict] = {}
    run_count = 0

    def one_run(family: str, inputs: dict, bucket: str):
        nonlocal run_count
        start = time.perf_counter_ns()
        outputs = session.run(None, inputs)
        elapsed_ms = (time.perf_counter_ns() - start) / 1e6
        run_count += 1
        timings[bucket].append(elapsed_ms)
        return outputs, elapsed_ms

    # Warm-up (counted in max/wall, excluded from medians).
    outputs, warm_ms = one_run("A", inputs_a, "warmup")
    if warm_ms > BAR_MAX_MS:
        fail(f"warm-up generation {warm_ms:.1f} ms > {BAR_MAX_MS} ms (early abort)")
        info["timings_ms"] = timings
        info["session_run_count"] = run_count
        info["max_ms_incl_warmup"] = warm_ms
        info["peak_rss_kib"] = proc_status_kib("VmHWM")
        info["vm_swap_kib"] = proc_status_kib("VmSwap")
        return info

    def validate_outputs(family, outputs, tag):
        if len(outputs) != 2:
            fail(f"{tag} output count {len(outputs)} != 2"); return None
        pred, pred_tokens = outputs
        if pred.shape != (1, 64, 366) or str(pred.dtype) != "float32":
            fail(f"{tag} pred shape/dtype {pred.shape}/{pred.dtype}")
        raw_tok = float(pred_tokens.reshape(-1)[0])
        if raw_tok != int(raw_tok):
            fail(f"{tag} pred_num_tokens non-integral {raw_tok}")
        tokens = int(raw_tok)
        if not (6 <= tokens <= 16):
            fail(f"{tag} pred_num_tokens {tokens} outside 6..16")
        if family == "B" and tokens != 11:
            fail(f"{tag} family B tokens {tokens} != allowed 11")
        if not bool(np.isfinite(pred[:, :4 * tokens, :]).all()):
            fail(f"{tag} pred not all finite in generated frames")
        return tokens

    validate_outputs("A", outputs, "warmup")
    first_outputs = {}
    for rep in range(10):  # interleaved A/B: neither family always cache-warm
        for family, inputs in (("A", inputs_a), ("B", inputs_b)):
            outputs, ms = one_run(family, inputs, family)
            validate_outputs(family, outputs, f"{family} rep{rep}")
            if rep == 0:
                first_outputs[family] = outputs
            if ms > BAR_MAX_MS:
                fail(f"family {family} generation {ms:.1f} ms > {BAR_MAX_MS} ms")

    info["timings_ms"] = timings
    info["session_run_count"] = run_count
    medians = {}
    for family in ("A", "B"):
        vals = sorted(timings[family])
        medians[family] = (vals[4] + vals[5]) / 2.0
        if medians[family] > BAR_MEDIAN_MS:
            fail(f"family {family} median {medians[family]:.1f} ms > {BAR_MEDIAN_MS} ms")
    info["median_ms"] = medians
    info["max_ms_incl_warmup"] = max(
        timings["warmup"] + timings["A"] + timings["B"])

    for family, outputs in first_outputs.items():
        pred, pred_tokens = outputs[0], outputs[1]
        tokens = int(pred_tokens.reshape(-1)[0])
        raw_frames = 4 * tokens
        entry = {"pred_shape": [int(s) for s in pred.shape],
                 "pred_num_tokens": tokens, "raw_frames": raw_frames}
        if pred.shape != (1, 64, 366):
            fail(f"family {family} pred shape {pred.shape} != (1,64,366)")
        if not (6 <= tokens <= 16):
            fail(f"family {family} pred_num_tokens {tokens} outside 6..16")
        if family == "B" and tokens != 11:
            fail(f"family B pred_num_tokens {tokens} != allowed 11")
        canon_full, _ = decode_canon17(np, pred[:, :raw_frames, :])
        canon = canon_full[3:-3] if raw_frames > 6 else canon_full[:0]
        entry["trimmed_frames"] = int(len(canon))
        entry["canon17_shape"] = [int(s) for s in canon.shape]
        finite = bool(np.isfinite(canon).all()) if len(canon) else False
        entry["all_finite"] = finite
        entry["canon17_sha256"] = sha256_bytes(
            np.ascontiguousarray(canon, dtype=np.float32).tobytes())
        entry["root_start_m"] = [float(x) for x in canon[0, 0]] if len(canon) else None
        entry["root_end_m"] = [float(x) for x in canon[-1, 0]] if len(canon) else None
        if len(canon) < 18:
            fail(f"family {family} trimmed frames {len(canon)} < 18")
        if not finite:
            fail(f"family {family} canon17 not all finite")
        if canon.shape[1:] != (17, 3):
            fail(f"family {family} canon17 shape wrong")
        results[family] = entry
        if family == "A" and len(canon) >= 2:
            info["sham_diagnostics"] = sham_diagnostics(np, canon)
    info["families"] = results
    info["canon_from_soma"] = CANON_FROM_SOMA
    info["dropped_soma_joints"] = DROPPED_SOMA
    info["unknown_slots"] = ["rotations", "contact", "phase", "uncertainty"]

    # Determinism: fresh session, both families, trimmed frames, both
    # outputs, timed into max; second load timed into load bar.
    t0 = time.perf_counter()
    session2 = make_session()
    info["load2_seconds"] = time.perf_counter() - t0
    if info["load2_seconds"] > BAR_LOAD_S:
        fail("second session load over 120 s")
    det = {}
    for family, inputs in (("A", inputs_a), ("B", inputs_b)):
        start = time.perf_counter_ns()
        out2 = session2.run(None, inputs)
        ms = (time.perf_counter_ns() - start) / 1e6
        run_count += 1
        timings.setdefault("determinism", []).append(ms)
        if ms > BAR_MAX_MS:
            fail(f"determinism {family} {ms:.1f} ms > {BAR_MAX_MS} ms")
        validate_outputs(family, out2, f"determinism {family}")
        def trimmed_hash(outputs):
            tok = int(float(outputs[1].reshape(-1)[0]))
            return sha256_bytes(np.ascontiguousarray(
                outputs[0][:, :4 * tok, :]).tobytes()) + ":" + str(tok)
        h1, h2 = trimmed_hash(first_outputs[family]), trimmed_hash(out2)
        det[family] = {"first": h1, "fresh_session": h2, "exact_equal": h1 == h2}
        if h1 != h2:
            fail(f"determinism: fresh-session family {family} output differs")
    info["determinism"] = det
    info["session_run_count"] = run_count
    info["timings_ms"] = timings
    info["max_ms_incl_warmup"] = max(
        timings["warmup"] + timings["A"] + timings["B"] + timings["determinism"])

    info["peak_rss_kib"] = proc_status_kib("VmHWM")
    info["vm_swap_kib"] = proc_status_kib("VmSwap")
    info["cgroup_memory_peak_bytes"] = cgroup_peak()
    if info["peak_rss_kib"] is None or info["peak_rss_kib"] > BAR_PEAK_RSS_KIB:
        fail(f"peak RSS {info['peak_rss_kib']} KiB unknown or over {BAR_PEAK_RSS_KIB} KiB")
    info["peak_rss_scope"] = "child probe process VmHWM only; cgroup peak reported, not barred"
    if info["vm_swap_kib"] is None or info["vm_swap_kib"] > 256 * 1024:
        fail(f"VmSwap {info['vm_swap_kib']} KiB unknown or over 256 MiB")
    return info


def identity() -> dict:
    keys = ["GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_SHA", "GITHUB_RUN_ID",
            "GITHUB_RUN_ATTEMPT", "GITHUB_WORKFLOW", "RUNNER_OS", "RUNNER_ARCH",
            "ImageOS", "ImageVersion"]
    out = {k: os.environ.get(k) for k in keys}
    out["python"] = platform.python_version()
    out["platform"] = platform.platform()
    try:
        cpuinfo = Path("/proc/cpuinfo").read_text()
        for line in cpuinfo.splitlines():
            if line.startswith("model name"):
                out["cpu_model"] = line.split(":", 1)[1].strip(); break
        for line in cpuinfo.splitlines():
            if line.startswith("flags"):
                out["cpu_flags_sha256"] = sha256_bytes(line.encode()); break
    except Exception:
        pass
    out["cpu_count_affinity"] = len(os.sched_getaffinity(0)) \
        if hasattr(os, "sched_getaffinity") else os.cpu_count()
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith(("MemTotal:", "MemAvailable:")):
                out[line.split(":")[0]] = int(line.split()[1])
    except Exception:
        pass
    return out


def _sanitize(obj):
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize(v) for v in obj]
    return obj


def write_outputs() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for key in list(LEDGER):
        LEDGER[key] = _sanitize(LEDGER[key])
    payload = {k: v for k, v in LEDGER.items() if k != "ledger_sha256"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, allow_nan=False)
    LEDGER["ledger_sha256"] = sha256_bytes(canonical.encode())
    text = json.dumps(LEDGER, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
    lines = [
        f"Stage 1 MotionBricks CPU probe: {LEDGER['verdict']}",
        f"ledger_sha256: {LEDGER['ledger_sha256']}",
        f"reasons: {REASONS if REASONS else '[]'}",
        f"attribution: {ATTRIBUTION}",
        "quality/acting/likeness: NOT_MEASURED; eye UNJUDGED/unspent",
    ]
    probe = LEDGER.get("probe", {})
    if isinstance(probe, dict) and "median_ms" in probe:
        lines.append(f"median_ms: {probe['median_ms']}")
        lines.append(f"max_ms_incl_warmup: {probe.get('max_ms_incl_warmup')}")
        lines.append(f"peak_rss_kib: {probe.get('peak_rss_kib')}")
    summary = "\n".join(lines) + "\n"
    (OUTDIR / ".stage1_ledger.json.tmp").write_text(text)
    (OUTDIR / ".stage1_summary.txt.tmp").write_text(summary)
    os.replace(OUTDIR / ".stage1_ledger.json.tmp", OUTDIR / "stage1_ledger.json")
    os.replace(OUTDIR / ".stage1_summary.txt.tmp", OUTDIR / "stage1_summary.txt")
    print(summary)
    print("LEDGER_JSON_BEGIN")
    print(text)
    print("LEDGER_JSON_END")
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write("## Stage 1 MotionBricks CPU probe\n\n```\n")
            fh.write(summary)
            fh.write("```\n")


def main() -> int:
    started = time.time()
    LEDGER["identity"] = identity()
    if "--in-venv" not in sys.argv:
        attempt = LEDGER["identity"].get("GITHUB_RUN_ATTEMPT")
        ref = LEDGER["identity"].get("GITHUB_REF")
        if os.environ.get("GITHUB_ACTIONS") == "true" and (attempt != "1" or ref != "refs/heads/main"):
            fail(f"guard: attempt={attempt} ref={ref}; attempt 1 on main only")
            LEDGER["verdict"] = "FAIL"; write_outputs(); return 2
        mem_total = LEDGER["identity"].get("MemTotal")
        if mem_total is not None and mem_total < 8 * 1024 * 1024:
            fail(f"MemTotal {mem_total} KiB below 8 GiB floor")
            LEDGER["verdict"] = "FAIL"; write_outputs(); return 2
    if "--in-venv" in sys.argv:
        # Second phase: downloads already done by parent invocation.
        try:
            state = json.loads((WORKDIR / "download_state.json").read_text())
        except Exception as exc:
            fail(f"download state load exception: {exc}")
            LEDGER["verdict"] = "FAIL"; write_outputs(); return 2
        LEDGER["download"] = state["download"]
        LEDGER["identity"] = state["identity"]
        REASONS[:] = state["reasons"]
        try:
            LEDGER["probe"] = run_probe()
        except Exception as exc:  # fail closed, still write ledger
            fail(f"probe exception: {type(exc).__name__}: {exc}")
        LEDGER["elapsed_seconds_child"] = round(time.time() - started, 3)
        LEDGER["elapsed_seconds_total"] = round(
            time.time() - state.get("parent_started", started), 3)
        LEDGER["verdict"] = "PASS-load-shape-time-only" if not REASONS else "FAIL"
        write_outputs()
        return 0 if not REASONS else 2

    WORKDIR.mkdir(parents=True, exist_ok=True)
    try:
        LEDGER["download"] = download_phase()
    except Exception as exc:
        fail(f"download exception: {type(exc).__name__}: {exc}")
        LEDGER["download"] = {"model_downloaded": False}
    if REASONS or not LEDGER["download"].get("model_downloaded"):
        if not REASONS:
            fail("model not downloaded")
        LEDGER["elapsed_seconds"] = round(time.time() - started, 3)
        LEDGER["verdict"] = "FAIL"
        write_outputs()
        return 2
    (WORKDIR / "download_state.json").write_text(json.dumps(
        {"download": LEDGER["download"], "identity": LEDGER["identity"],
         "reasons": REASONS, "parent_started": started}))
    try:
        result = run_probe()  # re-execs into venv, which writes final ledger
    except Exception as exc:
        fail(f"reexec exception: {type(exc).__name__}: {exc}")
        LEDGER["verdict"] = "FAIL"; write_outputs(); return 2
    return int(result.get("reexec_returncode", 2))


if __name__ == "__main__":
    raise SystemExit(main())
