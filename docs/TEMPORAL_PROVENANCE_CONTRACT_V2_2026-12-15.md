# Temporal Provenance Contract — Extended Specification (v2)

**Status:** SPECIFICATION (READ-ONLY) — No execution, no modifications until authorized
**Date:** 2026-12-15
**Source:** External review + historical audit at `bfb08b4` + external standards research
**Purpose:** Extend v1 contract with historical findings, external standards, and expanded event model

---

## Summary of New Additions

### From Historical Audit at `bfb08b4`

| Finding | Implication |
|---|---|
| Probe metadata timestamps exist but are not per-field measurement timestamps | Must distinguish probe-level vs field-level timestamps |
| Snapshot timestamp is taken before sequential probe execution | `snapshot_ts` ≠ `measurement_ts` for all fields |
| CPU `psutil.cpu_percent(interval=0.1)` represents a 100ms interval | Need `measurement_start_ts` / `measurement_end_ts` for interval sampling |
| GPU transfer probe conflates allocation + transfer | Must separate allocation window from transfer window |
| Reader field streams inherit snapshot `timestamp_utc` | Reader must record `consume_ts` independently |
| Reader swallows callback and validation exceptions | Failure propagation required (T-09) |
| `validate_field()` only checks NA reasons, not types/constraints | Type validation required (D-02) |
| `adaptive_quality_preset()` uses hardware availability, not execution qualification | Distinguish availability from qualification |

### From External Standards Research

| Standard | Relevance | Key Concepts Adopted |
|---|---|---|
| **OpenTelemetry** | Event/span semantics | Point-in-time events vs operations with duration; occurrence vs observation timestamps |
| **PEP 418** | Python clock semantics | `perf_counter_ns()` for durations; wall-clock vs monotonic separation |
| **CUDA Async Execution** | GPU timing | Dispatch, execution, synchronization, transfer completion are separate |
| **psutil Sampling** | CPU measurement | CPU % is calculated between observations; first non-blocking call is invalid |

---

## Expanded Temporal Model (v2)

### Five-Stage Pipeline with Start/End Timestamps

```
1. MEASUREMENT ACQUISITION
   measurement_start_ts / measurement_end_ts
   Per-field source, sampling window, UTC + monotonic

2. SNAPSHOT ASSEMBLY
   snapshot_start_ts / snapshot_end_ts
   Snapshot identity, field ages, coherence, producer identity

3. READER DELIVERY
   consume_start_ts / consume_end_ts
   Snapshot ID, delivery latency, callback status, errors

4. NUMERICAL EXECUTION
   execution_start_ts / execution_end_ts
   CPU/GPU backend, solver identity, simulation timestep, CUDA events, sync

5. REPRESENTATION
   render_start_ts / render_end_ts
   Input snapshot, numerical result hash, renderer identity, output artifact hash
```

**All stages retain UTC + monotonic where applicable. Simulation time remains a separate logical clock.**

### Simulation Time ≠ Execution Time

\\[ t_{\mathrm{simulation}} = n \Delta t \\]

A solver advancing 200 steps at \\(\Delta t=0.01\\) has advanced 2.0 simulation-time units.
**This does NOT mean 2 seconds of wall-clock time elapsed.**

This distinction is critical for classical–quantum–hydrodynamic convergence.

---

## Six Additional Requirements (T-05 through T-10)

| ID | Requirement | Why It Matters |
|---|---|---|
| **T-05** | Clock identity and calibration | Relate UTC and monotonic clocks without assuming their epochs match |
| **T-06** | Measurement windows | Represent interval-based CPU and other sampled measurements correctly (start + end) |
| **T-07** | Event correlation | Connect snapshot, solver execution, and rendered output through stable IDs |
| **T-08** | Async completion | Distinguish GPU dispatch, execution, and synchronization |
| **T-09** | Failure propagation | Preserve callback, validation, transfer, and rendering failures |
| **T-10** | Artifact lineage | Connect numerical results to exact rendered files derived from them |

---

## Artifact Provenance Standards (Research)

| Standard | Purpose | Application |
|---|---|---|
| **W3C PROV** | Provenance relationships (entities, activities, agents) | Formalize `hardware snapshot → solver config → numerical result → mesh → renderer → artifact` |
| **RO-Crate** | Package research data + software + metadata + outputs | Bundle reproducibility packages |
| **OpenTelemetry** | Correlate execution stages + record durations | Distributed tracing for the temporal pipeline |

---

## Historical Defects to Investigate (5 + Original 8 = 13 Total)

| ID | Priority | Title | Source |
|---|---|---|---|
| D-01 | Critical | NA sentinel: Python class vs serialized dict mismatch | Original |
| D-02 | Critical | Type validation missing — 88/88 only checks contract existence | Original |
| D-03 | High | `gpu_thermals()` omits `memory_mb` | Original |
| D-04 | High | Fan speed unit labeled RPM but nvidia-smi reports percentage | Original |
| D-05 | High | Reader suppresses validation exceptions | Original |
| D-06 | Medium | Transfer latency includes allocation + sync | Original |
| D-07 | Medium | Producer Git identity environment-dependent | Original |
| D-08 | Medium | CPU readings combine sampling mechanisms without timestamps | Original |
| **HD-01** | High | Timestamp inheritance: fields silently inherit snapshot assembly timestamp | Historical |
| **HD-02** | High | Interval sampling: CPU utilization needs sample-window start/end | Historical |
| **HD-03** | High | Error observability: reader swallows callback/validation exceptions | Historical |
| **HD-04** | High | Measurement validity: `validate_field()` doesn't validate types/constraints | Historical |
| **HD-05** | High | Adaptive rendering: hardware availability ≠ numerical execution qualification | Historical |

---

## Research Order (4 Passes)

| Pass | Investigation | Deliverable |
|---|---|---|
| **1** | Historical repository inventory and code usage | Historical implementation map |
| **2** | Temporal and CUDA implementation audit | Existing behavior vs missing contracts |
| **3** | External standards and research comparison | Standards-to-requirements matrix |
| **4** | Reconcile against existing specification | Proposed contract additions + dependency order |

---

## Updated Dependency Order

```
D-01 (NA) → D-02 (types) → D-08 (CPU sampling) + HD-02 (interval windows)
  ↓
HD-01 (timestamp inheritance) → D-06 (transfer probe separation)
  ↓
Temporal Contract Phase 2 (producer: measurement_start/end_ts per field)
  ↓
Phase 3 (reader: consume_start/end_ts + callback status)
  ↓
Phase 4 (solver: execution_start/end_ts + CUDA events + backend ID)
  ↓
Phase 5 (renderer: render_start/end_ts + input hash + solver_validation ref)
  ↓
T-07 (Event correlation IDs) + T-10 (Artifact lineage)
  ↓
T-05 (Clock calibration) + T-08 (Async completion) + T-09 (Failure propagation)
```

---

## Key Boundary Conditions

### What Must Not Be Confused

| Clock | Purpose | Not For |
|---|---|---|
| **UTC** | Cross-machine chronological ordering | Duration measurement (NTP/step adjustments) |
| **Monotonic** | Drift-free durations within process | Cross-machine ordering |
| **Simulation time** | Logical solver advancement (n·Δt) | Wall-clock or monotonic execution time |

### What Must Be Distinguished

| Concept | Not The Same As |
|---|---|
| Hardware availability (device present) | GPU execution qualification (kernel ran + sync + transfer) |
| CUDA_VISIBLE_DEVICES (environment) | DEVICE_ID (logical device index) |
| Probe metadata timestamp | Per-field measurement timestamp |
| Snapshot assembly timestamp | Per-field measurement timestamp |
| Reader storage timestamp | Consumer delivery timestamp |
| Callback completion | Delivery completion |
| Render timestamp | Solver execution timestamp |

---

## Proposed Schema Extensions (v2)

```json
{
  "measurement": {
    "field_path": "cpu.load_pct",
    "source": "psutil.cpu_percent(interval=0.1)",
    "measurement_start_ts_utc": "ISO 8601",
    "measurement_start_ts_mono": 12345.678,
    "measurement_end_ts_utc": "ISO 8601", 
    "measurement_end_ts_mono": 12345.778,
    "measurement_interval_ms": 100,
    "value": 45.2,
    "na_reason": null
  },
  "snapshot": {
    "snapshot_id": "SNAP-...",
    "snapshot_start_ts_utc": "...",
    "snapshot_start_ts_mono": 12345.780,
    "snapshot_end_ts_utc": "...",
    "snapshot_end_ts_mono": 12345.820,
    "producer_id": "...",
    "producer_commit": "...",
    "temporal_coherence": "coherent",
    "max_field_age_ms": 50,
    "fields": { ... }
  },
  "consumption": {
    "consume_id": "CONS-...",
    "consume_start_ts_utc": "...",
    "consume_start_ts_mono": 12345.821,
    "consume_end_ts_utc": "...",
    "consume_end_ts_mono": 12345.823,
    "snapshot_id_consumed": "SNAP-...",
    "delivery_latency_ms": 1.2,
    "callback_status": "success | failed",
    "callback_error": "string | null"
  },
  "execution": {
    "execution_id": "EXEC-...",
    "execution_start_ts_utc": "...",
    "execution_start_ts_mono": 12345.824,
    "execution_end_ts_utc": "...",
    "execution_end_ts_mono": 12346.100,
    "backend": "cupy | scipy-cpu",
    "device_id": 0,
    "solver_commit": "...",
    "solver_config": { "timestep": 0.01, "steps": 200 },
    "simulation_time_advanced": 2.0,
    "cuda_events": [
      { "name": "step_0", "start_ts_mono": 12345.824, "end_ts_mono": 12345.829 }
    ],
    "sync_method": "Stream.null.synchronize()",
    "numerical_result_hash": "sha256:..."
  },
  "representation": {
    "render_id": "REND-...",
    "render_start_ts_utc": "...",
    "render_start_ts_mono": 12346.101,
    "render_end_ts_utc": "...",
    "render_end_ts_mono": 12346.150,
    "renderer_id": "...",
    "renderer_commit": "...",
    "input_execution_id": "EXEC-...",
    "input_numerical_hash": "sha256:...",
    "output_artifact_hash": "sha256:...",
    "output_format": "PLY",
    "solver_validation": {
      "validated": true,
      "validation_ref": "evidence/solver_validation/EXEC-....json"
    }
  }
}
```

---

## Correlation Chain

```
Hardware Snapshot (SNAP-...)
  │
  ├─ measurement_start/end_ts per field
  │
  └─ snapshot_start/end_ts
        │
        ▼
Reader Delivery (CONS-...)
  │
  ├─ consume_start/end_ts
  ├─ callback_status/error
  │
  └─ snapshot_id_consumed
        │
        ▼
Numerical Execution (EXEC-...)
  │
  ├─ execution_start/end_ts
  ├─ backend + device_id + solver_commit
  ├─ CUDA events (per-step)
  ├─ simulation_time_advanced
  │
  └─ numerical_result_hash
        │
        ▼
Representation (REND-...)
  │
  ├─ render_start/end_ts
  ├─ renderer_commit
  ├─ input_execution_id (EXEC-...)
  ├─ input_numerical_hash
  ├─ output_artifact_hash
  │
  └─ solver_validation (ref to independent validation artifact)
```

---

## Next Action (Read-Only)

**Per recommendation:** Do not start implementing `measurement_ts` yet.

**First:** Complete Pass 1 — Full-tree historical inventory of the audit repository covering:
- Producer (`scripts/hw_producer.py`, `acquire_telemetry.py`, `provenance_all.py`)
- Solver execution (`forward/d273/*.py`, `perf_attribution/`, `benchmarks/`)
- Visualization/asset generation (`forward/phase38_visualization_attribution/`, `cpd_quantum_3d_asset_suite.py`)
- Provenance (`provenance_audit/`, `evidence/hw_measurement_contract/`, `evidence/phase37_*`, `evidence/phase38_*`, `evidence/phase39_*`)
- Reader/Consumer (`scripts/hw_producer_reader.py`, `scripts/field_contract_consumer.py`)

**Then:** Pass 2 — Temporal and CUDA implementation audit

**Then:** Pass 3 — Standards-to-requirements matrix (OpenTelemetry, PEP 418, CUDA async, W3C PROV, RO-Crate)

**Then:** Pass 4 — Reconcile and produce final contract with dependency order

---

**End of Extended Temporal Provenance Contract (v2)**

No execution performed. No files modified. Specification updated for research phase.