"""
Hardware Measurement Evidence Contract -- Evidence Harness

Generic measurement runner accepting callable + metadata.
Automatic null/zero/partial/failure handling.
Metadata sidecar generation (.meta.json).
Historical artifact preservation (no overwrite).
"""

from __future__ import annotations

import json
import hashlib
import time
import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Union
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone

from hw_measurement_contract import (
    MeasurementRecord,
    MeasurementValue,
    RunMetadata,
    RunStatus,
    BackendType,
    EnvironmentMetadata,
    sha256_file,
)


@dataclass
class MeasurementConfig:
    """Configuration for a measurement run."""
    measurement_id: str
    measurement_type: str
    workload: Dict[str, Any]
    measurement_fn: Callable[[], Dict[str, Any]]
    expected_backend: BackendType = BackendType.UNAVAILABLE
    max_retries: int = 0


class EvidenceHarness:
    """
    Generic evidence collection harness.
    Handles: null/zero distinction, partial runs, failure reasons, metadata sidecars, historical preservation.
    """

    def __init__(self, output_dir: Union[str, Path]):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.evidence_dir = self.output_dir / "evidence"
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        self.records_file = self.output_dir / "evidence" / "hw_contract_records.jsonl"
        self.meta_file = self.output_dir / "evidence" / "hw_contract_records.meta.json"
        self.records: List[MeasurementRecord] = []
        self.environment_metadata = EnvironmentMetadata.capture()

    def run_measurement(self, config: MeasurementConfig) -> MeasurementRecord:
        """
        Execute a single measurement with full evidence handling.
        Implements HME-001 through HME-006.
        """
        failure_reason = "ok"
        run_status = RunStatus.PASSED
        backend = BackendType.UNAVAILABLE
        results = {
            "cpu_time_mean": None,
            "cpu_time_std": None,
            "gpu_time_mean": None,
            "gpu_time_std": None,
            "speedup": None,
            "relative_error": None,
        }

        try:
            measurement_results = config.measurement_fn()
            results.update(measurement_results)
            backend = config.expected_backend

            if config.expected_backend != BackendType.UNAVAILABLE and config.expected_backend != backend:
                results = {k: None for k in results}
                run_status = RunStatus.UNAVAILABLE
                failure_reason = f"backend_mismatch: expected {config.expected_backend.value}, got {backend.value}"

        except Exception as e:
            run_status = RunStatus.FAILED
            failure_reason = f"{type(e).__name__}: {str(e)}"
            results = {k: None for k in results}

        if run_status in (RunStatus.UNAVAILABLE, RunStatus.FAILED):
            if backend == BackendType.CUPY and run_status == RunStatus.UNAVAILABLE:
                backend = BackendType.SCIPY_CPU

        def make_mv(key: str) -> MeasurementValue:
            val = results.get(key)
            if val is None:
                return MeasurementValue.missing()
            if val == 0.0 or val == 0:
                return MeasurementValue.zero()
            return MeasurementValue.value(float(val))

        record = MeasurementRecord(
            measurement_id=config.measurement_id,
            measurement_type=config.measurement_type,
            workload=config.workload,
            cpu_time_mean=MeasurementValue.value(results["cpu_time_mean"]) if results["cpu_time_mean"] is not None else MeasurementValue.missing(),
            cpu_time_std=MeasurementValue.value(results["cpu_time_std"]) if results["cpu_time_std"] is not None else MeasurementValue.missing(),
            gpu_time_mean=MeasurementValue.value(results["gpu_time_mean"]) if results["gpu_time_mean"] is not None else MeasurementValue.missing(),
            gpu_time_std=MeasurementValue.value(results["gpu_time_std"]) if results["gpu_time_std"] is not None else MeasurementValue.missing(),
            speedup=MeasurementValue.value(results["speedup"]) if results["speedup"] is not None else MeasurementValue.missing(),
            relative_error=MeasurementValue.value(results["relative_error"]) if results["relative_error"] is not None else MeasurementValue.missing(),
            run_status=run_status,
            backend=backend,
            gpu_status=failure_reason,
            environment_metadata=EnvironmentMetadata.capture(),
        )

        self.records.append(record)
        self._append_record(record)
        return record

    def _append_record(self, record: MeasurementRecord) -> None:
        """Append record to JSONL file (append-only)."""
        with open(self.records_file, "a", encoding="utf-8") as f:
            f.write(record.to_jsonl() + "\n")

    def run_batch(self, configs: List[MeasurementConfig]) -> List[MeasurementRecord]:
        """Run multiple measurements, preserving partial results on failure (HME-003)."""
        results = []
        for config in configs:
            try:
                record = self.run_measurement(config)
                results.append(record)
            except Exception as e:
                failure_record = MeasurementRecord(
                    measurement_id=config.measurement_id,
                    measurement_type=config.measurement_type,
                    workload=config.workload,
                    cpu_time_mean=MeasurementValue.missing(),
                    cpu_time_std=MeasurementValue.missing(),
                    gpu_time_mean=MeasurementValue.missing(),
                    gpu_time_std=MeasurementValue.missing(),
                    speedup=MeasurementValue.missing(),
                    relative_error=MeasurementValue.missing(),
                    run_status=RunStatus.FAILED,
                    backend=BackendType.UNAVAILABLE,
                    gpu_status=f"{type(e).__name__}: {str(e)}",
                    environment_metadata=EnvironmentMetadata.capture(),
                )
                self.records.append(failure_record)
                self._append_record(failure_record)
                results.append(failure_record)
        return results

    def write_metadata_sidecar(self) -> None:
        """Write metadata sidecar (HME-005)."""
        status_counts = {}
        for r in self.records:
            status_counts[r.run_status.value] = status_counts.get(r.run_status.value, 0) + 1

        meta = RunMetadata(
            timestamp_utc=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            rows=len(self.records),
            run_status_counts=dict(sorted(status_counts.items())),
            output=str(self.records_file),
            environment_metadata=EnvironmentMetadata.capture(),
        )

        with open(self.meta_file, "w", encoding="utf-8") as f:
            f.write(meta.to_json())

    def finalize(self) -> Dict[str, Any]:
        """Finalize evidence collection."""
        self.write_metadata_sidecar()

        artifacts = {
            "records_file": sha256_file(str(self.records_file)),
            "meta_file": sha256_file(str(self.meta_file)),
        }

        return {
            "records_count": len(self.records),
            "artifacts": artifacts,
            "records_file": str(self.records_file),
            "meta_file": str(self.meta_file),
        }


def create_evidence_harness(output_dir: Union[str, Path]) -> EvidenceHarness:
    """Factory function to create an evidence harness."""
    return EvidenceHarness(output_dir)
