# D27.3 Backend Examination — Read-Only Findings

**Date:** 2026-12-11
**Status:** READ-ONLY examination. No benchmark, no new execution, no modifications. This records what the two existing GPU probes and the production QuantumLab CUDA implementation each compute, before any reference-implementation selection.
**Scope:** `nvidia_validation/domain27_zero_floor/physics_integration.py` (audit), `nvidia_validation/domain27_zero_floor/zero_floor_classification.py` (audit), and the production QuantumLab CUDA implementation (`quantum-simulation-main/quantum-simulation-main/quantumlab/`).

---

## 1. The two existing GPU probes (audit repo)

### 1.1 `physics_integration.py` (471 lines) — labeled Domain 27.3

- **Imports** the production implementation: `quantumlab.solvers.split_operator.SplitOperatorSolver`, `backends.get_backend/cupy_available`, `core.grid`, `core.wavefunction`, `core.absorbing_boundary`, `potentials.oscillator`, `observables.current.vortex_positions`, `observables.expectation` (incl. `total_energy_expectation`), plus `cupy`.
- **Contains its own** `classify_zero(val, precision)` (line 48) returning NULL/NAN/INF/EXACT_ZERO/SUBNORMAL/NORMAL.
- **Tests** (all `test_*`, driven by `main`): `test_gaussian_tail_decay`, `test_vortex_core_density_floor`, `test_fft_numerical_zeros` (operates on `cupy.asarray`/`cupy.fft` directly), `test_gaussian_current_evolution`, `test_energy_threshold_with_zero_floor`.
- **Energy comparison:** `test_energy_threshold_with_zero_floor` (lines ~380-381) computes `total_energy_expectation(psi_cpu, V, ...)` and `total_energy_expectation(psi_gpu, V, ...)` and compares — i.e. it calls the **production** energy observable on CPU and GPU wavefunctions.
- **What it does NOT contain:** a standalone D27.3 energy computation from first principles. It orchestrates the production solver/observables and adds zero-floor classification tests. No execution_id, no pre-registered tolerance, no environment fingerprint in the probe itself.

### 1.2 `zero_floor_classification.py` (427 lines) — docstring says Domain 27.2

- **Imports** the production implementation (`SplitOperatorSolver`, backends, grid, wavefunction, `total_energy_expectation`, `position_expectation`) plus `cupy`.
- **Contains its own** `classify_value(value, device, precision)` (line 56) with backend-specific classes: `GPU_FTZ_ZERO`, `UNDERFLOW_ZERO`, `SUBNORMAL`, `EXACT_ZERO`, and `classify_device_array`.
- **Tests:** `test_precision_modes`, `test_subnormal_handling` (cupy vs numpy subnormals), `test_nan_inf_propagation`, `test_vortex_core_precision`, `test_norm_energy_conservation` (lines ~300/305 compare CPU vs GPU `total_energy_expectation`), `test_ftz_presence` (detects FTZ by contrasting CPU vs GPU on a subnormal).
- **What it does NOT contain:** a standalone D27.3 energy computation. It orchestrates the production observables and layers backend-specific zero-floor classification/FTZ detection. No pre-registered tolerance or execution identity.

**Shared boundary (both probes):** they are **experiment harnesses that call the production quantumlab** on CPU (NumPy/SciPy) and GPU (CuPy via the backend), then compare energies and classify zeros. The computation itself lives in the production repo, not in the probes. The probes carry their own classification logic, not the production's.

**Labeling inconsistency:** `physics_integration.py` is labeled Domain 27.3; `zero_floor_classification.py`'s docstring says Domain 27.2. Both live under `domain27_zero_floor/`. The labeling should be reconciled before either is cited as "the D27.3 probe."

---

## 2. The production QuantumLab CUDA implementation

### 2.1 `quantumlab/solvers/split_step_3d_gpu.py` (163 lines) — `SplitStep3DGPU`

- CuPy-accelerated 3D split-step Fourier solver; operators transferred to GPU once; supports in-VRAM batch stepping (`step_sequence`/`step_gpu`); **automatic fallback to CPU (SciPy) if CuPy is unavailable** (and on device-selection failure).
- Documents: "CPU and GPU agree to floating-point round-off (measured max|dU_T| = 1.1e-16, max|dpsi| per step 8.4e-17 .. 3.1e-16); they are not bit-identical because the two backends use different FFT libraries and accumulation orders."
- This is the **time-evolution** solver, not the energy observable. The energy comes from the observables layer.

### 2.2 `quantumlab/observables/expectation.py` (173 lines) — energy observables

- `total_energy_expectation(wf, potential, hbar, m)` = `kinetic_energy_expectation` + `potential_energy_expectation`.
- `kinetic_energy_expectation` = sum over axes of `momentum_squared_expectation(wf, axis, hbar) / (2m)`. `momentum_squared_expectation` works in **k-space**: `phi_prob = |FFT(psi)|²`, sums `p² * phi_prob * dk`.
- `potential_energy_expectation` = `sum(V * prob) * dx*dy*dz`, where `V = potential.evaluate(grid)` and `prob = wf.probability_density`.
- So total energy = kinetic (k-space momentum²) + potential (real-space V·probability). This is the production computation the probes call.

### 2.3 `quantumlab/core/wavefunction.py` — Gaussian signature

- `WaveFunction1D.gaussian(grid, x0, k0, sigma)` = `exp(-(x-x0)²/(4σ²)) · exp(i k0 x)`.
- The D27.3 historical record used `WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)` → x0=0, k0=0.5, sigma=1.

### 2.4 What the production implementation computes (summary)

- Time evolution: CuPy split-step FFT (with CPU fallback), documented round-off-level CPU/GPU agreement, not bit-identical.
- Energy: `total_energy_expectation` = kinetic (k-space Σp²·|ψ̂|²/2m) + potential (ΣV·|ψ|²·dV). Deterministic given grid/potential/dt/hbar/m/backend.

---

## 3. Equivalence — what is aligned and what is UNESTABLISHED

Per the requirement not to assume the probes and a clean GPU implementation are equivalent merely because both are labelled D27.3:

| Level | Aligned | Unestablished / to verify |
|-------|---------|--------------------------|
| Equation-level | Both ultimately route to the production `total_energy_expectation` (probes call it; production defines it as KE_kspace + PE_realspace) | Whether a clean implementation uses the same decomposition (k-space KE vs real-space KE; same V evaluation) — must be confirmed, not assumed |
| Input-level | Probes pass production grids/wavefunctions/potentials; D27.3 config is x0=0, k0=0.5, sigma=1 (1D) | The exact grid/shape/potential/hbar/m a clean run must pin, and whether the probes' test grids match the canonical D27.3 input — must be confirmed |
| Boundary-condition | Probes test zero-floor/FTZ behavior; production solver has absorbing-boundary and renormalization options | Which boundary conditions/renormalization a clean run uses, and whether the probes' boundary settings match — must be confirmed |

**Not asserted:** that the probes, a clean GPU implementation, and the production solver are numerically equivalent. They share the production observables where the probes call them, but the probes add their own classification logic and test grids, and a clean implementation would be new code. Equation/input/boundary equivalence must be established before any reference selection.

---

## 4. Recorded execution architecture (per the recommended approach)

| Component | Role | Evidence classification |
|-----------|------|------------------------|
| Existing `domain27_zero_floor` probes | Historical GPU reference | Existing implementation; independently reassessed |
| New clean D27.3 GPU execution | Forward GPU implementation | New execution, governed by pre-registration |
| Clean CPU execution | Numerical reference | New execution, same input fingerprint |
| CPU/GPU reconciliation | Cross-backend verification | Separate evidence population |

One fingerprinted canonical input spec → CPU execution (new ID) + GPU execution (new ID) → independent numerical reconciliation (KE/PE/total/conservation/dtype tolerances) → independent reproduction (distinct IDs).

---

## 5. Open decisions (for the authorized forward task)

1. Does the forward GPU reference = the existing probes (reassessed), a clean new GPU execution, or the production `SplitStep3DGPU` + `total_energy_expectation` directly?
2. What is the canonical D27.3 input fingerprint (grid, potential, hbar, m, dt/steps, backend) — to be pinned before any run.
3. How to reconcile the 27.2 vs 27.3 labeling of the two probes.
4. Whether the production CUDA source is the GPU authority even though the search hits are in the audit repo.

---

## 6. Addendum — pinned historical config, actual GPU authority, recomputation lineage

### 6.1 Canonical D27.3 input configuration (pinned from `cpd_independent_recomputation.py`)

The historical D27.3 recomputation fixes the full configuration:

```
n = 256;  x_min, x_max = -8.0, 8.0
grid = Grid1D(256, -8.0, 8.0)
V    = HarmonicOscillator(omega=1.0, m=1.0)
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)   # x0=0, k0=0.5, sigma=1
psi0.normalize()
cpu_solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend="numpy")
psi_cpu    = cpu_solver.evolve(psi0, 200)
gpu_solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend="cupy", device_id=0)
psi_gpu    = gpu_solver.evolve(psi0, 200)
cpu_energy = total_energy_expectation(psi_cpu, V, hbar=1.0, m=1.0)
gpu_energy = total_energy_expectation(psi_gpu, V, hbar=1.0, m=1.0)
```

Reported values: cpu_energy 0.7499948325323975, gpu_energy 0.7499948325323964 (disagreement ~1e-15); the same script also recomputes center/variance, FFT normalization, phase, 2D vortex-core density, and norm, all reported at ~1e-15 or better agreement. **Grid, dt=0.01, hbar=1.0, m=1.0, 200 steps, oscillator omega=1.0, Gaussian (0, 0.5, 1.0) are now pinned from the recomputation script — not inferred.**

### 6.2 The GPU authority is `SplitOperatorSolver(backend="cupy")`, not `SplitStep3DGPU`

`SplitStep3DGPU` is the **3D-specific** GPU solver. D27.3 is **1D** (`Grid1D`/`WaveFunction1D`), and its production GPU path is `SplitOperatorSolver(..., backend="cupy")` backed by an `ArrayBackend` (`get_backend`). Per its docstring, `evolve` keeps ψ **on the device between steps** and copies back only for callbacks/at the end; `step` copies per call. The absorber is optional and defaults to `None`.

**Correction to the recommended-treatment table:** the candidate GPU computational authority for the 1D D27.3 case is `SplitOperatorSolver` with the cupy backend, not `SplitStep3DGPU`. `SplitStep3DGPU` would be the authority only for a 3D variant.

### 6.3 The "independent recomputation" is same-code-two-backends, not an independent implementation

`cpd_independent_recomputation.py` calls the **same production** `SplitOperatorSolver` and `total_energy_expectation` on the numpy and cupy backends. It verifies the producers report the actual implementation's values — the script's own docstring says so ("verify that the producer functions report correct values per the actual quantumlab implementation, not to verify that the values match"). It is therefore **not** an independent implementation; it is one implementation across two backends. True implementation independence (a separate calculation of the same quantity) is NOT established by it.

### 6.4 Boundary treatment

`SplitOperatorSolver.__init__` takes `absorber=None` by default; the D27.3 recomputation and the probes' shown solver calls pass no absorber, so the default (no absorbing layer — effectively periodic/implicit) applies. The probes import `AbsorbingBoundaryLayer` but do not pass it in the shown calls. Any absorbing-boundary or renormalization setting must be explicitly pinned for a clean run; the historical default is no absorber.

### 6.5 Probes' actual parameters (summary)

- `physics_integration.py`: energy test uses the canonical config (gaussian(0, 0.5, 1), 200 steps, dt 0.01, HarmonicOscillator); other tests use other Gaussians and, in some cases, `potential=None` (free space). Grid variables `n/x_min/x_max` are defined per test.
- `zero_floor_classification.py`: `Grid1D(256, -8.0, 8.0)`, `HarmonicOscillator(omega=1.0, m=1.0)`, but its 1D energy/norm tests use `gaussian(0.0, 1.0, 1.0)` (**k0=1.0, not the canonical 0.5**); 2D vortex-core cases use `gaussian(-3.0, 2.0, 1.0)`. So the probes are not all running the canonical D27.3 state.

### 6.6 Observable backend behavior

`total_energy_expectation` is backend-agnostic in effect — the recomputation shows cpu_energy ≈ gpu_energy to ~1e-15 — but it is the **same function** applied to wavefunctions produced by the two backends. It does not constitute two independent calculations of the quantity.

This addendum is read-only and does not select a reference or authorize execution.

---

## Related Artifacts

- `cpd_d273_forward_run_pregistration_2026-12-11.md` — pre-registration (record fields, tolerance, acceptance, backend-discovery gate §3b, discovery record §3b.1).
- `cpd_forward_research_target_2026-12-11.md` — target selection.
- `cpd_g9_provenance_coverage_map_2026-12-11.md` — frozen historical boundary (G9).
