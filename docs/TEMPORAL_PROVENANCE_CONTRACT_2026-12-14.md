# Temporal Provenance Contract — Hardware → Representation Chain

**Status:** SPECIFICATION (READ-ONLY) — No execution, no modifications until authorized
**Date:** 2026-12-14
**Source:** External review refining three timestamps to four, plus three additional requirements
**Purpose:** Formalize the temporal chain from physical measurement through snapshot, consumption, and rendering

---

## 1. Four Timestamp Boundaries

| Timestamp | Meaning | Clock | Domain |
|---|---|---|---|
| `measurement_ts` | When an individual measurement was acquired | UTC + monotonic | Producer |
| `snapshot_ts` | When the assembled hardware snapshot was finalized | UTC + monotonic | Producer |
| `consume_ts` | When the reader delivered the snapshot to its consumer | UTC + monotonic | Reader |
| `render_ts` | When the output representation was actually produced | UTC + monotonic | Consumer / Renderer |

**Clock justification:**
- **UTC** establishes chronological provenance across machines (ordering across processes/hosts)
- **Monotonic** (`time.monotonic()`, `time.perf_counter()`) establishes elapsed durations without wall-clock adjustments corrupting measurements (ordering within a process, drift-free intervals)

Both clocks must be recorded. UTC alone breaks under NTP/step adjustments. Monotonic alone cannot order across machines.

---

## 2. Temporal Pipeline (Data Flow with Timestamps)

```
PHYSICAL HARDWARE
  CPU · GPU · VRAM · RAM · clocks · thermals
  │
  ├─ measurement_ts per field  ← NEW (currently missing)
  │
PRODUCER
  Individual measurements + provenance
  │
  ├─ snapshot_ts = timestamp_utc  ← EXISTS
  │
SNAPSHOT / FIELD CONTRACT
  Typed values · NA semantics · measurement age  ← measurement_age per field (NEW)
  │
  ├─ consume_ts  ← NEW (currently missing)
  │
CREATIVE CONSUMER
  Adaptive quality · simulation representation · geometry
  │
  ├─ render_ts  ← NEW (currently missing)
  │
OUTPUT OBJECT / RENDER
  Meshes · fluid representations · quantum visualizations · serialized artifacts
```

### Current State Verification

| Timestamp | Exists? | Where |
|---|---|---|
| `measurement_ts` | **NO** | Absent across all files |
| `snapshot_ts` (`timestamp_utc`) | **YES** | `hw_producer.py`, `hw_measurement_contract.py`, `acquire_telemetry.py`, `provenance_all.py`, `forward/d273/*.py`, benchmarks |
| `consume_ts` | **NO** | Absent across all files |
| `render_ts` | **NO** | Absent across all files |

**Gap:** Only the middle timestamp (snapshot) exists. The outer boundaries (measurement, consume, render) are unrecorded.

---

## 3. Three Additional Requirements

### A. Measurement Coherence

**Problem:** A snapshot containing CPU data acquired at one instant and GPU data acquired substantially later is not necessarily a simultaneous hardware state. Current implementation calls probes sequentially and assigns one `timestamp_utc` to the whole snapshot, implying simultaneity that may not hold.

**Requirement:**
1. Record `measurement_interval` per field or per probe (duration of that probe's acquisition window)
2. Record `measurement_age` per field (`snapshot_ts - measurement_ts` at assembly time)
3. Do not silently imply simultaneity — expose the temporal spread
4. Define a maximum allowed spread (e.g., < 500ms) for "coherent snapshot"; beyond that, mark as `temporal_coherence: "mixed"` with per-field ages

**Implementation sketch:**
```python
# In hw_producer.py, per probe
def probe_gpu_detailed() -> dict:
    t_start = time.monotonic()
    # ... acquire nvidia-smi data ...
    t_end = time.monotonic()
    return {
        "value": {...},
        "measurement_ts_utc": datetime.now(timezone.utc).isoformat(),
        "measurement_ts_mono": t_start,  # or t_start-to-t_end
        "measurement_interval_ms": (t_end - t_start) * 1000,
    }

# In snapshot() assembly
fields = {}
for probe_name, probe_fn in probes.items():
    fields[probe_name] = probe_fn()
snapshot_ts = time.monotonic()
# Compute per-field measurement_age = snapshot_ts - field.measurement_ts_mono
# If max(age) > threshold, add "temporal_coherence": "mixed" with details
```

**Files affected:** `scripts/hw_producer.py` (all probe functions), `scripts/hw_producer_reader.py` (on receipt), `schemas/hw_producer_field_contract_v1.json` (add `measurement_ts`, `measurement_age_ms`, `temporal_coherence` fields)

**Acceptance test:** Snapshot with CPU probe 0ms and GPU probe 200ms must show `temporal_coherence: "mixed"` and per-field ages 0ms/200ms.

---

### B. GPU Asynchronous Execution

**Problem:** CUDA event timing, host wall-clock timing, and actual completion time are different measurements. Synchronization must be explicit and included in the appropriate timing boundary.

**Current state:** The audit repo has extensive CUDA event timing and `Stream.null.synchronize()` calls, but the methodology varies:
- `forward/d273/exec_c_production_gpu.py`: syncs before readback (`synchronize_before_readback: True`)
- `benchmarks/priority2/p2_profiling_harness.py`: CUDA events with sync before/after
- `forward/perf_attribution/attribute_performance.py`: `run_with_cuda_events()` syncs at boundaries
- Diagnostics (`diagnose_checkpoint_cadence_final.py`): v4 fixed by synchronizing before t1 in every timed region

**Requirement:**
1. Every timed GPU region must end with explicit synchronization before stopping the clock
2. Distinguish three measurements:
   - **Kernel execution time** (CUDA event between launches, sync after event)
   - **Host wall-clock per step** (includes async queueing, sync before stop)
   - **Full pipeline time** (sync before final stop)
3. Record which measurement method was used per timing region
4. Explicitly include synchronization overhead in the reported boundary (or exclude it with clear labeling)

**Files affected:** `forward/perf_attribution/attribute_performance.py`, `forward/d273/exec_c_production_gpu.py`, `benchmarks/priority2/p2_profiling_harness.py`, `forward/hw_telemetry/provenance_all.py`, all diagnostics

**Acceptance test:** Run GPU timing with and without explicit sync; verify sync-inclusive and sync-exclusive methods produce documented differences and are labeled correctly.

---

### C. Rendering is Not Simulation

**Problem:** The output-object construction and rendering layers must retain their own provenance. A visually impressive result cannot validate the numerical solver that generated its input.

**Requirement:**
1. `render_ts` must be recorded independently of the solver/snapshot timestamps
2. Renderer provenance must identify: input snapshot/source hash, render timestamp, rendering method/parameters, output format/hash
3. Numerical solver correctness must be validated independently of visual output
4. Any claim linking visual output to numerical correctness must cite the solver validation, not the render

**Files affected:** Any renderer/output producer (currently in `forward/phase38_visualization_attribution/` and similar); `scripts/field_contract_consumer.py` (adaptive quality changes representation, not numerics — must not alter `render_ts` of solver output)

**Acceptance test:** Render the same numerical input with different quality settings; verify `render_ts` differs per render and solver output hash remains unchanged.

---

## 4. Temporal Contract Schema (Proposed)

```json
{
  "$schema": "temporal_contract_v1",
  "snapshot": {
    "snapshot_id": "string",
    "snapshot_ts_utc": "ISO 8601",
    "snapshot_ts_mono": "float (seconds since boot)",
    "producer_id": "string",
    "producer_commit": "string",
    "temporal_coherence": "coherent | mixed | degraded",
    "max_measurement_age_ms": "number",
    "fields": {
      "<field_path>": {
        "measurement_ts_utc": "ISO 8601",
        "measurement_ts_mono": "float",
        "measurement_interval_ms": "number",
        "measurement_age_ms_at_snapshot": "number",
        "value": "any | NA",
        "na_reason": "string | null",
        "source": "string (probe/module name)"
      }
    }
  },
  "consumption": {
    "consume_ts_utc": "ISO 8601",
    "consume_ts_mono": "float",
    "consumer_id": "string",
    "consumer_commit": "string",
    "snapshot_id_consumed": "string",
    "snapshot_ts_utc_consumed": "ISO 8601",
    "consume_latency_ms": "number"
  },
  "rendering": {
    "render_ts_utc": "ISO 8601",
    "render_ts_mono": "float",
    "renderer_id": "string",
    "renderer_commit": "string",
    "input_snapshot_id": "string",
    "input_snapshot_ts_utc": "ISO 8601",
    "render_latency_ms": "number",
    "output_hash": "string",
    "output_format": "string",
    "solver_validation": {
      "validated": "boolean",
      "validation_ref": "string (path/hash to solver validation artifact)",
      "solver_commit": "string"
    }
  }
}
```

---

## 5. Migration Path (No Execution)

### Phase 1: Contract Definition
- Define four timestamps in `schemas/hw_producer_snapshot_v1.json`
- Add `measurement_ts`, `consume_ts`, `render_ts` as optional fields (backwards compatible)
- Document clock requirements (UTC + mono)

### Phase 2: Producer Instrumentation (Phase 1 of remediation)
- Add `measurement_ts` per field in `hw_producer.py` probes
- Compute `measurement_age_ms` at snapshot assembly
- Compute `temporal_coherence` per snapshot
- Add `monotonic` timestamps alongside UTC

### Phase 3: Reader Consumption
- Record `consume_ts` when snapshot is delivered to consumer
- Store in reader state or callback metadata

### Phase 4: Consumer/Renderer
- Record `render_ts` in output artifacts
- Include `solver_validation` reference (separate validation artifact)

### Phase 5: Verification
- Test: snapshot with non-simultaneous probes → `temporal_coherence: "mixed"`
- Test: reader delivery → `consume_ts` present
- Test: render → `render_ts` present, `solver_validation` attached
- Test: sync-inclusive vs sync-exclusive GPU timing → labeled correctly

---

## 6. Preservation Notes

**Preserve as-is:**
- `timestamp_utc` (rename to `snapshot_ts_utc` for clarity, but keep compatibility)
- All existing probe implementations
- NA sentinel semantics
- 88-field contract (extend, don't replace)

**Do not change:**
- Producer/reader separation
- NA semantics (missing = null with reason, never zero)
- 88-field count (extend to 88+temporal fields, not replace)
- Numerical solver methodology (timing diagnostics are separate)
- Production/audit repo separation

**New artifacts required:**
- `schemas/temporal_contract_v1.json` (schema definition)
- `scripts/temporal_provenance.py` (timestamp computation helpers, if standalone)
- `tests/test_temporal_contract.py` (verification)

---

## 7. Acceptance Gates

| Gate | Test | Pass Criteria |
|---|---|---|
| T1 | Four timestamps present | `measurement_ts`, `snapshot_ts`, `consume_ts`, `render_ts` all recorded in sample artifact |
| T2 | Both clocks | UTC and mono present per timestamp |
| T3 | Measurement coherence | Non-simultaneous probes produce `temporal_coherence: "mixed"` with per-field ages |
| T4 | GPU sync explicit | Every timed region has sync boundary; method labeled |
| T5 | Render ≠ solver | Render carries `solver_validation` reference; render differs from solver output hash |
| T6 | Backwards compatibility | Existing snapshots parse with new schema (old fields preserved, new optional) |
| T7 | Monotonic vs UTC | Monotonic elapsed time stable across clock adjustments (tested with simulated step) |

---

## 8. Dependency on D-01 through D-08

The temporal contract **depends on** prior defect fixes:

- **D-01 (NA):** `measurement_ts` must be present even when value is NA (measurement happened, result unavailable)
- **D-02 (Type validation):** Temporal fields must validate as strings/floats/null
- **D-03 (GPU memory):** Not directly dependent, but `gpu_thermals` output must carry per-field timestamps
- **D-04 (Fan speed):** Not temporal
- **D-05 (Reader validation):** `consume_ts` should be set before or during validation
- **D-06 (Transfer latency):** `measurement_interval_ms` for transfer probe must exclude alloc/sync (per D-06 fix)
- **D-07 (Git identity):** `producer_commit` and `renderer_commit` must be reliable
- **D-08 (CPU sampling):** `measurement_ts` per CPU field essential; different sampling mechanisms must carry their own timestamps

**Recommended order:** D-01 → D-02 → D-08 (producer measurement timestamps) → D-06 (transfer probe interval) → temporal contract Phase 2 (producer instrumentation) → Phase 3 (reader consume_ts) → Phase 4 (render_ts)

---

## 9. Summary of Unmapped Requirements

| Requirement | Current State | Target |
|---|---|---|
| `measurement_ts` per field | MISSING | Add to all probe outputs |
| `consume_ts` | MISSING | Add to `LiveReader` delivery |
| `render_ts` | MISSING | Add to output artifacts |
| `measurement_age_ms` | MISSING | Compute at snapshot assembly |
| `temporal_coherence` | MISSING | Compute from max(age) |
| Monotonic timestamps | PARTIAL (`perf_counter` in timing, not in snapshots) | Add to snapshot fields |
| Explicit GPU sync in timed regions | INCONSISTENT (some files fixed, others not) | Standardize across all timing |
| `solver_validation` in render | MISSING | Add to renderer output |
| Render ≠ solver provenance | MISSING | Separate validation reference |

---

**End of Temporal Provenance Contract Specification**

No execution performed. No files modified. Specification ready for review.