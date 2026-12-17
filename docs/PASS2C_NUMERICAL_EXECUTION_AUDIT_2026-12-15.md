# Pass 2C — Numerical Execution Layer Audit (Read-Only)

**Date:** 2026-12-15
**Baseline Commit:** `bfb08b48217ea38a43735978e0f3d1e194ec6567` (main)
**Status:** READ-ONLY SOURCE AUDIT — No execution, no modifications
**Scope:** `forward/d273/exec_*.py`, `forward/perf_attribution/attribute_performance.py`, `benchmarks/priority2/p2_profiling_harness.py`

---

## **Deliverable 1: Execution Path Map**

### **Layer 4 — Numerical Execution: Complete Source Map**

| Execution Path | Script | Backend | Device | Key Characteristics |
|---|---|---|---|---|
| **CPU Production** | `forward/d273/exec_a_production_cpu.py` | `numpy` (via `SplitOperatorSolver(backend="numpy")`) | CPU | Uses quantumlab production machinery; per-step observables (KE/PE/total) after `solver.step()` |
| **CPU Independent** | `forward/d273/exec_b_reference_independent.py` | Pure NumPy FFT (no quantumlab) | CPU | Standalone split-step Fourier; shares only `common.INPUTS` + fingerprinting |
| **GPU Production** | `forward/d273/exec_c_production_gpu.py` | `cupy` (via `SplitOperatorSolver(backend="cupy", device_id=0)`) | GPU (device 0) | Uses quantumlab; `cp.cuda.Stream.null.synchronize()` before readback; converts to NumPy for observables |

### **Dispatch & Step Flow**

```
CPU Production (exec_a):
  SplitOperatorSolver(backend="numpy")
  → for step in steps:
       psi = solver.step(psi)          # Host computation
       observables(psi)                # Immediate (no sync needed)

CPU Independent (exec_b):
  step_split_fourier(psi, x, k, dx, dk, dt, hbar, m, V)  # Pure NumPy FFT
  → observables(psi, x, k, dx, dk, V, inp)               # Direct computation

GPU Production (exec_c):
  SplitOperatorSolver(backend="cupy", device_id=0)
  → for step in steps:
       psi = solver.step(psi)          # Kernel launch (async)
       cp.cuda.Stream.null.synchronize()  # EXPLICIT SYNC before readback
       host_psi = WaveFunction1D(grid, np.asarray(psi.psi))  # D2H transfer
       observables(host_psi)           # Host computation on transferred data
```

### **Synchronization & Result Handling**

| Path | Synchronization | Result Readback | Numerical Validation |
|---|---|---|---|
| CPU Production | None (synchronous) | Immediate | Per-step KE/PE/total, conservation residual, all_finite |
| CPU Independent | None (synchronous) | Immediate | Same as CPU production |
| GPU Production | **`cp.cuda.Stream.null.synchronize()` per step** | `np.asarray(psi.psi)` (D2H) | Same observables computed on host after transfer |

**Key Finding:** GPU path has **explicit synchronization boundary** (`synchronize()` before `np.asarray()`). CPU paths have implicit synchronization (synchronous execution).

---

## **Deliverable 2: Timing Semantics Matrix**

### **Exec_A / Exec_C (D27.3 Executions)**

| Timing Element | Clock | Start Boundary | End Boundary | Unit | Scope | Validity |
|---|---|---|---|---|---|---|
| **Execution timestamp** | UTC (`datetime.now(timezone.utc)`) | Script start | Script end | ISO 8601 | Whole run | Source-confirmed |
| **Per-step observables** | None recorded | `solver.step()` start | `solver.step()` end | N/A | Per step | **NOT TIMED** — only numerical values recorded |
| **GPU synchronize** | N/A (barrier) | Kernel launch queue | Device completion | N/A | Per step | Source-confirmed (`synchronize()` call) |
| **GPU D2H transfer** | N/A | `np.asarray()` call | Host array ready | N/A | Per step | Source-confirmed (implicit in `np.asarray()`) |

### **Perf Attribution (`attribute_performance.py`)**

| Timing Element | Clock | Start Boundary | End Boundary | Unit | Scope | Validity |
|---|---|---|---|---|---|---|
| **Host wall-clock (per step)** | `time.perf_counter()` | Before `solver.step()` | After `synchronize()` | seconds | Per step (200) | Source-confirmed |
| **CUDA event (per step)** | CUDA event API | `start_evt.record()` | `end_evt.record()` + `synchronize()` | milliseconds | Per step (200) | Source-confirmed |
| **Host wall-clock (total)** | `time.perf_counter()` | Before loop | After loop | seconds | 200 steps | Source-confirmed |
| **CPU baseline** | `time.perf_counter()` | Before `evolve(200)` | After `evolve(200)` | seconds | 200 steps | Source-confirmed |
| **Warmup** | `time.perf_counter()` | Not measured | Not measured | N/A | 10 steps | Discarded |

**Attribution Computed:**
- `gpu_host_vs_cuda_overhead_sec` = `host_avg_step - cuda_event_avg_step`
- `host_vs_cuda_ratio` = `host_avg_step / cuda_event_avg_step`
- `gpu_vs_cpu_ratio` = `host_avg_step / (cpu_time / 200)`

### **P2 Profiling Harness (`p2_profiling_harness.py`)**

| Timing Element | Clock | Start Boundary | End Boundary | Unit | Scope | Validity |
|---|---|---|---|---|---|---|
| **H2D transfer** | `time.perf_counter()` | Before `cp.asarray()` | After `synchronize()` | seconds | Per measurement | Source-confirmed |
| **Kernel (CUDA event)** | CUDA event API | `start_evt.record()` | `end_evt.record()` + `synchronize()` | seconds | Per measurement | Source-confirmed |
| **Kernel (wall-clock)** | `time.perf_counter()` | Before loop | After `synchronize()` | seconds | Per measurement | Source-confirmed |
| **D2H transfer** | `time.perf_counter()` | Before `cp.asnumpy()` | After `synchronize()` | seconds | Per measurement | Source-confirmed |
| **E2E step_sequence** | `time.perf_counter()` | Before `step_sequence()` | After `synchronize()` | seconds | Per measurement | Source-confirmed |
| **Telemetry correlation** | `time.perf_counter()` | `host_perf_counter` in sample | N/A | seconds | Continuous (0.2s interval) | Source-confirmed |

### **Critical Timing Distinctions (Source-Confirmed)**

| Distinction | Implemented? | Evidence |
|---|---|---|
| **CUDA event ≠ host wall-clock** | ✅ | Separate `run_with_cuda_events()` vs `run_host_timing_only()` |
| **Dispatch vs execution vs sync** | ⚠️ PARTIAL | CUDA event measures `record()` to `synchronize()`; dispatch not isolated |
| **H2D/D2H separated from kernel** | ✅ | P2 harness explicitly measures `h2d_s`, `kernel_cuda_event_s`, `d2h_s`, `e2e_step_sequence_s` |
| **Warmup excluded from measurement** | ✅ | 10 warmup steps discarded in all timing functions |
| **Cold vs stabilized clock** | ✅ | P2 harness: Condition A (idle-gap) vs Condition B (stabilized burst) |

---

## **Deliverable 3: CUDA Qualification Matrix**

### **Qualification Stages (Per Source Code)**

| Stage | Exec_C | Perf Attribution | P2 Harness | Status |
|---|---|---|---|---|
| **1. CuPy Import** | `import cupy as cp` (line 16) | `import cupy as cp` (line 77) | `import cupy as cp` (line 48) | Source-confirmed |
| **2. Device Discovery** | `cp.cuda.runtime.getDeviceCount()` | `cp.cuda.runtime.getDeviceCount()` | `cp.cuda.runtime.getDeviceCount()` | Source-confirmed |
| **3. Device Properties** | `getDeviceProperties(0)` → name, cc, MP count, clock rate | Same | Same + `get_backend()` | Source-confirmed |
| **4. CUDA Driver/Runtime** | `driverGetVersion()`, `runtimeGetVersion()` | Not in timing paths | Explicit in `verify_gpu_environment()` | Source-confirmed |
| **5. NVRTC** | Not tested | Not tested | **Explicitly verified** (`cp.cuda.nvrtc.getVersion()`) | Source-confirmed (P2 only) |
| **6. cuFFT** | Not tested | Not tested | **Explicitly verified** (`cp_fft.fftn()`) | Source-confirmed (P2 only) |
| **7. Kernel Dispatch** | `solver.step(psi)` (via SplitOperatorSolver) | Same | `solver_gpu._step_gpu_internal()` | Source-confirmed |
| **8. Synchronization** | `cp.cuda.Stream.null.synchronize()` per step | `end_evt.synchronize()` per step | `synchronize()` in all timing paths | Source-confirmed |
| **8a. Stream sync vs event sync** | Stream sync (host waits for stream) | Event sync (measures device elapsed) | Both used | Source-confirmed |
| **9. H2D Transfer** | Implicit in `np.asarray(psi.psi)` | Not separately measured | **Explicitly measured** (`h2d_s`) | P2 only |
| **10. D2H Transfer** | Implicit in `np.asarray(psi.psi)` | Not separately measured | **Explicitly measured** (`d2h_s`) | P2 only |
| **11. Actual Execution Evidence** | **Per-step sync + D2H + observables** | CUDA event per step + host wall-clock | CUDA event + wall-clock + H2D/D2H separated | Source-confirmed |

### **GPU Execution Evidence Classification**

| Evidence Type | Exec_C | Perf Attribution | P2 Harness |
|---|---|---|---|
| **Device residency** | Implied (backend="cupy") | Implied | Explicit `solver_gpu.backend == "cupy"` check |
| **Kernel launch** | `solver.step()` → kernel | `solver.step()` → kernel | `_step_gpu_internal()` → kernel |
| **Synchronization** | ✅ Stream sync per step | ✅ Event sync per step | ✅ Both |
| **Numerical validation** | ✅ Per-step observables + conservation | ❌ Only energy recorded | ✅ CPU/GPU rel_error (L2 norm) |
| **Timing decomposition** | ❌ None | ✅ Host vs CUDA event | ✅ H2D / Kernel / D2H / E2E |

**Key Gap:** Exec_C and Perf Attribution **do not separate H2D/D2H from kernel execution** in their primary timing paths. Only P2 harness does this decomposition.

---

## **Deliverable 4: Provenance Gap Register**

### **Identity & Correlation Gaps**

| Gap ID | Missing Element | Affected Paths | Impact |
|---|---|---|---|
| **PG-01** | No per-step `measurement_ts` (UTC/mono) | Exec_A, Exec_B, Exec_C | Cannot establish temporal coherence of numerical observables |
| **PG-02** | No per-step timing in D27.3 executions | Exec_A, Exec_B, Exec_C | Numerical observables have no duration metadata |
| **PG-03** | No unified correlation ID across CPU/GPU/Independent | Exec_A, Exec_B, Exec_C | Cannot trace same input through three execution paths |
| **PG-04** | `source_commit` points to PRODUCTION_ROOT, not audit repo | Exec_A, Exec_C | Provenance ambiguity: which commit actually produced the result? |
| **PG-05** | `environment_identity()` uses `sys.executable` at import time | Exec_A, Exec_B, Exec_C | If run via different interpreter than intended, misleading |
| **PG-06** | No backend identity in timing records | Exec_A, Exec_B, Exec_C | Timing records don't self-identify numpy vs cupy |
| **PG-07** | Perf Attribution `RUN_ID` not propagated to D27.3 records | Perf Attribution, D27.3 | Cannot correlate performance run with execution records |
| **PG-08** | P2 harness `epoch_label` not in D27.3 / Perf Attribution | All | No cross-referencing between profiling and execution |
| **PG-09** | Telemetry sampler (`nvidia-smi`) not correlated with CUDA events | P2 harness | Cannot correlate SM clocks/power with kernel timing |
| **PG-10** | CPU/GPU numerical equivalence only in P2 harness | P2 harness only | Exec_A vs Exec_C numerical comparison not automated |

### **Timestamp Gaps (Temporal Contract)**

| Contract Requirement | Exec_A | Exec_B | Exec_C | Perf Attr | P2 Harness |
|---|---|---|---|---|---|
| `execution_start_ts` (UTC) | ❌ | ❌ | ❌ | ✅ (`RUN_ID` timestamp) | ✅ |
| `execution_end_ts` (UTC) | ✅ (`timestamp_utc`) | ✅ | ✅ | ✅ (report timestamp) | ✅ |
| `execution_start_ts` (mono) | ❌ | ❌ | ❌ | ❌ | ❌ |
| `execution_end_ts` (mono) | ❌ | ❌ | ❌ | ❌ | ❌ |
| Per-step `measurement_ts` | ❌ | ❌ | ❌ | ✅ (CUDA event per step) | ✅ (CUDA event per step) |
| Per-step `duration` | ❌ | ❌ | ❌ | ✅ (CUDA event elapsed) | ✅ (CUDA event + wall) |
| H2D/D2H timing | ❌ | ❌ | ❌ | ❌ | ✅ |
| Warmup exclusion | ✅ (not in record) | ✅ | ✅ | ✅ (10 steps discarded) | ✅ |

### **Artifact Linkage Gaps**

| Gap | Description |
|---|---|
| **AG-01** | D27.3 records contain `script_sha256` but no `input_fingerprint` in filename — cannot auto-match |
| **AG-02** | Perf Attribution report has `environment_identity.json` but not linked to execution records |
| **AG-03** | P2 harness output has `environment` + `profiles` but no link to D27.3 or Perf Attribution runs |
| **AG-04** | Historical Phase 3.7/3.8 records use different ID schemes (`EXEC-D273-*`, `PERFATT-*`, `lineage_*`) — no unified correlation |

---

## **Deliverable 5: Temporal Contract Reconciliation**

### **Pass 2A/2B Requirements vs Numerical Layer (Layer 4)**

| Requirement (from Pass 2A/2B) | Layer 4 Status | Evidence |
|---|---|---|
| **T-05: Clock identity & calibration** | ⚠️ PARTIAL | UTC timestamps on records; `perf_counter()` for durations; CUDA events for device timing; **no monotonic timestamps on execution records** |
| **T-06: Measurement windows** | ❌ ABSENT | No per-step measurement windows; CPU/GPU observables have no acquisition metadata |
| **T-07: Event correlation** | ❌ ABSENT | No stable ID propagated across CPU/GPU/Independent/Perf/P2 |
| **T-08: Async completion** | ✅ SATISFIED (GPU) | Exec_C: `synchronize()` per step; Perf: CUDA events; P2: CUDA events + stream sync |
| **T-09: Failure propagation** | ❌ ABSENT | No error handling in execution paths; exceptions crash (no NA sentinel) |
| **T-10: Artifact lineage** | ⚠️ PARTIAL | `script_sha256`, `input_fingerprint`, `source_commit` in records; **but no cross-stage linkage** |

### **Pass 2A/2B Hardware Layer Gaps — Layer 4 Coverage**

| Hardware Gap | Layer 4 Mitigation |
|---|---|
| **No per-field `measurement_ts`** | Layer 4 has NO per-step timestamps at all |
| **No `measurement_interval_ms`** | Layer 4 has NO per-step intervals |
| **No `temporal_coherence` flag** | Layer 4 has no coherence concept |
| **CPU sampling window (two 100ms intervals)** | Layer 4 CPU execution is synchronous — no sampling window issue |
| **GPU unit mismatches (fan RPM, pstate)** | N/A — Layer 4 doesn't measure hardware telemetry |
| **Reader swallows exceptions** | Layer 4 executions crash on error (no silent failure) — **better observability** |

### **Layer 4 vs Layer 1-3 Temporal Continuity**

| Boundary | Layer 3 (Reader) → Layer 4 (Execution) | Layer 4 → Layer 5 (Representation) |
|---|---|---|
| **Timestamp handoff** | Reader has `consume_ts`; Execution has `timestamp_utc` (end) | Execution has `timestamp_utc`; Phase 3.8 has render timestamps |
| **Identity handoff** | No shared ID | Phase 3.8 links numerical hash → render hash |
| **Failure propagation** | Reader swallows; Execution crashes | Unknown (Phase 3.8 not audited here) |
| **Temporal coherence** | Reader interval ≠ Execution step time | Not audited |

---

## **Classification Summary**

| Finding | Classification | Basis |
|---|---|---|
| Three execution paths (CPU prod, CPU independent, GPU prod) | **Source-confirmed** | Direct source inspection at `bfb08b4` |
| GPU path has explicit `synchronize()` per step | **Source-confirmed** | `exec_c_production_gpu.py` line 63 |
| Perf Attribution separates host wall-clock vs CUDA events | **Source-confirmed** | `attribute_performance.py` functions |
| P2 harness separates H2D/Kernel/D2H/E2E | **Source-confirmed** | `p2_profiling_harness.py` `measure_single_separated()` |
| CUDA event timing ≠ host wall-clock | **Source-confirmed** | Two separate measurement functions |
| Warmup excluded in all timing paths | **Source-confirmed** | All three have warmup loops before measurement |
| No per-step timestamps in D27.3 records | **Source-confirmed** | Record structure lacks timing fields |
| No unified correlation IDs | **Source-confirmed** | Record schemas lack cross-referencing fields |
| `source_commit` points to production repo | **Source-confirmed** | `common.py` `source_commit()` uses `PRODUCTION_ROOT` |
| No H2D/D2H separation in Exec_C/Perf | **Source-confirmed** | Timing functions don't isolate transfers |
| NVRTC/cuFFT explicitly verified only in P2 | **Source-confirmed** | `verify_gpu_environment()` in P2 harness |
| CPU/GPU numerical equivalence only in P2 | **Source-confirmed** | `rel_error` computation in P2 harness |
| Historical baselines (Nov 2026) separate from current | **Historically reported** | Prior audit docs, not re-verified here |
| 36× vs 9.64× speedup claims | **Historically reported** | Prior reports, not source-confirmed in current tree |
| GPU execution actually occurred historically | **Historically reported** | Phase 3.7 artifacts exist, not re-executed |
| Current CuPy import fails everywhere | **Runtime-confirmed** | Dec 15 diagnostic (external to this audit) |

---

## **Pass 2C Conclusions**

### **Layer 4 (Numerical Execution) Strengths**
1. **Three independent execution implementations** (CPU prod, CPU independent, GPU prod) sharing only inputs
2. **Explicit GPU synchronization** in production GPU path (`synchronize()` per step)
3. **Perf Attribution properly separates** host wall-clock vs CUDA event timing
4. **P2 harness achieves full decomposition** (H2D, kernel event, kernel wall, D2H, E2E)
5. **Warmup excluded** in all timing paths
6. **Numerical validation** (conservation, finiteness) in D27.3 records

### **Layer 4 Critical Gaps for Temporal Contract**
1. **No per-step measurement timestamps** (UTC or monotonic) in D27.3 executions
2. **No monotonic timestamps** on any execution records
3. **No unified correlation IDs** across CPU/GPU/Independent/Perf/P2
4. **No H2D/D2H separation** in primary execution timing (only in P2 harness)
5. **No failure observability** — exceptions crash, no NA sentinel
6. **Provenance ambiguity** — `source_commit` points to production repo, not audit repo

### **Can Layer 4 Close Layer 1-3 Temporal Gaps?**

| Layer 1-3 Gap | Layer 4 Contribution |
|---|---|
| No per-field `measurement_ts` | **NO** — Layer 4 has NO per-step timestamps |
| No `measurement_interval_ms` | **NO** — Layer 4 has NO per-step intervals |
| No `temporal_coherence` | **NO** — Layer 4 has no coherence concept |
| CPU sampling incoherence | **N/A** — Layer 4 CPU is synchronous |
| Reader failure swallowing | **BETTER** — Layer 4 crashes visibly |
| GPU unit mismatches | **N/A** — Layer 4 doesn't measure telemetry |

**Verdict:** Layer 4 **does not close** the temporal gaps from Layers 1-3. It has its own temporal completeness issues (no per-step timestamps, no correlation IDs). The P2 harness is the only component with sufficient timing decomposition, but it's a separate profiling tool, not integrated into the execution record pipeline.

---

## **Next Steps (Pass 2D-2F)**

| Pass | Focus | Depends On |
|---|---|---|
| **2D** | Reconcile Phase 3.8/3.9 numerical-to-render lineage | Phase 3.8/3.9 source inspection |
| **2E** | Map to PROV / OpenTelemetry / RO-Crate 1.3 | Standards review |
| **2F** | Revise temporal contract with implementation dependencies | All Pass 2 findings |

**No implementation authorized.** This completes the read-only source audit of Layer 4.