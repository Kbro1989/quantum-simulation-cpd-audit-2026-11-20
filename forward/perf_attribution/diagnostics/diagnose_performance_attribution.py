"""
Performance attribution (continuation item 3).

Diagnostic ONLY — production solver and the 215131 run are not modified.

Question: for the D27.3 workload (N=256, 200 steps), decompose the end-to-end
timeline into:
  1. Host launch overhead (Python/dispatch/API)
  2. Device execution time (CUDA events around kernel/stream)
  3. H2D transfer time (upload)
  4. D2H transfer time (download)
  5. Synchronization wait (host blocking around sync)
  6. End-to-end (host wall-clock for the step)
  7. Contention context (NVML/nvidia-smi samples)

Design:
- Use CUDA events to bracket device-side work (execution, upload, download).
- Use host monotonic clock for host-side timing around sync boundaries.
- Run R=10 repetitions per mode to capture variance.
- Same psi0, solver, config for all modes.
- Modes: A (transfer every step), B K=25, B K=200 (residency).
- Check numerical equivalence independently (final energy vs D273 tol).
- Record GPU identity, clocks, contention at start/end of each repetition.
- Missing/unresolvable timing → null.
"""
import json
import os
import sys
import subprocess
import time
from datetime import datetime, timezone

import numpy as np

import cupy as cp

sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
from quantumlab.core.grid import Grid1D
from quantumlab.core.wavefunction import WaveFunction1D
from quantumlab.potentials.oscillator import HarmonicOscillator
from quantumlab.solvers.split_operator import SplitOperatorSolver
from quantumlab.observables.expectation import total_energy_expectation

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
OUTDIR = os.path.join(BASE, "forward", "perf_attribution", "diagnostics")
os.makedirs(OUTDIR, exist_ok=True)

N, XMIN, XMAX, DT, STEPS = 256, -8.0, 8.0, 0.01, 200
D273 = 0.7499948325323975
TOL = 5.6843418860808015e-14
REPS = 10
K_VALUES = [25, 200]
dV = (XMAX - XMIN) / N

grid = Grid1D(N, XMIN, XMAX)
V = HarmonicOscillator(omega=1.0, m=1.0)
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
psi0.normalize()


def energy(wf):
    return float(total_energy_expectation(wf, V, hbar=1.0, m=1.0))


def get_gpu_context():
    """Capture GPU identity, clocks, temperature, utilization, processes."""
    ctx = {"timestamp": time.time()}
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,driver_version,clocks.sm,clocks.max.sm,temperature.gpu,utilization.gpu,memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5
        )
        if out.returncode == 0 and out.stdout.strip():
            row = out.stdout.strip().split(", ")
            ctx["nvidia_smi"] = {
                "name": row[0],
                "driver_version": row[1],
                "clocks_sm_mhz": int(row[2]),
                "clocks_max_sm_mhz": int(row[3]),
                "temperature_c": int(row[4]),
                "utilization_pct": int(row[5]),
                "memory_used_mib": int(row[6]),
                "memory_total_mib": int(row[7]),
            }
    except Exception as e:
        ctx["nvidia_smi_error"] = str(e)
    try:
        props = cp.cuda.runtime.getDeviceProperties(0)
        ctx["cupy_device"] = {
            "name": bytes(props["name"]).decode(),
            "multi_processor_count": int(props["multiProcessorCount"]),
            "total_global_mem": int(props["totalGlobalMem"]),
        }
    except Exception as e:
        ctx["cupy_device_error"] = str(e)
    return ctx


def run_A(solver, psi0, steps):
    """Transfer every step; return per-step timing dicts + final energy/norm."""
    psi = psi0
    step_records = []
    for _ in range(steps):
        # host wall-clock start
        h0 = time.monotonic()
        # device events for upload/advance/download
        ev_upload_start = cp.cuda.Event()
        ev_upload_end = cp.cuda.Event()
        ev_advance_start = cp.cuda.Event()
        ev_advance_end = cp.cuda.Event()
        ev_download_start = cp.cuda.Event()
        ev_download_end = cp.cuda.Event()

        # UPLOAD
        ev_upload_start.record()
        psi_dev = solver._upload(psi)
        ev_upload_end.record()

        # ADVANCE
        ev_advance_start.record()
        psi_dev = solver._advance(psi_dev)
        ev_advance_end.record()

        # DOWNLOAD
        ev_download_start.record()
        wf = solver._download(psi_dev)
        ev_download_end.record()

        # synchronize to get completion
        cp.cuda.Stream.null.synchronize()
        h1 = time.monotonic()

        # elapsed (host wall-clock for the step)
        step_records.append({
            "host_step_ms": (h1 - h0) * 1000.0,
            "upload_ms": cp.cuda.get_elapsed_time(ev_upload_start, ev_upload_end),
            "advance_ms": cp.cuda.get_elapsed_time(ev_advance_start, ev_advance_end),
            "download_ms": cp.cuda.get_elapsed_time(ev_download_start, ev_download_end),
        })
        psi = wf

    final_E = energy(psi)
    final_N = float(np.sum(np.abs(np.asarray(psi.psi)) ** 2) * dV)
    return step_records, final_E, final_N


def run_B(solver, psi0, steps, K):
    """Residency K; return per-step timing dicts (only recorded at checkpoint steps) + final energy/norm."""
    # initial upload
    ev_upload_start = cp.cuda.Event()
    ev_upload_end = cp.cuda.Event()
    ev_upload_start.record()
    psi_dev = solver._upload(psi0)
    ev_upload_end.record()
    cp.cuda.Stream.null.synchronize()
    initial_upload_ms = cp.cuda.get_elapsed_time(ev_upload_start, ev_upload_end)

    step_records = []
    for i in range(1, steps + 1):
        h0 = time.monotonic()
        ev_advance_start = cp.cuda.Event()
        ev_advance_end = cp.cuda.Event()
        ev_advance_start.record()
        psi_dev = solver._advance(psi_dev)
        ev_advance_end.record()

        do_download = (i % K == 0) or (i == steps)
        if do_download:
            ev_download_start = cp.cuda.Event()
            ev_download_end = cp.cuda.Event()
            ev_download_start.record()
            wf = solver._download(psi_dev)
            ev_download_end.record()
            cp.cuda.Stream.null.synchronize()
            h1 = time.monotonic()
            step_records.append({
                "step": i,
                "host_step_ms": (h1 - h0) * 1000.0,
                "advance_ms": cp.cuda.get_elapsed_time(ev_advance_start, ev_advance_end),
                "download_ms": cp.cuda.get_elapsed_time(ev_download_start, ev_download_end),
                "is_checkpoint": True,
            })
        else:
            # advance only, no download — still measure advance on device, host returns immediately after launch
            cp.cuda.Stream.null.synchronize()
            h1 = time.monotonic()
            step_records.append({
                "step": i,
                "host_step_ms": (h1 - h0) * 1000.0,
                "advance_ms": cp.cuda.get_elapsed_time(ev_advance_start, ev_advance_end),
                "download_ms": None,
                "is_checkpoint": False,
            })

    final_E = energy(wf)
    final_N = float(np.sum(np.abs(np.asarray(wf.psi)) ** 2) * dV)
    return step_records, final_E, final_N, initial_upload_ms


out = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "environment": {"cupy": cp.__version__, "device": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode()},
    "config": {"N": N, "dt": DT, "steps": STEPS, "reps": REPS, "K_values": K_VALUES, "D273": D273, "tol": TOL},
    "note": "diagnostic only; production solver untouched. Performance attribution: host/device/transfer/sync decomposition.",
}

# sanity: 200-step final energy matches D273
solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)
sanity_A = run_A(solver, psi0, STEPS)
out["sanity"] = {
    "final_energy": sanity_A[1],
    "delta_vs_D273": abs(sanity_A[1] - D273),
    "matches_D273": abs(sanity_A[1] - D273) <= TOL,
    "final_norm": sanity_A[2],
}

# main experiment
modes = ["A_transfer_every_step"] + [f"B_residency_K{K}" for K in K_VALUES]
for mode in modes:
    mode_key = mode
    is_B = mode.startswith("B")
    K = int(mode.split("_K")[-1]) if is_B else None

    reps_data = []
    for rep in range(REPS):
        rep_start_ctx = get_gpu_context()
        t0 = time.monotonic()

        solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)
        if is_B:
            step_records, final_E, final_N, init_upload_ms = run_B(solver, psi0, STEPS, K)
        else:
            step_records, final_E, final_N = run_A(solver, psi0, STEPS)
            init_upload_ms = None

        t1 = time.monotonic()
        rep_end_ctx = get_gpu_context()

        reps_data.append({
            "rep": rep,
            "duration_s": t1 - t0,
            "final_energy": final_E,
            "final_norm": final_N,
            "energy_matches_D273": abs(final_E - D273) <= TOL,
            "energy_delta_vs_D273": abs(final_E - D273),
            "gpu_context_start": rep_start_ctx,
            "gpu_context_end": rep_end_ctx,
            "step_records": step_records,
            "initial_upload_ms": init_upload_ms,
        })

    out[mode_key] = reps_data

# summary statistics
def agg(vals):
    arr = [v for v in vals if v is not None]
    if not arr:
        return {"count": 0, "mean": None, "median": None, "stdev": None, "min": None, "max": None}
    arr = np.array(arr)
    return {
        "count": len(arr),
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "stdev": float(np.std(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }

out["summary"] = {}
for mode in modes:
    if mode not in out:
        continue
    all_advance = []
    all_upload = []
    all_download = []
    all_host = []
    energy_matches = 0
    for rep in out[mode]:
        energy_matches += 1 if rep["energy_matches_D273"] else 0
        for sr in rep["step_records"]:
            all_host.append(sr["host_step_ms"])
            if sr.get("advance_ms") is not None:
                all_advance.append(sr["advance_ms"])
            if sr.get("download_ms") is not None:
                all_download.append(sr["download_ms"])
        if rep.get("initial_upload_ms") is not None:
            all_upload.append(rep["initial_upload_ms"])

    out["summary"][mode] = {
        "energy_matches_D273": f"{energy_matches}/{REPS}",
        "host_step_ms": agg(all_host),
        "advance_ms": agg(all_advance),
        "download_ms": agg(all_download),
        "initial_upload_ms": agg(all_upload),
    }

outpath = os.path.join(OUTDIR, "performance_attribution_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")

# console summary
print("=" * 84)
print("Performance attribution (diagnostic only; production untouched)")
print("=" * 84)
print(f"sanity A(200): final_E={out['sanity']['final_energy']!r} delta={out['sanity']['delta_vs_D273']:.3e} matches={out['sanity']['matches_D273']}")
print()
for mode in modes:
    if mode not in out["summary"]:
        continue
    s = out["summary"][mode]
    print(f"{mode} (R={REPS}): energy_matches={s['energy_matches_D273']}")
    for key, label in [("host_step_ms", "host_step"), ("advance_ms", "advance"),
                        ("download_ms", "download"), ("initial_upload_ms", "init_upload")]:
        a = s[key]
        if a["count"]:
            print(f"  {label}: mean={a['mean']:.4f} median={a['median']:.4f} stdev={a['stdev']:.4f} "
                  f"min={a['min']:.4f} max={a['max']:.4f} (n={a['count']})")
        else:
            print(f"  {label}: no data")
    print()
print(f"saved: {outpath}")