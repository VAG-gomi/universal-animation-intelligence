#!/usr/bin/env python3
"""UAI servant-adapter Stage 0 environment preflight for GitHub Actions.

Public-safe environment preflight only: measures runner RAM/cores/disk/instruments
and HEAD-probes named public dependency routes. It downloads no model or
wheels, installs nothing, uses no GPU/secrets/private material, and does not
measure MotionBricks.
"""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

START = time.time()
OUTDIR = Path(os.environ.get("STAGE0_OUTDIR", "stage0-output"))
LEDGER = {
    "stage": 0,
    "platform": "github-actions",
    "purpose": "UAI planned servant-adapter environment preflight",
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "motionbricks": "NOT_MEASURED",
    "money": 0,
    "gpu": 0,
    "eye": "UNJUDGED/unspent",
    "private_material": "none: public repo code and public route HEAD probes only",
}


def read_text(path):
    try:
        return Path(path).read_text().strip()
    except Exception:
        return None


def run_version(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if result.returncode != 0:
            return "ABSENT"
        out = (result.stdout or "").strip()
        return out.splitlines()[0][:200] if out else "ABSENT"
    except Exception:
        return "ABSENT"


def meminfo():
    values = {}
    for line in (read_text("/proc/meminfo") or "").splitlines():
        key, _, value = line.partition(":")
        values[key.strip()] = value.strip()

    def kib(key):
        try:
            return int(values[key].split()[0])
        except Exception:
            return None

    return kib("MemTotal"), kib("MemAvailable"), kib("SwapTotal"), kib("SwapFree")


def cpu_model():
    for line in (read_text("/proc/cpuinfo") or "").splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.processor() or "UNKNOWN"


def cgroup():
    paths = {
        "cpu_max": ["/sys/fs/cgroup/cpu.max"],
        "cpu_cfs_quota_us": ["/sys/fs/cgroup/cpu/cpu.cfs_quota_us"],
        "cpu_cfs_period_us": ["/sys/fs/cgroup/cpu/cpu.cfs_period_us"],
        "memory_max": [
            "/sys/fs/cgroup/memory.max",
            "/sys/fs/cgroup/memory/memory.limit_in_bytes",
        ],
        "memory_peak": ["/sys/fs/cgroup/memory.peak"],
        "memory_current": ["/sys/fs/cgroup/memory.current"],
        "swap_current": ["/sys/fs/cgroup/memory.swap.current"],
    }
    out = {
        name: next((read_text(path) for path in candidates if read_text(path) is not None), None)
        for name, candidates in paths.items()
    }
    out["cpu_quota_cores"] = None
    try:
        quota, period = out["cpu_max"].split()
        if quota != "max":
            out["cpu_quota_cores"] = round(int(quota) / int(period), 3)
    except Exception:
        try:
            quota = int(out["cpu_cfs_quota_us"])
            period = int(out["cpu_cfs_period_us"])
            if quota > 0:
                out["cpu_quota_cores"] = round(quota / period, 3)
        except Exception:
            pass
    return out


def vmhwm_kib():
    for line in (read_text("/proc/self/status") or "").splitlines():
        if line.startswith("VmHWM:"):
            try:
                return int(line.split()[1])
            except Exception:
                return None
    return None


def package(name):
    try:
        module = __import__(name)
        version = getattr(module, "__version__", "present-no-version")
        providers = None
        if name == "onnxruntime":
            try:
                providers = module.get_available_providers()
            except Exception:
                providers = "UNKNOWN"
        return version, providers
    except Exception:
        return "ABSENT", None


def head_probe(label, url):
    started = time.time()
    try:
        request = urllib.request.Request(
            url, method="HEAD", headers={"User-Agent": "uai-stage0-preflight"}
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            return {
                "label": label,
                "url": url,
                "status": response.status,
                "body_bytes_read": 0,
                "header_bytes_approx": len(str(response.headers)),
                "elapsed_s": round(time.time() - started, 3),
                "proving": "HEAD-only, non-proving; TLS/header bytes approximate",
            }
    except urllib.error.HTTPError as error:
        return {
            "label": label,
            "url": url,
            "status": error.code,
            "body_bytes_read": 0,
            "header_bytes_approx": len(str(error.headers)) if error.headers else 0,
            "elapsed_s": round(time.time() - started, 3),
            "proving": "HEAD-only, non-proving",
        }
    except Exception as error:
        return {
            "label": label,
            "url": url,
            "status": "ERROR:" + type(error).__name__,
            "body_bytes_read": 0,
            "header_bytes_approx": 0,
            "elapsed_s": round(time.time() - started, 3),
            "proving": "HEAD-only, non-proving",
        }


SAFE_ENV_KEYS = [
    "GITHUB_REPOSITORY",
    "GITHUB_REF",
    "GITHUB_SHA",
    "GITHUB_RUN_ID",
    "GITHUB_RUN_ATTEMPT",
    "GITHUB_WORKFLOW",
    "RUNNER_OS",
    "RUNNER_ARCH",
    "ImageOS",
    "ImageVersion",
]


def write_outputs(verdict, reasons):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    LEDGER["verdict"] = verdict
    LEDGER["reasons"] = reasons
    LEDGER["ended_utc"] = datetime.now(timezone.utc).isoformat()
    LEDGER["elapsed_s"] = round(time.time() - START, 3)
    ledger_path = OUTDIR / "stage0_ledger.json"
    ledger_path.write_text(json.dumps(LEDGER, indent=1, sort_keys=True))
    if ledger_path.stat().st_size > 1048576:
        LEDGER["env"] = {"truncated": "output cap"}
        LEDGER.pop("route_probes", None)
        ledger_path.write_text(json.dumps(LEDGER, indent=1, sort_keys=True))
    digest = hashlib.sha256(ledger_path.read_bytes()).hexdigest()
    env = LEDGER.get("env", {})
    routes = ",".join(str(probe.get("status")) for probe in LEDGER.get("route_probes", []))
    line = (
        f"GitHub Actions Stage 0 {verdict}: MemTotal {env.get('mem_total_gib') or 'UNKNOWN'} GiB, "
        f"cores {env.get('cpu_cores_affinity') or 'UNKNOWN'}, "
        f"disk-free {env.get('disk_workspace_free_gib', 'UNKNOWN')} GiB, routes {routes or 'UNKNOWN'}, "
        f"Python {env.get('python', 'UNKNOWN')}, "
        f"git-lfs {env.get('git_lfs', 'ABSENT')}, onnxruntime {env.get('onnxruntime', 'ABSENT')}; "
        "MotionBricks NOT_MEASURED; eye UNJUDGED/unspent; money/GPU 0."
    )
    summary = line + "\nledger_sha256 " + digest + "\nreasons " + "; ".join(reasons) + "\n"
    if ledger_path.stat().st_size + len(summary.encode()) > 1048576:
        LEDGER["env"] = {"truncated": "total artifact cap"}
        LEDGER.pop("route_probes", None)
        ledger_path.write_text(json.dumps(LEDGER, indent=1, sort_keys=True))
        digest = hashlib.sha256(ledger_path.read_bytes()).hexdigest()
        summary = line + "\nledger_sha256 " + digest + "\nreasons " + "; ".join(reasons) + "\n"
    (OUTDIR / "stage0_summary.txt").write_text(summary)
    print(line)
    print("ledger_sha256", digest)
    print("reasons:", "; ".join(reasons) or "none")
    return 0 if verdict == "PASS-env" else 1


def main():
    reasons = []
    mem_total, mem_available, swap_total, swap_free = meminfo()
    cg = cgroup()
    ort_version, ort_providers = package("onnxruntime")
    numpy_version, _ = package("numpy")
    try:
        cores_affinity = len(os.sched_getaffinity(0))
    except Exception:
        cores_affinity = os.cpu_count()
    workspace = Path(os.environ.get("GITHUB_WORKSPACE", "."))
    disk_workspace = shutil.disk_usage(str(workspace))
    runner_temp = os.environ.get("RUNNER_TEMP", "/tmp")
    try:
        disk_temp = shutil.disk_usage(runner_temp)
    except Exception:
        disk_temp = None
    env = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "pip": run_version([sys.executable, "-m", "pip", "--version"]),
        "uv": run_version(["uv", "--version"]),
        "git": run_version(["git", "--version"]),
        "git_lfs": run_version(["git", "lfs", "version"]),
        "cpu_model": cpu_model(),
        "cpu_cores_affinity": cores_affinity,
        "cpu_count_host": os.cpu_count(),
        "loadavg": list(os.getloadavg()) if hasattr(os, "getloadavg") else None,
        "mem_total_kib": mem_total,
        "mem_available_kib": mem_available,
        "mem_total_gib": round(mem_total / 1048576, 3) if mem_total else None,
        "swap_total_kib": swap_total,
        "swap_free_kib": swap_free,
        "disk_workspace_free_gib": round(disk_workspace.free / 1073741824, 3),
        "disk_runner_temp_free_gib": (
            round(disk_temp.free / 1073741824, 3) if disk_temp else None
        ),
        "cgroup": cg,
        "vmhwm_kib": vmhwm_kib(),
        "onnxruntime": ort_version,
        "onnxruntime_providers": ort_providers,
        "numpy": numpy_version,
        "safe_env": {key: os.environ[key] for key in SAFE_ENV_KEYS if key in os.environ},
        "clock_utc": datetime.now(timezone.utc).isoformat(),
    }
    LEDGER["env"] = env
    LEDGER["route_probes"] = [
        head_probe("pypi-simple-onnxruntime", "https://pypi.org/simple/onnxruntime/"),
        head_probe("github-motionbricks-repo", "https://github.com/NVlabs/motionbricks"),
        head_probe(
            "github-motionbricks-lfs-batch",
            "https://github.com/NVlabs/motionbricks.git/info/lfs/objects/batch",
        ),
    ]
    route_status = {probe["label"]: probe["status"] for probe in LEDGER["route_probes"]}
    if route_status.get("pypi-simple-onnxruntime") != 200:
        reasons.append(f"PyPI route status {route_status.get('pypi-simple-onnxruntime')} != 200")
    if route_status.get("github-motionbricks-repo") != 200:
        reasons.append(f"GitHub route status {route_status.get('github-motionbricks-repo')} != 200")
    # LFS batch is a POST API; HEAD status is recorded non-gating only.
    if os.environ.get("GITHUB_REPOSITORY") != "VAG-gomi/universal-animation-intelligence":
        reasons.append("run identity repository mismatch: VOID")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        reasons.append("run identity ref mismatch: VOID")
    if os.environ.get("GITHUB_RUN_ATTEMPT") != "1":
        reasons.append("run attempt != 1: VOID")
    if not platform.python_version().startswith("3.12."):
        reasons.append(f"Python {platform.python_version()} != 3.12.x: VOID")
    if not mem_total or mem_total < 8 * 1048576:
        reasons.append(f"MemTotal {env['mem_total_gib']} GiB < 8 GiB")
    effective_ram_gib = env["mem_total_gib"]
    try:
        memory_max = int(cg["memory_max"])
        effective_ram_gib = min(effective_ram_gib, round(memory_max / 1073741824, 3))
        cg["memory_max_state"] = "finite"
    except Exception:
        cg["memory_max_state"] = "uncapped-or-unreported"
    env["effective_ram_gib"] = effective_ram_gib
    if not effective_ram_gib or effective_ram_gib < 8:
        reasons.append(f"effective RAM {effective_ram_gib} GiB < 8 GiB")
    if env["disk_workspace_free_gib"] < 3:
        reasons.append("workspace disk free < 3 GiB")
    if not cores_affinity or cores_affinity < 4:
        reasons.append("affinity cores < 4")
    if cg["cpu_quota_cores"] is not None and cg["cpu_quota_cores"] < 3.5:
        reasons.append(f"cpu quota {cg['cpu_quota_cores']} < 3.5 cores")
    if cg["memory_peak"] is None and env["vmhwm_kib"] is None:
        reasons.append("no RAM peak instrument (cgroup peak and VmHWM unavailable)")
    LEDGER["report_only"] = {
        "mem_available_kib": mem_available,
        "loadavg": env["loadavg"],
        "swap_total_kib": swap_total,
        "swap_free_kib": swap_free,
        "cpu_quota_cores": cg["cpu_quota_cores"],
        "memory_peak_existence_only": cg["memory_peak"] is not None,
        "n_runner_instances": 1,
    }
    verdict = "FAIL-env" if reasons else "PASS-env"
    return write_outputs(verdict, reasons)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as error:
        raise SystemExit(write_outputs("FAIL-env", ["unexpected error: " + type(error).__name__]))
