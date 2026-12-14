"""
Hardware Measurement Evidence Contract -- Core Contract Module

Frozen dataclasses for measurement records, environment metadata, and run status.
Enforces null/zero distinction, partial run preservation, and evidence immutability.
"""

from __future__ import annotations

import json
import hashlib
import platform
import sys
import subprocess
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Optional, Dict, List, Union
from enum import Enum
from pathlib import Path


class RunStatus(Enum):
    """Execution status of a measurement."""
    PASSED = "PASSED"
    UNAVAILABLE = "UNAVAILABLE"
    FAILED = "FAILED"


class BackendType(Enum):
    """Execution backend type."""
    NUMPY = "numpy"
    SCIPY_CPU = "scipy-cpu"
    CUPY = "cupy"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class EnvironmentMetadata:
    """Complete execution environment capture."""
    timestamp_utc: str
    os: str
    machine: str
    python: str
    numpy: str
    scipy: str
    cupy: Optional[str]
    cuda_driver: Optional[str]
    gpu: Optional[str]
    git_sha: str
    git_branch: str
    git_dirty: bool

    @classmethod
    def capture(cls) -> "EnvironmentMetadata":
        """Capture current environment."""
        # Git info
        git_sha = "unknown"
        git_branch = "unknown"
        git_dirty = False
        try:
            git_sha = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                capture_output=True, text=True, timeout=5
            ).stdout.strip() or "unknown"
            git_branch = subprocess.run(
                ["git", "branch", "--show-current"],
                capture_output=True, text=True, timeout=5
            ).stdout.strip() or "unknown"
            dirty = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True, text=True, timeout=5
            ).stdout.strip()
            git_dirty = len(dirty) > 0
        except Exception:
            pass

        # CUDA driver
        cuda_driver = None
        gpu = None
        try:
            out = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,driver_version",
                 "--format=csv,noheader"],
                capture_output=True, text=True, timeout=5
            ).stdout.strip()
            if out:
                parts = [p.strip() for p in out.split(",")]
                if len(parts) >= 2:
                    gpu, cuda_driver = parts[0], parts[1]
        except Exception:
            pass

        # CuPy version
        cupy_version = None
        try:
            import cupy
            cupy_version = cupy.__version__
        except Exception:
            pass

        return cls(
            timestamp_utc=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            os=platform.system(),
            machine=platform.machine(),
            python=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            numpy=__import__("numpy").__version__,
            scipy=__import__("scipy").__version__,
            cupy=cupy_version,
            cuda_driver=cuda_driver,
            gpu=gpu,
            git_sha=git_sha,
            git_branch=git_branch,
            git_dirty=git_dirty,
        )


class MeasurementValue:
    """
    Wrapper that enforces null/zero distinction.
    - None -> JSON null (missing measurement)
    - 0.0 or 0 -> JSON 0 (genuine zero measurement)
    - Any other float -> that float
    """

    def __init__(self, value: Optional[float] = None, is_missing: bool = False):
        if is_missing:
            self._value = None
            self._is_missing = True
        else:
            self._value = value
            self._is_missing = False

    @classmethod
    def missing(cls) -> "MeasurementValue":
        return cls(is_missing=True)

    @classmethod
    def zero(cls) -> "MeasurementValue":
        return cls(value=0.0)

    @classmethod
    def value(cls, v: float) -> "MeasurementValue":
        return cls(value=v)

    @property
    def is_missing(self) -> bool:
        return self._is_missing

    @property
    def value_or_none(self) -> Optional[float]:
        return None if self._is_missing else self._value

    def to_json(self) -> Union[float, None]:
        return None if self._is_missing else self._value

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, MeasurementValue):
            return False
        return self._is_missing == other._is_missing and self._value == other._value

    def __repr__(self) -> str:
        if self._is_missing:
            return "MeasurementValue.missing()"
        return f"MeasurementValue.value({self._value})"


@dataclass(frozen=True)
class MeasurementRecord:
    """
    Single measurement record with full provenance.
    Enforces HME-001 through HME-006.
    """
    # Identification
    measurement_id: str
    measurement_type: str
    workload: Dict[str, Any]

    # Results (null/zero distinction enforced)
    cpu_time_mean: MeasurementValue
    cpu_time_std: MeasurementValue
    gpu_time_mean: MeasurementValue
    gpu_time_std: MeasurementValue
    speedup: MeasurementValue
    relative_error: MeasurementValue

    # Status and attribution
    run_status: RunStatus
    backend: BackendType
    gpu_status: str  # failure reason or "ok"

    # Provenance
    environment_metadata: EnvironmentMetadata
    measurement_sha256: str = field(init=False)

    def __post_init__(self):
        # Compute deterministic SHA-256 of the record content (excluding this hash)
        record_dict = {
            "measurement_id": self.measurement_id,
            "measurement_type": self.measurement_type,
            "workload": self.workload,
            "cpu_time_mean": self.cpu_time_mean.to_json(),
            "cpu_time_std": self.cpu_time_std.to_json(),
            "gpu_time_mean": self.gpu_time_mean.to_json(),
            "gpu_time_std": self.gpu_time_std.to_json(),
            "speedup": self.speedup.to_json(),
            "relative_error": self.relative_error.to_json(),
            "run_status": self.run_status.value,
            "backend": self.backend.value,
            "gpu_status": self.gpu_status,
            "environment_metadata": asdict(self.environment_metadata),
        }
        # Deterministic JSON serialization
        canonical = json.dumps(record_dict, sort_keys=True, separators=(",", ":"))
        object.__setattr__(self, "measurement_sha256",
                           hashlib.sha256(canonical.encode()).hexdigest())

    def to_jsonl(self) -> str:
        """Serialize to JSON Lines format with all fields."""
        return json.dumps({
            "measurement_id": self.measurement_id,
            "measurement_type": self.measurement_type,
            "workload": self.workload,
            "cpu_time_mean": self.cpu_time_mean.to_json(),
            "cpu_time_std": self.cpu_time_std.to_json(),
            "gpu_time_mean": self.gpu_time_mean.to_json(),
            "gpu_time_std": self.gpu_time_std.to_json(),
            "speedup": self.speedup.to_json(),
            "relative_error": self.relative_error.to_json(),
            "run_status": self.run_status.value,
            "backend": self.backend.value,
            "gpu_status": self.gpu_status,
            "environment_metadata": asdict(self.environment_metadata),
            "measurement_sha256": self.measurement_sha256,
        }, sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_jsonl(cls, line: str) -> "MeasurementRecord":
        """Deserialize from JSON Lines format."""
        data = json.loads(line)

        def mv_from_json(v):
            if v is None:
                return MeasurementValue.missing()
            return MeasurementValue.value(v)

        return cls(
            measurement_id=data["measurement_id"],
            measurement_type=data["measurement_type"],
            workload=data["workload"],
            cpu_time_mean=mv_from_json(data["cpu_time_mean"]),
            cpu_time_std=mv_from_json(data["cpu_time_std"]),
            gpu_time_mean=mv_from_json(data["gpu_time_mean"]),
            gpu_time_std=mv_from_json(data["gpu_time_std"]),
            speedup=mv_from_json(data["speedup"]),
            relative_error=mv_from_json(data["relative_error"]),
            run_status=RunStatus(data["run_status"]),
            backend=BackendType(data["backend"]),
            gpu_status=data["gpu_status"],
            environment_metadata=EnvironmentMetadata(**data["environment_metadata"]),
        )


@dataclass(frozen=True)
class RunMetadata:
    """Sidecar metadata for a measurement run (HME-005)."""
    timestamp_utc: str
    rows: int
    run_status_counts: Dict[str, int]
    output: str
    environment_metadata: EnvironmentMetadata

    def to_json(self) -> str:
        return json.dumps({
            "timestamp_utc": self.timestamp_utc,
            "rows": self.rows,
            "run_status_counts": self.run_status_counts,
            "output": self.output,
            "environment_metadata": asdict(self.environment_metadata),
        }, sort_keys=True, separators=(",", ":"))


def sha256_file(path: str) -> str:
    """Compute SHA-256 of file contents."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
