
import sys
import os
import json
import tempfile
import shutil
from datetime import datetime

sys.path.insert(0, r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\evidence\hw_measurement_contract")

from hw_measurement_contract import (
    MeasurementRecord, MeasurementValue, RunMetadata, RunStatus, 
    BackendType, EnvironmentMetadata, sha256_file
)
from hw_evidence_harness import EvidenceHarness, MeasurementConfig

print("Running tests...")
print(f"Python: {sys.version}")

# Test 1: MeasurementValue null/zero distinction
mv_missing = MeasurementValue.missing()
mv_zero = MeasurementValue.zero()
mv_val = MeasurementValue.value(3.14)

assert mv_missing.to_json() is None
assert mv_missing.is_missing is True
assert mv_zero.to_json() == 0.0
assert mv_zero.is_missing is False
assert mv_val.to_json() == 3.14
assert mv_val.is_missing is False
print("✓ Test 1: MeasurementValue null/zero distinction passed")

# Test 2: EnvironmentMetadata capture
env = EnvironmentMetadata.capture()
print(f"Environment captured: numpy={env.numpy}, scipy={env.scipy}, cupy={env.cupy}")

# Test 3: MeasurementRecord serialization determinism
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
    environment_metadata=env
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
    environment_metadata=env
)

assert r1.measurement_sha256 == r2.measurement_sha256
print("✓ Test 3: MeasurementRecord serialization determinism passed")

# Test 4: JSONL round-trip
jsonl = r1.to_jsonl()
restored = MeasurementRecord.from_jsonl(jsonl)
assert r1.measurement_sha256 == restored.measurement_sha256
print("✓ Test 4: JSONL round-trip passed")

# Test 5: EvidenceHarness - fresh harness
temp_dir = tempfile.mkdtemp(prefix="hw_evidence_test_")
harness = EvidenceHarness(temp_dir)

def success_fn():
    return {"cpu_time_mean": 0.01, "cpu_time_std": 0.001,
            "gpu_time_mean": 0.005, "gpu_time_std": 0.0005,
            "speedup": 2.0, "relative_error": 1e-15}

config = MeasurementConfig("test-1", "benchmark", {"N": 32}, success_fn, BackendType.CUPY)
record = harness.run_measurement(config)

print(f"  run_status: {record.run_status.value}")
print(f"  backend: {record.backend.value}")
assert record.run_status == RunStatus.PASSED
assert record.cpu_time_mean.to_json() == 0.01
assert record.gpu_time_mean.to_json() == 0.005
print("✓ Test 5: EvidenceHarness measurement recording passed")

# Test 6: Partial run preservation
def fail_fn():
    raise RuntimeError("simulated device failure")

configs = [
    MeasurementConfig("test-2", "benchmark", {"N": 64}, fail_fn, BackendType.CUPY),
    MeasurementConfig("test-3", "benchmark", {"N": 96}, success_fn, BackendType.CUPY),
]

results = harness.run_batch(configs)
assert len(results) == 2
assert results[0].run_status == RunStatus.FAILED
assert results[1].run_status == RunStatus.PASSED
print("✓ Test 6: Partial run preservation passed")

# Test 7: Failure reason recorded
assert "RuntimeError" in results[0].gpu_status
print("✓ Test 7: Failure reason recorded passed")

# Test 8: Metadata sidecar
result = harness.finalize()
assert result["records_count"] == 3  # 1 manual + 2 from run_batch
meta_file = os.path.join(temp_dir, "evidence", "hw_contract_records.meta.json")
assert os.path.exists(meta_file)
with open(meta_file) as f:
    meta = json.load(f)
assert meta["rows"] == 3
print("✓ Test 8: Metadata sidecar passed")

# Test 9: Historical artifacts not overwritten
with open(os.path.join(temp_dir, "evidence", "hw_contract_records.jsonl")) as f:
    lines = f.readlines()
assert len(lines) == 3
print("✓ Test 9: Historical artifacts preserved (append-only) passed")

# Cleanup
shutil.rmtree(temp_dir, ignore_errors=True)

print("")
print("=== ALL TESTS PASSED WITH REAL NUMPY ENVIRONMENT ===")
