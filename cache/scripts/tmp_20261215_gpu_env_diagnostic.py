#!/usr/bin/env python3
"""
Read-only GPU Environment Diagnostic — Quantum Simulation CPD Audit
Collects hardware telemetry, environment inventory, CUDA qualification, 
and optional GPU execution test. Emits timestamped JSON evidence bundle.
NO MODIFICATIONS. NO INSTALLS. NO DELETIONS.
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

# Try imports, record availability
IMPORTS = {}
for mod in ["numpy", "scipy", "cupy", "torch", "psutil", "pynvml"]:
    try:
        __import__(mod)
        IMPORTS[mod] = True
    except Exception as e:
        IMPORTS[mod] = False

# Import available modules
if IMPORTS["psutil"]:
    import psutil
if IMPORTS["numpy"]:
    import numpy as np
if IMPORTS["cupy"]:
    import cupy as cp

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def mono_now():
    return time.perf_counter()

def run_cmd(cmd, timeout=30):
    """Run command, return (stdout, stderr, returncode, duration_ms)"""
    t0 = mono_now()
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        dt = (mono_now() - t0) * 1000
        return result.stdout.strip(), result.stderr.strip(), result.returncode, dt
    except subprocess.TimeoutExpired:
        dt = (mono_now() - t0) * 1000
        return "", "TIMEOUT", -1, dt
    except Exception as e:
        dt = (mono_now() - t0) * 1000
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

def main():
    evidence = {
        "diagnostic_id": f"DIAG-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{os.urandom(4).hex()}",
        "start_ts_utc": utc_now(),
        "start_ts_mono": mono_now(),
        "host": {
            "platform": platform.platform(),
            "python_version": sys.version,
            "python_executable": sys.executable,
            "cwd": os.getcwd(),
        },
        "stages": {}
    }

    # ============================================================
    # STAGE 1: Hardware Telemetry
    # ============================================================
    stage1_start = mono_now()
    stage1 = {
        "stage": "hardware_telemetry",
        "start_ts_utc": utc_now(),
        "start_ts_mono": stage1_start,
        "measurements": {}
    }

    # CPU
    if IMPORTS["psutil"]:
        cpu_start = mono_now()
        cpu_data = {}
        try:
            cpu_data["physical_cores"] = psutil.cpu_count(logical=False)
            cpu_data["logical_cores"] = psutil.cpu_count(logical=True)
            cpu_data["load_pct"] = psutil.cpu_percent(interval=0.1)
            cpu_data["per_core_load_pct"] = psutil.cpu_percent(interval=0.0, percpu=True)
            freq = psutil.cpu_freq()
            if freq:
                cpu_data["current_freq_mhz"] = freq.current
                cpu_data["min_freq_mhz"] = freq.min
                cpu_data["max_freq_mhz"] = freq.max
            cpu_data["measurement_ts_utc"] = utc_now()
            cpu_data["measurement_ts_mono"] = mono_now()
            cpu_data["measurement_interval_ms"] = (cpu_data["measurement_ts_mono"] - cpu_start) * 1000
        except Exception as e:
            cpu_data["error"] = str(e)
        stage1["measurements"]["cpu"] = cpu_data

        # RAM
        ram_start = mono_now()
        ram_data = {}
        try:
            vm = psutil.virtual_memory()
            ram_data["total_gb"] = round(vm.total / (1024**3), 2)
            ram_data["available_gb"] = round(vm.available / (1024**3), 2)
            ram_data["used_gb"] = round(vm.used / (1024**3), 2)
            ram_data["percent"] = vm.percent
            ram_data["measurement_ts_utc"] = utc_now()
            ram_data["measurement_ts_mono"] = mono_now()
            ram_data["measurement_interval_ms"] = (ram_data["measurement_ts_mono"] - ram_start) * 1000
        except Exception as e:
            ram_data["error"] = str(e)
        stage1["measurements"]["ram"] = ram_data

    # GPU via nvidia-smi (always works if driver present)
    gpu_start = mono_now()
    gpu_data = {}
    try:
        # Query all GPU metrics
        query = "temperature.gpu,power.draw,power.limit,utilization.gpu,utilization.memory,memory.total,memory.used,memory.free,clocks.gr,clocks.mem,clocks.sm,fan.speed,driver_version,pstate"
        out, err, rc, _ = run_cmd(f'nvidia-smi --query-gpu={query} --format=csv,noheader,nounits 2>&1')
        if rc == 0 and out:
            parts = [p.strip() for p in out.split(",")]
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
                }
        gpu_data["measurement_ts_utc"] = utc_now()
        gpu_data["measurement_ts_mono"] = mono_now()
        gpu_data["measurement_interval_ms"] = (gpu_data["measurement_ts_mono"] - gpu_start) * 1000
    except Exception as e:
        gpu_data["error"] = str(e)
    stage1["measurements"]["gpu"] = gpu_data

    # GPU via pynvml if available
    if IMPORTS["pynvml"]:
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            gpu_data["pynvml_memory_total_mb"] = mem.total / (1024**2)
            gpu_data["pynvml_memory_used_mb"] = mem.used / (1024**2)
            gpu_data["pynvml_memory_free_mb"] = mem.free / (1024**2)
            pynvml.nvmlShutdown()
        except Exception as e:
            gpu_data["pynvml_error"] = str(e)

    stage1["end_ts_utc"] = utc_now()
    stage1["end_ts_mono"] = mono_now()
    stage1["duration_ms"] = (stage1["end_ts_mono"] - stage1_start) * 1000
    evidence["stages"]["hardware_telemetry"] = stage1

    # ============================================================
    # STAGE 2: Environment Discovery
    # ============================================================
    stage2_start = mono_now()
    stage2 = {
        "stage": "environment_discovery",
        "start_ts_utc": utc_now(),
        "start_ts_mono": stage2_start,
        "interpreters": {},
        "virtual_environments": {},
        "packages": {}
    }

    # Known interpreter paths
    interpreters = {
        "windowsapps_311": "C:/Users/krist/AppData/Local/Microsoft/WindowsApps/python3.11.exe",
        "windowsapps_311_alt": "C:/Users/krist/AppData/Local/Microsoft/WindowsApps/python3.exe",
        "python311_programs": "C:/Users/krist/AppData/Local/Programs/Python/Python311/python.exe",
        "sys_executable": sys.executable,
    }

    for name, path in interpreters.items():
        if os.path.exists(path):
            out, err, rc, _ = run_cmd(f'"{path}" --version 2>&1')
            if rc == 0:
                stage2["interpreters"][name] = {"path": path, "version": out}
                # Check key packages
                pkgs = {}
                for pkg in ["numpy", "scipy", "cupy", "torch", "psutil", "pynvml"]:
                    out2, err2, rc2, _ = run_cmd(f'"{path}" -c "import {pkg}; print({pkg}.__version__)" 2>&1')
                    pkgs[pkg] = {"available": rc2 == 0, "version": out2.strip() if rc2 == 0 else None, "error": err2 if rc2 != 0 else None}
                stage2["packages"][name] = pkgs
            else:
                stage2["interpreters"][name] = {"path": path, "error": err}

    # Audit repo venvs
    aud = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")
    venvs = {
        "ci_test_venv": aud / ".ci-test-venv" / "Scripts" / "python.exe",
        "venv_p3_cu12_runtime": aud / ".venv_p3_cu12_runtime" / "Scripts" / "python.exe",
        "venv_p3_audit": aud / ".venv_p3_audit" / "Scripts" / "python.exe",
        "p3_isolated_env": aud / "p3_isolated_env" / "Scripts" / "python.exe",
    }
    for name, path in venvs.items():
        if path.exists():
            out, err, rc, _ = run_cmd(f'"{path}" --version 2>&1')
            if rc == 0:
                stage2["virtual_environments"][name] = {"path": str(path), "version": out}
                pkgs = {}
                for pkg in ["numpy", "scipy", "cupy", "torch", "psutil", "pynvml"]:
                    out2, err2, rc2, _ = run_cmd(f'"{path}" -c "import {pkg}; print({pkg}.__version__)" 2>&1')
                    pkgs[pkg] = {"available": rc2 == 0, "version": out2.strip() if rc2 == 0 else None, "error": err2 if rc2 != 0 else None}
                stage2["packages"][name] = pkgs
            else:
                stage2["virtual_environments"][name] = {"path": str(path), "error": err}
        else:
            stage2["virtual_environments"][name] = {"path": str(path), "error": "NOT FOUND"}

    # Hermes venv
    hermes_venv = Path("C:/Users/krist/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe")
    if hermes_venv.exists():
        out, err, rc, _ = run_cmd(f'"{hermes_venv}" --version 2>&1')
        if rc == 0:
            stage2["virtual_environments"]["hermes"] = {"path": str(hermes_venv), "version": out}
            pkgs = {}
            for pkg in ["numpy", "scipy", "cupy", "torch", "psutil", "pynvml"]:
                out2, err2, rc2, _ = run_cmd(f'"{hermes_venv}" -c "import {pkg}; print({pkg}.__version__)" 2>&1')
                pkgs[pkg] = {"available": rc2 == 0, "version": out2.strip() if rc2 == 0 else None, "error": err2 if rc2 != 0 else None}
            stage2["packages"]["hermes"] = pkgs

    stage2["end_ts_utc"] = utc_now()
    stage2["end_ts_mono"] = mono_now()
    stage2["duration_ms"] = (stage2["end_ts_mono"] - stage2_start) * 1000
    evidence["stages"]["environment_discovery"] = stage2

    # ============================================================
    # STAGE 3: CUDA Qualification
    # ============================================================
    stage3_start = mono_now()
    stage3 = {
        "stage": "cuda_qualification",
        "start_ts_utc": utc_now(),
        "start_ts_mono": stage3_start,
        "checks": {}
    }

    # Driver version (from nvidia-smi)
    out, _, rc, _ = run_cmd('nvidia-smi --query-gpu=driver_version --format=csv,noheader 2>&1')
    stage3["checks"]["driver_version"] = {"available": rc == 0, "value": out if rc == 0 else None}

    # CUDA Runtime version
    out, _, rc, _ = run_cmd('nvidia-smi --query-gpu=driver_version --format=csv,noheader 2>&1')
    stage3["checks"]["cuda_runtime_reported_by_driver"] = {"available": rc == 0, "value": out if rc == 0 else None}

    # nvcc
    out, _, rc, dt = run_cmd('nvcc --version 2>&1')
    stage3["checks"]["nvcc"] = {"available": rc == 0, "value": out.split('\n')[0] if rc == 0 else None, "duration_ms": dt}

    # CUDA Toolkit path
    cuda_paths = [
        "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v13.5",
        "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v13.2",
        "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v12.9",
    ]
    for cp in cuda_paths:
        if os.path.exists(cp):
            stage3["checks"]["cuda_toolkit_path"] = {"found": True, "path": cp}
            # Check headers
            headers = os.path.join(cp, "include", "cuda.h")
            stage3["checks"]["cuda_headers"] = {"found": os.path.exists(headers), "path": headers}
            # Check libs
            libs = os.path.join(cp, "lib", "x64")
            if os.path.exists(libs):
                lib_files = os.listdir(libs)
                stage3["checks"]["cuda_libraries"] = {"found": True, "count": len(lib_files), "sample": lib_files[:10]}
            break
    else:
        stage3["checks"]["cuda_toolkit_path"] = {"found": False}

    # Environment variables
    for var in ["CUDA_PATH", "CUDA_HOME", "CUPY_CUDA_LIB_PATH", "CUDA_VISIBLE_DEVICES", "DEVICE_ID"]:
        stage3["checks"][f"env_{var}"] = {"set": var in os.environ, "value": os.environ.get(var)}

    # CuPy import test per interpreter
    for name, info in stage2["interpreters"].items():
        if "error" not in info:
            path = info["path"]
            out, err, rc, dt = run_cmd(f'"{path}" -c "import cupy; print(cupy.__version__); print(cupy.cuda.runtime.getDeviceCount())" 2>&1')
            stage3["checks"][f"cupy_import_{name}"] = {"available": rc == 0, "output": out if rc == 0 else None, "error": err if rc != 0 else None, "duration_ms": dt}

    for name, info in stage2["virtual_environments"].items():
        if "error" not in info:
            path = info["path"]
            out, err, rc, dt = run_cmd(f'"{path}" -c "import cupy; print(cupy.__version__); print(cupy.cuda.runtime.getDeviceCount())" 2>&1')
            stage3["checks"][f"cupy_import_{name}"] = {"available": rc == 0, "output": out if rc == 0 else None, "error": err if rc != 0 else None, "duration_ms": dt}

    # NVRTC test (if CuPy available in current interpreter)
    if IMPORTS["cupy"]:
        try:
            nvrtc_out, _, rc, dt = run_cmd(f'"{sys.executable}" -c "import cupy; from cupy.cuda import nvrtc; prog = nvrtc.Program(b\\"extern __C__ __global__ void test() {{}}\\"; print(prog.compile())" 2>&1')
            stage3["checks"]["nvrtc_compile"] = {"available": rc == 0, "output": nvrtc_out if rc == 0 else None, "duration_ms": dt}
        except Exception as e:
            stage3["checks"]["nvrtc_compile"] = {"available": False, "error": str(e)}

    # cuFFT test
    if IMPORTS["cupy"]:
        try:
            fft_out, _, rc, dt = run_cmd(f'"{sys.executable}" -c "import cupy as cp; x = cp.random.rand(1024); y = cp.fft.fft(x); print(y.shape)" 2>&1')
            stage3["checks"]["cufft_exec"] = {"available": rc == 0, "output": fft_out if rc == 0 else None, "duration_ms": dt}
        except Exception as e:
            stage3["checks"]["cufft_exec"] = {"available": False, "error": str(e)}

    stage3["end_ts_utc"] = utc_now()
    stage3["end_ts_mono"] = mono_now()
    stage3["duration_ms"] = (stage3["end_ts_mono"] - stage3_start) * 1000
    evidence["stages"]["cuda_qualification"] = stage3

    # ============================================================
    # STAGE 4: GPU Execution Test (if CuPy available)
    # ============================================================
    stage4 = {
        "stage": "gpu_execution_test",
        "start_ts_utc": utc_now(),
        "start_ts_mono": mono_now(),
        "executed": False,
        "reason": "No functional CuPy environment found"
    }

    # Find first working CuPy interpreter
    cupy_interpreter = None
    for name, info in stage2["interpreters"].items():
        if "error" not in info and stage2["packages"].get(name, {}).get("cupy", {}).get("available"):
            cupy_interpreter = info["path"]
            break
    if not cupy_interpreter:
        for name, info in stage2["virtual_environments"].items():
            if "error" not in info and stage2["packages"].get(name, {}).get("cupy", {}).get("available"):
                cupy_interpreter = info["path"]
                break

    if cupy_interpreter:
        stage4["executed"] = True
        stage4["interpreter"] = cupy_interpreter
        stage4["reason"] = "Functional CuPy found"
        
        # Small GPU test: allocate -> kernel -> sync -> transfer -> compare with CPU
        test_code = '''
import cupy as cp
import numpy as np
import time

# Allocate
n = 1024 * 1024  # 1M elements
h_in = np.random.rand(n).astype(np.float32)
d_in = cp.asarray(h_in)

# Kernel: simple multiply
t0 = time.perf_counter()
d_out = d_in * 2.0
cp.cuda.Stream.null.synchronize()
t1 = time.perf_counter()

# Transfer back
h_out = d_out.get()
t2 = time.perf_counter()

# CPU reference
cpu_t0 = time.perf_counter()
cpu_out = h_in * 2.0
cpu_t1 = time.perf_counter()

# Verify
match = np.allclose(h_out, cpu_out, rtol=1e-5, atol=1e-7)

print(f"GPU_KERNEL_MS: {(t1-t0)*1000:.3f}")
print(f"GPU_D2H_MS: {(t2-t1)*1000:.3f}")
print(f"CPU_MS: {(cpu_t1-cpu_t0)*1000:.3f}")
print(f"NUMERICAL_MATCH: {match}")
print(f"MAX_DIFF: {np.max(np.abs(h_out - cpu_out)):.2e}")
'''
        out, err, rc, dt = run_cmd(f'"{cupy_interpreter}" -c "{test_code}" 2>&1', timeout=60)
        stage4["test_output"] = out
        stage4["test_error"] = err if err else None
        stage4["return_code"] = rc
        stage4["duration_ms"] = dt
        if rc == 0:
            stage4["success"] = True
        else:
            stage4["success"] = False

    stage4["end_ts_utc"] = utc_now()
    stage4["end_ts_mono"] = mono_now()
    stage4["duration_ms"] = (stage4["end_ts_mono"] - stage4["start_ts_mono"]) * 1000
    evidence["stages"]["gpu_execution_test"] = stage4

    # ============================================================
    # STAGE 5: Evidence Preservation
    # ============================================================
    stage5 = {
        "stage": "evidence_preservation",
        "start_ts_utc": utc_now(),
        "start_ts_mono": mono_now(),
        "producer_hashes": {},
        "repository": {}
    }

    # Hash key producer files
    aud = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")
    producer_files = [
        "scripts/hw_producer.py",
        "scripts/hw_producer_reader.py",
        "scripts/field_contract_consumer.py",
        "schemas/hw_producer_field_contract_v1.json",
        "schemas/hw_producer_snapshot_v1.json",
    ]
    for pf in producer_files:
        p = aud / pf
        if p.exists():
            stage5["producer_hashes"][pf] = sha256_file(p)

    # Git state
    stage5["repository"]["commit"] = get_git_hash(str(aud))
    stage5["repository"]["branch"] = "main"
    out, _, rc, _ = run_cmd(f'git -C "{aud}" status --short 2>&1')
    if rc == 0:
        stage5["repository"]["status_short"] = out

    # Environment fingerprint
    stage5["environment_fingerprint"] = {
        "python_executable": sys.executable,
        "python_version": sys.version,
        "platform": platform.platform(),
        "cuda_path_env": os.environ.get("CUDA_PATH"),
        "cuda_home_env": os.environ.get("CUDA_HOME"),
    }

    stage5["end_ts_utc"] = utc_now()
    stage5["end_ts_mono"] = mono_now()
    stage5["duration_ms"] = (stage5["end_ts_mono"] - stage5["start_ts_mono"]) * 1000
    evidence["stages"]["evidence_preservation"] = stage5

    # ============================================================
    # Finalize
    # ============================================================
    evidence["end_ts_utc"] = utc_now()
    evidence["end_ts_mono"] = mono_now()
    evidence["total_duration_ms"] = (evidence["end_ts_mono"] - evidence["start_ts_mono"]) * 1000

    # Write output
    out_dir = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/evidence/diagnostic_runs")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{evidence['diagnostic_id']}.json"
    
    with open(out_file, "w") as f:
        json.dump(evidence, f, indent=2)
    
    # Also write summary
    summary_file = out_dir / f"{evidence['diagnostic_id']}_SUMMARY.json"
    summary = {
        "diagnostic_id": evidence["diagnostic_id"],
        "start_ts_utc": evidence["start_ts_utc"],
        "end_ts_utc": evidence["end_ts_utc"],
        "total_duration_ms": evidence["total_duration_ms"],
        "hardware_telemetry": "ok" if "error" not in evidence["stages"]["hardware_telemetry"].get("measurements", {}).get("gpu", {}) else "partial",
        "environment_discovery": f"{len(evidence['stages']['environment_discovery']['interpreters'])} interpreters, {len(evidence['stages']['environment_discovery']['virtual_environments'])} venvs",
        "cuda_qualification": f"{sum(1 for v in evidence['stages']['cuda_qualification']['checks'].values() if v.get('available') or v.get('found'))} checks passed",
        "gpu_execution_test": "executed" if evidence["stages"]["gpu_execution_test"]["executed"] else "skipped",
        "evidence_file": str(out_file),
    }
    with open(summary_file, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"DIAGNOSTIC COMPLETE: {evidence['diagnostic_id']}")
    print(f"Evidence: {out_file}")
    print(f"Summary: {summary_file}")
    return 0

if __name__ == "__main__":
    sys.exit(main())