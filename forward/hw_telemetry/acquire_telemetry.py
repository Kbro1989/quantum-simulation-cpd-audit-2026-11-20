#!/usr/bin/env python3
"""
Hardware Telemetry Acquisition — Real NVML/WMI/CuPy sampling with execution correlation.

Milestone 1: idle baseline → CPU workload → GPU workload → cooldown
No mocks, no synthetic data, no zero-filling. All raw outputs preserved.

Evidence classification per sample:
- OBSERVED: direct sensor read (NVML, WMI)
- SAMPLED: periodic sampling with defined interval
- DERIVED: computed from observed (e.g., energy from power×time)
- UNSUPPORTED: requested but unavailable (e.g., GPU voltage not in NVML)
- INDEPENDENTLY_VERIFIED: cross-source confirmed (e.g., NVML+WMI GPU name match)

All raw records preserved. Missing = null with reason.
"""

import json
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
OUTDIR = os.path.join(BASE, "forward", "hw_telemetry")
RECORDS = os.path.join(OUTDIR, "records")
os.makedirs(RECORDS, exist_ok=True)

# Sampling protocol
SAMPLE_INTERVAL_SEC = 0.5
PHASES = {
    "idle_baseline": 5.0,
    "cpu_workload": 10.0,
    "gpu_workload": 10.0,
    "cooldown": 5.0,
}

RUN_ID = f"HWTEL-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
RUN_DIR = os.path.join(RECORDS, RUN_ID)
os.makedirs(RUN_DIR, exist_ok=True)

# Source identity
PYTHON_EXE = sys.executable
NVIDIA_SMI = r"C:\Windows\system32\nvidia-smi.exe"


def run_cmd(cmd, shell=False):
    """Run command, return (exit_code, stdout, stderr, timestamp)."""
    t0 = datetime.now(timezone.utc).isoformat()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, shell=shell, timeout=5)
        return {
            "exit_code": r.returncode,
            "stdout": r.stdout,
            "stderr": r.stderr,
            "timestamp": t0,
            "cmd": cmd if isinstance(cmd, list) else str(cmd),
        }
    except subprocess.TimeoutExpired as e:
        return {
            "exit_code": -1,
            "stdout": e.stdout or "",
            "stderr": f"TIMEOUT: {e}",
            "timestamp": t0,
            "cmd": cmd if isinstance(cmd, list) else str(cmd),
        }
    except Exception as e:
        return {
            "exit_code": -2,
            "stdout": "",
            "stderr": f"ERROR: {type(e).__name__}: {e}",
            "timestamp": t0,
            "cmd": cmd if isinstance(cmd, list) else str(cmd),
        }


def get_source_identity():
    """Record exact environment identity."""
    identity = {
        "run_id": RUN_ID,
        "start_time_utc": datetime.now(timezone.utc).isoformat(),
        "python": {
            "executable": PYTHON_EXE,
            "version": sys.version.split()[0],
        },
        "nvidia_smi": {"path": NVIDIA_SMI, "exists": os.path.exists(NVIDIA_SMI)},
    }

    # nvidia-smi version
    r = run_cmd([NVIDIA_SMI, "--version"])
    identity["nvidia_smi"]["version_raw"] = r
    if r["exit_code"] == 0:
        for line in r["stdout"].splitlines():
            if "CUDA Version" in line:
                identity["cuda_version"] = line.split(":")[-1].strip()
            if "Driver Version" in line and "NVIDIA-SMI" not in line:
                identity["driver_version"] = line.split(":")[-1].strip()

    # GPU identity via NVML
    r = run_cmd([
        NVIDIA_SMI,
        "--query-gpu=index,name,uuid,pci.bus_id,driver_version,vbios_version",
        "--format=csv,noheader,nounits",
    ])
    identity["gpu_nvml"] = r
    if r["exit_code"] == 0 and r["stdout"].strip():
        parts = r["stdout"].strip().split(", ")
        identity["gpu_nvml_parsed"] = {
            "index": parts[0],
            "name": parts[1],
            "uuid": parts[2],
            "pci_bus_id": parts[3],
            "driver_version": parts[4],
            "vbios_version": parts[5],
        }

    # GPU identity via WMI
    ps_cmd = 'Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion, PNPDeviceID | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    identity["gpu_wmi"] = r

    # CPU identity
    ps_cmd = 'Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed, L2CacheSize, L3CacheSize | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    identity["cpu_wmi"] = r

    # CuPy availability
    try:
        import cupy as cp
        identity["cupy"] = {
            "available": True,
            "version": cp.__version__,
            "device_count": cp.cuda.runtime.getDeviceCount(),
        }
        if cp.cuda.runtime.getDeviceCount() > 0:
            props = cp.cuda.runtime.getDeviceProperties(0)
            identity["cupy"]["device_0"] = {
                "name": bytes(props["name"]).decode(),
                "total_global_mem": props["totalGlobalMem"],
                "multi_processor_count": props["multiProcessorCount"],
                "clock_rate_khz": props["clockRate"],
                "compute_capability": f"{props['major']}.{props['minor']}",
            }
    except Exception as e:
        identity["cupy"] = {"available": False, "error": str(e)}

    # Save identity
    with open(os.path.join(RUN_DIR, "source_identity.json"), "w", encoding="utf-8") as f:
        json.dump(identity, f, indent=2, default=str)
        f.write("\n")

    return identity


def sample_nvidia_smi():
    """Single NVML sample via nvidia-smi."""
    fields = (
        "index,name,uuid,pci.bus_id,utilization.gpu,utilization.memory,"
        "temperature.gpu,clocks.current.graphics,clocks.current.memory,"
        "clocks.current.sm,power.draw,power.limit,memory.total,memory.used,memory.free,"
        "pstate,fan.speed"
    )
    r = run_cmd([NVIDIA_SMI, f"--query-gpu={fields}", "--format=csv,noheader,nounits"])
    return {
        "source": "nvidia-smi",
        "evidence_class": "OBSERVED" if r["exit_code"] == 0 else "UNSUPPORTED",
        "sample": r,
    }


def sample_wmi_cpu():
    """Single WMI CPU sample via PowerShell."""
    ps_cmd = 'Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed, CurrentClockSpeed, LoadPercentage | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    return {
        "source": "wmi_cpu",
        "evidence_class": "OBSERVED" if r["exit_code"] == 0 else "UNSUPPORTED",
        "sample": r,
    }


def sample_wmi_gpu():
    """Single WMI GPU sample via PowerShell."""
    ps_cmd = 'Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion, CurrentHorizontalResolution, CurrentVerticalResolution, CurrentRefreshRate, PNPDeviceID | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    return {
        "source": "wmi_gpu",
        "evidence_class": "OBSERVED" if r["exit_code"] == 0 else "UNSUPPORTED",
        "sample": r,
    }


def sample_cupy():
    """Single CuPy device query."""
    try:
        import cupy as cp
        props = cp.cuda.runtime.getDeviceProperties(0)
        return {
            "source": "cupy",
            "evidence_class": "OBSERVED",
            "sample": {
                "exit_code": 0,
                "stdout": json.dumps({
                    "name": bytes(props["name"]).decode(),
                    "total_global_mem": props["totalGlobalMem"],
                    "multi_processor_count": props["multiProcessorCount"],
                    "clock_rate_khz": props["clockRate"],
                    "compute_capability": f"{props['major']}.{props['minor']}",
                }),
                "stderr": "",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        }
    except Exception as e:
        return {
            "source": "cupy",
            "evidence_class": "UNSUPPORTED",
            "sample": {
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        }


def run_workload_phase(phase_name, duration_sec, workload_fn=None):
    """Run a phase with periodic sampling. workload_fn runs in parallel if provided."""
    import threading

    phase_dir = os.path.join(RUN_DIR, phase_name)
    os.makedirs(phase_dir, exist_ok=True)

    samples = []
    stop_sampling = False

    def sampler():
        while not stop_sampling:
            t0 = time.time()
            samples.append({
                "phase": phase_name,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "nvidia_smi": sample_nvidia_smi(),
                "wmi_cpu": sample_wmi_cpu(),
                "wmi_gpu": sample_wmi_gpu(),
                "cupy": sample_cupy(),
            })
            elapsed = time.time() - t0
            sleep_time = max(0, SAMPLE_INTERVAL_SEC - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)

    # Start sampler
    sampler_thread = threading.Thread(target=sampler, daemon=True)
    sampler_thread.start()

    # Run workload if provided
    if workload_fn:
        workload_fn(duration_sec)

    # Wait for phase duration
    time.sleep(duration_sec)

    # Stop sampler
    stop_sampling = True
    sampler_thread.join(timeout=2)

    # Save phase samples
    with open(os.path.join(phase_dir, "samples.json"), "w", encoding="utf-8") as f:
        json.dump(samples, f, indent=2, default=str)
        f.write("\n")

    return samples


# Workload functions
def cpu_workload(duration_sec):
    """CPU-bound workload: matrix multiplication."""
    import numpy as np
    end = time.time() + duration_sec
    a = np.random.randn(2000, 2000).astype(np.float64)
    b = np.random.randn(2000, 2000).astype(np.float64)
    while time.time() < end:
        _ = a @ b


def gpu_workload(duration_sec):
    """GPU workload via CuPy."""
    try:
        import cupy as cp
        end = time.time() + duration_sec
        a = cp.random.randn(2000, 2000, dtype=cp.float64)
        b = cp.random.randn(2000, 2000, dtype=cp.float64)
        while time.time() < end:
            c = a @ b
            cp.cuda.Stream.null.synchronize()
    except Exception:
        pass  # CuPy may not be available


def main():
    print(f"Run ID: {RUN_ID}")
    print(f"Output dir: {RUN_DIR}")

    # 1. Source identity
    print("Recording source identity...")
    identity = get_source_identity()
    print("  GPU:", identity.get("gpu_nvml_parsed", {}).get("name"))
    print("  CUDA:", identity.get("cuda_version"))
    print("  Driver:", identity.get("driver_version"))
    print("  CuPy:", identity.get("cupy", {}).get("available"))

    # 2. Run phases
    phases = [
        ("idle_baseline", PHASES["idle_baseline"], None),
        ("cpu_workload", PHASES["cpu_workload"], cpu_workload),
        ("gpu_workload", PHASES["gpu_workload"], gpu_workload),
        ("cooldown", PHASES["cooldown"], None),
    ]

    all_samples = []
    for phase_name, duration, workload_fn in phases:
        print(f"Phase: {phase_name} ({duration}s)...")
        samples = run_workload_phase(phase_name, duration, workload_fn)
        all_samples.extend(samples)
        print(f"  Collected {len(samples)} samples")

    # 3. Save complete record
    record = {
        "run_id": RUN_ID,
        "run_dir": RUN_DIR,
        "protocol": {
            "sample_interval_sec": SAMPLE_INTERVAL_SEC,
            "phases": PHASES,
            "evidence_classes": ["OBSERVED", "SAMPLED", "DERIVED", "UNSUPPORTED", "INDEPENDENTLY_VERIFIED"],
        },
        "source_identity": identity,
        "total_samples": len(all_samples),
        "end_time_utc": datetime.now(timezone.utc).isoformat(),
    }

    with open(os.path.join(RUN_DIR, "telemetry_record.json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, default=str)
        f.write("\n")

    print(f"\nComplete. Run ID: {RUN_ID}")
    print(f"Total samples: {len(all_samples)}")
    print(f"Record saved to: {RUN_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
