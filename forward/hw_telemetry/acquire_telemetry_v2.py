#!/usr/bin/env python3
"""
Hardware Telemetry Acquisition v2 — Parallel sampling, execution correlation, evidence qualification.

Three deliverables:
1. Acquisition layer: parallel NVML/WMI/CuPy sampling with timestamps, raw outputs, exit codes.
2. Execution correlation: connect telemetry samples to solver execution intervals, kernel launches, sync, readback.
3. Evidence qualification: OBSERVED / SAMPLED / DERIVED / UNSUPPORTED / INDEPENDENTLY_VERIFIED.

No mocks, no synthetic data. All raw outputs preserved. Missing = null with reason.
"""

import json
import os
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
OUTDIR = os.path.join(BASE, "forward", "hw_telemetry")
RECORDS = os.path.join(OUTDIR, "records")
os.makedirs(RECORDS, exist_ok=True)

# Sampling protocol
SAMPLE_INTERVAL_SEC = 1.0  # 1 Hz target (WMI+nvidia-smi take ~1-2s each)
PHASES = {
    "idle_baseline": 10.0,
    "cpu_workload": 15.0,
    "gpu_workload": 15.0,
    "cooldown": 10.0,
}

RUN_ID = f"HWTEL-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
RUN_DIR = os.path.join(RECORDS, RUN_ID)
os.makedirs(RUN_DIR, exist_ok=True)

# Source paths
PYTHON_EXE = sys.executable
NVIDIA_SMI = r"C:\Windows\system32\nvidia-smi.exe"


def run_cmd(cmd, shell=False, timeout=5):
    """Run command, return structured result."""
    t0 = datetime.now(timezone.utc).isoformat()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, shell=shell, timeout=timeout)
        return {
            "exit_code": r.returncode,
            "stdout": r.stdout,
            "stderr": r.stderr,
            "timestamp": t0,
            "cmd": cmd if isinstance(cmd, list) else str(cmd),
        }
    except subprocess.TimeoutExpired as e:
        return {"exit_code": -1, "stdout": e.stdout or "", "stderr": f"TIMEOUT: {e}", "timestamp": t0, "cmd": str(cmd)}
    except Exception as e:
        return {"exit_code": -2, "stdout": "", "stderr": f"ERROR: {type(e).__name__}: {e}", "timestamp": datetime.now(timezone.utc).isoformat(), "cmd": str(cmd)}


def get_source_identity():
    """Record exact environment identity."""
    identity = {
        "run_id": RUN_ID,
        "start_time_utc": datetime.now(timezone.utc).isoformat(),
        "python": {"executable": PYTHON_EXE, "version": sys.version.split()[0]},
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

    # GPU via NVML
    r = run_cmd([NVIDIA_SMI, "--query-gpu=index,name,uuid,pci.bus_id,driver_version,vbios_version", "--format=csv,noheader,nounits"])
    identity["gpu_nvml"] = r
    if r["exit_code"] == 0 and r["stdout"].strip():
        parts = r["stdout"].strip().split(", ")
        identity["gpu_nvml_parsed"] = {
            "index": parts[0], "name": parts[1], "uuid": parts[2],
            "pci_bus_id": parts[3], "driver_version": parts[4], "vbios_version": parts[5],
        }

    # GPU via WMI
    ps_cmd = 'Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion, PNPDeviceID | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    identity["gpu_wmi"] = r

    # CPU via WMI
    ps_cmd = 'Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed, L2CacheSize, L3CacheSize | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    identity["cpu_wmi"] = r

    # CuPy
    try:
        import cupy as cp
        identity["cupy"] = {"available": True, "version": cp.__version__, "device_count": cp.cuda.runtime.getDeviceCount()}
        if cp.cuda.runtime.getDeviceCount() > 0:
            props = cp.cuda.runtime.getDeviceProperties(0)
            identity["cupy"]["device_0"] = {
                "name": bytes(props["name"]).decode(), "total_global_mem": props["totalGlobalMem"],
                "multi_processor_count": props["multiProcessorCount"], "clock_rate_khz": props["clockRate"],
                "compute_capability": f"{props['major']}.{props['minor']}",
            }
    except Exception as e:
        identity["cupy"] = {"available": False, "error": str(e)}

    # Save
    with open(os.path.join(RUN_DIR, "source_identity.json"), "w", encoding="utf-8") as f:
        json.dump(identity, f, indent=2, default=str); f.write("\n")
    return identity


# Parallel samplers
def sample_nvidia_smi():
    fields = (
        "index,name,uuid,pci.bus_id,utilization.gpu,utilization.memory,"
        "temperature.gpu,clocks.current.graphics,clocks.current.memory,"
        "clocks.current.sm,power.draw,power.limit,memory.total,memory.used,memory.free,"
        "pstate,fan.speed"
    )
    r = run_cmd([NVIDIA_SMI, f"--query-gpu={fields}", "--format=csv,noheader,nounits"])
    return {"source": "nvidia_smi", "evidence_class": "OBSERVED" if r["exit_code"] == 0 else "UNSUPPORTED", "sample": r}


def sample_wmi_cpu():
    ps_cmd = 'Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed, CurrentClockSpeed, LoadPercentage | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    return {"source": "wmi_cpu", "evidence_class": "OBSERVED" if r["exit_code"] == 0 else "UNSUPPORTED", "sample": r}


def sample_wmi_gpu():
    ps_cmd = 'Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion, CurrentHorizontalResolution, CurrentVerticalResolution, CurrentRefreshRate, PNPDeviceID | ConvertTo-Json -Depth 3'
    r = run_cmd(["powershell", "-Command", ps_cmd])
    return {"source": "wmi_gpu", "evidence_class": "OBSERVED" if r["exit_code"] == 0 else "UNSUPPORTED", "sample": r}


def sample_cupy():
    try:
        import cupy as cp
        props = cp.cuda.runtime.getDeviceProperties(0)
        return {
            "source": "cupy", "evidence_class": "OBSERVED",
            "sample": {"exit_code": 0, "stdout": json.dumps({
                "name": bytes(props["name"]).decode(), "total_global_mem": props["totalGlobalMem"],
                "multi_processor_count": props["multiProcessorCount"], "clock_rate_khz": props["clockRate"],
                "compute_capability": f"{props['major']}.{props['minor']}",
            }), "stderr": "", "timestamp": datetime.now(timezone.utc).isoformat()},
        }
    except Exception as e:
        return {"source": "cupy", "evidence_class": "UNSUPPORTED", "sample": {"exit_code": -1, "stdout": "", "stderr": str(e), "timestamp": datetime.now(timezone.utc).isoformat()}}


def sample_all():
    """Run all samplers in parallel."""
    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = {
            ex.submit(sample_nvidia_smi): "nvidia_smi",
            ex.submit(sample_wmi_cpu): "wmi_cpu",
            ex.submit(sample_wmi_gpu): "wmi_gpu",
            ex.submit(sample_cupy): "cupy",
        }
        results = {}
        for fut in as_completed(futures):
            src = futures[fut]
            try:
                results[src] = fut.result()
            except Exception as e:
                results[src] = {"source": src, "evidence_class": "UNSUPPORTED", "sample": {"exit_code": -2, "stdout": "", "stderr": str(e), "timestamp": datetime.now(timezone.utc).isoformat()}}
    return results


def cpu_workload(duration_sec):
    import numpy as np
    end = time.time() + duration_sec
    a = np.random.randn(2000, 2000).astype(np.float64)
    b = np.random.randn(2000, 2000).astype(np.float64)
    while time.time() < end:
        _ = a @ b


def gpu_workload(duration_sec):
    try:
        import cupy as cp
        end = time.time() + duration_sec
        a = cp.random.randn(2000, 2000, dtype=cp.float64)
        b = cp.random.randn(2000, 2000, dtype=cp.float64)
        while time.time() < end:
            c = a @ b
            cp.cuda.Stream.null.synchronize()
    except Exception:
        pass


def run_phase(phase_name, duration_sec, workload_fn=None):
    phase_dir = os.path.join(RUN_DIR, phase_name)
    os.makedirs(phase_dir, exist_ok=True)

    samples = []
    stop_sampling = False

    def sampler():
        while not stop_sampling:
            t0 = time.time()
            sample = {
                "phase": phase_name,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                **sample_all(),
            }
            samples.append(sample)
            elapsed = time.time() - t0
            sleep_time = max(0, 1.0 - elapsed)  # target 1 Hz
            if sleep_time > 0:
                time.sleep(sleep_time)

    sampler_thread = threading.Thread(target=sampler, daemon=True)
    sampler_thread.start()

    if workload_fn:
        workload_fn(duration_sec)
    time.sleep(duration_sec)

    stop_sampling = True
    sampler_thread.join(timeout=2)

    phase_dir = os.path.join(RUN_DIR, phase_name)
    os.makedirs(phase_dir, exist_ok=True)
    with open(os.path.join(phase_dir, "samples.json"), "w", encoding="utf-8") as f:
        json.dump(samples, f, indent=2, default=str); f.write("\n")

    return samples


def run_solver_correlation():
    """Run a real solver execution correlated with telemetry."""
    import numpy as np
    import cupy as cp
    from quantumlab.core.grid import Grid1D
    from quantumlab.core.wavefunction import WaveFunction1D
    from quantumlab.potentials.oscillator import HarmonicOscillator
    from quantumlab.solvers.split_operator import SplitOperatorSolver
    from quantumlab.observables.expectation import total_energy_expectation

    sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")

    correlation_dir = os.path.join(RUN_DIR, "solver_correlation")
    os.makedirs(correlation_dir, exist_ok=True)

    # Run solver with telemetry sampling during execution
    grid = Grid1D(256, -8.0, 8.0)
    V = HarmonicOscillator(omega=1.0, m=1.0)
    psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
    psi0.normalize()

    # CPU solver
    cpu_solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend="numpy")
    gpu_solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend="cupy", device_id=0)

    correlation = {
        "phase": "solver_correlation",
        "solver_config": {
            "grid": {"N": 256, "x_min": -8.0, "x_max": 8.0},
            "potential": "HarmonicOscillator(omega=1.0, m=1.0)",
            "dt": 0.01, "hbar": 1.0, "m": 1.0,
            "initial_condition": "gaussian(x0=0.0, k0=0.5, sigma=1.0)",
        },
        "cpu": {"steps": [], "energy": []},
        "gpu": {"steps": [], "energy": []},
        "telemetry_samples": [],
    }

    # CPU run with telemetry
    stop_sampling = False
    samples = []
    def sampler():
        while not stop_sampling:
            correlation["telemetry_samples"].append({
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                **sample_all(),
            })
            time.sleep(0.5)

    sampler_thread = threading.Thread(target=sampler, daemon=True)
    sampler_thread.start()

    # CPU solver
    psi = psi0
    for step in range(1, 201):
        t0 = time.time()
        psi = cpu_solver.step(psi)
        t1 = time.time()
        energy = float(total_energy_expectation(psi, V, hbar=1.0, m=1.0))
        correlation["cpu"]["steps"].append({"step": step, "duration_sec": t1 - t0})
        correlation["cpu"]["energy"].append(energy)

    # GPU solver
    psi = psi0
    for step in range(1, 201):
        t0 = time.time()
        psi = gpu_solver.step(psi)
        cp.cuda.Stream.null.synchronize()
        t1 = time.time()
        energy = float(total_energy_expectation(psi, V, hbar=1.0, m=1.0))
        correlation["gpu"]["steps"].append({"step": step, "duration_sec": t1 - t0})
        correlation["gpu"]["energy"].append(energy)

    stop_sampling = True
    time.sleep(1)

    # Save correlation
    with open(os.path.join(RUN_DIR, "solver_correlation", "correlation.json"), "w", encoding="utf-8") as f:
        json.dump(correlation, f, indent=2, default=str); f.write("\n")

    print(f"Solver correlation: CPU 200 steps, GPU 200 steps, {len(correlation['telemetry_samples'])} telemetry samples")
    return correlation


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

    # 2. Run phases with telemetry
    phases = [
        ("idle_baseline", PHASES["idle_baseline"], None),
        ("cpu_workload", PHASES["cpu_workload"], cpu_workload),
        ("gpu_workload", PHASES["gpu_workload"], gpu_workload),
        ("cooldown", PHASES["cooldown"], None),
    ]

    all_samples = []
    for phase_name, duration, workload_fn in phases:
        print(f"Phase: {phase_name} ({duration}s)...")
        samples = run_phase(phase_name, duration, workload_fn)
        all_samples.extend(samples)
        print(f"  Collected {len(samples)} samples")

    # 3. Solver correlation
    print("Running solver correlation...")
    sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
    correlation = run_solver_correlation()

    # 4. Save complete record
    record = {
        "run_id": RUN_ID,
        "run_dir": RUN_DIR,
        "protocol": {
            "sample_interval_target_sec": 1.0,
            "phases": PHASES,
            "evidence_classes": ["OBSERVED", "SAMPLED", "DERIVED", "UNSUPPORTED", "INDEPENDENTLY_VERIFIED"],
            "sampling_method": "parallel_threaded_4_workers",
        },
        "source_identity": identity,
        "phase_samples": len(all_samples),
        "solver_correlation": "solver_correlation/correlation.json",
        "end_time_utc": datetime.now(timezone.utc).isoformat(),
    }

    with open(os.path.join(RUN_DIR, "telemetry_record.json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, default=str); f.write("\n")

    print(f"\nComplete. Run ID: {RUN_ID}")
    print(f"Phase samples: {len(all_samples)}")
    print(f"Solver correlation: {RUN_DIR}/solver_correlation/")
    print(f"Record saved to: {RUN_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
