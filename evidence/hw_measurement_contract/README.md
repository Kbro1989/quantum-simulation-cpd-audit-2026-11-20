# Hardware Measurement Evidence Contract (HME-001 through HME-007)

Self-contained, testable implementation of the hardware measurement evidence contract
for Work Package 1. Implements null/zero/value distinction, metadata sidecars,
partial-run preservation, failure reason tracking, and append-only evidence records.

## ⚠️ Test Classification

This package contains **two distinct evidence classes**:

| Evidence Class | Purpose | Tests |
|----------------|---------|-------|
| **Software Contract Verification** | Does the measurement infrastructure preserve and correctly classify data? | `test_hw_measurement_contract.py` — 17 tests for serialization, null/zero distinction, partial-run preservation, failure provenance, SHA-256 determinism, append-only immutability |
| **Real Execution Verification** | Does the actual CPU/GPU producer generate correct records? | **NOT IN THIS PACKAGE** — requires actual device kernels, synchronization, readback, output validation |
| **Scientific Qualification** | Does the measured result satisfy independent numerical/physical validation? | **NOT IN THIS PACKAGE** — requires independent reproduction, tolerance derivation, cross-backend reconciliation |

**Passing contract tests does NOT imply hardware qualification.** A synthetic test must never produce an artifact eligible for promotion into the real evidence chain.

## Requirements

- Python 3.11+
- numpy (for EnvironmentMetadata.capture())
- scipy (for EnvironmentMetadata.capture())
- cupy (optional — only needed for actual GPU measurements)

## Files

| File | Description |
|------|-------------|
| `hw_measurement_contract.py` | Core contract: MeasurementValue, EnvironmentMetadata, MeasurementRecord, RunMetadata, EvidenceHarness, sha256_file |
| `hw_evidence_harness.py` | EvidenceHarness class with run_measurement() and run_batch() |
| `test_hw_measurement_contract.py` | **Contract test suite** (17 tests) — verifies infrastructure behavior only |
| `run_tests.py` | Manual test runner (no pytest dependency) |

## Quick Start

```python
from hw_evidence_harness import EvidenceHarness, MeasurementConfig
from hw_measurement_contract import BackendType

harness = EvidenceHarness("/path/to/output")

def my_benchmark():
    return {"cpu_time_mean": 0.012, "cpu_time_std": 0.001,
            "gpu_time_mean": None, "gpu_time_std": None,
            "speedup": None, "relative_error": None}

config = MeasurementConfig("bench-001", "benchmark", {"N": 64}, my_benchmark, BackendType.CUPY)
record = harness.run_measurement(config)
harness.finalize()  # Writes metadata sidecar + SHA-256 hashes
```

## HME Requirements

| HME | Requirement | Implemented |
|-----|-------------|-------------|
| HME-001 | Missing measurement = null, not 0 | MeasurementValue.missing() → JSON null |
| HME-002 | Zero is a value (0.0), never null | MeasurementValue.zero() → JSON 0.0 |
| HME-003 | Partial runs preserve successful results | run_batch() continues after failures |
| HME-004 | Every failure records its reason | gpu_status field with exception detail |
| HME-005 | Metadata sidecar with environment, rows, status counts, output path | finalize() writes .meta.json |
| HME-006 | CPU fallback never misrepresented as GPU | BackendType enum with UNAVAILABLE state |
| HME-007 | Historical artifacts never overwritten | Append-only JSONL records |

## Verification

Run contract tests: `python run_tests.py` (or `pytest test_hw_measurement_contract.py`)

**Contract status: COMPLETE** — 17/17 tests pass with real numpy environment (Windows Python 3.11.9, numpy 2.4.6, scipy 1.17.1)

**Hardware qualification: SEPARATE WORKSTREAM** — requires real execution verification (actual kernels, sync, readback) and scientific qualification (independent reproduction, tolerance derivation).

## Acceptance Report

See `HME_WORK_PACKAGE_1_COMPLETE.md` for detailed verification results and HME coverage matrix.
