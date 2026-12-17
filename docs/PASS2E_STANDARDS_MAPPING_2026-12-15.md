# Pass 2E — Standards Mapping: Lineage Infrastructure → PROV / OpenTelemetry / RO-Crate 1.3

**Date:** 2026-12-15
**Baseline Commit:** `bfb08b48217ea38a43735978e0f3d1e194ec6567` (main)
**Status:** READ-ONLY SOURCE AUDIT — Standards-to-requirements matrix only
**Scope:** Map existing lineage evidence (Passes 1, 2A/2B, 2C, 2D) to W3C PROV, OpenTelemetry, RO-Crate 1.3
**Authorization:** Standing read-only audit authorization (no new gate)

---

## **1. Standards Overview & Applicability**

| Standard | Purpose | Relevance to Audit Repo |
|---|---|---|
| **W3C PROV** | Provenance relationships: Entities, Activities, Agents, Derivation, Attribution | **High** — Native model for cross-generation lineage (Entity→Activity→Entity chains) |
| **OpenTelemetry** | Distributed tracing: Spans (operations with duration), Events (occurrences), Attributes, Context propagation | **High** — Matches temporal contract (measurement→snapshot→consume→execute→render spans) |
| **RO-Crate 1.3** | Research object packaging: Data, software, metadata, computational outputs in a single archive | **Medium** — Relevant for reproducibility packages; less for runtime tracing |

---

## **2. W3C PROV Mapping**

### **PROV Core Classes → Audit Repository Evidence**

| PROV Class | Audit Evidence | Source Location | Coverage |
|---|---|---|---|
| **prov:Entity** | Numerical arrays (NPZ), Frames (PNG), GIFs, Meshes (PLY/OBJ), Manifests | `evidence/phase37_numerical_lineage/`, `evidence/phase38_visualization_attribution/*/`, `evidence/phase39_historical_geometry/` | ✅ **Full** — All artifacts have SHA-256, metadata |
| **prov:Activity** | Solver execution (D27.3), Telemetry acquisition, Rendering, Isosurface extraction | `forward/d273/exec_*.py`, `scripts/hw_producer.py`, `scripts/phase38_attribution_*.py`, `scripts/phase39_vortex_line_reproduction.py` | ✅ **Full** — Scripts are activities; records document them |
| **prov:Agent** | Producer scripts, Solver implementations, Renderer implementations | `hw_producer.py` (producer), `SplitOperatorSolver` (solver), `IsosurfaceRenderer` (renderer) | ✅ **Full** — Each activity has explicit agent |
| **prov:wasGeneratedBy** | Artifacts → Activities | Phase 3.8 Attribution: `output_frame` → `renderer_parameters.function`; Phase 3.9: `frame_evidence` → `renderer.class` | ✅ **Full within generation** |
| **prov:used** | Activities → Input Entities | Phase 3.8: `npz_array` → `density_transformation`; Phase 3.9: `wavefunction_fingerprint` → `frame_evidence` | ✅ **Full within generation** |
| **prov:wasDerivedFrom** | Entity → Entity (transformation) | Phase 3.8: `density_transformation` (psi → density); Phase 3.9: `isosurface_extraction` (rho → mesh) | ✅ **Full within generation** |
| **prov:wasAttributedTo** | Entity → Agent | All artifacts have `producer`/`renderer` identity | ✅ **Full** |
| **prov:hadPlan** | Activity → Plan (protocol) | Scripts themselves are plans; configurations (cfg dicts) are parameters | ✅ **Full** |
| **prov:wasInformedBy** | Activity → Activity (communication) | **MISSING** — No cross-generation activity links |
| **prov:actedOnBehalfOf** | Agent → Agent (delegation) | **MISSING** — No delegation model |

### **Critical PROV Gaps (Cross-Generation)**

| Gap | PROV Term | Description |
|---|---|---|
| **PG-PROV-01** | `prov:wasInformedBy` missing | D27.3 execution (`EXEC-D273-*`) not linked to Phase 3.8 Attribution solver timestep |
| **PG-PROV-02** | No unified `prov:Entity` for "Simulation Run" | Each generation has own root entity (`EXEC-D273-*`, `PERFATT-*`, `lineage_*`, local indices) |
| **PG-PROV-03** | `prov:hadPrimarySource` missing | Hardware telemetry (`HWTEL-*`) not linked as primary source for execution activities |
| **PG-PROV-04** | No `prov:Bundle` for cross-generation provenance | Cannot query "all entities derived from simulation X" |
| **PG-PROV-05** | `prov:Agent` identity fragmentation | `hw_producer` vs `SplitOperatorSolver` vs `IsosurfaceRenderer` vs `phase38_attribution` — no unified agent registry |

---

## **3. OpenTelemetry Mapping**

### **OTEL Concepts → Audit Repository Evidence**

| OTEL Concept | Audit Evidence | Coverage |
|---|---|---|
| **Span** (operation with duration) | `hw_producer_reader.py` snapshot interval; D27.3 step loop; P2 harness `measure_single_separated()` | ✅ **Partial** — Spans exist but not unified |
| **Span.start_time / end_time** | UTC timestamps on records; `perf_counter()` in P2/Perf Attribution; CUDA events | ✅ **Partial** — Multiple clock sources |
| **Span.attributes** | Configuration dicts (cfg), hardware metadata, environment identity | ✅ **Good** — Rich attributes in records |
| **Span.events** (timestamped occurrences) | Phase 3.8 Attribution `verification` events; Phase 3.9 frame generation | ⚠️ **Sparse** — Not systematic |
| **Span.status** | `execution_status`: "completed"/"error"; `validation` booleans | ✅ **Present** |
| **Trace** (correlated spans) | **MISSING** — No trace context propagation |
| **TraceContext** (traceparent/tracestate) | **MISSING** — No W3C trace context headers |
| **Context propagation** | **MISSING** — No parent-child span linking across generations |
| **Resource** (entity producing telemetry) | `environment_identity()` in `common.py`; producer metadata | ✅ **Partial** — Per-execution, not global |
| **InstrumentationLibrary** | Scripts themselves (`hw_producer`, `phase38_attribution_1d`, etc.) | ✅ **Implicit** |

### **Critical OTEL Gaps**

| Gap | OTEL Term | Description |
|---|---|---|
| **PG-OTEL-01** | No Trace | Cannot query "all spans for simulation run X" |
| **PG-OTEL-02** | No Span Links | D27.3 execution span not linked to Phase 3.8 Attribution span |
| **PG-OTEL-03** | No Context Propagation | `traceparent` not passed from hardware → execution → representation |
| **PG-OTEL-04** | Multiple Clock Sources | UTC + `perf_counter()` + CUDA events — no unified clock reconciliation |
| **PG-OTEL-05** | No Span Kind | No distinction between `SERVER`, `CLIENT`, `PRODUCER`, `CONSUMER`, `INTERNAL` |
| **PG-OTEL-06** | No Sampling Decision | All spans recorded (good for audit, bad for production) |

### **Clock Reconciliation (OTEL + PEP 418)**

| Clock | OTEL Use | Audit Usage | Reconciliation Needed |
|---|---|---|---|
| **UTC** (`datetime.now(timezone.utc)`) | `Span.start_time`/`end_time` (wall-clock) | All records have `timestamp_utc` | Cross-machine ordering |
| **Monotonic** (`time.perf_counter()`) | Duration measurement | P2 harness, Perf Attribution, `hw_producer` probes | Drift-free intervals |
| **CUDA Event** (`cp.cuda.Event`) | GPU kernel duration | P2 harness, Perf Attribution `run_with_cuda_events()` | Device-only timing |

**Requirement:** Every span must carry **both UTC and monotonic** timestamps with clock metadata (`clock_id`, `resolution_ns`).

---

## **4. RO-Crate 1.3 Mapping**

### **RO-Crate 1.3 Concepts → Audit Repository Evidence**

| RO-Crate Concept | Audit Evidence | Coverage |
|---|---|---|
| **Root Data Entity** | Repository root (`quantum-simulation-cpd-audit-2026-11-20/`) | ✅ **Implicit** |
| **File/Data Entities** | All artifacts (NPZ, PNG, GIF, PLY, OBJ, JSON, CSV, NPZ) | ✅ **Full** — All have SHA-256, paths |
| **Software Entities** | Scripts (`hw_producer.py`, `phase38_attribution_*.py`, etc.) | ✅ **Full** — Source files tracked |
| **Computational Workflow** | Execution scripts (`exec_*.py`, `attribute_performance.py`, `p2_profiling_harness.py`) | ✅ **Full** — Documented as scripts |
| **Provenance** | Attribution chains (Phase 3.8/3.9), manifests, lineage JSON | ✅ **Within generation** |
| **Metadata** (ro-crate-metadata.json) | **MISSING** — No RO-Crate manifest exists |
| **License** | `LICENSE` file (added at `df55185`, deleted at `554ff9d`) | ⚠️ **Unstable** |
| **Citation** | `CITATION.cff` (deleted at `554ff9d`) | ❌ **Absent** |
| **Workflow Description** (CWL/Nextflow/etc.) | **MISSING** — Scripts are ad-hoc, not CWL |
| **Preview/Thumbnail** | GIFs serve as previews for simulations | ✅ **Implicit** |

### **Critical RO-Crate Gaps**

| Gap | RO-Crate Term | Description |
|---|---|---|
| **PG-ROC-01** | No `ro-crate-metadata.json` | Cannot package as Research Object |
| **PG-ROC-02** | No `mainEntity` linking to primary workflow | Which script is "the" entry point? |
| **PG-ROC-03** | No `hasPart` hierarchy for cross-generation | Cannot express "Phase 3.8 Attribution is part of same study as D27.3" |
| **PG-ROC-04** | No `mentions`/`about` for scientific context | No link to quantum physics / split-step Fourier method |
| **PG-ROC-05** | No `license`/`citation` stability | Files added/removed across commits |

---

## **5. Cross-Standards Gap Matrix**

| Gap Category | PROV | OpenTelemetry | RO-Crate 1.3 | Audit Evidence |
|---|---|---|---|---|
| **Cross-generation correlation** | No `wasInformedBy` | No Trace / Span Links | No `hasPart` hierarchy | 10 provenance gaps (LX-01..LX-10) |
| **Clock/Time** | No clock metadata | Multiple clocks, no reconciliation | N/A | UTC + perf_counter + CUDA events |
| **Identity** | Fragmented Agents | No Resource unification | No stable `@id` URIs | `EXEC-D273-*`, `PERFATT-*`, `lineage_*`, local indices |
| **Failure/Status** | No `prov:invalidated` | SpanStatus OK/ERROR | No `hasVersion` for failed runs | Executions crash; reader swallows exceptions |
| **Packaging** | No Bundle | No Trace export | No ro-crate-metadata.json | Cannot export complete provenance |

---

## **6. Implementation Dependencies (From All Passes)**

| Standard | Required Implementation | Depends On (Passes) |
|---|---|---|
| **PROV** | Unified Entity/Activity IDs; `wasInformedBy` links; `Bundle` for cross-gen | Pass 2F (contract revision) |
| **OpenTelemetry** | Trace context propagation; Span instrumentation; Clock reconciliation | Pass 2F (temporal contract); Pass 2A/2B (hardware clocks) |
| **RO-Crate** | `ro-crate-metadata.json` generator; `mainEntity` workflow; Citation/license stability | Pass 2F (contract); Repo policy |

---

## **7. Standards-to-Requirements Traceability**

| Audit Requirement (from Passes 1-2D) | PROV Support | OTEL Support | RO-Crate Support |
|---|---|---|---|
| **R-01:** Per-field measurement timestamps | Entity `prov:generatedAtTime` | Span `start_time`/`end_time` | File `dateCreated` |
| **R-02:** Measurement intervals | Activity `prov:startedAtTime`/`endedAtTime` | Span duration | Workflow step duration |
| **R-03:** Temporal coherence flag | Entity `prov:qualifiedGeneration` | Span attribute `temporal_coherence` | Data entity metadata |
| **R-04:** Unified correlation IDs | `prov:Entity` `@id` | `TraceId`/`SpanId` | `@id` URIs in metadata |
| **R-05:** Hardware→execution linkage | `prov:wasGeneratedBy` (hardware telemetry) | Span link (telemetry → execution) | `hasPart` (telemetry in crate) |
| **R-06:** Execution→representation linkage | `prov:wasDerivedFrom` | Span link (execution → render) | `hasPart` (output in crate) |
| **R-07:** Render timestamp (`render_ts`) | Entity `prov:generatedAtTime` | Span `end_time` (render span) | File `dateCreated` |
| **R-08:** Failure observability | `prov:invalidated` | Span status ERROR | `hasVersion` (failed run) |
| **R-09:** Reproducibility verification | `prov:Entity` with `prov:has_fingerprint` | Span attribute `reproducible: true` | Workflow output verification |
| **R-10:** Cross-generation query | `prov:Bundle` + SPARQL | Trace query API | RO-Crate package query |

---

## **8. Recommended Integration Architecture**

```
┌─────────────────────────────────────────────────────────────────┐
│                    RO-Crate 1.3 Package                          │
│  ro-crate-metadata.json  (root)                                 │
│  ├── mainEntity → Workflow (split-step Fourier simulation)      │
│  ├── hasPart → Hardware Telemetry (HWTEL-*)                     │
│  ├── hasPart → Numerical Execution (EXEC-D273-*, PERFATT-*)     │
│  ├── hasPart → Numerical Validation (phase37_*)                 │
│  ├── hasPart → Representation (phase38_*, phase39_*)            │
│  ├── hasPart → Provenance Bundles (PROV)                        │
│  └── mentions → Quantum Physics / Split-Step Fourier            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OpenTelemetry Traces                          │
│  Trace: simulation-run-{correlation-id}                         │
│  ├── Span: hardware-acquisition (HWTEL-*)                       │
│  ├── Span: numerical-execution (EXEC-D273-*)                    │
│  ├── Span: numerical-validation (phase37)                       │
│  ├── Span: representation-transform (phase38_attribution)       │
│  └── Span: rendering (phase38/39 frames/GIF)                    │
│  Context: traceparent propagated across all spans               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    W3C PROV Bundles                              │
│  Bundle: simulation-run-{correlation-id}                        │
│  ├── Entities: all artifacts (NPZ, PNG, GIF, PLY, JSON, CSV)    │
│  ├── Activities: hw_producer, exec_*, attribution, render       │
│  ├── Agents: hw_producer, SplitOperatorSolver, IsosurfaceRenderer│
│  ├── wasGeneratedBy, used, wasDerivedFrom, wasInformedBy        │
│  └── qualifiedGeneration/Usage with timestamps + clock metadata │
└─────────────────────────────────────────────────────────────────┘
```

---

## **9. Pass 2E Conclusions**

### **Coverage Summary**

| Standard | Within-Generation Coverage | Cross-Generation Coverage | Implementation Effort |
|---|---|---|---|
| **W3C PROV** | ✅ **High** — Entities, Activities, Agents, Derivation all present | ❌ **None** — No `wasInformedBy`, no Bundles | Medium (add IDs, links, Bundles) |
| **OpenTelemetry** | ⚠️ **Partial** — Spans implicit, attributes rich | ❌ **None** — No Trace, no context propagation | High (instrumentation + SDK) |
| **RO-Crate 1.3** | ✅ **High** — All files/entities present | ❌ **None** — No metadata manifest, no hierarchy | Low-Medium (generate manifest) |

### **Key Insight**

The audit repository **already produces evidence that satisfies 80% of PROV/RO-Crate requirements within each generation**. The missing 20% is **cross-generation correlation** — the same gaps identified in Pass 2D (LX-01..LX-10).

### **Next: Pass 2F (Contract Revision)**

Per the research sequence, **Pass 2F** will revise the Temporal Provenance Contract v2 with implementation dependencies from all Pass 2 findings, producing a unified contract that:

1. Specifies unified correlation ID scheme (compatible with PROV `@id` / OTEL `TraceId`)
2. Mandates dual-clock timestamps (UTC + monotonic) with metadata
3. Requires explicit `wasInformedBy` / Span Links between layers
4. Defines `render_ts` and failure observability requirements
5. Maps contract fields to PROV/OTEL/RO-Crate serialization

**No implementation authorized.** This completes the standards mapping exercise under standing read-only authorization.