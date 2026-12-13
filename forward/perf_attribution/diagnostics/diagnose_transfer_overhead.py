"""
Isolate transfer cost: transfer-every-step vs on-device residency at checkpoints.

Diagnostic ONLY — the production solver and the 215131 run are not modified.

All modes use the pinned D27.3 config (N=256, [-8,8], HarmonicOscillator(1,1),
gaussian(0,0.5,1), dt=0.01, 200 steps, hbar=1, m=1, periodic) and the same psi0.

  A transfer_every_step : production-equivalent — upload + advance + download each
                          step via solver.step() (host <-> device every step).
  B resident_checkpoint : upload once, 200 device-resident advances, download at
                          observation checkpoints every 25 steps only.
  C resident_no_transfer: upload once, 200 device-resident advances, single
                          download at the end (pure compute + 1 transfer each way).

Reports total time, per-step, final energy, checkpoint energies, agreement
between implementations, and the implied per-step transfer overhead. Keeps the
three implementations distinct in the output. No production path is rewritten.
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
DT, STEPS, WARMUP, CKPT = 0.01, 200, 10, 25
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


out = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "environment": {
        "cupy": cp.__version__,
        "device": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode(),
        "solver_backend": solver.backend,
        "xp_is_cupy": solver.xp is cp,
    },
    "config": {"N": N, "dt": DT, "steps": STEPS, "checkpoint_every": CKPT, "warmup": WARMUP},
    "modes": {},
}

# shared warmup (stabilizes cuPy context / FFT plans) on the production path
for _ in range(WARMUP):
    solver.step(psi0)
cp.cuda.Stream.null.synchronize()

# Mode A — transfer every step (production-equivalent via solver.step)
psi_wf = psi0
ckptA = {}
tA0 = time.perf_counter()
for i in range(1, STEPS + 1):
    psi_wf = solver.step(psi_wf)
    if i % CKPT == 0:
        ckptA[i] = energy(psi_wf)
tA = time.perf_counter() - tA0
finalA = energy(psi_wf)
out["modes"]["A_transfer_every_step"] = {
    "total_ms": round(ms(tA), 4),
    "per_step_ms": round(ms(tA / STEPS), 4),
    "final_energy": finalA,
    "checkpoints": ckptA,
    "note": "production-equivalent: upload+advance+download each step via solver.step()",
}

# Mode B — resident, download only at observation checkpoints (keep on device between)
psi_dev = solver._upload(psi0)
ckptB = {}
tB0 = time.perf_counter()
for i in range(1, STEPS + 1):
    psi_dev = solver._advance(psi_dev)
    if i % CKPT == 0:
        ckptB[i] = energy(solver._download(psi_dev))
tB = time.perf_counter() - tB0
finalB = energy(solver._download(psi_dev))
out["modes"]["B_resident_checkpoint"] = {
    "total_ms": round(ms(tB), 4),
    "per_step_ms": round(ms(tB / STEPS), 4),
    "final_energy": finalB,
    "checkpoints": ckptB,
    "note": "upload once; 200 device-resident advances; download at checkpoints only",
}

# Mode C — resident, no transfer until final (pure compute + 1 transfer each way)
psi_dev2 = solver._upload(psi0)
tC0 = time.perf_counter()
for _ in range(STEPS):
    psi_dev2 = solver._advance(psi_dev2)
tC = time.perf_counter() - tC0
finalC = energy(solver._download(psi_dev2))
out["modes"]["C_resident_no_transfer"] = {
    "total_ms": round(ms(tC), 4),
    "per_step_ms": round(ms(tC / STEPS), 4),
    "final_energy": finalC,
    "checkpoints": {},
    "note": "upload once, 200 device-resident advances, single download at end",
}


def close(a, b):
    return abs(a - b) <= max(TOL, 1e-12)


A = out["modes"]["A_transfer_every_step"]
B = out["modes"]["B_resident_checkpoint"]
C = out["modes"]["C_resident_no_transfer"]

out["agreement"] = {
    "A_vs_B_final_delta": abs(A["final_energy"] - B["final_energy"]),
    "B_vs_C_final_delta": abs(B["final_energy"] - C["final_energy"]),
    "A_vs_D273_delta": abs(A["final_energy"] - D273),
    "all_final_match_within_tol": bool(
        close(A["final_energy"], B["final_energy"])
        and close(B["final_energy"], C["final_energy"])
        and abs(A["final_energy"] - D273) <= TOL
    ),
    "checkpoint_A_vs_B_max_delta": (
        max(abs(ckptA[k] - ckptB[k]) for k in ckptA) if ckptA and ckptB else None
    ),
}

out["transfer_analysis"] = {
    "A_per_step_ms": A["per_step_ms"],
    "B_per_step_ms": B["per_step_ms"],
    "C_per_step_ms": C["per_step_ms"],
    "estimated_per_step_transfer_overhead_ms": round(A["per_step_ms"] - C["per_step_ms"], 4),
    "residency_savings_total_ms": round(A["total_ms"] - B["total_ms"], 4),
    "residency_speedup_A_vs_B": round(A["total_ms"] / B["total_ms"], 3) if B["total_ms"] else None,
    "compute_to_transfer_ratio_A": round(A["per_step_ms"] / C["per_step_ms"], 3) if C["per_step_ms"] else None,
}

outpath = os.path.join(OUTDIR, "transfer_overhead_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")

print("=" * 74)
print("Transfer-overhead isolation (diagnostic only; production untouched)")
print("=" * 74)
for k, v in out["modes"].items():
    print(f"{k}: total={v['total_ms']:.4f} ms  per_step={v['per_step_ms']:.4f} ms  final_E={v['final_energy']!r}")
print("\nagreement:")
print(json.dumps(out["agreement"], indent=2, default=str))
print("\ntransfer_analysis:")
print(json.dumps(out["transfer_analysis"], indent=2, default=str))
print(f"\nsaved: {outpath}")