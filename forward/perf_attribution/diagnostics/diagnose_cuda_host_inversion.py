"""
Diagnose the CUDA-event > host wall-clock inversion (C5d).

Tests the user's hypotheses directly, with real measurement:
  H1 "competing applications of measurement of time"
     -> measure host wall-clock and CUDA-event on the SAME steps, in the SAME
        loop, per step (not two separate loops whose averages are compared).
  H2 "cpu fallback routing"
     -> confirm the cupy backend stays on device (no silent numpy/scipy
        substitution); get_backend('cupy') raises rather than falling back.
  H3 "competing GPU work / other processes on the device"
     -> enumerate nvidia-smi compute apps during the loop.

Also decomposes full step into compute-only vs transfer-only, and probes
whether solver.step() blocks (to_host) or returns asynchronously.

Run: python3 diagnose_cuda_host_inversion.py
"""
import json
import os
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
import cupy as cp
from quantumlab.core.grid import Grid1D
from quantumlab.core.wavefunction import WaveFunction1D
from quantumlab.potentials.oscillator import HarmonicOscillator
from quantumlab.solvers.split_operator import SplitOperatorSolver
from quantumlab.observables.expectation import total_energy_expectation

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
OUTDIR = os.path.join(BASE, "forward", "perf_attribution", "diagnostics")
os.makedirs(OUTDIR, exist_ok=True)

N, XMIN, XMAX = 256, -8.0, 8.0
DT, STEPS, WARMUP = 0.01, 200, 10
D273_ENERGY = 0.7499948325323975

grid = Grid1D(N, XMIN, XMAX)
V = HarmonicOscillator(omega=1.0, m=1.0)
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
psi0.normalize()

solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)

out = {
    "timestamp_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    "environment": {
        "cupy_version": cp.__version__,
        "cuda_devices": cp.cuda.runtime.getDeviceCount(),
        "device_name": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode(),
        "solver_backend": solver.backend,
        "array_backend_name": solver.array_backend.name,
        "xp_is_cupy": solver.xp is cp,
    },
    "notes": [
        "SplitOperatorSolver.step() = _download(_advance(_upload(wf))) per the source, "
        "so every step() does host->device upload, device compute, device->host download.",
        "get_backend('cupy') raises (does not silently fall back to numpy) if CuPy/device unavailable.",
    ],
}

# --- confirm device residency through the actual step internals ---
psi_dev = solver._upload(psi0)
out["device_residency"] = {
    "after_upload_type": type(psi_dev).__module__,
    "after_upload_is_cupy": isinstance(psi_dev, cp.ndarray),
}
adv = solver._advance(psi_dev)
out["device_residency"]["after_advance_is_cupy"] = isinstance(adv, cp.ndarray)
cp.cuda.Stream.null.synchronize()


def ms(x):
    return float(x) * 1000.0


def bench_full(steps, warmup=WARMUP):
    psi_wf = psi0
    for _ in range(warmup):
        psi_wf = solver.step(psi_wf)
    cp.cuda.Stream.null.synchronize()
    hosts, cudas = [], []
    inversions = 0
    for _ in range(steps):
        s, e = cp.cuda.Event(), cp.cuda.Event()
        t0 = time.perf_counter()
        s.record()
        psi_wf = solver.step(psi_wf)
        e.record()
        e.synchronize()
        t1 = time.perf_counter()
        h = t1 - t0
        c = cp.cuda.get_elapsed_time(s, e) / 1000.0
        hosts.append(h)
        cudas.append(c)
        if c > h:
            inversions += 1
    return hosts, cudas, inversions


def bench_compute(steps, warmup=WARMUP):
    psi = solver._upload(psi0)
    for _ in range(warmup):
        psi = solver._advance(psi)
    cp.cuda.Stream.null.synchronize()
    hosts, cudas = [], []
    inversions = 0
    for _ in range(steps):
        s, e = cp.cuda.Event(), cp.cuda.Event()
        t0 = time.perf_counter()
        s.record()
        psi = solver._advance(psi)
        e.record()
        e.synchronize()
        t1 = time.perf_counter()
        h = t1 - t0
        c = cp.cuda.get_elapsed_time(s, e) / 1000.0
        hosts.append(h)
        cudas.append(c)
        if c > h:
            inversions += 1
    return hosts, cudas, inversions


def bench_transfer(steps, warmup=WARMUP):
    psi_wf = psi0
    for _ in range(warmup):
        psi_wf = solver.step(psi_wf)
    cp.cuda.Stream.null.synchronize()
    ts = []
    for _ in range(steps):
        t0 = time.perf_counter()
        dev = solver._upload(psi_wf)
        dev = solver._advance(dev)
        back = solver._download(dev)
        ts.append(time.perf_counter() - t0)
        psi_wf = back
    return ts


def blocking_probe():
    """If solver.step() already blocks (to_host sync), an extra trailing
    Stream.null.synchronize() adds ~0. If async, it adds the residual wait."""
    psi_wf = psi0
    for _ in range(WARMUP):
        psi_wf = solver.step(psi_wf)
    cp.cuda.Stream.null.synchronize()
    with_sync = []
    without_sync = []
    for _ in range(STEPS):
        t0 = time.perf_counter()
        psi_wf = solver.step(psi_wf)
        t1 = time.perf_counter()
        without_sync.append(t1 - t0)
        cp.cuda.Stream.null.synchronize()
        t2 = time.perf_counter()
        with_sync.append(t2 - t0)
    return without_sync, with_sync


def gpu_compute_apps():
    r = subprocess.run(
        ["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"],
        capture_output=True, text=True,
    )
    return [ln for ln in r.stdout.strip().splitlines() if ln.strip()] or ["(no other compute apps reported)"]


# [A] full solver.step(), host+cuda on the SAME steps in the SAME loop
h, c, inv_a = bench_full(STEPS)
out["A_full_step_same_loop"] = {
    "n": STEPS,
    "host_mean_ms": round(ms(np.mean(h)), 4),
    "host_median_ms": round(ms(np.median(h)), 4),
    "cuda_mean_ms": round(ms(np.mean(c)), 4),
    "cuda_median_ms": round(ms(np.median(c)), 4),
    "host_minus_cuda_mean_ms": round(ms(np.mean(np.array(h) - np.array(c))), 4),
    "inversion_count": inv_a,
    "inversion_pct": round(100.0 * inv_a / STEPS, 1),
}

# [B] compute-only _advance (device-resident, no transfer)
hc, cc, inv_b = bench_compute(STEPS)
out["B_compute_only"] = {
    "n": STEPS,
    "host_mean_ms": round(ms(np.mean(hc)), 4),
    "cuda_mean_ms": round(ms(np.mean(cc)), 4),
    "host_minus_cuda_mean_ms": round(ms(np.mean(np.array(hc) - np.array(cc))), 4),
    "inversion_count": inv_b,
}

# [C] transfer-only (upload+advance+download) host timing
tt = bench_transfer(STEPS)
out["C_transfer_inclusive_host_ms"] = {
    "n": STEPS,
    "mean_ms": round(ms(np.mean(tt)), 4),
}

# [D] competing GPU compute apps
out["D_gpu_compute_apps"] = gpu_compute_apps()

# [E] numpy CPU baseline in the same process (for contrast, not a fallback claim)
cpu_solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="numpy")
cpu_solver.evolve(psi0, WARMUP)
t0 = time.perf_counter()
cpu_solver.evolve(psi0, STEPS)
cpu_total = time.perf_counter() - t0
out["E_numpy_cpu_baseline"] = {"n": STEPS, "total_ms": round(ms(cpu_total), 2), "per_step_ms": round(ms(cpu_total / STEPS), 4)}

# [F] blocking probe: does step() already block?
wo, wi = blocking_probe()
out["F_blocking_probe"] = {
    "step_without_extra_sync_mean_ms": round(ms(np.mean(wo)), 4),
    "step_with_extra_sync_mean_ms": round(ms(np.mean(wi)), 4),
    "extra_sync_cost_mean_ms": round(ms(np.mean(np.array(wi) - np.array(wo))), 4),
    "interpretation": "step() blocks if extra_sync_cost ~ 0; async if large",
}

# final energy sanity: fresh 200-step evolution (matches D27.3 pinned config)
check_solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)
final_wf = check_solver.evolve(psi0, STEPS)
out["final_energy"] = float(total_energy_expectation(final_wf, V, hbar=1.0, m=1.0))
out["final_energy_d273_delta"] = abs(out["final_energy"] - D273_ENERGY)

outpath = os.path.join(OUTDIR, "cuda_host_inversion_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")

print("=" * 74)
print("CUDA-event vs host wall-clock diagnostic")
print("=" * 74)
print(f"backend={out['environment']['solver_backend']} xp_is_cupy={out['environment']['xp_is_cupy']} "
      f"device={out['environment']['device_name']}")
print(f"device residency: upload={out['device_residency']['after_upload_is_cupy']} "
      f"advance={out['device_residency']['after_advance_is_cupy']}")
print()
a = out["A_full_step_same_loop"]
print(f"[A] full solver.step(), SAME loop per-step (n={a['n']}):")
print(f"    host mean={a['host_mean_ms']:.4f} ms | cuda mean={a['cuda_mean_ms']:.4f} ms | "
      f"host-cuda={a['host_minus_cuda_mean_ms']:.4f} ms")
print(f"    inversions (cuda>host): {a['inversion_count']}/{a['n']} ({a['inversion_pct']}%)")
b = out["B_compute_only"]
print(f"[B] compute-only _advance (no transfer): host={b['host_mean_ms']:.4f} | "
      f"cuda={b['cuda_mean_ms']:.4f} | inversions={b['inversion_count']}/{b['n']}")
c = out["C_transfer_inclusive_host_ms"]
print(f"[C] transfer-inclusive step host mean={c['mean_ms']:.4f} ms")
print(f"[D] GPU compute apps: {out['D_gpu_compute_apps'][:1]}")
e = out["E_numpy_cpu_baseline"]
print(f"[E] numpy CPU baseline: {e['per_step_ms']:.4f} ms/step (contrast only)")
f = out["F_blocking_probe"]
print(f"[F] blocking probe: step w/o extra sync={f['step_without_extra_sync_mean_ms']:.4f} ms, "
      f"with extra sync={f['step_with_extra_sync_mean_ms']:.4f} ms, "
      f"extra cost={f['extra_sync_cost_mean_ms']:.4f} ms -> {f['interpretation']}")
print(f"final energy={out['final_energy']!r} (D27.3={D273_ENERGY!r})")
print(f"\nsaved: {outpath}")