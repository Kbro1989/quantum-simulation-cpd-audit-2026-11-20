# PASS3D_HISTORICAL_WORKLOAD_AND_INTEGRATION_DELTA

**Generated:** 2026-12-15T03:43:43.290037+00:00

**Reference Passes:** PASS3A, PASS3B, PASS3C

**Baseline Commit:** bfb08b48217ea38a43735978e0f3d1e194ec6567

## Discovery Summary

- **time_dependent_hamiltonian**: 2 files
- **quantum_state_visualization**: 185 files
- **depth_reconstruction**: 0 files (`NOT_FOUND_IN_SCANNED_SCOPE`)
- **shap_e_kingwen_3d**: 0 files (`NOT_FOUND_IN_SCANNED_SCOPE`)
- **scientific_visual_integration**: 0 files (`NOT_FOUND_IN_SCANNED_SCOPE`)
- **visual_corpus_analysis**: 0 files (`NOT_FOUND_IN_SCANNED_SCOPE`)
- **vision_comparison**: 0 files (`NOT_FOUND_IN_SCANNED_SCOPE`)
- **engine_integration**: 11 files
- **gpu_cpu_parity_extended**: 10 files
- **historical_datasets**: 0 files (`NOT_FOUND_IN_SCANNED_SCOPE`)
- **integration_bridges**: 0 files (`NOT_FOUND_IN_SCANNED_SCOPE`)

**Total Discovered:** 208 files

## Detailed Findings

### 3D-01: Time-Dependent Hamiltonians

Found **2 files**:

- `evidence\probe_06_time_dependent.txt` (1079 bytes)
- `probes\probe_06_time_dependent.py` (3327 bytes)

**Mathematical Authority:** Dynamic potential sampling vs frozen t=0 legacy solver discrepancy. Time-dependent GPE/SSF with correct vs incorrect potential sampling.

---

### 3D-02: Quantum State Visualization

Found **185 files**:

- `evidence\phase38_visualization_attribution\1d\phase38_visualization_attribution_1d.json` (27807 bytes)
- `evidence\phase38_visualization_attribution\1d\simulation_1d.gif` (117790 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_000_t0.000s.png` (36101 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_001_t0.100s.png` (36470 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_002_t0.200s.png` (39975 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_003_t0.300s.png` (40377 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_004_t0.400s.png` (40000 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_005_t0.550s.png` (40508 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_006_t0.650s.png` (40478 bytes)
- `evidence\phase38_visualization_attribution\1d\frames\frame_007_t0.750s.png` (40566 bytes)
- ... and 175 more

**Mathematical Authority:** Wavefunction phase and density visualization. Probability density from |psi|^2, phase maps.

---

### 3D-03: Engine Integration

Found **11 files**:

- `cpd_stage1_cpd_v1_reproduction_2026-11-23.md` (3727 bytes)
- `cpd_stage1_cupy_conditional_failures_2026-11-23.md` (2548 bytes)
- `cpd_stage1_qualifications_2026-11-23.md` (4304 bytes)
- `cpd_stage1_remediation_evidence_cpd_p0_1_2026-11-23.md` (5442 bytes)
- `cpd_stage1_test_consumer_contract.py` (3448 bytes)
- `cpd_stage1_test_cpd_p0_1.py` (5031 bytes)
- `cpd_stage1_test_cpd_v1.py` (3764 bytes)
- `cpd_stage1_test_cpd_v1_gpu.py` (3518 bytes)
- `STAGE1_capability_dependency_matrix.md` (19848 bytes)
- `STAGE1_STAGE2_CROSSREFERENCE.md` (19812 bytes)
- `merge_recovery_2026-12-09\provenance_stages_2026-12-09.md` (9759 bytes)

**Mathematical Authority:** Godot scenes, OpenUSD stages, Blender integration. Engine-specific formats.

---

### 3D-04: GPU/CPU Parity Extended

Found **10 files**:

- `benchmarks\priority2\cpu_gpu_crossover\correctness_results.json` (1063 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\raw_samples.jsonl` (26372 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\run_experiment_b.py` (11118 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\statistical_analysis.json` (4208 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\workload_manifest.json` (475 bytes)
- `benchmarks\priority2\reports\crossover_report.md` (3501 bytes)
- `nvidia_validation\domain21_precision_zero_floor\domain21_precision_zero_floor.json` (3032 bytes)
- `nvidia_validation\domain21_precision_zero_floor\domain21_precision_zero_floor.py` (12457 bytes)
- `nvidia_validation\domain21_precision_zero_floor\domain21_run.log` (732 bytes)
- `validation_artifacts_ext\domain18_cpu_gpu_precision.png` (251354 bytes)

**Mathematical Authority:** Float32/64 comparison, FTZ (flush-to-zero), subnormal behavior, precision crossover. Numerical parity vs geometry parity.

---

### 3D-05: Not Found in Scanned Scope

- **depth_reconstruction**: `NOT_FOUND_IN_SCANNED_SCOPE` (not `HISTORICALLY_NONEXISTENT`)
- **shap_e_kingwen_3d**: `NOT_FOUND_IN_SCANNED_SCOPE` (not `HISTORICALLY_NONEXISTENT`)
- **scientific_visual_integration**: `NOT_FOUND_IN_SCANNED_SCOPE` (not `HISTORICALLY_NONEXISTENT`)
- **visual_corpus_analysis**: `NOT_FOUND_IN_SCANNED_SCOPE` (not `HISTORICALLY_NONEXISTENT`)
- **vision_comparison**: `NOT_FOUND_IN_SCANNED_SCOPE` (not `HISTORICALLY_NONEXISTENT`)
- **historical_datasets**: `NOT_FOUND_IN_SCANNED_SCOPE` (not `HISTORICALLY_NONEXISTENT`)
- **integration_bridges**: `NOT_FOUND_IN_SCANNED_SCOPE` (not `HISTORICALLY_NONEXISTENT`)

**Search scope:** Full tree audit excluding .venv, __pycache__, .git, venvs, cache, node_modules.
**Ignored paths:** .venv_p3_cu12_runtime, .venv_p3_audit, p3_isolated_env, .ci-test-venv, cache, node_modules

## Five-Identity Classification

Each discovered artifact must be classified across five independent identities:

1. **Mathematical problem** — Hamiltonian, PDE, eigenvalue problem
2. **Numerical implementation** — Discretization, operators, precision, BCs
3. **Actual producer** — Which Python program generated the numerical data
4. **Representation generator** — Which program converted data to PNG/GIF/PLY/OBJ
5. **Independent validation** — Evidence establishing correctness independently

**Critical rule:** A verified producer does NOT imply verified mathematics.

## King Wen Separation

King Wen mathematical recovery (extraction, MathML/AST, KING-WEN integration) remains **separate** from QuantumLab and the quantum/geometric simulation program. Shared 3D formats or visualization libraries do not establish shared mathematical authority.

## Acceptance Assessment

**Discovery: ACCEPTED**

**Completeness: NOT YET ESTABLISHED**

PASS3D identifies historical workload families and integration bridges that may fall outside PASS3A-C. The absence of historical tooling and datasets is `NOT_FOUND_IN_SCANNED_SCOPE`, not proof of nonexistence.
