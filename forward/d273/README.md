# Forward Research — D27.3 Energy Reconciliation (first forward execution)

**Status:** Forward execution records under the clean-execution baseline.
**Pre-registration:** `../cpd_d273_forward_run_pregistration_2026-12-11.md` (governs acceptance; this directory does not modify it).
**Target selection:** `../cpd_forward_research_target_2026-12-11.md` (D27.3 named strongest candidate).

## Scope

- Domain: quantum-simulation domain 27 (1D zero-floor / energy reconciliation).
- Pinned configuration (from `cpd_independent_recomputation.py` and `cpd_d273_backend_examination_2026-12-11.md`):
  `Grid1D(256, -8.0, 8.0)`, `HarmonicOscillator(omega=1.0, m=1.0)`,
  `gaussian(grid, 0.0, 0.5, 1.0).normalize()`, `dt=0.01`, `hbar=1.0`, `m=1.0`,
  200 steps, boundary = none (historical default, stated explicitly).
- The historical record `../cpd_d273_energy_reconciliation.md` is FROZEN and is not read,
  modified, or substituted. No status from it is inherited.

## What was built

| File | Role |
|------|------|
| `tolerance_derivation.json` | Pre-run tolerance derivation (fixed before execution) |
| `exec_a_production_cpu.py` | Execution A — production `SplitOperatorSolver(backend="numpy")`, per-step observables |
| `exec_b_reference_independent.py` | Independent reproduction — standalone implementation, no `quantumlab` import |
| `exec_c_production_gpu.py` | Backend comparison execution — production `SplitOperatorSolver(backend="cupy")`, per-step observables |
| `compare.py` | Applies pre-registered tolerances, writes comparison + acceptance record |
| `records/*.json` | Raw execution records (written by the execution scripts) |

## Non-goals

- No new GPU solver is written. The production cupy path is used only to test whether it
  provides correct computational machinery, as the pre-registration decision rule requires.
- No frozen artifact is regenerated, repaired, or re-classified.
- Performance is not measured here and is not part of any verdict.

## Environment note

The contract's E1 interpreter (`.venv_p3_cu12_runtime\Scripts\python.exe`) is not runnable
(its site-packages carry CuPy bytecode without `__init__.py`/dist-info). The GPU execution
therefore runs under the host Python 3.11.9 with CuPy 14.2.0 from the WindowsApps Python
site-packages. This is an environment-identity deviation, recorded per execution, not a
silent substitution.
