"""
Checkpoint-cadence diagnostic v3 — trimmed statistics (R=7, interleaved, drift/contention-resistant).

Diagnostic ONLY — production solver and the 215131 run are not modified.

v1/v2 correctness: every cadence checkpoint == A exactly (0.0), finals == D273.
v2 timing was contaminated by GPU contention (rs2client.exe): kernel varied
87-244 ms across runs, per-trial max outliers to 1402 ms, paired overhead
negative for sparse cadences (physically impossible -> contention, not physics).

v3: more trials (R=7), trimmed means (drop 2 tails each) per cadence and per
kernel, overhead = trimmed(cadence) - trimmed(kernel), plus a linear fit of
overhead vs download count. If overhead scales with downloads and the slope
matches the measured download cost, that is a clean cadence-cost basis.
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
R = 7
TRIM = 2
D273 = 0.7499948325323975
TOL = 5.6843418860808015e-14

grid = Grid1D(N, XMIN, XMAX)
V = HarmonicOscillator(omega=1.0, m=1.0)
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
psi0.normalize()

solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)


def ms(x):
    return float(x) * 1000.0


def trim_mean(x, trim=TRIM):
    y = sorted(float(v) for v in x)
    n = len(y)
    if n - 2 * trim < 1:
        return float(np.mean(y))
    return float(np.mean(y[trim:n - trim]))


out = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "environment": {
        "cupy": cp.__version__,
        "device": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode(),
        "solver_backend": solver.backend,
        "xp_is_cupy": solver.xp is cp,
    },
    "config": {"N": N, "dt": DT, "steps": STEPS, "cadence": CADENCE, "trials": R, "trim": TRIM, "warmup": WARMUP},
    "note": "diagnostic only; production solver untouched. Trimmed means over interleaved trials.",
}

# warmup
for _ in range(WARMUP):
    solver.step(psi0)
psi = solver._upload(psi0)
for _ in range(WARMUP):
    psi = solver._advance(psi)
cp.cuda.Stream.null.synchronize()

# per-transfer costs
res = solver._upload(psi0)
cp.cuda.Stream.null.synchronize()


def bench(fn, reps=30):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return float(np.mean(ts))


out["transfers"] = {
    "upload_ms": round(ms(bench(lambda: (solver._upload(psi0), cp.cuda.Stream.null.synchronize()))), 4),
    "download_ms": round(ms(bench(lambda: (solver._download(res), cp.cuda.Stream.null.synchronize()))), 4),
}

# interleaved trials: kernel + all cadences per trial
kernel_trials = []
totals = {K: [] for K in CADENCE}
for _ in range(R):
    psi_dev = solver._upload(psi0)
    cp.cuda.Stream.null.synchronize()
    t0 = time.perf_counter()
    for _ in range(STEPS):
        psi_dev = solver._advance(psi_dev)
    t1 = time.perf_counter()
    kernel_trials.append(ms(t1 - t0))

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
kernel_trim = trim_mean(kernel_trials)
out["kernel_trimmed_ms"] = round(kernel_trim, 3)

timing = {}
for K in CADENCE:
    n_dl = len([i for i in range(1, STEPS + 1) if i % K == 0 or i == STEPS])
    total_trim = trim_mean(totals[K])
    timing[str(K)] = {
        "n_downloads": n_dl,
        "trimmed_total_ms": round(total_trim, 3),
        "median_total_ms": round(float(np.median(totals[K])), 3),
        "min_total_ms": round(min(totals[K]), 3),
        "trimmed_paired_overhead_vs_kernel_ms": round(total_trim - kernel_trim, 3),
        "per_step_ms": round(total_trim / STEPS, 4),
    }
out["timing"] = timing

# fit overhead vs download count
ks = sorted(CADENCE, key=lambda k: len([i for i in range(1, STEPS + 1) if i % k == 0 or i == STEPS]))
xs = np.array([len([i for i in range(1, STEPS + 1) if i % k == 0 or i == STEPS]) for k in ks], dtype=float)
ys = np.array([timing[str(k)]["trimmed_paired_overhead_vs_kernel_ms"] for k in ks], dtype=float)
if xs.std() > 0:
    slope, intercept = np.polyfit(xs, ys, 1)
    pred = slope * xs + intercept
    ss_res = float(np.sum((ys - pred) ** 2))
    ss_tot = float(np.sum((ys - np.mean(ys)) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else None
else:
    slope = intercept = r2 = None
out["fit_overhead_vs_downloads"] = {
    "slope_ms_per_download": round(float(slope), 4) if slope is not None else None,
    "intercept_ms": round(float(intercept), 3) if intercept is not None else None,
    "r_squared": round(r2, 4) if r2 is not None else None,
    "download_measurement_ms": out["transfers"]["download_ms"],
}

out["summary"] = {
    "correctness_from_v1_v2": "all checkpoints == A exactly (0.0); finals == D273 within tol",
    "kernel_trimmed_ms": round(kernel_trim, 3),
    "overhead_scales_with_downloads": bool(slope is not None and slope > 0),
    "note": "trimmed means reduce contention outliers; slope vs download count is the cadence-cost basis",
}

outpath = os.path.join(OUTDIR, "checkpoint_cadence_trimmed_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")

print("=" * 92)
print("Checkpoint-cadence diagnostic v3 — trimmed statistics (R=7)")
print("=" * 92)
print(f"kernel trimmed = {out['kernel_trimmed_ms']:.3f} ms | upload={out['transfers']['upload_ms']:.4f} ms | download={out['transfers']['download_ms']:.4f} ms")
print()
print(f"{'K':>4} {'downloads':>10} {'trim_total':>12} {'median':>10} {'min':>10} {'trim_ovh_vs_kernel':>22} {'per_step_ms':>13}")
for K in CADENCE:
    t = timing[str(K)]
    print(f"{K:>4} {t['n_downloads']:>10} {t['trimmed_total_ms']:>12.3f} {t['median_total_ms']:>10.3f} "
          f"{t['min_total_ms']:>10.3f} {t['trimmed_paired_overhead_vs_kernel_ms']:>22.3f} {t['per_step_ms']:>13.4f}")
print()
fit = out["fit_overhead_vs_downloads"]
print(f"fit overhead vs downloads: slope={fit['slope_ms_per_download']} ms/dl, intercept={fit['intercept_ms']} ms, R2={fit['r_squared']} (download measurement={fit['download_measurement_ms']} ms)")
print(f"overhead scales with downloads: {out['summary']['overhead_scales_with_downloads']}")
print(f"\nsaved: {outpath}")