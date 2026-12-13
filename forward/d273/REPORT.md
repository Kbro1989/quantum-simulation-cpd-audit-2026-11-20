# D27.3 Forward Execution — Report

**Date:** 2026-12-11
**Pre-registration:** `../cpd_d273_forward_run_pregistration_2026-12-11.md` (criteria fixed before execution; not modified)
**Historical record:** `../cpd_d273_energy_reconciliation.md` — FROZEN, not read, not substituted, no status inherited.

## Result

**VALIDATED under the pre-registration's own criteria** (A new execution + B independent reproduction both within tolerance), with the instrument limitation recorded below.

| Execution | Path | Class | Final total energy | Max \|Δ\| vs A |
|---|---|---|---:|---:|
| EXEC-D273-0001 | production `SplitOperatorSolver(backend="numpy")` | CPU | 0.7499948325323975 | — |
| EXEC-D273-0002 | standalone split-step + direct observables (no `quantumlab` import) | CPU (independent reproduction) | 0.7499948325323921 | 5.44e-15 |
| EXEC-D273-0003 | production `SplitOperatorSolver(backend="cupy")` | GPU | 0.7499948325323964 | 2.00e-15 |

Tolerance (fixed pre-run): `tol = C·ε·S = 256 × 2.220446049250313e-16 × 1.0 = 5.6843418860808015e-14`.
All per-step comparisons (200 checkpoints × 3 quantities) for A vs B and A vs C are within tolerance.

Cross-checks:
- Input fingerprints identical across all three executions (same pinned configuration, including the k0=0.5 Gaussian).
- All raw values finite; no NaN/Inf.
- A vs B per-quantity max differences: KE 2.78e-15, PE 2.78e-15, total 5.44e-15.
- A vs C per-quantity max differences: KE 2.44e-15, PE 1.89e-15, total 2.00e-15.

## Status register (three separate statuses)

| Status | Result | Basis |
|---|---|---|
| Numerical cross-implementation agreement | **PASS** | A vs B, 200 checkpoints, max Δ 5.44e-15 (total) vs tol 5.684e-14; B imports no `quantumlab` |
| GPU device execution | **PASS** | C on RTX A1000 6GB, device_count 1, sync before readback, max Δ 2.00e-15 vs A |
| Contract E1 environment qualification | **NOT_PASS** | E1 interpreter not runnable; all runs used host Python 3.11.9 + CuPy 14.2.0 (WindowsApps site-packages) + CUDA 13.5 runtime. GPU success does not repair the contract |
| Physical-model correctness | **NOT_ESTABLISHED** | Agreement is numerical reproducibility of the pinned model, not validation against an independent physical reference or experiment; the tautological conservation residual cannot supply that evidence |

The pre-registration's `VALIDATED` flag (A and B pass) is retained as a separate field and does not collapse these four statuses.

Vortex-gate inputs were pinned before any gate derivation: `forward/vortex_gate/INPUT_PIN_2026-12-11.json` (hashes, constants, both holdout sets kept distinct, two degenerate `centre_std` observations preserved uncorrected).

## What the executions established

1. The production NumPy path reproduces the pinned configuration and yields a stable total energy (≈0.75) over 200 steps.
2. An independently written implementation (no `quantumlab` import) reproduces the same observables to ~5e-15 per step — implementation independence is established for this configuration, not just same-code-two-backends.
3. The production CuPy path executes on the actual device and agrees with the NumPy path to ~2e-15, with explicit synchronization before readback. Device: NVIDIA RTX A1000 6GB Laptop, device_count 1.

## Instrument limitations (recorded, not hidden)

1. **The pre-registered conservation residual is tautological.** `total` is defined as `KE + PE` by the observable, so `KE + PE − total` is identically 0 in every record. It is not an independent conservation test. This is recorded in each record under `conservation[].residual_definition`.
2. **Energy drift is reported separately and is not covered by the floating-point tolerance.** Max |E_t − E_0| over 200 steps is 6.2492e-6 for all three executions (final drift 5.1668e-6). This drift is Trotter/splitting bias — method error, not roundoff — and is identical across the three paths to ~1e-15, which is evidence that the three implementations share the same systematic splitting error rather than accumulating independent noise. It is not used to change PASS/FAIL, because the pre-registration's tolerance is a floating-point comparison bound.
3. **Correction history:** the first independent-reproduction run returned 1.1874169340068617 and failed against A. Cause found by cross-comparison: a double square root in the initial-state normalization (`psi / sqrt(norm)` where `norm` was already `sqrt(Σ|ψ|²dx)`). Fixed in `exec_b_reference_independent.py`; the corrected run is the record above. The faulty value is reported here rather than left implicit.

## Backend discovery (pre-registration §3b)

- Search performed in the audit workspace and production checkout for CPU, CuPy, CUDA, dispatch, hybrid, and verification paths for the 1D D27.3 energy computation.
- Found: production `SplitOperatorSolver` with `backend="numpy"` and `backend="cupy"`; production `total_energy_expectation`; `cpd_independent_recomputation.py` (same-code-two-backends, not an independent implementation — consistent with the 2026-12-11 examination).
- CuPy 14.2.0 is importable and functional in this environment (device query + kernel execution + sync + readback verified), so GPU execution was available and was performed rather than excluded.
- `SplitStep3DGPU` is the 3D-specific solver and was not used for the 1D case.
- No new GPU solver was written, per the decision rule.

## Environment identity (deviations recorded, not smoothed)

- Contract E1 specifies `.venv_p3_cu12_runtime\Scripts\python.exe` with `cupy-cuda12x`/CUDA 12. That venv is not runnable (site-packages carry CuPy bytecode without `__init__.py`/dist-info).
- All three executions ran under the host Python 3.11.9 (`C:\Users\krist\AppData\Local\Microsoft\WindowsApps\python3.11.exe`), NumPy 2.4.6, SciPy 1.17.1.
- The GPU execution therefore used CuPy 14.2.0 from the WindowsApps Python site-packages with the system CUDA 13.5 runtime and driver 597.06. Hardware is the RTX A1000 6GB; this is E1-equivalent hardware/software but not the contract's named interpreter or CUDA 12 pin.
- Consequence: the GPU result is valid evidence of device execution and numerical agreement in this environment; it is not a qualification of contract E1 as specified.

## Residual unverified scope

- GPU equivalence is established for this pinned 1D configuration only; it is not a general GPU qualification.
- No performance measurement was made or claimed (correctness and performance are separate evidence streams).
- No frozen historical artifact was modified, regenerated, or re-classified. The historical D27.3 record retains its prior status.
- The pre-registration's conservation criterion remains tautological; a future revision should replace it with drift-based conservation plus an explicit Trotter-error allowance. This report does not amend the pre-registration.

## Artifacts

- `forward/d273/tolerance_derivation.json` — pre-run tolerance constants
- `forward/d273/exec_a_production_cpu.py`, `exec_b_reference_independent.py`, `exec_c_production_gpu.py`
- `forward/d273/compare.py` — applies pre-registered tolerances
- `forward/d273/records/EXEC-D273-0001.json`, `EXEC-D273-0002.json`, `EXEC-D273-0003.json`
- `forward/d273/records/comparison_record.json` — acceptance record (`VALIDATED: true`)
