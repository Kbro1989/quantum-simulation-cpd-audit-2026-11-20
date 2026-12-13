"""
Checkpoint-cadence diagnostic — clean timing pass (v2).

Diagnostic ONLY — production solver and the 215131 run are not modified.

v1 established correctness (every checkpoint == A exactly, 0.0) but its timing
curve was noisy/non-monotonic under GPU contention (rs2client.exe). This pass
fixes the timing method:
  - correctness: one pass, every cadence's checkpoints vs the A_energy reference (expect 0.0)
  - timing: INTERLEAVED paired trials. In each of R trials, measure kernel
    (200 advances, transfers outside timer) and every cadence back-to-back under
    the same instantaneous GPU state, then pair each cadence total with the
    same-trial kernel. Report medians and paired (drift-cancelling) overhead.

Config: pinned D27.3, N=256, 200 steps, same psi0. Diagnostic only.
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
R = 5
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


def median(x):
    return float(np.median(x))


out = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "environment": {
        "cupy": cp.__version__,
        "device": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode(),
        "solver_backend": solver.backend,
        "xp_is_cupy": solver.xp is cp,
    },
    "config": {"N": N, "dt": DT, "steps": STEPS, "cadence": CADENCE, "trials": R, "warmup": WARMUP},
    "note": "diagnostic only; production solver untouched. Timing = interleaved paired medians (drift-cancelling).",
}

# warmup
for _ in range(WARMUP):
    solver.step(psi0)
psi = solver._upload(psi0)
for _ in range(WARMUP):
    psi = solver._advance(psi)
cp.cuda.Stream.null.synchronize()

# ---------- correctness (single pass) ----------
psi_wf = psi0
E_A = []
for _ in range(STEPS):
    psi_wf = solver.step(psi_wf)
    E_A.append(energy(psi_wf))

correctness = {}
for K in CADENCE:
    psi_dev = solver._upload(psi0)
    cp.cuda.Stream.null.synchronize()
    energies = {}
    for i in range(1, STEPS + 1):
        psi_dev = solver._advance(psi_dev)
        if i % K == 0 or i == STEPS:
            energies[i] = energy(solver._download(psi_dev))
    deltas = [abs(energies[s] - E_A[s - 1]) for s in energies]
    correctness[str(K)] = {
        "n_checkpoints": len(energies),
        "max_delta_vs_A": max(deltas) if deltas else None,
        "final_energy": energies[STEPS],
        "final_delta_vs_D273": abs(energies[STEPS] - D273),
    }
out["correctness"] = correctness
out["correctness_all_checkpoints_match_A"] = all(
    v["max_delta_vs_A"] == 0.0 for v in correctness.values()
)
out["correctness_all_finals_match_D273"] = all(
    v["final_delta_vs_D273"] <= TOL for v in correctness.values()
)

# ---------- per-transfer costs (single, with sync) ----------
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


def bench(fn, reps=20):
    return float(np.mean([ (lambda t0: (fn(), time.perf_counter() - t0)[1])(time.perf_counter()) for _ in range(reps)]))


out["transfers"] = {"upload_ms": round(ms(bench(do_upload)), 4), "download_ms": round(ms(bench(do_download)), 4)}

# ---------- timing: interleaved paired trials ----------
kernel_trials = []
totals = {K: [] for K in CADENCE}

for _ in range(R):
    # kernel
    psi_dev = solver._upload(psi0)
    cp.cuda.Stream.null.synchronize()
    t0 = time.perf_counter()
    for _ in range(STEPS):
        psi_dev = solver._advance(psi_dev)
    t1 = time.perf_counter()
    kernel_trials.append(ms(t1 - t0))

    # cadences, same trial / same state window
    for K in CADENCE:
        psi_dev = solver._upload(psi0)
        cp.cuda.Stream.null.synchronize()
        t0 = time.perf_counter()
        for i in range(1, STEPS + 1):
            psi_dev = solver._advance(psi_dev)
            if i % K == 0 or i == STEPS:
                solver._download(psi_dev)
        t1 = time.perf_counter()
        totals[K].append(ms(t1 - t0))

out["kernel_trials_ms"] = [round(x, 3) for x in kernel_trials]
out["kernel_median_ms"] = round(median(kernel_trials), 3)

timing = {}
for K in CADENCE:
    paired = [totals[K][t] - kernel_trials[t] for t in range(R)]
    timing[str(K)] = {
        "n_downloads": len(range(K, STEPS + 1, K)) + (0 if STEPS % K == 0 else 0),
        "median_total_ms": round(median(totals[K]), 3),
        "min_total_ms": round(min(totals[K]), 3),
        "max_total_ms": round(max(totals[K]), 3),
        "median_paired_overhead_vs_kernel_ms": round(median(paired), 3),
        "per_step_ms": round(median(totals[K]) / STEPS, 4),
    }
    # fix n_downloads precisely (200 forced final)
    timing[str(K)]["n_downloads"] = len([i for i in range(1, STEPS + 1) if i % K == 0 or i == STEPS])

out["timing"] = timing

# ---------- summary ----------
downloads = {K: timing[str(K)]["n_downloads"] for K in CADENCE}
overheads = {K: timing[str(K)]["median_paired_overhead_vs_kernel_ms"] for K in CADENCE}
# expect overhead non-decreasing with downloads (more checkpoints => more download cost)
ks_by_downloads = [K for K in sorted(CADENCE, key=lambda k: downloads[k])]
mono = all(overheads[ks_by_downloads[i]] <= overheads[ks_by_downloads[i + 1]] + 1e-6 for i in range(len(ks_by_downloads) - 1))
out["summary"] = {
    "correctness_all_checkpoints_match_A": out["correctness_all_checkpoints_match_A"],
    "correctness_all_finals_match_D273": out["correctness_all_finals_match_D273"],
    "kernel_median_ms": out["kernel_median_ms"],
    "overhead_increases_with_download_count": bool(mono),
    "note": "correctness is cadence-independent; timing uses paired medians to cancel drift/contention",
}

outpath = os.path.join(OUTDIR, "checkpoint_cadence_timed_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")

print("=" * 84)
print("Checkpoint-cadence diagnostic v2 — clean timing (interleaved paired medians)")
print("=" * 84)
print(f"correctness: all checkpoints match A exactly = {out['correctness_all_checkpoints_match_A']}; "
      f"all finals match D273 = {out['correctness_all_finals_match_D273']}")
print(f"kernel median = {out['kernel_median_ms']:.3f} ms | upload={out['transfers']['upload_ms']:.4f} ms | download={out['transfers']['download_ms']:.4f} ms")
print()
print(f"{'K':>4} {'downloads':>10} {'med_total_ms':>14} {'min':>10} {'max':>10} {'paired_ovh_vs_kernel':>22} {'per_step_ms':>13}")
for K in CADENCE:
    t = timing[str(K)]
    print(f"{K:>4} {t['n_downloads']:>10} {t['median_total_ms']:>14.3f} {t['min_total_ms']:>10.3f} "
          f"{t['max_total_ms']:>10.3f} {t['median_paired_overhead_vs_kernel_ms']:>22.3f} {t['per_step_ms']:>13.4f}")
print()
print(f"overhead increases with download count: {out['summary']['overhead_increases_with_download_count']}")
print(f"\nsaved: {outpath}")