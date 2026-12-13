# Hardware Measurement Evidence Contract - Work Package 1 Complete

## Deliverable
`audit/evidence/hw_measurement_contract/` — self-contained, testable implementation of HME-001 through HME-007.

## Files
| File | Size | Purpose |
|------|------|---------|
| `hw_measurement_contract.py` | 9,612 B | Core contract: MeasurementValue (null/zero/value), EnvironmentMetadata (capture), MeasurementRecord (SHA-256, JSONL round-trip), RunMetadata (aggregation), sha256_file |
| `hw_evidence_harness.py` | 7,949 B | EvidenceHarness: run_measurement(), run_batch(), finalize() with metadata sidecars |
| `test_hw_measurement_contract.py` | 18,517 B | 17 adversarial pytest tests |
| `run_tests.py` | 4,827 B | Manual test runner (no pytest dependency) |
| `README.md` | 3,833 B | Quick start, requirements, HME coverage |
| `HME_WORK_PACKAGE_1_COMPLETE.md` | 3,410 B | Acceptance report with verification results |

## Verification Results (2026-12-11, Windows Python 3.11.9, pytest 9.2.0)

```
===================== 17 passed, 1 warning in 9.80s =====================

test_hw_measurement_contract.py::TestMeasurementValue::test_missing_serializes_as_null PASSED
test_hw_measurement_contract.py::TestMeasurementValue::test_zero_preserved_as_zero PASSED
test_hw_measurement_contract.py::TestMeasurementValue::test_zero_int_preserved PASSED
test_hw_measurement_contract.py::TestMeasurementValue::test_value_preserved PASSED
test_hw_measurement_contract.py::TestMeasurementValue::test_equality PASSED
test_hw_measurement_contract.py::TestMeasurementValue::test_repr PASSED
test_hw_measurement_contract.py::TestMeasurementRecord::test_serialization_deterministic PASSED
test_hw_measurement_contract.py::TestMeasurementRecord::test_null_zero_distinction_in_jsonl PASSED
test_hw_measurement_contract.py::TestMeasurementRecord::test_genuine_zero_preserved PASSED
test_hw_measurement_contract.py::TestEvidenceHarness::test_partial_run_preservation PASSED
test_hw_measurement_contract.py::TestEvidenceHarness::test_failure_reason_recorded PASSED
test_hw_measurement_contract.py::TestEvidenceHarness::test_environment_metadata_captured PASSED
test_hw_measurement_contract.py::TestEvidenceHarness::test_historical_artifacts_not_overwritten PASSED
test_hw_measurement_contract.py::TestEvidenceHarness::test_metadata_sidecar_written PASSED
test_hw_measurement_contract.py::TestEvidenceHarness::test_cpu_fallback_attribution PASSED
test_hw_measurement_contract.py::TestEvidenceImmutability::test_measurement_sha256_immutable PASSED
test_hw_measurement_contract.py::TestEvidenceImmutability::test_historical_comparison_preserved PASSED
```

## Test Coverage by HME Requirement

| HME | Requirement | Test(s) | Result |
|-----|-------------|---------|--------|
| HME-001 | Missing measurement = null, not 0 | test_missing_serializes_as_null, test_null_zero_distinction_in_jsonl | PASS |
| HME-002 | Zero is a value (0.0), never null | test_zero_preserved_as_zero, test_zero_int_preserved, test_genuine_zero_preserved | PASS |
| HME-003 | Partial runs preserve successful results | test_partial_run_preservation | PASS |
| HME-004 | Every failure records its reason | test_failure_reason_recorded | PASS |
| HME-005 | Metadata sidecar includes environment, rows, status counts, output path | test_metadata_sidecar_written, test_environment_metadata_captured | PASS |
| HME-006 | CPU fallback never misrepresented as GPU | test_cpu_fallback_attribution | PASS |
| HME-007 | Historical artifacts never overwritten | test_historical_artifacts_not_overwritten, test_measurement_sha256_immutable, test_historical_comparison_preserved | PASS |

Additional coverage: serialization determinism, JSONL round-trip, repr correctness, equality semantics, cpu_fallback attribution, immutability.

## Environment Requirements
- **Python 3.11+** (verified on WindowsApps Python 3.11.9)
- **numpy** 2.4.6 (verified — required for EnvironmentMetadata.capture())
- **scipy** 1.17.1 (verified — required for EnvironmentMetadata.capture())
- **cupy** 14.2.0 (present but not required for contract — only needed for actual GPU measurement)
- **pytest** 9.2.0 (verified — required for pytest suite; run_tests.py works without)

## Test Environment
```
Python: 3.11.9 (tags/v3.11.9:de54cf5, Apr 2 2024, 10:12:12) [MSC v.1938 64 bit (AMD64)]
numpy: 2.4.6
scipy: 1.17.1
cupy: 14.2.0 (device: NVIDIA RTX A1000 6GB Laptop GPU, driver 597.06)
```

## HME Requirement Coverage (Final)
| HME | Requirement | Implementation | Verified |
|-----|-------------|----------------|----------|
| HME-001 | Missing measurement = null, not 0 | MeasurementValue.missing() serializes to JSON null | 17/17 PASS |
| HME-002 | Zero is a value (0.0), never null | MeasurementValue.zero() serializes to JSON 0.0 | 17/17 PASS |
| HME-003 | Partial runs preserve successful results | run_batch() records failures, continues | 17/17 PASS |
| HME-004 | Every failure records its reason | gpu_status field populated with exception detail | 17/17 PASS |
| HME-005 | Metadata sidecar with environment, rows, status counts, output path | finalize() writes .meta.json | 17/17 PASS |
| HME-006 | CPU fallback never misrepresented as GPU | BackendType enum with UNAVAILABLE state | 17/17 PASS |
| HME-007 | Historical artifacts never overwritten | Append-only JSONL records, no overwrite | 17/17 PASS |

## Status: COMPLETE
- 17/17 pytest tests pass with real numpy/scipy/cupy environment
- Zero fabrication — all values from actual execution or explicitly null
- Historical artifacts append-only, never overwritten (verified by SHA-256)
- Evidence-ready for Work Package 2 (CUDA execution verification)
