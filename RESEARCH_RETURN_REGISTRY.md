# Research-Return Registry
## Applications & Extensions of R01–R14 Breakthroughs

**Purpose:** Record what each breakthrough subsequently enabled — including unexpected applications, cross-domain transfers, and methodological returns. This registry grows as the research graph expands.

**Governance:** Append-only. Each entry links back to its originating breakthrough (R01–R14) and records the application context, evidence, and any new hypotheses generated.

---

## Registry Schema

| Field | Description |
|-------|-------------|
| `return_id` | Unique identifier (e.g., `RR-001`) |
| `source_breakthrough` | R01–R14 identifier |
| `application_domain` | Where the finding was applied |
| `application_type` | INSTRUMENT / METHOD / HYPOTHESIS / VALIDATION / ARCHITECTURE |
| `description` | What was enabled |
| `evidence` | Artifact, script, report, or measurement |
| `status` | PROPOSED / IMPLEMENTED / VALIDATED / GENERALIZED |
| `date` | When the return was recognized |
| `notes` | Constraints, limitations, new hypotheses |

---

## Registry Entries

### RR-001: R05 (Float32 FTZ) → Vortex Detection Threshold Sensitivity
| Field | Value |
|-------|-------|
| `return_id` | RR-001 |
| `source_breakthrough` | R05 (Float32 GPU FTZ vs CPU subnormal) |
| `application_domain` | Vortex detector acceptance criteria |
| `application_type` | VALIDATION |
| `description` | Float32 FTZ behavior (2.8×10⁻⁴⁵ → 0) directly governs vortex core density threshold sensitivity. Density ratio 0.187 excluded by 0.2 threshold demonstrates how FTZ behavior suppresses numerical structures. |
| `evidence` | `pks_vortex_detector_v3.md` D1 FAIL (Gaussian no depleted core); `domain27_zero_floor/` taxonomy; `cpd_d273_energy_reconciliation.md` |
| `status` | VALIDATED |
| `date` | 2026-11-22 |
| `notes` | Zero-floor taxonomy (EXACT_ZERO through UNRESOLVED) directly derived from R05. Threshold 0.2 excludes 0.187 ratio — demonstrates how FTZ behavior suppresses meaningful structures. |

### RR-002: R05 (Float32 FTZ) → Numerical Validation Zero-Floor Taxonomy
| Field | Value |
|-------|-------|
| `return_id` | RR-002 |
| `source_breakthrough` | R05 (Float32 GPU FTZ vs CPU subnormal) |
| `application_domain` | Numerical acceptance criteria / evidence classification |
| `application_type` | METHOD |
| `description` | Float32 FTZ behavior generalized into 7-class zero-floor taxonomy (EXACT_ZERO, SUBNORMAL, UNDERFLOW, ROUNDED_ZERO, THRESHOLD_ZERO, MISSING, UNRESOLVED) for classifying numerical results across all domains. |
| `evidence` | `domain27_zero_floor/` taxonomy; `cpd_domain_certification_matrix.md`; `d273_energy_reconciliation.md` |
| `status` | GENERALIZED |
| `date` | 2026-11-27 |
| `notes` | Taxonomy applied to D27.3 energy reconciliation (0.75 vs 0.625 resolved by k0=0.5). Provides classification framework for all numerical evidence. |

### RR-003: R05 (Float32 FTZ) → 3D Visualization Zero-Floor Representation
| Field | Value |
|-------|-------|
| `return_id` | RR-003 |
| `source_breakthrough` | R05 (Float32 GPU FTZ vs CPU subnormal) |
| `application_domain` | 3D asset generation / visualization |
| `application_type` | VALIDATION |
| `description` | Float32 FTZ behavior affects PLY/OBJ isosurface extraction at low density thresholds. Zero-floor classification determines which geometric features are preserved vs flushed. |
| `evidence` | `phase39_vortex_line_report.md` geometry BIT-IDENTICAL; `quantum_3d_asset_suite/` density thresholds |
| `status` | VALIDATED |
| `date` | 2026-11-29 |
| `notes` | Geometry BIT-IDENTICAL (SHA-256 match) despite renderer divergence — numerical zero-floor preserved in geometry. |

### RR-004: R05 (Float32 FTZ) → Benchmarking Precision-Dependent Performance
| Field | Value |
|-------|-------|
| `return_id` | RR-004 |
| `source_breakthrough` | R05 (Float32 GPU FTZ vs CPU subnormal) |
| `application_domain` | Benchmark design / performance characterization |
| `application_type` | METHOD |
| `description` | Float32 FTZ behavior creates precision-dependent performance boundaries. GPU Float32 vs CPU Float64 comparison requires zero-floor awareness. |
| `evidence` | `crossover_report.md` precision analysis; `g9l_report.md` Float32 vs Float64 comparison |
| `status` | APPLIED |
| `date` | 2026-11-25 |
| `notes` | GPU Float32 speedup 3.24×/8.47×/9.36× with Float64 agreement ~2.5e-16 L2. |

### RR-005: R03 (Device Residency) → Benchmark Design Transfer-Cost Separation
| Field | Value |
|-------|-------|
| `return_id` | RR-005 |
| `source_breakthrough` | R03 (Device residency vs host/device transfer) |
| `application_domain` | Benchmark design / performance measurement |
| `application_type` | METHOD |
| `description` | Separation of `step()` (host/device transfers) vs `evolve()` (device-resident evolution) established as fundamental benchmark design principle. Transfer overhead <5% at N=96. |
| `evidence` | `g9l_report.md` L3 (transfer 4.1% of GPU time); `crossover_report.md` GPU compute vs E2E convergence |
| `status` | APPLIED |
| `date` | 2026-11-25 |
| `notes` | Architectural distinction: device-resident evolution vs host-device transfer path. |

### RR-006: R06 (Float64 Agreement) → Numerical Regression Error Budgets
| Field | Value |
|-------|-------|
| `return_id` | RR-006 |
| `source_breakthrough` | R06 (Float64 CPU/GPU agreement ~2.5×10⁻¹⁶ L2) |
| `application_domain` | Numerical regression testing / error budgeting |
| `application_type` | VALIDATION |
| `description` | Float64 CPU/GPU agreement at ~2.5×10⁻¹⁶ L2 establishes baseline for numerical regression tests. Precision-specific error budgets derived from this baseline. |
| `evidence` | `d273_energy_reconciliation.md` (0.00e+00 agreement); `crossover_report.md` Float64 agreement |
| `status` | GENERALIZED |
| `date` | 2026-11-27 |
| `notes` | Float64 agreement at machine precision (~2.5×10⁻¹⁶) becomes baseline for numerical regression gates. |

### RR-007: R10 (Detector Bias) → Vortex Detector Acceptance Criteria
| Field | Value |
|-------|-------|
| `return_id` | RR-007 |
| `source_breakthrough` | R10 (Vortex detector bias — centroid drift, domain boundary) |
| `application_domain` | Vortex detector acceptance gates |
| `application_type` | VALIDATION |
| `description` | Detector bias (centroid drift, domain_exit failures) directly informed Gate 1–2 design and v4 circle-fit operating envelope. Angular coverage governs accuracy. |
| `evidence` | `pks_vortex_gate1_d3.md` (detector bias); `pks_vortex_d3_remediation_v4.md` (circle fit, angular coverage gate) |
| `status` | VALIDATED |
| `date` | 2026-11-22 |
| `notes` | Detector bias (domain_exit) directly shaped Gate 1–2 criteria and v4 circle-fit operating envelope. Angular coverage governs accuracy (coverage 0.5→1.81 error, 0.6→1.07, 0.75→0.55, 0.9→0.11). |

### RR-008: R12 (Num→Geom) → PLY/OBJ Generation Deterministic Pipeline
| Field | Value |
|-------|-------|
| `return_id` | RR-008 |
| `source_breakthrough` | R12 (Numerical→geometric transformation) |
| `application_domain` | 3D asset generation / asset pipeline |
| `application_type` | ARCHITECTURE |
| `description` | Numerical→geometric pipeline (Solver→NPZ→Density→PLY/OBJ→GIF) established as deterministic, traceable pipeline with SHA-256 provenance at each stage. |
| `evidence` | `phase37_g2_acceptance_report.md`, `phase38_attribution_report.md`, `phase39_vortex_line_report.md` |
| `status` | APPLIED |
| `date` | 2026-11-29 |
| `notes` | Full provenance chain: Solver→NPZ (SHA-256)→Density (max_diff=0.0)→PLY/OBJ (BIT-IDENTICAL)→Renderer (divergent). |

### RR-009: R13 (Provenance) → Bee Marley Cross-Domain Manifest
| Field | Value |
|-------|-------|
| `return_id` | RR-009 |
| `source_breakthrough` | R13 (Provenance & reproducibility) |
| `application_domain` | Cross-domain asset provenance (NPC ↔ CUDA environment) |
| `application_type` | METHOD |
| `description` | Provenance methodology (compact declaration → resolved references → downstream consumers) applied to NPC (Bee Marley) and CUDA environment tracing with identical 9-class taxonomy. |
| `evidence` | `provenance_audit/manifest_npc_32237.json`, `manifest_unified_cross_domain.json`, `phase0_inventory.json` |
| `status` | APPLIED |
| `date` | 2026-12-10 |
| `notes` | Structural equivalence: NPC animation ref ↔ device interface, sound ref ↔ runtime dependency, model ref ↔ computational backend. |

### RR-010: R14 (Renderer as Instrument) → Visualization Attribution Chain
| Field | Value |
|-------|-------|
| `return_id` | RR-010 |
| `source_breakthrough` | R14 (Renderer as scientific instrument) |
| `application_domain` | Visualization pipeline / scientific visualization |
| `application_type` | ARCHITECTURE |
| `description` | Renderer as scientific instrument principle: geometry follows numerical state only; renderer does not manufacture scientific results. 30/30 checkpoints verified with SHA-256 provenance. |
| `evidence` | `phase38_attribution_report.md` (30/30 checkpoints); `phase39_vortex_line_report.md` (geometry BIT-IDENTICAL, renderer divergent) |
| `status` | APPLIED |
| `date` | 2026-11-29 |
| `notes` | "Better image quality does not invalidate provenance, and provenance does not require reproducing every historical pixel." |

### RR-011: R01 (Math Validation) → Independent Physics Validation Matrix
| Field | Value |
|-------|-------|
| `return_id` | RR-011 |
| `source_breakthrough` | R01 (Core mathematical validation — 12 domains) |
| `application_domain` | Independent physics validation planning |
| `application_type` | METHOD |
| `description` | 12-domain validation (11 VALIDATED, 1 PARTIAL) established the framework for independent physics validation matrix with 13 planned tests and R1–R6 evidence taxonomy. |
| `evidence` | `cpd_mathematical_validation_report.md`, `independent_physics_validation_matrix.md` |
| `status` | METHOD |
| `date` | 2026-11-26 |
| `notes` | 11 VALIDATED / 1 PARTIAL / 0 FAILED across 12 domains establishes validation framework. |

### RR-012: R11 (Vortex Reconstruction) → PKS/Schauberger Cross-Domain Comparison
| Field | Value |
|-------|-------|
| `return_id` | RR-012 |
| `source_breakthrough` | R11 (Mathematical vortex reconstruction) |
| `application_domain` | Historical physics comparison (Schauberger vs quantum vortices) |
| `application_type` | HYPOTHESIS |
| `description` | Mathematical vortex reconstruction (Ei-Kurve, circle fitting) connected to Schauberger historical research. Terms share vocabulary but referents differ (flow vs phase topology). |
| `evidence` | `cpd_vortex_fluid_vs_quantum_comparison.md`, `pks_printed_math_recovery.md`, `schauberger_atlas.md` |
| `status` | HYPOTHESIS |
| `date` | 2026-11-23 |
| `notes` | Shared vocabulary ≠ shared referent. "Vortex" = Referent A (Schauberger centripetal flow) vs Referent B (quantum phase-winding). |

### RR-013: R09 (Paired Benchmarks) → Statistical Rigor Standard
| Field | Value |
|-------|-------|
| `return_id` | RR-013 |
| `source_breakthrough` | R09 (CPU/GPU paired performance scaling) |
| `application_domain` | Statistical benchmark design |
| `application_type` | METHOD |
| `description` | 30 paired blocks, randomized execution order, bootstrap CI established as statistical rigor standard for CPU/GPU comparisons. |
| `evidence` | `crossover_report.md` (30 paired blocks, bootstrap CI); `clock_state_report.md` (180 samples, paired block bootstrap) |
| `status` | GENERALIZED |
| `date` | 2026-11-25 |
| `notes` | Paired-block bootstrap CI excludes 1.0 at all grid sizes. Run-order effects <5% inconsistent. |

### RR-014: R04 (FFT Performance) → GPU Workload Characterization
| Field | Value |
|-------|-------|
| `return_id` | RR-014 |
| `source_breakthrough` | R04 (FFT performance characterization) |
| `application_domain` | GPU workload analysis / solver optimization |
| `application_type` | METHOD |
| `description` | FFT plan caching, FFT-dominated workload identification established as basis for GPU performance characterization and bottleneck isolation. |
| `evidence` | `g9l_report.md` L4 (FFT plan cached after first call); `g9n_audit_report.md` (profiling tools not available) |
| `status` | METHOD |
| `date` | 2026-11-25 |
| `notes` | FFT plan cached after first call; subsequent calls reuse plan. Kernel execution dominates cost. |

### RR-015: R02 (Gaussian/Vortex) → Initial Condition Sensitivity
| Field | Value |
|-------|-------|
| `return_id` | RR-015 |
| `source_breakthrough` | R02 (Gaussian & vortex numerical experiments) |
| `application_domain` | Initial condition design / detector testing |
| `application_type` | EXPERIMENTAL |
| `description` | Gaussian vs regularized vortex states revealed initial condition sensitivity: Gaussian (max on axis) vs regularized (axis ρ=0). N even/odd grid convention critical. |
| `evidence` | `pks_vortex_detector_v3.md` (N even → origin exact); `pks_vortex_regularized.md` (regularized fixes D1) |
| `status` | EXPERIMENTAL |
| `date` | 2026-11-22 |
| `notes` | Grid convention: N even → origin exact (N=48: x[24]=0.0; N=49: x[24]=-0.122). Regularized state fixes D1 depletion. |

---

## Research-Return Summary

| Breakthrough | Returns Count | Applications |
|--------------|---------------|--------------|
| **R05 (FTZ)** | 4 | Vortex detection, numerical taxonomy, 3D viz, benchmarking |
| **R03 (Residency)** | 1 | Benchmark design |
| **R06 (Float64)** | 1 | Error budgets |
| **R10 (Detector Bias)** | 1 | Vortex acceptance gates |
| **R12 (Num→Geom)** | 1 | 3D asset pipeline |
| **R13 (Provenance)** | 1 | Cross-domain manifest |
| **R14 (Renderer)** | 1 | Visualization attribution |
| **R01 (Math Validation)** | 1 | Validation matrix |
| **R11 (Vortex Recon)** | 1 | Cross-domain comparison |
| **R09 (Benchmarks)** | 1 | Statistical rigor |
| **R04 (FFT)** | 1 | GPU workload |
| **R02 (States)** | 1 | Initial condition sensitivity |

**Total Research Returns:** 16 from 15 breakthroughs (R05 has 4 returns; WP-01 contract is RR-016)

**Most Consequential:** R05 (Float32 FTZ) → 4 independent applications across vortex detection, numerical taxonomy, 3D visualization, and benchmarking.

---

### RR-016: HME Contract → Numerical Verification Gates

| Field | Value |
|-------|-------|
| `return_id` | RR-016 |
| `source_breakthrough` | WP-01 (Hardware measurement evidence contract, HME-001 through HME-007) |
| `application_domain` | Numerical verification gates / evidence classification |
| `application_type` | METHOD |
| `description` | The hardware measurement contract implements null/zero/value distinction, partial-run preservation, failure reason tracking, metadata sidecars, CPU-fallback attribution, and append-only evidence records. It is the instrument that WP-03 (numerical measurement verification) and WP-04 (asset transformation integrity) will use to structure their evidence. The contract itself is not an execution; it is the measuring instrument. |
| `evidence` | `evidence/hw_measurement_contract/` (hw_measurement_contract.py, hw_evidence_harness.py, test_hw_measurement_contract.py 17/17 pass, run_tests.py, README.md, HME_WORK_PACKAGE_1_COMPLETE.md) |
| `status` | IMPLEMENTED |
| `date` | 2026-12-11 |
| `notes` | 17/17 pytest pass on Windows Python 3.11.9 (numpy 2.4.6, scipy 1.17.1, cupy 14.2.0). Validation of the contract is 17/17; validation of a numerical measurement using the contract is WP-03 and remains pending. Historical artifacts append-only, SHA-256 verified. Level 4 (independent reproduction) not applicable yet — the contract is an instrument, not an execution. |

## Next Registry Actions

1. **Track new returns** as work packages execute
2. **Update status** when returns move PROPOSED → IMPLEMENTED → VALIDATED → GENERALIZED
3. **Cross-link** returns that share evidence or generate new hypotheses
4. **Flag contradictions** where returns from different breakthroughs conflict

**Completed:**
- Work Package 1 → RR-016: Hardware measurement contract → numerical verification gates (IMPLEMENTED, 2026-12-11)

**Next Expected Returns:**
- Work Package 2 → RR-017: CUDA execution verification → kernel-level profiling
- Work Package 3 → RR-018: Numerical measurement verification → uncertainty quantification
- Work Package 4 → RR-019: Asset transformation integrity → geometric provenance chain