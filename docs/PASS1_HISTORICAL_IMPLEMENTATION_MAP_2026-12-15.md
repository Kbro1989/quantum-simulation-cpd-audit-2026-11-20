# Pass 1 — Historical Implementation Map (Read-Only Audit)

**Date:** 2026-12-15
**Baseline Commit:** `bfb08b48217ea38a43735978e0f3d1e194ec6567` (main branch)
**Status:** COMPLETE — Read-only, no execution, no modifications
**Purpose:** Full-tree inventory of audit repository classified by temporal pipeline stage

---

## 1. Repository Structure & Evidence Distribution

| Area | Tracked Files | Role in Temporal Pipeline |
|---|---|---|
| `forward/hw_telemetry/` | 69 | Hardware sampling, execution correlation, evidence qualification |
| `forward/d273/` | 13 | CPU, independent-reference, GPU execution records |
| `forward/perf_attribution/` | 32 | CUDA timing, transfers, allocation, sync, performance diagnostics |
| `forward/vortex_gate/` | 9 | Pinned inputs, preflight, diagnosis, reproducibility |
| `scripts/` | 63 | Producers, readers, field consumers, solver instrumentation, rendering |
| `benchmarks/` | 88 | CPU/GPU timing, clock-state, warmup, crossover, environment evidence |
| `probes/` | 18 | Numerical, runtime, consumer-correctness, performance probes |
| `provenance_audit/` | 20 | Environment and CUDA provenance, registries, variable traces |
| `schemas/` | 2 | Hardware snapshot and field-contract schemas |
| `artifacts/` | 16 | Execution, solver, numerical output, lineage records |

**Total tree:** 1,143 files, 140 directories (GitHub recursive tree, `truncated=false`)

---

## 2. Five-Stage Implementation Map

### Stage 1 — Measurement Acquisition

**Primary Sources:**
- `scripts/hw_producer.py` — 13 probes, probe metadata UTC timestamps, CPU `psutil.cpu_percent(interval=0.1)`
- `forward/hw_telemetry/acquire_telemetry.py` — 0.5s sampling, UTC + `time.time()` loop timing
- `forward/hw_telemetry/acquire_telemetry_v2.py` — 1s sampling, parallel NVML/WMI/CuPy
- `forward/hw_telemetry/provenance_all.py` — Consolidated acquisition + provenance, UTC + parallel sampling

**Finding:** Multiple timestamp granularities and sampling semantics. Probe metadata timestamp ≠ per-field measurement interval. CPU probe is interval-based (100ms window), not point observation.

---

### Stage 2 — Snapshot Assembly & Reader Delivery

**Primary Sources:**
- `scripts/hw_producer_reader.py` — LiveReader (1s default interval), stores before callback, swallows exceptions
- `scripts/field_contract_consumer.py` — Extracts values, reuses snapshot timestamp
- `schemas/hw_producer_snapshot_v1.json` — Snapshot schema
- `schemas/hw_producer_field_contract_v1.json` — 88-field contract

**Finding:** Identifiable storage → callback → consumer operations, but schema lacks separate timing per operation. Main location for HD-01 (timestamp inheritance) and HD-03 (error observability). Reader cadence ≠ callback delivery cadence.

---

### Stage 3 — Numerical Execution

**Primary Sources:**
- `forward/d273/` — CPU, independent-reference, GPU execution records (EXEC-D273-*)
- `forward/perf_attribution/attribute_performance.py` — Host `perf_counter()`, CUDA events, explicit sync, H2D/D2H separation, allocation diagnostics
- `benchmarks/perf_comparison.py` — CPU vs GPU benchmarking
- `benchmarks/priority2/p2_profiling_harness.py` — CUDA events + synchronization

**Finding:** Partial T-08 implementation exists across tools (CUDA dispatch, events, sync, transfer). Not yet one consistent execution-time contract. D27.3 execution timestamp ≠ complete execution interval.

---

### Stage 4 — Representation

**Primary Sources:**
- `scripts/phase38_attribution_1d.py` / `2d.py` / `3d.py`
- `scripts/temporal_simulation_evidence_pipeline.py`
- `scripts/phase39_vortex_line_reproduction.py`
- `evidence/phase38_visualization_attribution/` (1d/2d/3d)
- `evidence/phase39_historical_geometry/`

**Finding:** T-10 has substantial foundations — numerical array fingerprints → exact rendered frame hashes. Phase 3.8 records: solver timestep, simulation time, array path/hash/shape/dtype, density transformation, renderer params, output frame path+SHA256, render reproducibility. Gap: consistent temporal boundary + shared correlation model across records.

---

### Stage 5 — Cross-Stage Provenance

**Primary Sources:**
- `artifacts/lineage_manifest.json`
- `artifacts/lineage_chain.json`
- `scripts/run_lineage_instrumentation.py`
- `provenance_audit/`

**Finding:** Multiple local identity systems:
- `HWTEL-*` — hardware telemetry
- `PERFATT-*` — performance attribution
- `EXEC-D273-*` — numerical execution
- `lineage_*` — numerical transformation
- File hashes — representation artifacts

**No single stable identifier propagated across all five stages.**

---

## 3. Important Historical Discoveries

| Discovery | Implication |
|---|---|
| **A. Multiple visualization evidence generations** | `evidence/simulation_visualization/`, `scripts/evidence/simulation_visualization/`, `evidence/phase38_visualization_attribution/`, `evidence/phase39_historical_geometry/` — do not merge; reconcile producers/timestamps/manifests first |
| **B. Rendering lineage > telemetry lineage** | Phase 3.8 links numerical arrays → frame hashes; telemetry has weaker measurement→snapshot→consumer chain. Reuse existing representation lineage. |
| **C. Timing instrumentation is distributed across generations** | 0.5s telemetry, 1s telemetry v2, 1s reader, `perf_counter()`, CUDA events — not interchangeable. Supports T-05, T-06, T-08 as independent requirements. |
| **D. Failure evidence exists but observability inconsistent** | Failed-attempt logs retained; some paths catch exceptions without structured failure propagation. Preserving log ≠ propagating failure state. |
| **E. Repository contains source + generated evidence** | 174 Python, 269 JSON, 171 Markdown + generated assets. Must distinguish producer code, generated outputs, manifests, diagnostics, copied materials. `ALL-FILES.md` lists local env paths not in Git tree. |

---

## 4. Contract-to-Inventory Mapping (13 Defects Located)

| Defect | Historical Locations | Disposition |
|---|---|---|
| D-01 — NA mismatch | `schemas/`, `hw_producer.py`, `field_contract_consumer.py` | Located |
| D-02 — Type validation | Field contract, consumer | Located |
| D-03 — GPU memory | Hardware producer, GPU probes | Located |
| D-04 — Fan RPM unit | GPU producer, field schema | Located |
| D-05 — Reader exceptions | `hw_producer_reader.py` | Located |
| D-06 — Transfer latency | Producer transfer probe, perf attribution | Located |
| D-07 — Git identity | Producer metadata, provenance records | Located |
| D-08 — CPU sampling | Producer CPU probe, telemetry samplers | Located |
| HD-01 — Timestamp inheritance | Producer, reader, field consumer | Located |
| HD-02 — Sampling windows | CPU probes, telemetry acquisition | Located |
| HD-03 — Error observability | Reader, acquisition scripts, execution logs | Located |
| HD-04 — Measurement validity | Evidence qualification, schemas, numerical validation | Located |
| HD-05 — Adaptive rendering qualification | `field_contract_consumer.py`, Phase 3.8, rendering manifests | Located |

"Located" = relevant implementation/evidence area identified. NOT independently reproduced or satisfied.

---

## 5. Repository-State Discrepancy

**Specification files not in tracked tree at `bfb08b4`:**
- `docs/TEMPORAL_PROVENANCE_CONTRACT_V2_2026-12-15.md`
- `docs/TEMPORAL_PROVENANCE_CONTRACT_2026-12-14.md`

These exist locally but are **not in GitHub `main` snapshot**. Cannot verify tracked hashes from this inspection.

---

## 6. Pass 1 Conclusion

The repository **already has much of the machinery** for the extended contract:

1. Multiple hardware measurement producers
2. Snapshot reader + field consumer
3. CUDA execution + performance instrumentation
4. Numerical transformation lineage
5. Numerical-to-rendered-artifact attribution
6. Multiple provenance/execution manifest generations

**Primary problem:** Fragmented temporal semantics and identity propagation — not complete absence of instrumentation.

---

## 7. Mandatory Pass 2 Items

Per audit recommendation, Pass 2 must:

1. **Audit every timestamp field** by actual event boundary and clock source (UTC vs mono vs simulation)
2. **Trace one real execution** from telemetry acquisition → solver result → rendered artifact, recording where identity/temporal continuity breaks
3. **Compare old vs new implementations** of each producer/reader path instead of treating similarly named files as equivalent

---

## 8. Pass 2 Scope Definition

**Pass 2 = Source-level temporal and CUDA audit** (not another filename inventory)

**Target directories:**
- `scripts/` (hw_producer, hw_producer_reader, field_contract_consumer, phase38_*, phase39_*, temporal_simulation_evidence_pipeline)
- `forward/hw_telemetry/` (acquire_telemetry, acquire_telemetry_v2, provenance_all)
- `forward/d273/` (exec_*.py)
- `forward/perf_attribution/` (attribute_performance, diagnostics/)
- `benchmarks/` (perf_comparison, priority2/, g9l_measurement.py)
- `provenance_audit/` (phase1_registry, phase1_final, phase2_variable_traces)
- `artifacts/` (lineage_manifest, lineage_chain)
- `schemas/` (hw_producer_snapshot_v1.json, hw_producer_field_contract_v1.json)
- `evidence/` (hw_measurement_contract/, phase37_*, phase38_*, phase39_*)

**Deliverable:** Existing behavior vs missing contracts matrix, with line-level evidence for each timestamp field, clock source, event boundary, and identity propagation point.

---

**Pass 1 Complete. Ready for Pass 2 authorization.**

No files changed. No code executed. No implementation started.