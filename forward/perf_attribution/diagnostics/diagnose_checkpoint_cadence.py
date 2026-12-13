"""
Checkpoint-cadence diagnostic (extends the A/B/C transfer evidence).

Diagnostic ONLY — production solver and the 215131 run are not modified.

Purpose: give an empirical basis for selecting observability/checkpoint frequency,
and decompose the cost floor into kernel / upload / download / observability,
so the earlier "0.436 ms/step" is labeled precisely (it was the timed 200-advance
device-compute region with its single upload/download outside the timer).

Config: pinned D27.3 (N=256, [-8,8], HarmonicOscillator(1,1), gaussian(0,0.5,1),
dt=0.01, 200 steps, hbar=1, m=1, periodic), same psi0.

Measurements (all real, one session, same GPU contention):
  - A_time : production step() every step, timed (no extra energy work)
  - A_energy: production step() every step, energy recorded EVERY step (correctness reference)
  - kernel : residency, 200 device advances timed; single upload before / download after (outside timer)
  - per-transfer: single upload time, single download time (with sync)
  - cadence K in {1,5,10,25,50,100,200}: residency, upload once, 200 advances,
    download + record energy every K steps (and at 200). Timed includes downloads.
    Every checkpoint compared to the A_energy reference (expect 0.0 delta).

Correctness must hold at every checkpoint for every K; time is what cadence changes.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone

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
CADENCE = [1, 5, 10, 25, 50, 100, 200]
D273 = 0.7499948325323975
TOL = 5.6843418860808015e-14

grid = Grid1D(N, XMIN, XMAX)
V = HarmonicOscillator(omega=1.0, m=1.0)
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
psi0.normalize()

solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)


def energy(wf):
    return float(total_energy_expectation(wf, V, hbar=1.0, m=1.0))


def ms(x):
    return float(x) * 1000.0


def bench(fn, reps=20):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        t1 = time.perf_counter()
        ts.append(t1 - t0)
    return float(np.mean(ts))


out = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "environment": {
        "cupy": cp.__version__,
        "device": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode(),
        "solver_backend": solver.backend,
        "xp_is_cupy": solver.xp is cp,
    },
    "config": {"N": N, "dt": DT, "steps": STEPS, "cadence": CADENCE, "warmup": WARMUP},
    "note": "diagnostic only; production solver untouched. kernel timed window excludes its single upload/download.",
}

# warmup
for _ in range(WARMUP):
    solver.step(psi0)
psi = solver._upload(psi0)
for _ in range(WARMUP):
    psi = solver._advance(psi)
cp.cuda.Stream.null.synchronize()

# ---- per-transfer costs (with sync) ----
res = solver._upload(psi0)
cp.cuda.Stream.null.synchronize()


def do_upload():
    d = solver._upload(psi0)
    cp.cuda.Stream.null.synchronize()
    return d


def do_download():
    h = solver._download(res)
    cp.cuda.Stream.null.synchronize()
    return h


out["transfers"] = {
    "upload_ms": round(ms(bench(do_upload)), 4),
    "download_ms": round(ms(bench(do_download)), 4),
}

# ---- kernel-only: 200 advances timed, single upload/download outside timer ----
psi_dev = solver._upload(psi0)
cp.cuda.Stream.null.synchronize()
t0 = time.perf_counter()
for _ in range(STEPS):
    psi_dev = solver._advance(psi_dev)
t1 = time.perf_counter()
kernel_ms = ms(t1 - t0)
out["kernel"] = {
    "total_ms": round(kernel_ms, 4),
    "per_step_ms": round(kernel_ms / STEPS, 4),
    "final_energy": energy(solver._download(psi_dev)),
    "note": "200 device-resident advances timed; single upload before / download after outside timer",
}

# ---- A_time: production step() every step, timed ----
psi_wf = psi0
t0 = time.perf_counter()
for _ in range(STEPS):
    psi_wf = solver.step(psi_wf)
t1 = time.perf_counter()
out["reference_A_time"] = {
    "total_ms": round(ms(t1 - t0), 4),
    "per_step_ms": round(ms(t1 - t0) / STEPS, 4),
    "final_energy": energy(psi_wf),
    "note": "production-equivalent transfer-every-step, timed, no extra energy work",
}

# ---- A_energy: production step() every step, energy recorded EVERY step (reference) ----
psi_wf = psi0
E_A = []
for _ in range(STEPS):
    psi_wf = solver.step(psi_wf)
    E_A.append(energy(psi_wf))
out["reference_A_energy"] = {
    "final_energy": E_A[-1],
    "note": "energy after every step; correctness reference for cadence checkpoints",
}

# ---- cadence runs (residency) ----
cadences = {}
for K in CADENCE:
    psi_dev = solver._upload(psi0)
    cp.cuda.Stream.null.synchronize()
    energies = {}
    t0 = time.perf_counter()
    for i in range(1, STEPS + 1):
        psi_dev = solver._advance(psi_dev)
        if i % K == 0 or i == STEPS:
            energies[i] = energy(solver._download(psi_dev))
    t1 = time.perf_counter()
    total_ms = ms(t1 - t0)
    deltas = [abs(energies[s] - E_A[s - 1]) for s in energies]
    cadences[str(K)] = {
        "total_ms": round(total_ms, 4),
        "per_step_ms": round(total_ms / STEPS, 4),
        "n_downloads": len(energies),
        "final_energy": energies[STEPS],
        "max_delta_vs_A_at_checkpoints": max(deltas) if deltas else None,
        "overhead_vs_kernel_ms": round(total_ms - kernel_ms, 4),
        "implied_cost_per_download_ms": (
            round((total_ms - kernel_ms) / len(energies), 4) if energies else None
        ),
        "checkpoints": energies,
    }
out["cadences"] = cadences

# ---- summary ----
all_zero = all(
    c["max_delta_vs_A_at_checkpoints"] is not None and c["max_delta_vs_A_at_checkpoints"] == 0.0
    for c in cadences.values()
)
finals_ok = all(abs(c["final_energy"] - D273) <= TOL for c in cadences.values()) and abs(E_A[-1] - D273) <= TOL
out["summary"] = {
    "all_checkpoints_match_A_exactly": bool(all_zero),
    "all_final_match_D273_within_tol": bool(finals_ok),
    "kernel_per_step_ms": round(kernel_ms / STEPS, 4),
    "A_time_per_step_ms": round(ms(t1 - t0) / STEPS, 4) if False else out["reference_A_time"]["per_step_ms"],
    "note": "cadence changes observability frequency, not the computed trajectory; all checkpoints should equal A exactly",
}

outpath = os.path.join(OUTDIR, "checkpoint_cadence_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")

print("=" * 78)
print("Checkpoint-cadence diagnostic (diagnostic only; production untouched)")
print("=" * 78)
print(f"kernel (200 advances, transfers outside timer): {out['kernel']['per_step_ms']:.4f} ms/step "
      f"({out['kernel']['total_ms']:.2f} ms total), final_E={out['kernel']['final_energy']!r}")
print(f"transfers: upload={out['transfers']['upload_ms']:.4f} ms  download={out['transfers']['download_ms']:.4f} ms")
print(f"A (transfer every step, timed): {out['reference_A_time']['per_step_ms']:.4f} ms/step "
      f"({out['reference_A_time']['total_ms']:.2f} ms), final_E={out['reference_A_time']['final_energy']!r}")
print()
print(f"{'K':>4} {'downloads':>10} {'total_ms':>11} {'per_step_ms':>13} {'ovh_vs_kernel':>15} {'cost/download':>15} {'max_dE_vs_A':>12}")
for K in CADENCE:
    c = cadences[str(K)]
    md = c["max_delta_vs_A_at_checkpoints"]
    print(f"{K:>4} {c['n_downloads']:>10} {c['total_ms']:>11.3f} {c['per_step_ms']:>13.4f} "
          f"{c['overhead_vs_kernel_ms']:>15.3f} {str(c['implied_cost_per_download_ms']):>15} {str(md):>12}")
print()
print(f"all checkpoints match A exactly: {out['summary']['all_checkpoints_match_A_exactly']}")
print(f"all finals match D273 within tol: {out['summary']['all_final_match_D273_within_tol']}")
print(f"\nsaved: {outpath}")