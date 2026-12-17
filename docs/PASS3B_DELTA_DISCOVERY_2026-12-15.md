# PASS3B_HISTORICAL_GENERATION_DELTA_DISCOVERY

**Generated:** 2026-12-15T03:38:35

**Reference:** PASS3A_HISTORICAL_MATHEMATICAL_GEOMETRIC_GENERATION_MAP

**Baseline Commit:** bfb08b48217ea38a43735978e0f3d1e194ec6567

## Discovery Summary

- **1d_wavefunction**: 4 files
- **2d_propagation**: 4 files
- **3d_evolution**: 4 files
- **bec_ground_state**: 11 files
- **gpu_cpu_parity**: 61 files
- **domain27_zero_floor**: 25 files
- **overlooked_evidence**: 69 files

**Total Discovered:** 178 files

## Detailed Findings

### 3B-01: 1D Wavefunction and Gaussian Workloads

Found **4 files**:

- `artifacts\initial_wavefunction` (341 bytes)
- `artifacts\initial_wavefunction.json` (341 bytes)
- `output\02_harmonic_oscillator_final.png` (214289 bytes)
- `output\02_harmonic_oscillator_spacetime.png` (950951 bytes)

**Mathematical Authority:** Harmonic oscillator wavefunction propagation with Gaussian initial state, split-step Fourier evolution, final/spacetime visualization.

---

### 3B-02: 2D Propagation, Interference and Potential Landscapes

Found **4 files**:

- `output\01_gaussian_barrier_dual.png` (229268 bytes)
- `output\01_gaussian_barrier_final.png` (426550 bytes)
- `output\01_gaussian_barrier_spacetime.png` (979585 bytes)
- `scripts\06_3d_gaussian_barrier.py` (4020 bytes)

**Mathematical Authority:** Gaussian barrier dual/visualization, split-step 2D propagation, 3D Gaussian barrier script.

---

### 3B-03: 3D Real-Time and Imaginary-Time Evolution

Found **4 files**:

- `literature_gpe_benchmarks\b1_results_2026-11-22.json` (507 bytes)
- `literature_gpe_benchmarks\benchmark_01_tf_profile.py` (4841 bytes)
- `literature_gpe_benchmarks\BENCHMARK_SPEC.md` (4855 bytes)
- `literature_gpe_benchmarks\results\benchmark_01_tf_profile.json` (270 bytes)

**Mathematical Authority:** Literature GPE benchmark with TF profile analysis, benchmark specification, results.

---

### 3B-04: BEC Ground-State Generations

Found **11 files**:

- `B—BEC_ground_state.png` (54278 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_evolution.gif` (102549 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_frame_100.png` (225160 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_frame_200.png` (230039 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_frame_300.png` (230307 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_rho_0p03.obj` (114994 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_rho_0p03.ply` (94389 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_rho_0p15.obj` (91161 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_rho_0p15.ply` (74636 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_rho_0p5.obj` (55876 bytes)
- `quantum_3d_asset_suite\B_bec_ground_state\bec_ground_state_rho_0p5.ply` (45743 bytes)

**Mathematical Authority:** Imaginary-time evolution of BEC ground state with multiple density thresholds (rho_0p03, rho_0p15, rho_0p5), PLY/OBJ geometry, PNG/GIF representations, evolution animation.

---

### 3B-05: GPU/CPU Parity Generations

Found **61 files**:

- `C—GPU_parity.png` (100045 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\correctness_results.json` (1063 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\raw_samples.jsonl` (26372 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\run_experiment_b.py` (11118 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\statistical_analysis.json` (4208 bytes)
- `benchmarks\priority2\cpu_gpu_crossover\workload_manifest.json` (475 bytes)
- `benchmarks\priority2\readiness_verify\p3_cu12_controlled_verify.json` (997 bytes)
- `benchmarks\priority2\results_cu12_controlled\p3_cu12_controlled_p2_profile.json` (34429 bytes)
- `C-gpu_parity_files\082931382c49.css` (19938 bytes)
- `C-gpu_parity_files\13b17f3696fc.css` (2280 bytes)
- ... and 51 more files

**Mathematical Authority:** C_gpu_parity GPU-generated geometry with density-based mesh outputs, CPU/GPU crossover benchmark with statistical analysis, p3_cu12_controlled verification, zero-floor density comparison. Note: matching geometry does not independently establish numerical parity — underlying arrays and observables must be compared.

---

### 3B-06: Zero-Floor, Precision and Numerical Boundary Experiments

Found **25 files**:

- `cpd_domain27_index_repair_verify_2026-11-22.py` (1795 bytes)
- `benchmarks\domain27\baseline_preservation.json` (4436 bytes)
- `nvidia_validation\domain21_precision_zero_floor\domain21_precision_zero_floor.json` (3032 bytes)
- `nvidia_validation\domain21_precision_zero_floor\domain21_precision_zero_floor.py` (12457 bytes)
- `nvidia_validation\domain21_precision_zero_floor\domain21_run.log` (732 bytes)
- `nvidia_validation\domain27_zero_floor\domain27_zero_floor_comparison.json` (3148 bytes)
- `nvidia_validation\domain27_zero_floor\domain27_zero_floor_physics.json` (9083 bytes)
- `nvidia_validation\domain27_zero_floor\generate_validation_artifacts.py` (15107 bytes)
- `nvidia_validation\domain27_zero_floor\physics_integration.py` (17726 bytes)
- `nvidia_validation\domain27_zero_floor\pix2text_extraction_report.json` (375 bytes)
- `nvidia_validation\domain27_zero_floor\validation_index.html` (4219 bytes)
- `nvidia_validation\domain27_zero_floor\zero_floor_classification.py` (15208 bytes)
- `nvidia_validation\domain27_zero_floor\energy_threshold_with_zero_floor\classification_breakdown.png` (31485 bytes)
- `nvidia_validation\domain27_zero_floor\energy_threshold_with_zero_floor\energy_distribution.png` (35163 bytes)
- `nvidia_validation\domain27_zero_floor\fft_numerical_zeros\fft_magnitude_spectrum.png` (33504 bytes)
- `nvidia_validation\domain27_zero_floor\fft_numerical_zeros\fft_zero_components.png` (34869 bytes)
- `nvidia_validation\domain27_zero_floor\fft_numerical_zeros\phase_agreement.png` (31095 bytes)
- `nvidia_validation\domain27_zero_floor\gaussian_current_evolution\gaussian_center.png` (32924 bytes)
- `nvidia_validation\domain27_zero_floor\gaussian_current_evolution\gaussian_evolution.gif` (32875 bytes)
- `nvidia_validation\domain27_zero_floor\gaussian_current_evolution\gaussian_variance.png` (35667 bytes)
- `nvidia_validation\domain27_zero_floor\gaussian_tail_decay\gaussian_tail_abs_sq.png` (57864 bytes)
- `nvidia_validation\domain27_zero_floor\gaussian_tail_decay\tail_threshold_summary.png` (44862 bytes)
- `nvidia_validation\domain27_zero_floor\vortex_core_density_floor\vortex_core_density.png` (32459 bytes)
- `nvidia_validation\domain27_zero_floor\vortex_core_density_floor\vortex_evolution.gif` (78356 bytes)
- `scripts\domain27_ieee754_reference.py` (11724 bytes)

**Mathematical Authority:** Domain 27 zero-floor classification, energy threshold with zero floor, FFT numerical zeros, vortex core density floor, Gaussian current evolution, Gaussian tail decay. Contains numerical evidence, execution provenance, independent evaluation requirements and visualization outputs.

---

### 3B-10: Historical Scripts, Notebooks, Outputs and Abandoned Producers

**No historical tooling files found** for the 7 listed tools: bridge_quantumlab_visualization.py, shap_e_kingwen_3d_generator.py, bridge_depth_anything_v2.py, pdf_visual_corpus_integrator.py, chroma_visual_reader.py, vision_comparison_pipeline.py, build_visual_review_log.py.

---

### Additional Datasets

**No dataset directories found** for depth_maps_16bit, depth_pointclouds, godot_scenes, openusd_stages, vision_comparison.

---

### 3B-09: Secondary Visualization and Evidence Trees

Found **69 files** across probes, validation_artifacts, validation_artifacts_ext.

- **probes**: 18 files
- **validation_artifacts**: 30 files
- **validation_artifacts_ext**: 21 files

**Mathematical Authority:** Probes 01-13 cover Strang ordering, hermiticity, normalization, Fourier, potentials, time-dependent, convergence, energy/momentum, vortex, absorber, CPU/GPU, resolution, performance. Validation artifacts domains 1-18 cover Strang, hermiticity, norm, Fourier, barrier, TD step, convergence, energy/momentum, vortex, absorber, gaussian width, aniso, Parseval, superposition, grid translation, threshold sensitivity, vortex charges, straight vortex, vortex ring, threshold map, underflow, zero taxonomy, CPU/GPU precision, resolution crosscheck.

---

## Reconciliation Against PASS3A

PASS3A mapped 12 generations with 432 artifacts across 16 directories.

PASS3B discovered additional files in 178 across 7 categories (1D/2D/3D wavefunction, BEC, GPU/CPU parity, domain27, overlooked evidence).

**Key distinction:** Many PASS3B files are validation outputs (PNG) and probe scripts (PY) that support existing generations rather than new independent generations. The 4 explicit quantum-simulation workload families (1D wavefunction, 2D propagation, 3D evolution, BEC ground state) are partially covered by existing visualizations (evidence/simulation_visualization, quantum_3d_asset_suite) but with separate provenance.

## Mathematical Authority Separation

Per user guidance, PASS3B distinguishes:

1. **Mathematical generation:** The physical/mathematical problem solved
2. **Numerical implementation:** Discretization, operators, precision, BCs
3. **Producer:** Which Python program generated the numerical data
4. **Representation:** Programs converting data to PNG/GIF/PLY/OBJ
5. **Independent validation:** Evidence establishing correctness independently of producer

## King Wen Separation

King Wen mathematical recovery work (extraction, MathML/AST, geometric generation, KING-WEN integration) is **not** included in this map. It is a separate program.
