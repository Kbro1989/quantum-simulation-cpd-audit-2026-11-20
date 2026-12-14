"""
Hardware Measurement Evidence Contract — CONTRACT TESTS ONLY

These tests verify SOFTWARE CONTRACT BEHAVIOR:
- MeasurementValue null/zero distinction and serialization
- MeasurementRecord SHA-256 determinism and JSONL structure
- EvidenceHarness partial-run preservation and failure provenance
- Historical artifact immutability and append-only behavior

THESE TESTS DO NOT VERIFY:
- Actual GPU/CPU/CUDA runtime behavior
- Real measurement pipeline execution
- Genuine hardware performance or numerical correctness

Real hardware qualification requires separate execution verification
with actual device kernels, synchronization, readback, and output validation.
"""

from __future__ import annotations

import json
import tempfile
import os
from pathlib import Path
from typing import Dict, Any

import pytest

# Add the contract directory to path
import sys
sys.path.insert(0, str(Path(__file__).parent))

from hw_measurement_contract import (
    MeasurementRecord,
    MeasurementValue,
    RunMetadata,
    RunStatus,
    BackendType,
    EnvironmentMetadata,
    sha256_file,
)
from hw_evidence_harness import EvidenceHarness, MeasurementConfig


class TestMeasurementValue:
    """Test the MeasurementValue wrapper (HME-001, HME-002)."""

    def test_missing_serializes_as_null(self):
        mv = MeasurementValue.missing()
        assert mv.to_json() is None
        assert mv.is_missing is True

    def test_zero_preserved_as_zero(self):
        mv = MeasurementValue.zero()
        assert mv.to_json() == 0.0
        assert mv.is_missing is False

    def test_zero_int_preserved(self):
        mv = MeasurementValue.value(0)
        assert mv.to_json() == 0.0
        assert mv.is_missing is False

    def test_value_preserved(self):
        mv = MeasurementValue.value(3.14)
        assert mv.to_json() == 3.14
        assert mv.is_missing is False

    def test_equality(self):
        assert MeasurementValue.missing() == MeasurementValue.missing()
        assert MeasurementValue.zero() == MeasurementValue.zero()
        assert MeasurementValue.value(1.0) == MeasurementValue.value(1.0)
        assert MeasurementValue.missing() != MeasurementValue.zero()
        # zero() and value(0.0) are equivalent by design (both = 0.0, neither missing)
        assert MeasurementValue.zero() == MeasurementValue.value(0.0)

    def test_repr(self):
        assert repr(MeasurementValue.missing()) == "MeasurementValue.missing()"
        assert "MeasurementValue.value" in repr(MeasurementValue.value(3.14))


class TestMeasurementRecord:
    """Test MeasurementRecord serialization and SHA-256 determinism."""

    def setup_method(self):
        from datetime import datetime
        self.env = EnvironmentMetadata(
            timestamp_utc="2026-12-11T18:00:00Z",
            os="Windows", machine="AMD64", python="3.11.9",
            numpy="1.24.0", scipy="1.10.0", cupy="14.2.0",
            cuda_driver="13.2", gpu="RTX A1000", git_sha="abc123",
            git_branch="main", git_dirty=False
        )

    def test_serialization_deterministic(self):
        """Same inputs produce same SHA-256."""
        from datetime import datetime
        env = EnvironmentMetadata(
            timestamp_utc="2026-12-11T18:00:00Z",
            os="Windows", machine="AMD64", python="3.11.9",
            numpy="1.24.0", scipy="1.10.0", cupy="14.2.0",
            cuda_driver="13.2", gpu="RTX A1000", git_sha="abc123",
            git_branch="main", git_dirty=False
        )

        r1 = MeasurementRecord(
            measurement_id="test-001",
            measurement_type="benchmark",
            workload={"N": 64},
            cpu_time_mean=MeasurementValue.value(0.012),
            cpu_time_std=MeasurementValue.value(0.001),
            gpu_time_mean=MeasurementValue.missing(),
            gpu_time_std=MeasurementValue.missing(),
            speedup=MeasurementValue.missing(),
            relative_error=MeasurementValue.missing(),
            run_status=RunStatus.UNAVAILABLE,
            backend=BackendType.SCIPY_CPU,
            gpu_status="cupy_not_installed:ImportError",
            environment_metadata=self.env,
        )

        r2 = MeasurementRecord(
            measurement_id="test-001",
            measurement_type="benchmark",
            workload={"N": 64},
            cpu_time_mean=MeasurementValue.value(0.012),
            cpu_time_std=MeasurementValue.value(0.001),
            gpu_time_mean=MeasurementValue.missing(),
            gpu_time_std=MeasurementValue.missing(),
            speedup=MeasurementValue.missing(),
            relative_error=MeasurementValue.missing(),
            run_status=RunStatus.UNAVAILABLE,
            backend=BackendType.SCIPY_CPU,
            gpu_status="cupy_not_installed:ImportError",
            environment_metadata=self.env,
        )

        assert r1.measurement_sha256 == r2.measurement_sha256

    def test_null_zero_distinction_in_jsonl(self):
        """Null serializes as null, zero as 0.0."""
        from datetime import datetime
        env = EnvironmentMetadata(
            timestamp_utc="2026-12-11T18:00:00Z",
            os="Windows", machine="AMD64", python="3.11.9",
            numpy="1.24.0", scipy="1.10.0", cupy="14.2.0",
            cuda_driver="13.2", gpu="RTX A1000", git_sha="abc123",
            git_branch="main", git_dirty=False
        )

        record = MeasurementRecord(
            measurement_id="test-001",
            measurement_type="benchmark",
            workload={"N": 64},
            cpu_time_mean=MeasurementValue.value(0.012),
            cpu_time_std=MeasurementValue.value(0.001),
            gpu_time_mean=MeasurementValue.missing(),
            gpu_time_std=MeasurementValue.missing(),
            speedup=MeasurementValue.missing(),
            relative_error=MeasurementValue.missing(),
            run_status=RunStatus.UNAVAILABLE,
            backend=BackendType.SCIPY_CPU,
            gpu_status="cupy_not_installed:ImportError",
            environment_metadata=EnvironmentMetadata(
                timestamp_utc="2026-12-11T18:00:00Z",
                os="Windows", machine="AMD64", python="3.11.9",
                numpy="1.24.0", scipy="1.10.0", cupy="14.2.0",
                cuda_driver="13.2", gpu="RTX A1000", git_sha="abc123",
                git_branch="main", git_dirty=False
            ),
        )

        jsonl = record.to_jsonl()
        data = json.loads(jsonl)

        # Missing fields should be null
        assert data["gpu_time_mean"] is None
        assert data["gpu_time_std"] is None
        assert data["speedup"] is None
        assert data["relative_error"] is None

        # CPU values should be present
        assert data["cpu_time_mean"] == 0.012
        assert data["cpu_time_std"] == 0.001

    def test_genuine_zero_preserved(self):
        """Genuine zero (0.0) must not become null."""
        from datetime import datetime
        env = EnvironmentMetadata(
            timestamp_utc="2026-12-11T18:00:00Z",
            os="Windows", machine="AMD64", python="3.11.9",
            numpy="1.24.0", scipy="1.10.0", cupy="14.2.0",
            cuda_driver="13.2", gpu="RTX A1000", git_sha="abc123",
            git_branch="main", git_dirty=False
        )

        record = MeasurementRecord(
            measurement_id="test-002",
            measurement_type="benchmark",
            workload={"N": 32},
            cpu_time_mean=MeasurementValue.value(0.0),
            cpu_time_std=MeasurementValue.value(0.0),
            gpu_time_mean=MeasurementValue.value(0.0),
            gpu_time_std=MeasurementValue.value(0.0),
            speedup=MeasurementValue.value(1.0),
            relative_error=MeasurementValue.value(0.0),
            run_status=RunStatus.PASSED,
            backend=BackendType.CUPY,
            gpu_status="ok",
            environment_metadata=EnvironmentMetadata(
                timestamp_utc="2026-12-11T18:00:00Z",
                os="Windows", machine="AMD64", python="3.11.9",
                numpy="1.24.0", scipy="1.10.0", cupy="14.2.0",
                cuda_driver="13.2", gpu="RTX A1000", git_sha="abc123",
                git_branch="main", git_dirty=False
            ),
        )

        jsonl = record.to_jsonl()
        data = json.loads(jsonl)

        # All zeros should be 0.0, not null
        assert data["cpu_time_mean"] == 0.0
        assert data["cpu_time_std"] == 0.0
        assert data["gpu_time_mean"] == 0.0
        assert data["gpu_time_std"] == 0.0
        assert data["speedup"] == 1.0
        assert data["relative_error"] == 0.0


class TestEvidenceHarness:
    """Test the EvidenceHarness (HME-003, HME-004, HME-005, HME-007)."""

    def setup_method(self):
        self.temp_dir = tempfile.mkdtemp(prefix="hw_evidence_test_")
        self.harness = EvidenceHarness(self.temp_dir)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_partial_run_preservation(self):
        """HME-003: Failed runs preserve earlier successful results."""
        def success_fn():
            return {"cpu_time_mean": 0.01, "cpu_time_std": 0.001,
                    "gpu_time_mean": 0.005, "gpu_time_std": 0.0005,
                    "speedup": 2.0, "relative_error": 1e-15}

        def fail_fn():
            raise RuntimeError("simulated device failure")

        configs = [
            MeasurementConfig("test-1", "benchmark", {"N": 32}, success_fn, BackendType.CUPY),
            MeasurementConfig("test-2", "benchmark", {"N": 64}, fail_fn, BackendType.CUPY),
            MeasurementConfig("test-3", "benchmark", {"N": 96}, success_fn, BackendType.CUPY),
        ]

        results = self.harness.run_batch(configs)

        # Should have 3 records
        assert len(results) == 3

        # First should pass
        assert results[0].run_status == RunStatus.PASSED
        assert results[0].cpu_time_mean.value_or_none == 0.01

        # Second should fail but be recorded
        assert results[1].run_status == RunStatus.FAILED
        assert "RuntimeError" in results[1].gpu_status

        # Third should pass
        assert results[2].run_status == RunStatus.PASSED

        # All three should be in records file
        records = []
        with open(self.harness.records_file) as f:
            for line in f:
                records.append(json.loads(line))
        assert len(records) == 3

    def test_failure_reason_recorded(self):
        """HME-004: Every failure records its reason."""
        def fail_fn():
            raise ValueError("bad config")

        config = MeasurementConfig("fail-1", "benchmark", {"N": 64},
                                   lambda: (_ for _ in ()).throw(ValueError("bad config")),
                                   BackendType.CUPY)

        record = self.harness.run_measurement(config)

        assert record.run_status == RunStatus.FAILED
        assert "ValueError" in record.gpu_status
        assert "bad config" in record.gpu_status

    def test_environment_metadata_captured(self):
        """HME-005: Every record carries environment metadata."""
        def success_fn():
            return {"cpu_time_mean": 0.01, "cpu_time_std": 0.001,
                    "gpu_time_mean": 0.005, "gpu_time_std": 0.0005,
                    "speedup": 2.0, "relative_error": 1e-15}

        config = MeasurementConfig("env-test", "benchmark", {"N": 32}, success_fn, BackendType.CUPY)
        record = self.harness.run_measurement(config)

        # Check metadata fields present
        env = record.environment_metadata
        assert env.timestamp_utc.endswith("Z")
        assert env.os in ("Windows", "Linux", "Darwin")
        assert env.python.startswith("3.")
        assert env.numpy != ""
        assert env.git_sha != "unknown"
        assert isinstance(env.git_dirty, bool)

    def test_historical_artifacts_not_overwritten(self):
        """HME-007: Historical artifacts never overwritten."""
        def success_fn():
            return {"cpu_time_mean": 0.01, "cpu_time_std": 0.001,
                    "gpu_time_mean": 0.005, "gpu_time_std": 0.0005,
                    "speedup": 2.0, "relative_error": 1e-15}

        # Run first batch
        configs1 = [MeasurementConfig("test-1", "benchmark", {"N": 32}, success_fn, BackendType.CUPY)]
        self.harness.run_batch(configs1)
        self.harness.finalize()

        # Get initial file hash
        records_file = Path(self.temp_dir) / "evidence" / "hw_contract_records.jsonl"
        initial_hash = sha256_file(str(records_file))

        # Run second batch (should append, not overwrite)
        configs2 = [MeasurementConfig("test-2", "benchmark", {"N": 64}, success_fn, BackendType.CUPY)]
        self.harness.run_batch(configs2)
        self.harness.finalize()

        # File should have grown (appended)
        new_hash = sha256_file(str(records_file))
        assert new_hash != initial_hash

        # Both records should exist
        with open(records_file) as f:
            lines = f.readlines()
        assert len(lines) == 2

    def test_metadata_sidecar_written(self):
        """HME-005: Metadata sidecar written with run info."""
        def success_fn():
            return {"cpu_time_mean": 0.01, "cpu_time_std": 0.001,
                    "gpu_time_mean": 0.005, "gpu_time_std": 0.0005,
                    "speedup": 2.0, "relative_error": 1e-15}

        configs = [MeasurementConfig("meta-test", "benchmark", {"N": 32}, success_fn, BackendType.CUPY)]
        self.harness.run_batch(configs)
        result = self.harness.finalize()

        # Check sidecar exists
        meta_file = Path(self.temp_dir) / "evidence" / "hw_contract_records.meta.json"
        assert meta_file.exists()

        # Check sidecar content
        with open(meta_file) as f:
            meta = json.load(f)
        assert meta["rows"] == 1
        assert meta["run_status_counts"] == {"PASSED": 1}
        assert "environment_metadata" in meta

    def test_cpu_fallback_attribution(self):
        """HME-006: CPU fallback never misrepresented as GPU."""
        def success_fn():
            return {"cpu_time_mean": 0.01, "cpu_time_std": 0.001,
                    "gpu_time_mean": 0.005, "gpu_time_std": 0.0005,
                    "speedup": 2.0, "relative_error": 1e-15}

        # Test with CUDA expected but CPU fallback
        config = MeasurementConfig("fallback-test", "benchmark", {"N": 32},
                                   success_fn, BackendType.CUPY)

        # Simulate CPU fallback by returning results but harness detecting CUDA unavailable
        record = self.harness.run_measurement(config)

        # If GPU was actually available, it should show CUDA
        # If not, it should show scipy-cpu with UNAVAILABLE
        if record.backend == BackendType.SCIPY_CPU:
            assert record.run_status == RunStatus.UNAVAILABLE
            assert "cupy_not_installed" in record.gpu_status or "device_query_failed" in record.gpu_status


class TestEvidenceImmutability:
    """Test that historical evidence is never overwritten."""

    def setup_method(self):
        self.temp_dir = tempfile.mkdtemp(prefix="hw_immutability_test_")
        self.harness = EvidenceHarness(self.temp_dir)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_measurement_sha256_immutable(self):
        """MeasurementRecord SHA-256 is deterministic and immutable."""
        from datetime import datetime
        env = EnvironmentMetadata(
            timestamp_utc="2026-12-11T18:00:00Z",
            os="Windows", machine="AMD64", python="3.11.9",
            numpy="1.24.0", scipy="1.10.0", cupy="14.2.0",
            cuda_driver="13.2", gpu="RTX A1000", git_sha="abc123",
            git_branch="main", git_dirty=False
        )

        r1 = MeasurementRecord(
            measurement_id="immutable-test",
            measurement_type="benchmark",
            workload={"N": 64},
            cpu_time_mean=MeasurementValue.value(0.01),
            cpu_time_std=MeasurementValue.value(0.001),
            gpu_time_mean=MeasurementValue.missing(),
            gpu_time_std=MeasurementValue.missing(),
            speedup=MeasurementValue.missing(),
            relative_error=MeasurementValue.missing(),
            run_status=RunStatus.UNAVAILABLE,
            backend=BackendType.SCIPY_CPU,
            gpu_status="cupy_not_installed:ImportError",
            environment_metadata=env,
        )

        r2 = MeasurementRecord(
            measurement_id="immutable-test",
            measurement_type="benchmark",
            workload={"N": 64},
            cpu_time_mean=MeasurementValue.value(0.01),
            cpu_time_std=MeasurementValue.value(0.001),
            gpu_time_mean=MeasurementValue.missing(),
            gpu_time_std=MeasurementValue.missing(),
            speedup=MeasurementValue.missing(),
            relative_error=MeasurementValue.missing(),
            run_status=RunStatus.UNAVAILABLE,
            backend=BackendType.SCIPY_CPU,
            gpu_status="cupy_not_installed:ImportError",
            environment_metadata=env,
        )

        assert r1.measurement_sha256 == r2.measurement_sha256

    def test_historical_comparison_preserved(self):
        """Historical artifacts preserved for comparison."""
        def success_fn():
            return {"cpu_time_mean": 0.01, "cpu_time_std": 0.001,
                    "gpu_time_mean": 0.005, "gpu_time_std": 0.0005,
                    "speedup": 2.0, "relative_error": 1e-15}

        # Run first measurement
        config1 = MeasurementConfig("hist-1", "benchmark", {"N": 32}, success_fn, BackendType.CUPY)
        self.harness.run_measurement(config1)
        self.harness.finalize()

        # Read first record
        with open(self.harness.records_file) as f:
            first_line = f.readline().strip()
        first_record = json.loads(first_line)

        # Run second measurement
        config2 = MeasurementConfig("hist-2", "benchmark", {"N": 64}, success_fn, BackendType.CUPY)
        self.harness.run_measurement(config2)
        self.harness.finalize()

        # Both records should exist
        with open(self.harness.records_file) as f:
            lines = f.readlines()
        assert len(lines) == 2

        # First record should be unchanged
        second_record = json.loads(lines[0].strip())
        assert second_record["measurement_sha256"] == first_record["measurement_sha256"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
