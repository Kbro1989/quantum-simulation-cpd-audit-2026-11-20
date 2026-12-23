#!/usr/bin/env python3
"""
Hardware Baseline Reacquisition — Quantum Simulation CPD Audit
Acquires current CPU/GPU/RAM/CUDA measurements and compares against historical baseline.

NO MOCKED OR HARDCODED HARDWARE VALUES. All measurements acquired live.
Outputs uniquely named timestamped JSON. No overwrites. No dependency installs.
"""
import json
import sys
import os
import subprocess
import platform
import time
import hashlib
from datetime import datetime, timezone
from pathlib import Path

# Contract version for producer identity and output sidecar. Bump deliberately
# when either the identity block or the sidecar schema changes.
PRODUCER_VERSION = "2026.12.20-identity"

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def mono_now():
    return time.perf_counter()

def run_cmd(cmd, timeout=30):
    """Run command, return (stdout, stderr, returncode, duration_ms)"""
    t0 = time.perf_counter()
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        dt = (time.perf_counter() - t0) * 1000
        return result.stdout.strip(), result.stderr.strip(), result.returncode, dt
    except subprocess.TimeoutExpired:
        dt = (time.perf_counter() - t0) * 1000
        return "", "TIMEOUT", -1, dt
    except Exception as e:
        dt = (time.perf_counter() - t0) * 1000
        return "", str(e), -1, dt

def sha256_file(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None

def get_git_hash(path):
    try:
        out, _, rc, _ = run_cmd(f'git -C "{path}" rev-parse HEAD 2>&1')
        return out if rc == 0 else None
    except Exception:
        return None

def producer_identity(run_id, started_utc, started_mono):
    """Identity of this executable, computed before any hardware measurement."""
    path = Path(__file__).resolve()
    st = path.stat()
    return {
        "producer_path": str(path),
        "producer_sha256": sha256_file(path),
        "producer_size_bytes": st.st_size,
        "producer_mtime": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
        "producer_version": PRODUCER_VERSION,
        "producer_commit": get_git_hash(str(path.parent.parent)),
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "run_id": run_id,
        "started_at_utc": started_utc,
        "started_at_monotonic_s": started_mono,
    }

def report_incomplete(run_id, artifact_path, reason):
    """Structured stderr report when evidence publication did not complete."""
    artifact = Path(artifact_path)
    report = {
        "status": "incomplete",
        "stage": "sidecar_publication",
        "reason": reason,
        "run_id": run_id,
        "artifact_path": str(artifact.resolve()),
        "artifact_preserved": artifact.exists(),
        "artifact_admissible": False,
    }
    print(json.dumps(report, indent=2), file=sys.stderr)

def load_baseline(baseline_path):
    try:
        with open(baseline_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        return {"error": str(e)}

def flatten_baseline(baseline):
    """Extract leaf values from baseline with their paths"""
    result = {}
    def _flatten(obj, prefix=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                _flatten(v, f"{prefix}.{k}" if prefix else k)
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                _flatten(item, f"{prefix}[{i}]")
        else:
            result[prefix] = obj
    _flatten(baseline)
    return result

def flatten_current(current):
    """Extract leaf values from current measurement with their paths"""
    result = {}
    def _flatten(obj, prefix=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k not in ["measurement_ts_utc", "measurement_ts_mono", "measurement_interval_ms",
                            "measurement_ts_utc", "measurement_ts_monotonic_s", "start_ts_utc",
                            "start_ts_mono", "end_ts_utc", "end_ts_mono", "started_at_utc",
                            "started_at_monotonic_s", "ended_at_utc", "duration_ms",
                            "start_ts_mono", "end_ts_mono", "start_ts_utc", "end_ts_utc"]:
                    _flatten(v, f"{prefix}.{k}" if prefix else k)
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                _flatten(item, f"{prefix}[{i}]")
        else:
            result[prefix] = obj
    _flatten(current)
    return result

def compare_values(old_values, new_values):
    """Compare baseline and current values with qualification"""
    fields = []
    all_keys = set(old_values.keys()) | set(new_values.keys())
    
    for key in sorted(all_keys):
        old = old_values.get(key)
        new = new_values.get(key)
        
        if old is not None and new is not None:
            # Both present
            if isinstance(old, (int, float)) and isinstance(new, (int, float)):
                diff = abs(old - new)
                # Tolerance based on key type
                if any(k in key.lower() for k in ["temp", "temperature"]):
                    qual = "COMPARABLE" if diff <= 2.0 else "DIFFERENT"
                elif any(k in key.lower() for k in ["power", "watt"]):
                    qual = "COMPARABLE" if diff <= 5.0 else "DIFFERENT"
                elif any(k in key.lower() for k in ["util", "utilization", "pct", "percent"]):
                    qual = "COMPARABLE" if diff <= 5.0 else "DIFFERENT"
                elif any(k in key.lower() for k in ["clock", "mhz", "freq", "frequency"]):
                    qual = "COMPARABLE" if diff <= 50.0 else "DIFFERENT"
                elif any(k in key.lower() for k in ["memory", "ram", "vram", "mb", "gb"]):
                    qual = "COMPARABLE" if diff <= 50.0 else "DIFFERENT"
                elif any(k in key.lower() for k in ["cores", "count", "total"]):
                    qual = "SAME" if old == new else "DIFFERENT"
                elif any(k in key.lower() for k in ["driver", "version", "uuid"]):
                    qual = "SAME" if str(old) == str(new) else "DIFFERENT"
                else:
                    qual = "SAME" if old == new else "DIFFERENT"
                
                fields.append({
                    "path": key,
                    "historical": old,
                    "current": new,
                    "difference": diff if isinstance(old, (int, float)) and isinstance(new, (int, float)) else "N/A",
                    "qualification": qual
                })
            else:
                qual = "SAME" if old == new else "DIFFERENT"
                fields.append({
                    "path": key,
                    "historical": old,
                    "current": new,
                    "difference": "N/A",
                    "qualification": qual
                })
        elif old is not None:
            # Historical only
            fields.append({
                "path": key,
                "historical": old,
                "current": None,
                "difference": "N/A",
                "qualification": "HISTORICAL_ONLY"
            })
        else:
            # Current only
            fields.append({
                "path": key,
                "historical": None,
                "current": new,
                "difference": "N/A",
                "qualification": "CURRENT_ONLY"
            })
    return fields

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Hardware Baseline Reacquisition")
    parser.add_argument("--baseline", required=True, help="Path to baseline JSON file")
    parser.add_argument("--output", required=True, help="Output directory for reacquisition JSON")
    args = parser.parse_args()
    
    baseline_path = Path(args.baseline)
    output_dir = Path(args.output)
    
    if not baseline_path.exists():
        print(f"ERROR: Baseline not found: {baseline_path}", file=sys.stderr)
        return 1
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique output filename (run_id is the identity; never overwrite)
    run_id = f"REACQ-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{os.urandom(4).hex()}"
    output_file = output_dir / f"{run_id}.json"
    if output_file.exists():
        print(f"ERROR: refusing to overwrite existing output: {output_file}", file=sys.stderr)
        return 1
    
    # Load baseline
    baseline = load_baseline(baseline_path)
    if "error" in baseline:
        print(f"ERROR loading baseline: {baseline['error']}", file=sys.stderr)
        return 1
    
    # Start timing
    started_mono = mono_now()
    started_utc = utc_now()

    # Producer identity, computed before the first hardware measurement
    producer = producer_identity(run_id, started_utc, started_mono)
    
    # Build snapshot
    snapshot = {
        "run_id": run_id,
        "producer": producer,
        "started_at_utc": started_utc,
        "started_at_monotonic_s": started_mono,
        "baseline_file": str(baseline_path.resolve()),
        "baseline_sha256": sha256_file(baseline_path),
        "baseline_generated_at": baseline.get("generated_at"),
        "workspace": {
            "root": str(Path.cwd()),
            "git_commit": get_git_hash(Path.cwd()),
            "git_dirty": None
        },
        "host": {
            "hostname": platform.node(),
            "os": platform.system(),
            "os_version": platform.release(),
            "architecture": platform.machine(),
            "platform": platform.platform(),
        },
        "python": {
            "executable": sys.executable,
            "version": sys.version.split()[0],
            "implementation": platform.python_implementation(),
            "prefix": sys.prefix,
            "base_prefix": sys.base_prefix,
        },
        "measurements": {}
    }
    
    # Git state
    git = shutil.which("git")
    if git:
        head = run_cmd(f'{git} rev-parse HEAD 2>&1')
        dirty = run_cmd(f'{git} status --porcelain 2>&1')
        if head[2] == 0:
            snapshot["workspace"]["git_commit"] = head[0].strip() or None
        if dirty[2] == 0:
            snapshot["workspace"]["git_dirty"] = bool(dirty[0].strip())
    
    # CPU
    cpu_start = mono_now()
    cpu_data = {"state": "unavailable", "reason": "psutil_not_available"}
    try:
        import psutil
        cpu_data = {
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "load_pct": psutil.cpu_percent(interval=0.1),
            "per_core_load_pct": psutil.cpu_percent(interval=0.0, percpu=True),
            "state": "ok"
        }
        freq = psutil.cpu_freq()
        if freq:
            cpu_data["current_freq_mhz"] = freq.current
            cpu_data["min_freq_mhz"] = freq.min
            cpu_data["max_freq_mhz"] = freq.max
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
                    cpu_data["model"] = data.get("Name")
                    cpu_data["cim_physical_cores"] = data.get("NumberOfCores")
                    cpu_data["cim_logical_cores"] = data.get("NumberOfLogicalProcessors")
                    cpu_data["cim_max_freq_mhz"] = data.get("MaxClockSpeed")
                    cpu_data["cim_current_freq_mhz"] = data.get("CurrentClockSpeed")
                    cpu_data["cim_load_pct"] = data.get("LoadPercentage")
                    cpu_data["l2_cache_kb"] = data.get("L2CacheSize")
                    cpu_data["l3_cache_kb"] = data.get("L3CacheSize")
            except Exception:
                pass
        cpu_data["temperature_c"] = None
        cpu_data["power_w"] = None
        cpu_data["package_temp_c"] = None
        cpu_data["core_temps_c"] = None
        cpu_data["measurement_ts_utc"] = utc_now()
        cpu_data["measurement_ts_mono"] = mono_now()
        cpu_data["measurement_interval_ms"] = (cpu_data["measurement_ts_mono"] - cpu_start) * 1000
        cpu_data["state"] = "ok"
    except Exception as e:
        cpu_data = {"state": "error", "reason": f"{type(e).__name__}: {e}"}
    snapshot["measurements"]["cpu"] = cpu_data
    
    # RAM
    ram_start = mono_now()
    ram_data = {"state": "unavailable"}
    try:
        import psutil
        vm = psutil.virtual_memory()
        ram_data = {
            "total_gb": round(vm.total / (1024**3), 2),
            "available_gb": round(vm.available / (1024**3), 2),
            "used_gb": round(vm.used / (1024**3), 2),
            "percent": vm.percent,
            "state": "ok"
        }
        ram_data["measurement_ts_utc"] = utc_now()
        ram_data["measurement_ts_mono"] = mono_now()
        ram_data["measurement_interval_ms"] = (ram_data["measurement_ts_mono"] - ram_start) * 1000
    except Exception as e:
        ram_data = {"state": "error", "reason": f"{type(e).__name__}: {e}"}
    snapshot["measurements"]["ram"] = ram_data
    
    # GPU via nvidia-smi
    gpu_start = mono_now()
    gpu_data = {"state": "unavailable"}
    try:
        ns = r"C:\Windows\system32\nvidia-smi.exe" if sys.platform == "win32" else "nvidia-smi"
        query = "temperature.gpu,power.draw,power.limit,utilization.gpu,utilization.memory,memory.total,memory.used,memory.free,clocks.gr,clocks.mem,clocks.sm,fan.speed,driver_version,pstate"
        out, err, rc, _ = run_cmd(f'{ns} --query-gpu={query} --format=csv,noheader,nounits 2>&1')
        if rc == 0 and out:
            parts = [p.strip() for p in out.strip().split(",")]
            if len(parts) >= 13:
                gpu_data = {
                    "temperature_c": float(parts[0]) if parts[0] != "[N/A]" else None,
                    "power_draw_w": float(parts[1]) if parts[1] != "[N/A]" else None,
                    "power_limit_w": float(parts[2]) if parts[2] != "[N/A]" else None,
                    "utilization_gpu_pct": float(parts[3]) if parts[3] != "[N/A]" else None,
                    "utilization_memory_pct": float(parts[4]) if parts[4] != "[N/A]" else None,
                    "memory_total_mb": float(parts[5]) if parts[5] != "[N/A]" else None,
                    "memory_used_mb": float(parts[6]) if parts[6] != "[N/A]" else None,
                    "memory_free_mb": float(parts[7]) if parts[7] != "[N/A]" else None,
                    "clocks_gr_mhz": float(parts[8]) if parts[8] != "[N/A]" else None,
                    "clocks_mem_mhz": float(parts[9]) if parts[9] != "[N/A]" else None,
                    "clocks_sm_mhz": float(parts[10]) if parts[10] != "[N/A]" else None,
                    "fan_speed_pct": float(parts[11]) if parts[11] != "[N/A]" else None,
                    "driver_version": parts[12] if len(parts) > 12 else None,
                    "pstate": parts[13] if len(parts) > 13 else None,
                    "state": "ok"
                }
        gpu_data["measurement_ts_utc"] = utc_now()
        gpu_data["measurement_ts_mono"] = mono_now()
        gpu_data["measurement_interval_ms"] = (gpu_data["measurement_ts_mono"] - gpu_start) * 1000
    except Exception as e:
        gpu_data = {"state": "error", "reason": f"{type(e).__name__}: {e}"}
    snapshot["measurements"]["gpu"] = gpu_data
    
    # GPU via pynvml
    try:
        import pynvml
        pynvml.nvmlInit()
        handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
        gpu_data["pynvml_memory_total_mb"] = mem.total / (1024**2)
        gpu_data["pynvml_memory_used_mb"] = mem.used / (1024**2)
        gpu_data["pynvml_memory_free_mb"] = mem.free / (1024**2)
        pynvml.nvmlShutdown()
    except Exception:
        pass
    
    # CUDA / CuPy
    cuda_data = {"state": "unavailable"}
    try:
        import cupy as cp
        cuda_data = {
            "cupy_version": cp.__version__,
            "device_count": cp.cuda.runtime.getDeviceCount(),
            "state": "ok" if cp.cuda.runtime.getDeviceCount() > 0 else "no_device"
        }
        if cp.cuda.runtime.getDeviceCount() > 0:
            props = cp.cuda.runtime.getDeviceProperties(0)
            cuda_data["device_name"] = props["name"].decode(errors="replace")
            cuda_data["compute_capability"] = f"{props['major']}.{props['minor']}"
            cuda_data["total_global_mem_mb"] = round(props["totalGlobalMem"] / (1024**2), 2)
            cuda_data["multiprocessor_count"] = props["multiProcessorCount"]
            cuda_data["clock_rate_khz"] = props["clockRate"]
        try:
            cuda_data["cuda_driver_version"] = str(int(cp.cuda.runtime.driverGetVersion()))
        except Exception:
            pass
        try:
            cuda_data["cuda_runtime_version"] = str(int(cp.cuda.runtime.runtimeGetVersion()))
        except Exception:
            pass
    except Exception as e:
        cuda_data = {"state": "unavailable", "reason": f"{type(e).__name__}: {e}"}
    snapshot["measurements"]["cuda"] = cuda_data
    
    # Git state
    git = shutil.which("git")
    if git:
        head = run_cmd(f'git -C "{Path.cwd()}" rev-parse HEAD 2>&1')
        dirty = run_cmd(f'git -C "{Path.cwd()}" status --porcelain 2>&1')
        if head[2] == 0:
            snapshot["workspace"]["git_commit"] = head[0].strip() or None
        if dirty[2] == 0:
            snapshot["workspace"]["git_dirty"] = bool(dirty[0].strip())
    
    # Environment
    snapshot["environment_fingerprint"] = {
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "cuda_path_env": os.environ.get("CUDA_PATH"),
        "cuda_home_env": os.environ.get("CUDA_HOME"),
    }
    
    # Comparison with baseline
    baseline = load_baseline(Path(args.baseline))
    if "error" not in baseline:
        old_values = flatten_baseline(baseline)
        new_values = flatten_current(snapshot)
        comparison = compare_values(old_values, new_values)
        snapshot["comparison"] = {
            "baseline_path": str(Path(args.baseline).resolve()),
            "baseline_sha256": sha256_file(Path(args.baseline)),
            "baseline_generated_at": baseline.get("generated_at"),
            "comparison_note": "Historical and current readings are separate observations. Differences are descriptive, not evidence of measurement error.",
            "fields": comparison
        }
    else:
        snapshot["comparison"] = {
            "status": "error",
            "baseline_path": str(Path(args.baseline).resolve()),
            "reason": baseline["error"]
        }
    
    # Finalize
    snapshot["ended_at_utc"] = utc_now()
    snapshot["duration_ms"] = round((mono_now() - started_mono) * 1000, 3)
    
    # Write output
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump(snapshot, f, indent=2, default=str)

    # Sidecar manifest with the completed artifact's identity. The artifact cannot
    # contain its own final SHA-256, so the manifest is written alongside it.
    sidecar_file = output_file.with_suffix(".manifest.json")
    manifest = {
        "schema": "quantumlab-reacquisition-manifest-1.0",
        "artifact_path": str(output_file.resolve()),
        "artifact_size_bytes": output_file.stat().st_size,
        "artifact_sha256": sha256_file(output_file),
        "run_id": run_id,
        "producer": producer,
        "created_utc": utc_now(),
        "note": "External manifest: the artifact cannot contain its own final SHA-256.",
    }
    try:
        with open(sidecar_file, "w") as f:
            json.dump(manifest, f, indent=2)
    except IsADirectoryError:
        report_incomplete(run_id, output_file, "SIDECAR_PATH_NOT_WRITABLE")
        return 1
    except PermissionError:
        report_incomplete(run_id, output_file, "SIDECAR_PERMISSION_DENIED")
        return 1
    except OSError:
        report_incomplete(run_id, output_file, "SIDECAR_WRITE_FAILED")
        return 1
    except (TypeError, ValueError):
        report_incomplete(run_id, output_file, "SIDECAR_SERIALIZATION_FAILED")
        return 1

    print(json.dumps({
        "status": "written",
        "run_id": snapshot["run_id"],
        "output": str(output_file.resolve()),
        "sidecar": str(sidecar_file.resolve()),
        "comparison_fields": len(snapshot.get("comparison", {}).get("fields", [])),
        "gpu_cupy_status": snapshot["measurements"].get("cuda", {}).get("state"),
    }, indent=2))
    return 0

if __name__ == "__main__":
    import shutil
    import argparse
    args = argparse.Namespace()
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    sys.exit(main())