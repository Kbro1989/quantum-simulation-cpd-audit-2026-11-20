#!/usr/bin/env python3
"""Execution B — independent reproduction for D27.3 (standalone, no quantumlab).

Standalone split-step Fourier integrator and standalone observables:
  psi_hat = fft(psi) * (dx / sqrt(2*pi))
  KE = (hbar^2 / 2m) * sum(k^2 |psi_hat|^2) * dk
  PE = sum(V |psi|^2) * dx
  V(x) = 0.5 * m * omega^2 * (x - position)^2

This file imports no quantumlab module. It shares only input definition,
fingerprinting and record I/O (common.py).
"""

import hashlib
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import common  # noqa: E402

EXECUTION_ID = "EXEC-D273-0002"


def build_inputs():
    inp = common.INPUTS
    g = inp["grid"]
    n = g["N"]
    dx = (g["x_max"] - g["x_min"]) / n
    x = np.linspace(g["x_min"], g["x_max"], n, endpoint=False)
    k = 2 * np.pi * np.fft.fftfreq(n, dx)
    dk = 2 * np.pi / (g["x_max"] - g["x_min"])
    return inp, x, k, dx, dk


def initial_state(x, ic):
    psi = np.exp(-((x - ic["x0"]) ** 2) / (4.0 * ic["sigma"] ** 2)) * np.exp(1j * ic["k0"] * x)
    dx = x[1] - x[0]
    norm = np.sqrt(np.sum(np.abs(psi) ** 2) * dx)
    return psi / norm


def potential(x, inp):
    p = inp["potential"]
    return 0.5 * p["mass"] * p["omega"] ** 2 * (x - p["position"]) ** 2


def step_split_fourier(psi, x, k, dx, dk, dt, hbar, m, V):
    psi_half = psi * np.exp(-1j * V * dt / 2.0)
    psi_k = np.fft.fft(psi_half) * (dx / np.sqrt(2 * np.pi))
    psi_k = psi_k * np.exp(-1j * (hbar * k) ** 2 * dt / (2.0 * m))
    psi_half = np.fft.ifft(psi_k) * (np.sqrt(2 * np.pi) / dx)
    return psi_half * np.exp(-1j * V * dt / 2.0)


def observables(psi, x, k, dx, dk, V, inp):
    psi_hat = np.fft.fft(psi) * (dx / np.sqrt(2 * np.pi))
    ke = (inp["hbar"] ** 2 / (2.0 * inp["m"])) * np.sum((inp["hbar"] * k) ** 2 * np.abs(psi_hat) ** 2) * dk
    pe = float(np.sum(V * np.abs(psi) ** 2) * dx)
    return float(ke), pe, float(ke + pe)


def main() -> int:
    inp, x, k, dx, dk = build_inputs()
    V = potential(x, inp)
    psi = initial_state(x, inp["initial_condition"])

    dt = inp["timestep"]
    hbar = inp["hbar"]
    m = inp["m"]
    steps = inp["steps"]

    step_rows = []
    for i in range(steps):
        psi = step_split_fourier(psi, x, k, dx, dk, dt, hbar, m, V)
        ke, pe, tot = observables(psi, x, k, dx, dk, V, inp)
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
        "backend": "numpy",
        "execution_class": "CPU",
        "implementation": "standalone split-step Fourier + direct observables (no quantumlab import)",
        "timestamp_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "script": os.path.abspath(__file__),
        "script_sha256": hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
        "source_commit": None,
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
