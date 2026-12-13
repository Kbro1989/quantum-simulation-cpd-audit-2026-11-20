"""
Long-run residency stability (continuation item 1).

Diagnostic ONLY — production solver and the 215131 run are not modified.

Question: does residency/cadence preserve numerical equivalence over EXTENDED
execution (beyond the 200-step benchmark), and are energy/norm conserved over
long horizons?

Config: pinned D27.3 (N=256, [-8,8], HarmonicOscillator(1,1), gaussian(0,0.5,1),
dt=0.01, hbar=1, m=1, periodic). 

Horizons:
  2000: A (transfer every step, reference) + B(K=25) + B(K=200) residency.
        B vs A compared at every shared checkpoint (expect 0.0); final vs A.
  5000: B(K=25) + B(K=200) residency only (A-at-5000 not run — transfer-every-step
        cost under contention is disproportionate; B-vs-B equivalence + conservation
        still tested). 
Tracks energy drift from E0 and norm range over each horizon.

200-step sanity anchor: A(200) final must equal D273 within tol.
"""
import json
import os
import sys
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
DT = 0.01
D273 = 0.7499948325323975
TOL = 5.6843418860808015e-14
H2, H5 = 2000, 5000

grid = Grid1D(N, XMIN, XMAX)
V = HarmonicOscillator(omega=1.0, m=1.0)
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
psi0.normalize()
solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)
dV = (XMAX - XMIN) / N


def energy(wf):
    return float(total_energy_expectation(wf, V, hbar=1.0, m=1.0))


def norm(wf):
    return float(np.sum(np.abs(np.asarray(wf.psi)) ** 2) * dV)


def run_A(H, stride):
    """Transfer every step (production-equivalent). Record at multiples of stride and final."""
    psi = psi0
    rec = {}
    for i in range(1, H + 1):
        psi = solver.step(psi)
        if i % stride == 0 or i == H:
            rec[i] = (energy(psi), norm(psi))
    return rec


def run_B(H, K):
    """Residency: upload once, advance K-free on device, download every K (+ final)."""
    psi_dev = solver._upload(psi0)
    cp.cuda.Stream.null.synchronize()
    rec = {}
    for i in range(1, H + 1):
        psi_dev = solver._advance(psi_dev)
        if i % K == 0 or i == H:
            wf = solver._download(psi_dev)
            rec[i] = (energy(wf), norm(wf))
    return rec


def compare(B, A):
    common = sorted(set(B) & set(A))
    if not common:
        return None, 0
    return max(abs(B[s][0] - A[s][0]) for s in common), len(common)


def summarize(name, rec, E0):
    final_E, final_N = rec[max(rec)]
    drifts = [e - E0 for e, _ in rec.values()]
    norms = [n for _, n in rec.values()]
    return {
        "mode": name,
        "n_records": len(rec),
        "final_step": max(rec),
        "final_energy": final_E,
        "drift_from_E0_final": final_E - E0,
        "max_drift_over_records": max(drifts),
        "norm_min": min(norms),
        "norm_max": max(norms),
    }


out = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "environment": {
        "cupy": cp.__version__,
        "device": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode(),
        "solver_backend": solver.backend,
        "xp_is_cupy": solver.xp is cp,
    },
    "config": {"N": N, "dt": DT, "H2": H2, "H5": H5, "D273_200step": D273},
    "note": "diagnostic only; production solver untouched. Long-run numerical equivalence + conservation.",
}

# E0 and 200-step sanity anchor
E0 = energy(psi0)
N0 = norm(psi0)
A200 = run_A(200, 200)
out["E0"] = E0
out["norm0"] = N0
out["sanity_200step"] = {
    "final_energy": A200[200][0],
    "delta_vs_D273": abs(A200[200][0] - D273),
    "matches_D273": abs(A200[200][0] - D273) <= TOL,
}

# Horizon 2000: A + B25 + B200
A2000 = run_A(H2, 250)
B25_2000 = run_B(H2, 25)
B200_2000 = run_B(H2, 200)
d_b25, n_b25 = compare(B25_2000, A2000)
d_b200, n_b200 = compare(B200_2000, A2000)
out["horizon_2000"] = {
    "A_reference": summarize("A_transfer_every_step", A2000, E0),
    "B_K25_vs_A": {"max_delta_energy_vs_A": d_b25, "n_shared_checkpoints": n_b25,
                  **summarize("B_K25", B25_2000, E0)},
    "B_K200_vs_A": {"max_delta_energy_vs_A": d_b200, "n_shared_checkpoints": n_b200,
                   **summarize("B_K200", B200_2000, E0)},
    "final_delta_B25_vs_A": abs(B25_2000[H2][0] - A2000[H2][0]),
    "final_delta_B200_vs_A": abs(B200_2000[H2][0] - A2000[H2][0]),
}

# Horizon 5000: B25 + B200 (residency only), B-vs-B equivalence + conservation
B25_5000 = run_B(H5, 25)
B200_5000 = run_B(H5, 200)
d_5000, n_5000 = compare(B25_5000, B200_5000)
out["horizon_5000"] = {
    "B_K25": summarize("B_K25", B25_5000, E0),
    "B_K200": summarize("B_K200", B200_5000, E0),
    "B25_vs_B200": {"max_delta_energy": d_5000, "n_shared_checkpoints": n_5000},
}

out["summary"] = {
    "sanity_200_matches_D273": out["sanity_200step"]["matches_D273"],
    "h2000_B_vs_A_checkpoints_match": (d_b25 == 0.0 and d_b200 == 0.0),
    "h5000_B25_vs_B200_match": d_5000 == 0.0,
    "note": "equivalence is cadence-independent; conservation reported separately",
}

outpath = os.path.join(OUTDIR, "longrun_residency_stability_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")

print("=" * 84)
print("Long-run residency stability (diagnostic only; production untouched)")
print("=" * 84)
print(f"E0={E0!r} norm0={N0!r}")
print(f"sanity A(200) final={out['sanity_200step']['final_energy']!r} "
      f"delta_vs_D273={out['sanity_200step']['delta_vs_D273']:.3e} matches={out['sanity_200step']['matches_D273']}")
print()
h2 = out["horizon_2000"]
print(f"Horizon 2000:")
print(f"  A (reference): final_E={h2['A_reference']['final_energy']!r} drift={h2['A_reference']['drift_from_E0_final']:.3e} "
      f"norm=[{h2['A_reference']['norm_min']:.6f},{h2['A_reference']['norm_max']:.6f}]")
print(f"  B K=25  vs A: max_dE={d_b25} over {n_b25} shared ckpts; final_dE={h2['final_delta_B25_vs_A']:.3e}; "
      f"drift={h2['B_K25_vs_A']['drift_from_E0_final']:.3e} norm=[{h2['B_K25_vs_A']['norm_min']:.6f},{h2['B_K25_vs_A']['norm_max']:.6f}]")
print(f"  B K=200 vs A: max_dE={d_b200} over {n_b200} shared ckpts; final_dE={h2['final_delta_B200_vs_A']:.3e}; "
      f"drift={h2['B_K200_vs_A']['drift_from_E0_final']:.3e} norm=[{h2['B_K200_vs_A']['norm_min']:.6f},{h2['B_K200_vs_A']['norm_max']:.6f}]")
print()
h5 = out["horizon_5000"]
print(f"Horizon 5000 (residency only):")
print(f"  B K=25 : final_E={h5['B_K25']['final_energy']!r} drift={h5['B_K25']['drift_from_E0_final']:.3e} "
      f"norm=[{h5['B_K25']['norm_min']:.6f},{h5['B_K25']['norm_max']:.6f}]")
print(f"  B K=200: final_E={h5['B_K200']['final_energy']!r} drift={h5['B_K200']['drift_from_E0_final']:.3e} "
      f"norm=[{h5['B_K200']['norm_min']:.6f},{h5['B_K200']['norm_max']:.6f}]")
print(f"  B25 vs B200: max_dE={d_5000} over {n_5000} shared ckpts")
print()
print(f"summary: sanity200={out['summary']['sanity_200_matches_D273']} "
      f"h2000_B_vs_A={out['summary']['h2000_B_vs_A_checkpoints_match']} "
      f"h5000_B25_vs_B200={out['summary']['h5000_B25_vs_B200_match']}")
print(f"\nsaved: {outpath}")