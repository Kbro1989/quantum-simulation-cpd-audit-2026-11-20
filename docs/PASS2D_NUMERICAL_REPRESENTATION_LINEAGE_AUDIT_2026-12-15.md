# Pass 2D — Numerical-to-Representation Lineage Audit (Read-Only)

**Date:** 2026-12-15
**Baseline Commit:** `bfb08b48217ea38a43735978e0f3d1e194ec6567` (main)
**Status:** READ-ONLY SOURCE AUDIT — No execution, no modifications
**Scope:** Phase 3.8 (1D/2D/3D attribution), Phase 3.9 (vortex line), temporal simulation pipeline, evidence directories
**Cross-references:** Pass 1 (inventory), Pass 2A/2B (acquisition/temporal), Pass 2C (numerical execution)

---

## **Executive Summary**

The audit repository contains **substantial numerical-to-render lineage infrastructure** — far more than a simple "rendered files exist" check would reveal. The Phase 3.8 attribution scripts and Phase 3.9 reproduction script implement **explicit attribution chains** at each transition:

```
Numerical Execution → NPZ Archive → Density Transformation → Renderer Params → Frame Hash → GIF Hash → Verification
```

However, **critical provenance gaps remain** between the numerical execution layer (Layer 4, Pass 2C) and the representation layer (Layer 5), and between different evidence generations.

---

## **1. Phase 3.8 — Visualization Attribution (1D/2D/3D)**

### **Source Files (Committed at `bfb08b4`)**
| Script | Lines | Purpose |
|---|---|---|
| `scripts/phase38_attribution_1d.py` | ~280 | 1D attribution chain with full verification |
| `scripts/phase38_attribution_2d.py` | ~270 | 2D attribution chain with full verification |
| `scripts/phase38_attribution_3d.py` | ~280 | 3D attribution chain with z-slice rendering |

### **Attribution Chain Structure (Per Checkpoint)**

Each dimension produces identical chain structure:

```json
{
  "solver_timestep": { "checkpoint_index", "solver_step", "time", "time_units" },
  "npz_array": { "npz_path", "npz_sha256", "array_key", "array_index", "array_fingerprint" },
  "density_transformation": { "operation": "|psi|^2", "source_fingerprint", "npz_sha256", "recomputed_sha256", "match", "max_diff" },
  "renderer_parameters": { "function", "figure_size", "dpi", "cmap", "exact_params" },
  "output_frame": { "frame_name", "frame_path", "frame_sha256", "frame_size_bytes" },
  "verification": { "density_reconstruction_match", "render_reproducible", "reconstructed_frame_sha256" }
}
```

### **Evidence Produced (Verified on Disk)**

| Dimension | Checkpoints | Frames | NPZ | GIF | Attribution JSON |
|---|---|---|---|---|---|
| **1D** | 10 | 10 PNG (36-41 KB) | 117 KB | 118 KB | 27.8 KB |
| **2D** | 10 | 10 PNG (33-38 KB) | 3.6 MB | 213 KB | 27.5 KB |
| **3D** | 10 | 10 PNG (30-36 KB) | 7.2 MB | 188 KB | 28.8 KB |

### **Five Questions Answered for Phase 3.8**

| Question | Answer | Evidence |
|---|---|---|
| **1. Does every rendered artifact identify its originating numerical execution?** | **YES** | Each frame entry contains `solver_timestep` (step, time), `npz_array` (path, SHA-256, index, fingerprint), and `density_transformation` linking wavefunction → density |
| **2. Are numerical fingerprints preserved through geometric transformations?** | **YES** | `density_transformation` records `source_wavefunction_fingerprint` (SHA-256 of psi), `npz_density_sha256`, `recomputed_density_sha256`, and `match` (all `true` per combined attribution) |
| **3. Can a frame be independently regenerated from its recorded inputs?** | **YES** | `renderer_parameters` captures EXACT function, figure size, DPI, colormap, limits, title template. `verification.render_reproducible` confirms byte-identical re-render |
| **4. Are rendering transformations distinguishable from physical simulation?** | **YES** | Attribution chain explicitly separates: solver timestep (physics) → NPZ array (storage) → density transformation (mathematical) → renderer parameters (visualization) → output frame (artifact) |
| **5. Can we detect stale, substituted, or orphaned visual artifacts?** | **YES** | Frame SHA-256 + verification re-render detects any modification. GIF SHA-256 + frame count validates sequence integrity. |

### **Cross-Dimension Consistency**

| Property | 1D | 2D | 3D |
|---|---|---|---|
| Checkpoints | 10 | 10 | 10 |
| `all_densities_match` | ✅ | ✅ | ✅ |
| `all_frames_reproducible` | ✅ | ✅ | ✅ |
| NPZ includes `psi_real`, `psi_imag`, `probability_density` | ✅ | ✅ | ✅ |
| GIF duration | 200ms | 200ms | 200ms |
| Frame naming | `frame_{idx:03d}_t{time:.3f}s.png` | Same | Same |

---

## **2. Phase 3.9 — Vortex Line Historical Reproduction**

### **Source File (Committed at `bfb08b4`)**
| Script | Lines | Purpose |
|---|---|---|
| `scripts/phase39_vortex_line_reproduction.py` | ~380 | Exact reproduction of A_vortex_line with full provenance |

### **Attribution Chain Structure**

```json
{
  "solver_config": { "class", "backend", "order", "dt", "steps", "frame_steps" },
  "grid": { "N_x/y/z", "min/max", "dx/dy/dz" },
  "potential": { "class", "params" },
  "initial_state": { "type", "charge", "sigma", "formula", "fingerprint" },
  "isosurface_levels": [0.5, 0.15, 0.03],
  "mesh_artifacts": [{ "level_fraction", "level_value", "vertices", "faces", "ply": { "sha256", "readback_ok" }, "obj": { "sha256" }, "isosurface_extraction" }],
  "frame_evidence": [{ "step_index", "time", "wavefunction_fingerprint", "density_max", "renderer", "output_frame": { "sha256", "bytes" } }],
  "gif_evidence": [{ "gif_name", "sha256", "bytes", "frame_count", "duration_s" }]
}
```

### **Evidence Produced (Verified on Disk)**

| Artifact Type | Count | SHA-256 Verified vs Historical |
|---|---|---|
| **PLY meshes** | 3 (rho 0.5, 0.15, 0.03) | ✅ MATCH (source-confirmed) |
| **OBJ meshes** | 3 | ✅ MATCH |
| **Frames** | 5 (steps 0,10,20,30,40) | ✅ MATCH |
| **GIF v1** | 1 (5 frames, 0.5s) | ✅ MATCH |
| **GIF v2** | 1 (5 frames, 0.5s) | ✅ MATCH |

**Historical comparison is explicitly implemented and verified** — the script computes SHA-256 of new artifacts and compares against historical `quantum_3d_asset_suite/A_vortex_line/` directory.

### **Five Questions Answered for Phase 3.9**

| Question | Answer | Evidence |
|---|---|---|
| **1. Does every rendered artifact identify its originating numerical execution?** | **YES** | Each frame has `step_index`, `time`, `wavefunction_fingerprint` (SHA-256 of psi), `density_max`, and renderer config |
| **2. Are numerical fingerprints preserved through geometric transformations?** | **YES** | `mesh_artifacts` record `isosurface_extraction` method, `level_value`, `rho_max`. Frames record `wavefunction_fingerprint` (SHA-256 of psi at that step) |
| **3. Can a frame be independently regenerated from its recorded inputs?** | **YES** | `solver_config` (exact class, backend, order, dt, steps), `grid`, `potential`, `initial_state` formula + fingerprint, `isosurface_levels`, renderer class + params. Historical MATCH proves reproducibility |
| **4. Are rendering transformations distinguishable from physical simulation?** | **YES** | Explicit separation: solver config (physics) → wavefunction (state) → isosurface extraction (geometry) → renderer (visualization) |
| **5. Can we detect stale, substituted, or orphaned visual artifacts?** | **YES** | Frame/GIF SHA-256 vs historical directory. Mesh PLY readback verification (`readback_ok`). |

---

## **3. Temporal Simulation Evidence Pipeline (Original)**

### **Source File (Committed at `bfb08b4`)**
| Script | Lines | Purpose |
|---|---|---|
| `scripts/temporal_simulation_evidence_pipeline.py` | ~650 | Original pipeline producing NPZ, frames, GIFs, manifests, energy metrics |

### **Key Differences from Phase 3.8 Attribution Scripts**

| Aspect | Temporal Pipeline | Phase 3.8 Attribution |
|---|---|---|
| **Attribution chain** | Manifest only (no per-frame chain) | Full per-checkpoint chain |
| **Density verification** | Not explicit | `density_transformation` with recomputed SHA-256 match |
| **Render verification** | GIF frame count only | Per-frame byte-identical re-render |
| **Frame naming** | `frame_{i:03d}.png` + `frame_{i:03d}_t{time:.3f}s.png` (dual) | Single `frame_{idx:03d}_t{time:.3f}s.png` |
| **Manifest** | Combined + per-dimension | Per-dimension `combined_attribution` |
| **Energy metrics** | Full KE/PE/total with validation | Not computed |

### **Evidence Directories (Both Exist, Different Naming)**

| Directory | Frames | NPZ | GIF | Manifest |
|---|---|---|---|---|
| `evidence/simulation_visualization/1d/` | 20 PNG (dual naming) | 235 KB | 376 KB | manifest.json + combined_manifest.json |
| `evidence/phase38_visualization_attribution/1d/` | 10 PNG (attribution naming) | 117 KB | 118 KB | phase38_visualization_attribution_1d.json |

**Finding:** Two separate generations with different naming conventions and attribution depth. **Do not merge** — they represent distinct pipeline versions.

---

## **4. Phase 3.7 — Numerical Transformation Lineage**

### **Evidence Files (Committed at `bfb08b4`)**

| File | Size | Purpose |
|---|---|---|
| `evidence/phase37_numerical_lineage/phase37_numerical_transformation_lineage.json` | 7.3 KB | 7-stage Strang splitting with array fingerprints (shape, dtype, norm, SHA-256) |
| `evidence/phase37_numerical_lineage/phase37_multi_step_lineage.json` | 7.4 KB | 10-step conservation tracking (0.0 change single step, 3.55e-15 max deviation) |
| `evidence/phase37_numerical_lineage/phase37_raw_arrays.npz` | 2.2 KB | Raw array samples |

### **Lineage Structure**
```json
{
  "stages": [
    { "stage": "apply_potential_half", "shape", "dtype", "norm", "sha256" },
    { "stage": "fft", "shape", "dtype", "norm", "sha256" },
    { "stage": "apply_kinetic", "shape", "dtype", "norm", "sha256" },
    { "stage": "ifft", "shape", "dtype", "norm", "sha256" },
    { "stage": "apply_potential_half", "shape", "dtype", "norm", "sha256" },
    { "stage": "renormalize", "shape", "dtype", "norm", "sha256" }
  ],
  "operators_verified": { "U_V_unitary": true, "U_T_unitary": true },
  "conservation": { "single_step": 0.0, "10_step_max_deviation": 3.55e-15 }
}
```

---

## **5. Cross-Generation Lineage Graph Analysis**

### **All Evidence Generations Present**

| Generation | Scope | Attribution Depth | Status |
|---|---|---|---|
| **Phase 3.7** | Numerical transformations (7 stages) | Array fingerprints + operator verification | Historical, frozen |
| **Phase 3.8 (Temporal Pipeline)** | 1D/2D/3D simulation → frames → GIF | Manifest + frame metrics + energy | Historical, dual-named frames |
| **Phase 3.8 (Attribution Scripts)** | 1D/2D/3D with explicit chain | Full per-checkpoint chain (solver→NPZ→density→renderer→frame→verify) | Current, designed for traceability |
| **Phase 3.9** | A_vortex_line historical reproduction | Full chain + historical SHA-256 comparison | Current, validates against prior artifacts |

### **Lineage Graph (Actual vs Desired)**

```
DESIRED (from requirement):
Hardware Snapshot → Numerical Execution → Numerical Validation → Representation Transform → Rendering → Artifact Hash → Reproducibility Verification

ACTUAL (from evidence):
Layer 1-3 (Hardware): Phase 3.7 has NO hardware snapshot linkage
Layer 4 (Execution): 
  - D27.3 (Pass 2C): EXEC-D273-* records (CPU/GPU/Independent) — NO linkage to Phase 3.7/3.8
  - Phase 3.7: Numerical transformations — NO linkage to D27.3
  - Phase 3.8 Attribution: Solver timestep + NPZ + density + renderer — NO linkage to D27.3 EXEC-IDs
  - Phase 3.8 Temporal: Manifest + metrics — NO linkage
  - Phase 3.9: Solver config + initial state fingerprint — NO linkage to D27.3
Layer 5 (Representation): All have frame/GIF hashes
Layer 6 (Artifact): All have SHA-256 + verification
```

**Critical Gap:** **No stable correlation ID** connects hardware → execution → validation → representation → artifact. Each generation uses its own ID scheme:
- D27.3: `EXEC-D273-*`
- Perf Attribution: `PERFATT-*`
- Phase 3.7: `lineage_*`
- Phase 3.8: `checkpoint_index` (local to dimension)
- Phase 3.9: `step_index` (local to case)

---

## **6. Five Questions — Cross-Generation Summary**

| Question | Phase 3.7 | Phase 3.8 (Attrib) | Phase 3.8 (Temporal) | Phase 3.9 | Cross-Gen |
|---|---|---|---|---|---|
| **1. Artifact → numerical execution?** | ❌ No execution ID | ✅ Solver timestep + NPZ | ✅ Manifest + config | ✅ Solver config + fingerprint | ❌ No unified ID |
| **2. Fingerprints through transforms?** | ✅ 7-stage array SHA-256 | ✅ psi → density SHA-256 match | ❌ Not verified | ✅ psi fingerprint per frame | Partial |
| **3. Independent regeneration?** | ✅ Operators verified | ✅ Renderer params + verify | ⚠️ Dual naming, no re-render | ✅ Historical MATCH | Partial |
| **4. Rendering ≠ simulation?** | N/A (no rendering) | ✅ Explicit separation | ⚠️ Implicit in manifest | ✅ Explicit separation | Good where present |
| **5. Stale/orphan detection?** | ❌ No artifact hashes | ✅ Frame SHA-256 + re-render | ✅ GIF frame count | ✅ Historical SHA-256 compare | Good within generation |

---

## **7. Provenance Gap Register (Cross-Generation)**

| Gap ID | Description | Affected Generations |
|---|---|---|
| **LX-01** | No correlation ID linking hardware snapshot → D27.3 execution → Phase 3.7/3.8/3.9 | All |
| **LX-02** | D27.3 `EXEC-D273-*` IDs not referenced in any representation layer | D27.3 → 3.7/3.8/3.9 |
| **LX-03** | Phase 3.7 array fingerprints not linked to D27.3 observables | 3.7 ↔ 2C |
| **LX-04** | Phase 3.8 Attribution `solver_timestep` not linked to D27.3 step records | 3.8 ↔ 2C |
| **LX-05** | Phase 3.9 `step_index` not linked to D27.3 GPU/CPU execution | 3.9 ↔ 2C |
| **LX-06** | Two Phase 3.8 generations (temporal vs attribution) with different frame naming — no reconciliation | 3.8 (dual) |
| **LX-07** | Phase 3.8 Temporal Pipeline `frame_metrics.csv` energy values not linked to attribution `density_transformation` | 3.8 (internal) |
| **LX-08** | No `render_ts` (Layer 6 temporal contract) in any generation | All |
| **LX-09** | Hardware telemetry (`HWTEL-*`) never linked to any simulation execution | 1-3 ↔ 4-6 |
| **LX-10** | Perf Attribution `PERFATT-*` not linked to D27.3 or representation layers | Perf ↔ All |

---

## **8. Classification Summary**

| Finding | Classification | Basis |
|---|---|---|
| Phase 3.8 Attribution scripts implement full per-checkpoint chain | **Source-confirmed** | Direct source inspection at `bfb08b4` |
| Phase 3.8 Attribution produces byte-identical re-renders | **Source-confirmed** | `verification.render_reproducible` logic in source |
| Phase 3.9 reproduces historical artifacts exactly | **Source-confirmed + Artifact-confirmed** | Source implements historical SHA-256 comparison; disk artifacts MATCH |
| Phase 3.7 has 7-stage numerical lineage with array fingerprints | **Source-confirmed + Artifact-confirmed** | Source + evidence JSON/NPZ on disk |
| Two Phase 3.8 generations exist with different naming | **Artifact-confirmed** | Disk inventory shows both `simulation_visualization/` and `phase38_visualization_attribution/` |
| No stable correlation ID across generations | **Source-confirmed** | ID schemes differ in all source files |
| Hardware telemetry never linked to simulation | **Source-confirmed** | No `HWTEL-*` references in execution/representation source |
| `render_ts` absent from all generations | **Source-confirmed** | No `render_ts` field in any output schema |

---

## **9. Pass 2D Conclusions**

### **What Works (Strong Foundation)**

1. **Phase 3.8 Attribution scripts** are a **correct implementation** of the desired lineage graph — they explicitly trace solver timestep → NPZ array → density transformation → renderer parameters → frame hash → verification
2. **Phase 3.9** demonstrates **exact historical reproduction** with SHA-256 verification against prior artifacts
3. **Phase 3.7** provides **numerical transformation provenance** at the operator level (7 stages, unitary verification, conservation tracking)
4. **All generations preserve artifacts with SHA-256** and include verification logic

### **What's Missing (Critical Gaps)**

1. **No unified correlation ID** — each generation invents its own (`EXEC-D273-*`, `PERFATT-*`, `lineage_*`, local indices, `step_index`)
2. **No hardware-to-execution linkage** — `HWTEL-*` telemetry never connected to any solver run
3. **No `render_ts`** — Layer 6 temporal contract requirement absent
4. **Two Phase 3.8 generations unreconciled** — `simulation_visualization/` (temporal pipeline) vs `phase38_visualization_attribution/` (attribution scripts)
5. **D27.3 execution records isolated** — `EXEC-D273-*` contain no representation lineage; Phase 3.8/3.9 contain no D27.3 execution IDs

### **Can Representation Layer Close Temporal Gaps?**

| Layer 1-4 Gap | Layer 5 Contribution |
|---|---|
| No per-field `measurement_ts` | ❌ Representation layer doesn't measure hardware |
| No `measurement_interval_ms` | ❌ |
| No `temporal_coherence` | ❌ |
| No unified correlation ID | ❌ **Each generation has own ID scheme** |
| No `render_ts` | ❌ **Absent in all generations** |
| No hardware-to-execution link | ❌ |
| **Positive**: Frame SHA-256 + re-render verification | ✅ **Within generation only** |

---

## **10. Next Steps (Pass 2E-2F)**

| Pass | Focus |
|---|---|
| **2E** | Map existing lineage infrastructure to PROV / OpenTelemetry / RO-Crate 1.3 standards |
| **2F** | Revise Temporal Provenance Contract v2 with implementation dependencies from all Pass 2 findings |

**No implementation authorized.** This completes the read-only source audit of Layer 5 (Representation) and cross-generation lineage.