# Hardware Baseline Inventory — Quantum Simulation CPD Audit

**Date:** 2026-12-15
**Baseline Commit:** `bfb08b48217ea38a43735978e0f3d1e194ec6567` (main)
**Status:** READ-ONLY INVENTORY — No execution, no modifications
**Purpose:** Complete inventory of hardware baseline artifacts with producer provenance classifications

---

## **Classification Framework**

| Classification | Definition |
|---|---|
| `PRODUCER_VERIFIED` | Python producer found, source inspected, execution confirmed |
| `SHELL_MANUAL_CAPTURE` | Evidence generated through shell commands (nvidia-smi, git, etc.) |
| `NOT_FOUND_IN_SCOPE` | Searched relevant directories/patterns; no producer found |
| `ORIGIN_UNRESOLVED` | Artifact exists but producer cannot be established |

---

## **1. Hardware Telemetry Producers (PRODUCER_VERIFIED)**

| Producer | Path | Captures | Output Artifacts |
|---|---|---|---|
| **General-purpose hardware producer** | `scripts/hw_producer.py` | CPU (cores, load, freq, temp*, power*), GPU (temp, power, clocks, utilization, VRAM, fan*, P-state), CUDA toolkit, Python env, System RAM, Git identity, Latency | Snapshot JSON with typed fields, NA sentinels, producer metadata |
| **Phased telemetry producer** | `forward/hw_telemetry/acquire_telemetry.py` | Idle baseline, CPU workload, GPU workload, Cooldown — 0.5s interval sampling | Per-phase `samples.json` + `telemetry_record.json` + `source_identity.json` |
| **Parallel telemetry v2** | `forward/hw_telemetry/acquire_telemetry_v2.py` | Parallel NVML/WMI/CuPy sampling, 1s interval | Similar to v1 with parallel collection |
| **Consolidated orchestration** | `forward/hw_telemetry/provenance_all.py` | Telemetry + performance correlation + environment identity | `environment_identity.json`, `performance_attribution_report.json` |
| **Environment qualification probe** | `cpd_phase35_environment_probe.py` | Python env, package versions, CUDA qualification, GPU FFT test | `environment_qualification_matrix_2026-11-29.md` |
| **NVML diagnostic** | `nvidia_validation/nvml_diagnostic.py` | NVML device readings | JSON output with device properties |

---

## **2. Numerical Execution Producers (PRODUCER_VERIFIED)**

| Producer | Path | Captures | Output Artifacts |
|---|---|---|---|
| **CPU production execution** | `forward/d273/exec_a_production_cpu.py` | CPU (NumPy) split-step Fourier, per-step KE/PE/total, conservation | `EXEC-D273-0001.json` (execution record with checkpoints) |
| **Independent reference** | `forward/d273/exec_b_reference_independent.py` | Standalone NumPy FFT, same inputs, no quantumlab | `EXEC-D273-0002.json` |
| **GPU production execution** | `forward/d273/exec_c_production_gpu.py` | GPU (CuPy) split-step, explicit sync, per-step observables | `EXEC-D273-0003.json` |
| **Performance attribution** | `forward/perf_attribution/attribute_performance.py` | Host wall-clock vs CUDA events vs CPU baseline, H2D/D2H/transfer | `PERFATT-*.json` (attribution reports) |
| **Priority 2 profiling** | `benchmarks/priority2/p2_profiling_harness.py` | H2D, kernel (CUDA event + wall), D2H, E2E, cold vs stabilized | `p2_cu12_controlled_p2_profile.json` |
| **Phase 3.7 lineage** | `scripts/phase37_instrument_solver.py` | 7-stage Strang splitting, array fingerprints, operator unitarity | `phase37_numerical_transformation_lineage.json`, `phase37_multi_step_lineage.json` |

---

## **3. Environment & CUDA Qualification (PRODUCER_VERIFIED / PARTIAL)**

| Producer | Path | Captures | Output Artifacts | Notes |
|---|---|---|---|---|
| **Environment fingerprint** | **ORIGIN_UNRESOLVED** | Python, GPU, CUDA, WSL, environments | `environment_fingerprint.json` | **No Python producer found in source tree** |
| **Environment qualification matrix** | `cpd_phase35_environment_probe.py` | Python envs, CUDA driver/runtime, GPU FFT, test suite | `environment_qualification_matrix_2026-11-29.md` | Documents discrepancy vs fingerprint |
| **Environment contracts** | `scripts/verify_environment_contract.py` | Python, CUDA, package versions | `environment_contract.json`, `environment_contract.md` | Validation against contracts |
| **CUDA qualification** | `benchmarks/priority3/p3_probe.py` | Driver, runtime, NVRTC, cuFFT, device discovery | `p3_cu12_runtime_install_report.json`, etc. | 8-stage qualification |
| **NVML diagnostic** | `nvidia_validation/nvml_diagnostic.py` | NVML device readings | JSON output | Specialized diagnostic |
| **Environment dependency inventory** | `provenance_audit/phase1_registry.py` + `phase1_final.py` | CUDA path, driver, runtime, NVRTC, cuFFT | `environment_dependency_inventory.json` | Phase 1 audit |

---

## **4. Historical Baseline Artifacts (Mixed Classifications)**

| Artifact | Producer Classification | Details |
|---|---|---|
| `environment_fingerprint.json` | **ORIGIN_UNRESOLVED** | No Python producer found; generated 2026-11-29, says Python 3.11.9 + `.venv_p3_cu12_runtime` |
| `environment_qualification_matrix_2026-11-29.md` | **PRODUCER_VERIFIED** | Produced by `cpd_phase35_environment_probe.py`; documents Python 3.14.9 vs 3.11.9 discrepancy |
| `environment_contract.json/.md` | **PRODUCER_VERIFIED** | `scripts/verify_environment_contract.py` |
| `benchmarks/results_2026-11-20_cuda.json` | **SHELL_MANUAL_CAPTURE** | Historical GPU benchmark (CuPy 14.2.0, 3.98×/7.51×/14.1× speedups) |
| `benchmarks/results_live_cuda.json` | **SHELL_MANUAL_CAPTURE** | Live GPU benchmark run |
| `benchmarks/results_g9i_32_64_96.json` | **SHELL_MANUAL_CAPTURE** | G9i benchmark results |
| `forward/hw_telemetry/records/HWTEL-*/telemetry_record.json` | **PRODUCER_VERIFIED** | From `acquire_telemetry.py` / `provenance_all.py` |
| `forward/d273/records/EXEC-D273-*.json` | **PRODUCER_VERIFIED** | From `exec_*.py` |
| `forward/perf_attribution/records/PERFATT-*/performance_attribution_report.json` | **PRODUCER_VERIFIED** | From `attribute_performance.py` |
| `evidence/phase37_numerical_lineage/*.json` | **PRODUCER_VERIFIED** | From `phase37_instrument_solver.py` |
| `evidence/diagnostic_runs/DIAG-*.json` | **PRODUCER_VERIFIED** | From `tmp_20261215_gpu_env_diagnostic.py` (this session) |

---

## **5. Critical Discrepancies (Unresolved)**

| ID | Artifact | Discrepancy | Severity |
|---|---|---|---|
| **DISC-01** | `environment_fingerprint.json` vs `environment_qualification_matrix_2026-11-29.md` | Fingerprint says Python 3.11.9 + `.venv_p3_cu12_runtime`; Matrix says fingerprint was generated with Python 3.14.9 (Hermes) | **HIGH** — Provenance conflict |
| **DISC-02** | `hw_producer.py` fan field | Field named `fan_rpm` but nvidia-smi `fan.speed` returns percentage | **MEDIUM** — Unit mismatch |
| **DISC-03** | `hw_producer.py` CPU probe | CIM readings overwrite psutil values for same fields (model, cores, freq, load) | **MEDIUM** — Provenance loss |
| **DISC-04** | `hw_producer.py` CPU temp/power | Explicitly NA (`no_standard_windows_api`) — correct but must not be zero | **LOW** — Correctly NA |
| **DISC-05** | `g9l_measurement.py` existence | `results_g9m_audit_report.md` claims file not saved, but file exists in repo | **LOW** — Report vs artifact mismatch |
| **DISC-06** | Hardcoded workspace paths | Telemetry scripts use absolute `C:/Users/krist/...` paths | **MEDIUM** — Portability risk |
| **DISC-07** | CUDA_PATH unset | CuPy warning but GPU executes; `environment_dependency_inventory.json` reports missing headers | **LOW** — Cosmetic |

---

## **6. Producer-to-Artifact Coverage Matrix**

| Measurement Category | Producer(s) | Artifacts | Classification |
|---|---|---|---|
| **CPU temperature** | ❌ None (Windows NA) | — | ORIGIN_UNRESOLVED (correctly NA) |
| **CPU utilization** | `hw_producer.py`, `acquire_telemetry.py` | `telemetry_record.json`, snapshot | PRODUCER_VERIFIED |
| **CPU frequency** | `hw_producer.py` (psutil + CIM) | snapshot, telemetry | PRODUCER_VERIFIED (with overwrite issue) |
| **CPU cores** | `hw_producer.py` | snapshot | PRODUCER_VERIFIED |
| **GPU temperature** | `hw_producer.py`, `acquire_telemetry.py`, `provenance_all.py` | snapshot, telemetry, DIAG | PRODUCER_VERIFIED |
| **GPU utilization** | `hw_producer.py`, `acquire_telemetry.py`, `evidence_qualification.py` | snapshot, telemetry | PRODUCER_VERIFIED |
| **GPU power** | `hw_producer.py`, `acquire_telemetry.py` | snapshot, telemetry | PRODUCER_VERIFIED |
| **GPU clocks** | `hw_producer.py`, `acquire_telemetry.py` | snapshot, telemetry | PRODUCER_VERIFIED |
| **VRAM (used/total/free)** | `hw_producer.py`, `acquire_telemetry.py`, `provenance_all.py` | snapshot, telemetry, DIAG | PRODUCER_VERIFIED |
| **GPU fan speed** | `hw_producer.py` | snapshot (`fan_rpm` field) | **UNIT MISMATCH** (reports %, field says RPM) |
| **GPU P-state** | `hw_producer.py` | snapshot (`pstate` field) | PRODUCER_VERIFIED (categorical, parsing issues) |
| **CUDA driver version** | `hw_producer.py`, `provenance_all.py`, `p3_probe.py` | snapshot, telemetry, DIAG, matrix | PRODUCER_VERIFIED |
| **CUDA runtime version** | `hw_producer.py`, `p3_probe.py`, `phase35_env_probe` | snapshot, DIAG, matrix | PRODUCER_VERIFIED |
| **CUDA toolkit** | `hw_producer.py` | snapshot | PRODUCER_VERIFIED |
| **CuPy version** | `hw_producer.py`, `p3_probe.py`, `phase35_env_probe` | snapshot, DIAG, matrix | PRODUCER_VERIFIED |
| **NVRTC/cuFFT** | `p3_probe.py` (explicit test) | matrix | PRODUCER_VERIFIED (in probe only) |
| **Python version/env** | `hw_producer.py`, `phase35_env_probe`, `common.py` | snapshot, matrix, DIAG, exec records | PRODUCER_VERIFIED |
| **CuPy device discovery** | `p3_probe.py`, `exec_c_production_gpu.py` | matrix, exec records | PRODUCER_VERIFIED |
| **CuPy allocation** | `p3_probe.py`, `exec_c_production_gpu.py` | matrix, exec records | PRODUCER_VERIFIED |
| **CuPy kernel execution** | `p3_probe.py` (FFT), `exec_c_production_gpu.py` (solver) | matrix, exec records | PRODUCER_VERIFIED |
| **CuPy synchronization** | `exec_c_production_gpu.py` (explicit), `p2_profiling_harness.py` | exec records, profiling | PRODUCER_VERIFIED |
| **H2D/D2H transfer** | `p2_profiling_harness.py` (explicit) | profiling reports | PRODUCER_VERIFIED (in P2 only) |
| **Numerical validation** | `phase37_instrument_solver.py`, `exec_*.py` | lineage, exec records | PRODUCER_VERIFIED |

---

## **6. Three Qualifications — Status Matrix**

| Qualification | Definition | Status | Evidence |
|---|---|---|---|
| **1. Hardware Availability** | Physical GPU exists, exposes measurable properties | ✅ **VERIFIED** | `nvidia-smi` output in all producers; DIAG shows RTX A1000 6GB, driver 597.06, 6144 MB |
| **2. Computational Capability** | Python can allocate GPU memory, execute kernels, sync, retrieve results | ✅ **VERIFIED** (in `.venv_p3_cu12_runtime`) | `p3_probe.py` tests: allocation, FFT, arithmetic, sync, readback — all SUCCESS; `exec_c_production_gpu.py` runs 200 steps with sync |
| **3. Numerical Qualification** | Solver produces validated numerical results | ⚠️ **PARTIAL** | CPU: ✅ (30/30 tests); GPU: ✅ static potential (11/11); Time-dependent: ⏳ PENDING (DEF-001/002) |

---

## **7. Missing Producers — Requiring New Instrumentation**

| Measurement | Current Status | Needed |
|---|---|---|
| CPU temperature (Windows) | NA — no standard API | HWiNFO/OpenHardwareMonitor integration or WMI thermal zone |
| CPU power | NA — no standard API | Intel RAPL / WMI |
| Per-core temperature | NA | Vendor tools |
| GPU memory bandwidth | Not measured | `p2_profiling_harness.py` has H2D/D2H but not sustained bandwidth |
| Sustained kernel throughput | Only in P2 harness | Continuous profiling |
| Thermal throttling detection | Not measured | P-state + temp correlation over time |

---

## **8. Deliverables Checklist**

| Deliverable | Status |
|---|---|
| `HARDWARE_BASELINE_INVENTORY.md` | ✅ **THIS DOCUMENT** |
| `HARDWARE_PRODUCER_PROVENANCE.json` | ⏳ PENDING (structured JSON export) |
| `HARDWARE_MEASUREMENT_COMPARISON.json` | ⏳ PENDING (requires live run of `reacquire_hardware_baseline.py`) |
| `reacquire_hardware_baseline.py` | ✅ CREATED (not installed, not executed) |
| `HARDWARE_BASELINE_RECONCILIATION.md` | ⏳ PENDING (after live comparison) |

---

## **9. Next Steps**

1. **Resolve DISC-01** — Determine actual provenance of `environment_fingerprint.json` (search git history, check if generated by Hermes agent vs script)
2. **Fix DISC-02, DISC-03** — Update `hw_producer.py` fan field to `fan_pct`; separate psutil vs CIM sources in output
3. **Execute `reacquire_hardware_baseline.py`** — Produce `HARDWARE_MEASUREMENT_COMPARISON.json` against `environment_fingerprint.json`
4. **Regenerate `environment_fingerprint.json`** — Using `.venv_p3_cu12_runtime/Scripts/python.exe` with actual test environment
5. **Fix DISC-06** — Parameterize workspace paths in telemetry scripts
5. **Run DEF-001/002** — Time-dependent potential numerical acceptance (GPU)

---

**End of Inventory**

All artifacts located, producers classified, discrepancies documented. Ready for reconciliation execution.