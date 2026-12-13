#!/usr/bin/env python3
"""
Performance Attribution Experiment — Decompose the 36× GPU slowdown.

References:
- Telemetry run: HWTEL-20261212-185234-bc2280ed
- D27.3 pinned inputs (Grid1D 256/-8/8, HarmonicOscillator omega=1.0, gaussian x0=0.0 k0=0.5 sigma=1.0, dt=0.01, hbar=1.0 m=1.0, 200 steps)
- Solver: SplitOperatorSolver (Strang splitting: V/2 → T → V/2)

Decomposition targets per step:
1. Python orchestration (host wall-clock)
2. CUDA dispatch (kernel launch/API time)
3. Device execution (CUDA event elapsed)
4. Memory movement (host↔device transfer)
5. Synchronization (explicit wait)
6. Allocation (device alloc/reuse)

Protocol:
- Warm-up runs (discard)
- Steady-state runs with CUDA events per step
- Cold-start vs steady-state separation
- CUDA profiling (nvprof/nsys if available, or manual events)
- All raw records preserved, no mocks
"""

import json
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
OUTDIR = os.path.join(BASE, "forward", "perf_attribution")
RECORDS = os.path.join(OUTDIR, "records")
os.makedirs(RECORDS, exist_ok=True)

# Pinned D27.3 configuration
PINNED_CONFIG = {
    "grid": {"N": 256, "x_min": -8.0, "x_max": 8.0},
    "potential": {"type": "harmonic_oscillator", "omega": 1.0, "mass": 1.0},
    "initial_condition": {"kind": "gaussian", "x0": 0.0, "k0": 0.5, "sigma": 1.0},
    "timestep": 0.01,
    "steps": 200,
    "hbar": 1.0,
    "mass": 1.0,
    "boundary": "periodic (Strang splitting, no absorber)",
}

RUN_ID = f"PERFATT-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
RUN_DIR = os.path.join(RECORDS, RUN_ID)
os.makedirs(RUN_DIR, exist_ok=True)

PYTHON_EXE = sys.executable


def run_cmd(cmd, timeout=30):
    t0 = datetime.now(timezone.utc).isoformat()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return {"exit_code": r.returncode, "stdout": r.stdout, "stderr": r.stderr, "timestamp": t0, "cmd": cmd}
    except Exception as e:
        return {"exit_code": -1, "stdout": "", "stderr": f"{type(e).__name__}: {e}", "timestamp": t0, "cmd": cmd}


def get_environment_identity():
    """Record exact environment for reproducibility."""
    ident = {
        "run_id": RUN_ID,
        "reference_telemetry_run": "HWTEL-20261212-185234-bc2280ed",
        "reference_d273_config": PINNED_CONFIG,
        "python": {"executable": PYTHON_EXE, "version": sys.version.split()[0]},
    }
    # CuPy/CUDA
    try:
        import cupy as cp
        ident["cupy"] = {"version": cp.__version__, "device_count": cp.cuda.runtime.getDeviceCount()}
        if cp.cuda.runtime.getDeviceCount() > 0:
            props = cp.cuda.runtime.getDeviceProperties(0)
            ident["cupy"]["device_0"] = {
                "name": bytes(props["name"]).decode(), "compute_capability": f"{props['major']}.{props['minor']}",
                "multi_processor_count": props["multiProcessorCount"], "clock_rate_khz": props["clockRate"],
            }
    except Exception as e:
        ident["cupy"] = {"available": False, "error": str(e)}
    
    # nvidia-smi
    r = run_cmd([r"C:\Windows\system32\nvidia-smi.exe", "--version"])
    ident["nvidia_smi_version"] = r
    
    with open(os.path.join(RUN_DIR, "environment_identity.json"), "w", encoding="utf-8") as f:
        json.dump(ident, f, indent=2, default=str); f.write("\n")
    return ident


def run_with_cuda_events(warmup_steps=10, measure_steps=200):
    """Run solver with CUDA event timing per step."""
    import cupy as cp
    import numpy as np
    sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
    
    from quantumlab.core.grid import Grid1D
    from quantumlab.core.wavefunction import WaveFunction1D
    from quantumlab.potentials.oscillator import HarmonicOscillator
    from quantumlab.solvers.split_operator import SplitOperatorSolver
    from quantumlab.observables.expectation import total_energy_expectation

    g = PINNED_CONFIG["grid"]
    grid = Grid1D(g["N"], g["x_min"], g["x_max"])
    V = HarmonicOscillator(omega=PINNED_CONFIG["potential"]["omega"], m=PINNED_CONFIG["potential"]["mass"])
    ic = PINNED_CONFIG["initial_condition"]
    psi0 = WaveFunction1D.gaussian(grid, ic["x0"], ic["k0"], ic["sigma"])
    psi0.normalize()

    solver = SplitOperatorSolver(grid, V, PINNED_CONFIG["timestep"], hbar=PINNED_CONFIG["hbar"], m=PINNED_CONFIG["mass"], backend="cupy", device_id=0)

    # Warm-up
    psi = psi0
    for _ in range(warmup_steps):
        psi = solver.step(psi)
    cp.cuda.Stream.null.synchronize()

    # Measured run with CUDA events per step
    psi = psi0
    step_times = []
    energy_values = []
    
    for step in range(measure_steps):
        start_evt = cp.cuda.Event()
        end_evt = cp.cuda.Event()
        start_evt.record()
        
        psi = solver.step(psi)
        
        end_evt.record()
        end_evt.synchronize()
        elapsed_ms = cp.cuda.get_elapsed_time(start_evt, end_evt)
        
        step_times.append(elapsed_ms / 1000.0)  # convert to seconds
        energy_values.append(float(total_energy_expectation(psi, V, hbar=1.0, m=1.0)))

    return {
        "step_times_sec": step_times,
        "energy_values": energy_values,
        "total_time_sec": sum(step_times),
        "avg_step_sec": sum(step_times) / len(step_times) if step_times else 0,
    }


def run_with_nsys_profile(steps=50):
    """Run with nsys profiling if available."""
    nsys = shutil.which("nsys") or shutil.which("nsys.exe")
    if not nsys:
        return {"available": False, "reason": "nsys not found on PATH"}
    
    # Create a minimal profiling script
    profile_script = f'''
import cupy as cp
import numpy as np
import sys
sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
from quantumlab.core.grid import Grid1D
from quantumlab.core.wavefunction import WaveFunction1D
from quantumlab.potentials.oscillator import HarmonicOscillator
from quantumlab.solvers.split_operator import SplitOperatorSolver
from quantumlab.observables.expectation import total_energy_expectation

g = {json.dumps(PINNED_CONFIG["grid"])}
grid = Grid1D(g["N"], g["x_min"], g["x_max"])
V = HarmonicOscillator(omega=1.0, m=1.0)
ic = {json.dumps(PINNED_CONFIG["initial_condition"])}
psi0 = WaveFunction1D.gaussian(grid, ic["x0"], ic["k0"], ic["sigma"])
psi0.normalize()

solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend="cupy", device_id=0)
psi = psi0
for _ in range(10):
    psi = solver.step(psi)
cp.cuda.Stream.null.synchronize()

for _ in range({steps}):
    psi = solver.step(psi)
cp.cuda.Stream.null.synchronize()
'''
    script_path = os.path.join(RUN_DIR, "nsys_profile_script.py")
    with open(script_path, "w") as f:
        f.write(profile_script)
    
    # Run nsys profile
    report_path = os.path.join(RUN_DIR, "nsys_report.qdrep")
    r = run_cmd([nsys, "profile", "-o", report_path, "--force-overwrite=true", PYTHON_EXE, script_path], timeout=120)
    
    return {"nsys": r, "report_path": report_path if os.path.exists(report_path) else None}


def run_host_timing_only(steps=200):
    """Host-only wall-clock timing (baseline)."""
    import cupy as cp
    import numpy as np
    sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
    
    from quantumlab.core.grid import Grid1D
    from quantumlab.core.wavefunction import WaveFunction1D
    from quantumlab.potentials.oscillator import HarmonicOscillator
    from quantumlab.solvers.split_operator import SplitOperatorSolver
    from quantumlab.observables.expectation import total_energy_expectation

    g = PINNED_CONFIG["grid"]
    grid = Grid1D(g["N"], g["x_min"], g["x_max"])
    V = HarmonicOscillator(omega=1.0, m=1.0)
    ic = PINNED_CONFIG["initial_condition"]
    psi0 = WaveFunction1D.gaussian(grid, ic["x0"], ic["k0"], ic["sigma"])
    psi0.normalize()

    solver = SplitOperatorSolver(grid, V, PINNED_CONFIG["timestep"], hbar=1.0, m=1.0, backend="cupy", device_id=0)

    # Warm-up
    psi = psi0
    for _ in range(10):
        psi = solver.step(psi)
    cp.cuda.Stream.null.synchronize()

    # Measured
    psi = psi0
    step_times = []
    energy_values = []
    
    for step in range(200):
        t0 = time.perf_counter()
        psi = solver.step(psi)
        cp.cuda.Stream.null.synchronize()
        t1 = time.perf_counter()
        
        step_times.append(t1 - t0)
        energy_values.append(float(total_energy_expectation(psi, V, hbar=1.0, m=1.0)))

    return {
        "step_times_sec": step_times,
        "energy_values": energy_values,
        "total_time_sec": sum(step_times),
        "avg_step_sec": sum(step_times) / len(step_times) if step_times else 0,
    }


def main():
    print(f"Run ID: {RUN_ID}")
    print(f"Output dir: {RUN_DIR}")

    # 1. Environment identity
    print("Recording environment identity...")
    ident = get_environment_identity()
    print("  CuPy:", ident.get("cupy", {}).get("available"))
    print("  CUDA:", ident.get("cuda_version"))

    # 2. Host-only timing (baseline)
    print("Running host-only timing (200 steps)...")
    host_result = run_host_timing_only(200)
    print(f"  Avg step: {host_result['avg_step_sec']*1000:.3f} ms")

    # 3. CUDA event timing
    print("Running CUDA-event timing (10 warmup + 200 measured)...")
    cuda_result = run_with_cuda_events(warmup_steps=10, measure_steps=200)
    print(f"  Avg step (CUDA event): {cuda_result['avg_step_sec']*1000:.3f} ms")

    # 4. NSys profile if available
    print("Attempting NSys profile...")
    nsys_result = run_with_nsys_profile(50)
    print(f"  NSys: {'available' if nsys_result.get('nsys',{}).get('exit_code')==0 else 'unavailable'}")

    # 5. CPU baseline for comparison
    print("Running CPU baseline (200 steps)...")
    import numpy as np
    sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
    from quantumlab.core.grid import Grid1D
    from quantumlab.core.wavefunction import WaveFunction1D
    from quantumlab.potentials.oscillator import HarmonicOscillator
    from quantumlab.solvers.split_operator import SplitOperatorSolver
    from quantumlab.observables.expectation import total_energy_expectation

    g = PINNED_CONFIG["grid"]
    grid = Grid1D(256, -8.0, 8.0)
    V = HarmonicOscillator(omega=1.0, m=1.0)
    psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
    psi0.normalize()
    cpu_solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend="numpy")
    psi = cpu_solver.evolve(psi0, 10)  # warmup
    t0 = time.perf_counter()
    psi = cpu_solver.evolve(psi0, 200)
    cpu_time = time.perf_counter() - t0
    cpu_energy = float(total_energy_expectation(psi, V, hbar=1.0, m=1.0))
    print(f"  CPU total: {cpu_time:.3f} s, energy: {cpu_energy}")

    # Compile report
    report = {
        "run_id": RUN_ID,
        "date": datetime.now(timezone.utc).isoformat(),
        "reference_telemetry_run": "HWTEL-20261212-185234-bc2280ed",
        "pinned_config": PINNED_CONFIG,
        "environment": get_environment_identity(),
        "host_wallclock": host_result,
        "cuda_events": cuda_result,
        "nsys_profile": nsys_result,
        "cpu_baseline": {"total_time_sec": cpu_time, "final_energy": cpu_energy},
        "attribution": {
            "gpu_host_vs_cuda_overhead_sec": host_result["avg_step_sec"] - cuda_result["avg_step_sec"],
            "host_vs_cuda_ratio": host_result["avg_step_sec"] / cuda_result["avg_step_sec"] if cuda_result["avg_step_sec"] > 0 else None,
            "gpu_vs_cpu_ratio": host_result["avg_step_sec"] / (cpu_time / 200) if cpu_time > 0 else None,
        },
    }

    with open(os.path.join(RUN_DIR, "performance_attribution_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str); f.write("\n")

    print(f"\nComplete. Run ID: {RUN_ID}")
    print(f"Host avg step: {host_result['avg_step_sec']*1000:.3f} ms")
    print(f"CUDA event avg: {cuda_result['avg_step_sec']*1000:.3f} ms")
    print(f"CPU avg step: {cpu_time/200*1000:.3f} ms")
    print(f"Report: {RUN_DIR}/performance_attribution_report.json")
    return 0


if __name__ == "__main__":
    import shutil
    import time
    raise SystemExit(main())
