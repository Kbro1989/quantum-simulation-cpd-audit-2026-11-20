#!/usr/bin/env python3
"""Execution A — production CPU path (numpy) for D27.3 energy reconciliation.

Computation: production SplitOperatorSolver(backend="numpy") with the pinned
configuration, advanced one step at a time; KE/PE/total evaluated with the
production observables after every step (per-step raw measurements).

Imports quantumlab by design: this execution tests the production machinery.
"""

import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")

import common  # noqa: E402

from quantumlab.core.grid import Grid1D  # noqa: E402
from quantumlab.core.wavefunction import WaveFunction1D  # noqa: E402
from quantumlab.observables.expectation import (  # noqa: E402
    kinetic_energy_expectation,
    potential_energy_expectation,
    total_energy_expectation,
)
from quantumlab.potentials.oscillator import HarmonicOscillator  # noqa: E402
from quantumlab.solvers.split_operator import SplitOperatorSolver  # noqa: E402

EXECUTION_ID = "EXEC-D273-0001"
BACKEND = "numpy"


def main() -> int:
    inp = common.INPUTS
    g = inp["grid"]
    grid = Grid1D(g["N"], g["x_min"], g["x_max"])
    V = HarmonicOscillator(omega=inp["potential"]["omega"], m=inp["potential"]["mass"])
    ic = inp["initial_condition"]
    psi = WaveFunction1D.gaussian(grid, ic["x0"], ic["k0"], ic["sigma"])
    psi.normalize()

    solver = SplitOperatorSolver(
        grid,
        V,
        inp["timestep"],
        hbar=inp["hbar"],
        m=inp["m"],
        backend=BACKEND,
    )

    steps = inp["steps"]
    step_rows = []
    ke_all, pe_all, tot_all = [], [], []
    for i in range(steps):
        psi = solver.step(psi)
        ke = float(kinetic_energy_expectation(psi, inp["hbar"], inp["m"]))
        pe = float(potential_energy_expectation(psi, V))
        tot = float(total_energy_expectation(psi, V, hbar=inp["hbar"], m=inp["m"]))
        ke_all.append(ke)
        pe_all.append(pe)
        tot_all.append(tot)
        step_rows.append(
            {
                "step": i + 1,
                "ke": ke,
                "pe": pe,
                "total": tot,
                "conservation_residual": ke + pe - tot,
            }
        )

    record = {
        "execution_id": EXECUTION_ID,
        "execution_status": "completed",
        "backend": BACKEND,
        "execution_class": "CPU",
        "timestamp_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "script": os.path.abspath(__file__),
        "script_sha256": hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
        "source_commit": common.source_commit(),
        "environment": common.environment_identity(),
        "inputs": inp,
        "input_fingerprint": common.input_fingerprint(),
        "measurements": {
            "checkpoints": step_rows,
            "final": step_rows[-1],
            "max_conservation_residual": max(abs(r["conservation_residual"]) for r in step_rows),
        },
        "numerical_verification": {
            "all_finite": all(
                np.isfinite([r["ke"], r["pe"], r["total"]]).all() for r in step_rows
            ),
            "max_abs_total": float(max(abs(r["total"]) for r in step_rows)),
        },
        "independent_reproduction": {"execution_id": None, "status": "pending"},
    }
    path = common.write_record(record)
    print("wrote", path)
    print("final total:", record["measurements"]["final"]["total"])
    print("max conservation residual:", record["measurements"]["max_conservation_residual"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
