#!/usr/bin/env python3
"""
Hardware/Environment Producer - single importable module for consistent environment reads.

Extended with detailed GPU/CPU metrics, latency probes, and a baseline output schema.
Every measurement:
- Direct Python call (no shell unless explicitly wrapped)
- `null` for unavailable (never fabricated zero)
- Probe reason recorded separately from value
- Producer identity on every measurement for traceability
"""

from __future__ import annotations
import json
import platform
import subprocess
import sys
import time
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# Producer identity
_PRODUCER_NAME = "hw_producer"
try:
    import git
    _REPO = git.Repo(search_parent_directories=True)
    _PRODUCER_COMMIT = _REPO.head.object.hexsha[:12]
    _PRODUCER_DIRTY = _REPO.is_dirty()
except Exception:
    _PRODUCER_COMMIT = None
    _PRODUCER_DIRTY = None

_PRODUCER_VERSION = "1.1.0"


def _producer_meta(extra: Optional[dict] = None) -> dict:
    base = {
        "producer": _PRODUCER_NAME,
        "producer_version": _PRODUCER_VERSION,
        "producer_commit": _PRODUCER_COMMIT,
        "producer_dirty": _PRODUCER_DIRTY,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    if extra:
        base.update(extra)
    return base


# N/A sentinel handling
class NA:
    __slots__ = ("reason",)
    def __init__(self, reason: str):
        self.reason = reason
    def __repr__(self): return f"NA({self.reason!r})"

def na(reason: str) -> NA:
    return NA(reason)

def _json_enc(obj):
    if isinstance(obj, NA):
        return {"value": None, "na_reason": obj.reason}
    if isinstance(obj, (datetime,)):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj).__name__} not JSON serializable")


# GPU detailed probe
def probe_gpu_detailed() -> dict:
    meta = _producer_meta({"probe": "gpu_detailed"})
    base = {"state": "unavailable", "reason": "not_probed", "producer": meta}

    ns = r"C:\Windows\system32\nvidia-smi.exe" if sys.platform == "win32" else "nvidia-smi"

    try:
        r = subprocess.run([
            ns, "--query-gpu=temperature.gpu,power.draw,clocks.gr,clocks.mem,clocks.sm,"
                "fan.speed,utilization.gpu,utilization.memory,memory.used,memory.total,"
                "memory.free,pstate",
            "--format=csv,noheader,nounits"
        ], capture_output=True, text=True, timeout=10)

        if r.returncode == 0 and r.stdout.strip():
            parts = [p.strip() for p in r.stdout.strip().split(",")]
            if len(parts) >= 11:
                base["state"] = "ok"
                base["reason"] = "ok"
                base["temperature_c"] = _parse_na(parts[0], "temperature.gpu")
                base["power_w"] = _parse_na(parts[1], "power.draw")
                base["clocks_mhz"] = {
                    "graphics": _parse_na(parts[2], "clocks.gr"),
                    "memory": _parse_na(parts[3], "clocks.mem"),
                    "sm": _parse_na(parts[4], "clocks.sm"),
                }
                base["fan_rpm"] = _parse_na(parts[5], "fan.speed")
                base["utilization"] = {
                    "gpu_pct": _parse_na(parts[6], "utilization.gpu"),
                    "memory_pct": _parse_na(parts[7], "utilization.memory"),
                }
                base["memory_mb"] = {
                    "used": _parse_na(parts[8], "memory.used"),
                    "total": _parse_na(parts[9], "memory.total"),
                    "free": _parse_na(parts[10], "memory.free"),
                }
                base["pstate"] = _parse_na(parts[11], "pstate") if len(parts) > 11 else na("pstate_missing")
    except Exception as exc:
        base["reason"] = f"detailed_query_failed:{type(exc).__name__}"

    try:
        r = subprocess.run([
            ns, "--query-gpu=uuid,gpu_bus_id,vbios_version",
            "--format=csv,noheader,nounits"
        ], capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            parts = [p.strip() for p in r.stdout.strip().split(",")]
            if len(parts) >= 3:
                base["device_uuid"] = parts[0] if parts[0] != "[N/A]" else None
                base["pci_bus_id"] = parts[1] if parts[1] != "[N/A]" else None
                base["vbios_version"] = parts[2] if parts[2] != "[N/A]" else None
    except Exception:
        pass

    return base


def _parse_na(val: str, field_name: str) -> Any:
    v = val.strip()
    if v in ("[N/A]", "N/A", "", "N/A "):
        return na(f"{field_name}_not_supported")
    try:
        if "." in v:
            return float(v)
        return int(v)
    except ValueError:
        return na(f"{field_name}_parse_failed:{v}")


# CPU detailed probe
def probe_cpu_detailed() -> dict:
    meta = _producer_meta({"probe": "cpu_detailed"})
    out = {"state": "ok", "reason": "ok", "producer": meta}

    out["model"] = platform.processor() or platform.machine()
    out["architecture"] = platform.architecture()[0]

    try:
        import psutil
        out["physical_cores"] = psutil.cpu_count(logical=False)
        out["logical_cores"] = psutil.cpu_count(logical=True)
        freq = psutil.cpu_freq()
        if freq:
            out["max_freq_mhz"] = freq.max
            out["current_freq_mhz"] = freq.current
            out["min_freq_mhz"] = freq.min
        out["load_pct"] = psutil.cpu_percent(interval=0.1)
        out["per_core_load_pct"] = psutil.cpu_percent(interval=0.1, percpu=True)
    except ImportError:
        out["physical_cores"] = na("psutil_not_installed")
        out["logical_cores"] = na("psutil_not_installed")
        out["max_freq_mhz"] = na("psutil_not_installed")
        out["current_freq_mhz"] = na("psutil_not_installed")
        out["min_freq_mhz"] = na("psutil_not_installed")
        out["load_pct"] = na("psutil_not_installed")
        out["per_core_load_pct"] = na("psutil_not_installed")

    if sys.platform == "win32":
        try:
            result = subprocess.run([
                "powershell", "-NoProfile", "-Command",
                "Get-CimInstance Win32_Processor | "
                "Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,"
                "MaxClockSpeed,CurrentClockSpeed,LoadPercentage,L2CacheSize,L3CacheSize | ConvertTo-Json -Depth 3"
            ], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                data = json.loads(result.stdout)
                if isinstance(data, list):
                    data = data[0]
                out["model"] = data.get("Name", out["model"])
                out["physical_cores"] = data.get("NumberOfCores", out["physical_cores"])
                out["logical_cores"] = data.get("NumberOfLogicalProcessors", out["logical_cores"])
                out["max_freq_mhz"] = data.get("MaxClockSpeed", out["max_freq_mhz"])
                out["current_freq_mhz"] = data.get("CurrentClockSpeed", out["current_freq_mhz"])
                out["load_pct"] = data.get("LoadPercentage", out["load_pct"])
                out["l2_cache_kb"] = data.get("L2CacheSize")
                out["l3_cache_kb"] = data.get("L3CacheSize")
        except Exception:
            pass

    out["temperature_c"] = na("no_standard_windows_api")
    out["power_w"] = na("no_standard_windows_api")
    out["package_temp_c"] = na("no_standard_windows_api")
    out["core_temps_c"] = na("no_standard_windows_api")

    return out


# Latency probe
def probe_latency(target: str = "127.0.0.1", port: int = 80, count: int = 3) -> dict:
    meta = _producer_meta({"probe": "latency", "target": f"{target}:{port}"})
    out = {"state": "ok", "reason": "ok", "producer": meta, "target": target, "port": port}

    import socket
    times = []
    for _ in range(count):
        try:
            t0 = time.perf_counter()
            with socket.create_connection((target, port), timeout=2):
                pass
            times.append((time.perf_counter() - t0) * 1000)
        except Exception as exc:
            out["state"] = "unavailable"
            out["reason"] = f"connect_failed:{type(exc).__name__}"
            break

    if times:
        out["min_ms"] = round(min(times), 3)
        out["avg_ms"] = round(sum(times) / len(times), 3)
        out["max_ms"] = round(max(times), 3)
        out["samples"] = len(times)
    else:
        out["min_ms"] = na("no_successful_connects")
        out["avg_ms"] = na("no_successful_connects")
        out["max_ms"] = na("no_successful_connects")
        out["samples"] = 0

    return out


def probe_gpu_transfer_latency(size_mb: int = 10, iterations: int = 5) -> dict:
    meta = _producer_meta({"probe": "gpu_transfer_latency", "size_mb": size_mb})
    out = {"state": "unavailable", "reason": "cupy_not_available", "producer": meta}

    try:
        import cupy as cp
        import numpy as np

        n_bytes = size_mb * 1024 * 1024
        n_elements = n_bytes // 8
        host_buf = np.random.rand(n_elements).astype(np.float64)

        h2d_times = []
        d2h_times = []

        for _ in range(iterations):
            t0 = time.perf_counter()
            dev_buf = cp.asarray(host_buf)
            cp.cuda.Stream.null.synchronize()
            h2d_times.append((time.perf_counter() - t0) * 1000)

            t0 = time.perf_counter()
            _ = dev_buf.get()
            d2h_times.append((time.perf_counter() - t0) * 1000)

        out["state"] = "ok"
        out["reason"] = "ok"
        out["size_mb"] = size_mb
        out["iterations"] = iterations
        out["h2d_ms"] = {
            "min": round(min(h2d_times), 3),
            "avg": round(sum(h2d_times) / len(h2d_times), 3),
            "max": round(max(h2d_times), 3),
        }
        out["d2h_ms"] = {
            "min": round(min(d2h_times), 3),
            "avg": round(sum(d2h_times) / len(d2h_times), 3),
            "max": round(max(d2h_times), 3),
        }
        out["bandwidth_gb_s"] = {
            "h2d": round((size_mb / 1024) / (sum(h2d_times) / len(h2d_times) / 1000), 2) if h2d_times else None,
            "d2h": round((size_mb / 1024) / (sum(d2h_times) / len(d2h_times) / 1000), 2) if d2h_times else None,
        }
    except ImportError:
        out["reason"] = "cupy_not_installed"
    except Exception as exc:
        out["state"] = "error"
        out["reason"] = f"{type(exc).__name__}:{exc}"

    out["producer"] = meta
    return out


# GPU/CUDA probe
def probe_gpu() -> dict:
    meta = _producer_meta({"probe": "gpu"})
    base = {"state": "unavailable", "reason": "cupy_not_installed", "producer": meta}

    # Try CuPy first (preferred for quantumlab compatibility)
    try:
        import cupy
        base["cupy_version"] = getattr(cupy, "__version__", None)
        base["cupy_available"] = True

        try:
            count = int(cupy.cuda.runtime.getDeviceCount())
            if count == 0:
                base["reason"] = "no_cuda_device"
                base["device_count"] = 0
                return base
        except Exception as exc:
            base["reason"] = f"device_count_failed:{type(exc).__name__}"
            base["state"] = "error"
            return base

        try:
            props = cupy.cuda.runtime.getDeviceProperties(0)
            base["device_name"] = props["name"].decode(errors="replace")
            base["device_uuid"] = props.get("uuid", b"").decode(errors="replace")
            base["pci_bus_id"] = props.get("pciBusID", b"").decode(errors="replace")
            base["compute_capability"] = f"{props['major']}.{props['minor']}"
            base["total_global_mem_mb"] = round(props["totalGlobalMem"] / (1024**2), 2)
            base["multiprocessor_count"] = props["multiProcessorCount"]
            base["clock_rate_khz"] = props["clockRate"]
        except Exception as exc:
            base["device_props_failed"] = f"{type(exc).__name__}:{exc}"

        try:
            base["cuda_driver_version"] = str(int(cupy.cuda.runtime.driverGetVersion()))
        except Exception:
            base["cuda_driver_version"] = None
        try:
            base["cuda_runtime_version"] = str(int(cupy.cuda.runtime.runtimeGetVersion()))
        except Exception:
            base["cuda_runtime_version"] = None

        base["state"] = "ok"
        base["reason"] = "ok"
        base["device_count"] = count
        return base

    except ImportError as exc:
        base["reason"] = f"cupy_not_installed:{type(exc).__name__}"
    except Exception as exc:
        base["state"] = "error"
        base["reason"] = f"{type(exc).__name__}:{exc}"

    # Fallback: nvidia-smi (only if CuPy unavailable)
    try:
        ns = r"C:\Windows\system32\nvidia-smi.exe" if sys.platform == "win32" else "nvidia-smi"
        r = subprocess.run([ns, "--query-gpu=name,uuid,pci.bus_id,driver_version,compute_cap,memory.total",
                           "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            parts = [p.strip() for p in r.stdout.strip().split(",")]
            if len(parts) >= 6:
                base["state"] = "ok"
                base["reason"] = "nvidia_smi_fallback"
                base["device_name"] = parts[0]
                base["device_uuid"] = parts[1]
                base["pci_bus_id"] = parts[2]
                base["driver_version"] = parts[3]
                base["compute_capability"] = parts[4]
                base["memory_total_mb"] = int(parts[5])
                base["cupy_available"] = False
                return base
    except Exception:
        pass

    return base


# Other probes
def probe_cuda_toolkit() -> dict:
    meta = _producer_meta({"probe": "cuda_toolkit"})
    out = {"state": "unavailable", "reason": "not_probed", "producer": meta}
    for nvcc_path in ["nvcc", r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.5\bin\nvcc.exe"]:
        try:
            r = subprocess.run([nvcc_path, "--version"], capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                for ln in r.stdout.strip().splitlines():
                    if "release" in ln.lower():
                        out["nvcc_version"] = ln.strip()
                        out["nvcc_path"] = nvcc_path
                        out["state"] = "ok"
                        out["reason"] = "nvcc_found"
                        break
                break
        except Exception:
            continue
    import os
    for env_var in ["CUDA_PATH", "CUDA_HOME"]:
        val = os.environ.get(env_var)
        if val:
            out[env_var.lower()] = val
            if out["state"] == "unavailable":
                out["state"] = "ok"
                out["reason"] = f"{env_var}_set"
    return out


def probe_python_env() -> dict:
    meta = _producer_meta({"probe": "python_env"})
    out = {"state": "ok", "reason": "ok", "producer": meta,
           "python_executable": sys.executable,
           "python_version": platform.python_version(),
           "python_implementation": platform.python_implementation()}
    for pkg in ["numpy", "scipy", "cupy", "torch", "cupy-cuda13x", "psutil"]:
        try:
            import importlib.metadata as im
            out[pkg.replace("-", "_")] = im.version(pkg)
        except Exception:
            # Fallback: try importing module directly for known packages
            if pkg in ("cupy", "cupy-cuda13x"):
                try:
                    import cupy
                    out[pkg.replace("-", "_")] = cupy.__version__
                except Exception:
                    out[pkg.replace("-", "_")] = na("not_installed")
            else:
                out[pkg.replace("-", "_")] = na("not_installed")
    return out


def probe_system() -> dict:
    meta = _producer_meta({"probe": "system"})
    out = {"state": "ok", "reason": "ok", "producer": meta,
           "platform": platform.platform(), "system": platform.system(),
           "release": platform.release(), "version": platform.version(),
           "machine": platform.machine()}
    try:
        import psutil
        vm = psutil.virtual_memory()
        out["total_physical_memory_mb"] = round(vm.total / (1024**2), 1)
        out["available_physical_memory_mb"] = round(vm.available / (1024**2), 1)
    except ImportError:
        out["total_physical_memory_mb"] = na("psutil_not_installed")
        out["available_physical_memory_mb"] = na("psutil_not_installed")
    try:
        if sys.platform == "win32":
            import ctypes
            free = ctypes.c_ulonglong(); total = ctypes.c_ulonglong()
            ctypes.windll.kernel32.GetDiskFreeSpaceExW("C:\\", ctypes.byref(free), ctypes.byref(total), None)
            out["c_drive_free_gb"] = round(free.value / (1024**3), 2)
            out["c_drive_total_gb"] = round(total.value / (1024**3), 2)
    except Exception:
        out["c_drive_free_gb"] = na("disk_query_failed")
        out["c_drive_total_gb"] = na("disk_query_failed")
    return out


def probe_git() -> dict:
    meta = _producer_meta({"probe": "git"})
    out = {"state": "ok", "reason": "ok", "producer": meta}
    try:
        out["sha"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        out["sha"] = na("git_not_found"); out["state"] = "unavailable"; out["reason"] = "git_not_found"
    try:
        out["branch"] = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        out["branch"] = na("git_branch_failed")
    try:
        out["dirty"] = bool(subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, check=True).stdout.strip())
    except Exception:
        out["dirty"] = na("git_status_failed")
    return out


# Complete snapshot
def snapshot(include_latency: bool = False, latency_target: str = "127.0.0.1") -> dict:
    ts = datetime.now(timezone.utc).isoformat()
    snap = {
        "snapshot_id": f"SNAP-{ts.replace(':', '').replace('-', '')}",
        "timestamp_utc": ts,
        "producer": f"{_PRODUCER_NAME}@{_PRODUCER_VERSION}",
        "cpu": probe_cpu_detailed(),
        "gpu": probe_gpu(),
        "gpu_detailed": probe_gpu_detailed(),
        "cuda_toolkit": probe_cuda_toolkit(),
        "python_env": probe_python_env(),
        "system": probe_system(),
        "git": probe_git(),
    }
    if include_latency:
        snap["latency_network"] = probe_latency(latency_target)
        snap["latency_gpu_transfer"] = probe_gpu_transfer_latency()
    return snap


# CLI
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Hardware/Environment Producer v1.1.0")
    parser.add_argument("--probe", choices=["cpu", "gpu", "gpu_detailed", "cuda", "python", "system", "git", "latency", "gpu_transfer", "all"],
                        default="all", help="Which probe to run")
    parser.add_argument("--output", help="Write JSON to file")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON")
    parser.add_argument("--include-latency", action="store_true", help="Include latency probes in snapshot")
    args = parser.parse_args()

    dispatch = {
        "cpu": probe_cpu_detailed,
        "gpu": probe_gpu,
        "gpu_detailed": probe_gpu_detailed,
        "cuda": probe_cuda_toolkit,
        "python": probe_python_env,
        "system": probe_system,
        "git": probe_git,
        "latency": lambda: probe_latency(),
        "gpu_transfer": lambda: probe_gpu_transfer_latency(),
        "all": lambda: snapshot(include_latency=args.include_latency),
    }
    result = dispatch[args.probe]()
    out = json.dumps(result, indent=2 if args.pretty else None, ensure_ascii=False, default=_json_enc)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"Written to {args.output}")
    else:
        print(out)
