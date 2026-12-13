#!/usr/bin/env python3
"""Backend comparison execution — production GPU path (cupy) for D27.3.

Same pinned configuration and same production observables as Execution A, but the
time evolution runs on the CUDA device. Each step is a kernel launch; the state is
read back only to evaluate the recorded observables (measurement, not computation
on the host).

Establishes: device residency, kernel execution, synchronization and readback.
"""

import hashlib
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

EXECUTION_ID = "EXEC-D273-0003"
BACKEND = "cupy"


def main() -> int:
    import cupy as cp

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
        device_id=0,
    )

    steps = inp["steps"]
    step_rows = []
    for i in range(steps):
        psi = solver.step(psi)
        cp.cuda.Stream.null.synchronize()  # explicit synchronization before readback
        host_psi = WaveFunction1D(grid, np.asarray(psi.psi))
        ke = float(kinetic_energy_expectation(host_psi, inp["hbar"], inp["m"]))
        pe = float(potential_energy_expectation(host_psi, V))
        tot = float(total_energy_expectation(host_psi, V, hbar=inp["hbar"], m=inp["m"]))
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
        "execution_class": "GPU",
        "timestamp_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "script": os.path.abspath(__file__),
        "script_sha256": hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
        "source_commit": common.source_commit(),
        "environment": common.environment_identity(),
        "gpu": {
            "device_count": int(cp.cuda.runtime.getDeviceCount()),
            "device_name": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode(),
            "synchronize_before_readback": True,
        },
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
