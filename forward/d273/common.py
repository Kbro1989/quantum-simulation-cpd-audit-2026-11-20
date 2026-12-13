"""Shared helpers for the D27.3 forward run.

Contains ONLY input definition, fingerprinting, environment identity, hashing and
record I/O. No quantumlab import and no physics computation: the executions define
their own computation paths.
"""

import hashlib
import json
import os
import platform
import sys

import numpy as np

AUDIT_ROOT = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
PRODUCTION_ROOT = r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main"
RECORDS_DIR = os.path.join(AUDIT_ROOT, "forward", "d273", "records")

INPUTS = {
    "grid": {"N": 256, "x_min": -8.0, "x_max": 8.0},
    "timestep": 0.01,
    "steps": 200,
    "hbar": 1.0,
    "m": 1.0,
    "potential": {"type": "harmonic_oscillator", "omega": 1.0, "mass": 1.0, "position": 0.0},
    "initial_condition": {"kind": "gaussian", "x0": 0.0, "k0": 0.5, "sigma": 1.0},
    "boundary": "none (periodic split-step; historical default has no absorber)",
}


def input_fingerprint() -> str:
    payload = json.dumps(INPUTS, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def environment_identity() -> dict:
    return {
        "python": sys.version.split()[0],
        "python_executable": sys.executable,
        "numpy": np.__version__,
        "scipy": _scipy_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "working_dtype": "float64",
    }


def _scipy_version() -> str:
    try:
        import scipy

        return scipy.__version__
    except Exception:
        return "not_used"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def source_commit() -> str:
    import subprocess

    try:
        out = subprocess.run(
            ["git", "-C", PRODUCTION_ROOT, "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return out.stdout.strip()
    except Exception:
        return "uncommitted"


def ensure_records_dir() -> str:
    os.makedirs(RECORDS_DIR, exist_ok=True)
    return RECORDS_DIR


def write_record(record: dict) -> str:
    os.makedirs(RECORDS_DIR, exist_ok=True)
    path = os.path.join(RECORDS_DIR, record["execution_id"] + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2, allow_nan=False)
        fh.write("\n")
    return path
