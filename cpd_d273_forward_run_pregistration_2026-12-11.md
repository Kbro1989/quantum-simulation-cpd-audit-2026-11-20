# D27.3 Forward Run — Pre-Registration and Acceptance Criteria

**Date:** 2026-12-11
**Status:** Pre-registration. No execution performed. This document locks the record requirements, the numerical tolerance method, and the acceptance criteria BEFORE any run, so the criteria cannot be tuned after seeing results.
**Scope:** Forward research only. The historical D27.3 record (`cpd_d273_energy_reconciliation.md`, and its prior classifications) is FROZEN and is not modified, re-labeled, or substituted.
**Backend neutrality:** CPU is NOT assumed the default or the only path. The first script inspected being NumPy does not make the computation CPU-only. Backend discovery precedes any backend exclusion (see §3b).

---

## 1. Record separation (mandatory)

The historical D27.3 result and the new D27.3 execution are **separate research records**:

- **Historical record** — `cpd_d273_energy_reconciliation.md` and any prior status attached to it. Frozen. It describes the parameter-resolution of the 0.75-vs-0.625 discrepancy as previously assessed. It is not evidence for the new run, and the new run does not inherit its status.
- **New execution record** — produced by this forward run under the clean-execution baseline. It is its own record with its own execution_id, inputs, environment, raw measurements, numerical verification, and (separately) independent reproduction.

The two are never merged into one claim. A conclusion from the new run applies only to the new execution.

---

## 2. What the new run must establish (six fields)

1. **Execution identity** — unique execution_id; source commit (or explicit "uncommitted"); script SHA-256; execution_status.
2. **Input identity** — grid dimensions; timestep; Gaussian parameters (x0, k0, sigma); initial condition definition; any potential/definition; an input fingerprint (hash of these).
3. **Environment identity** — Python version; NumPy version; SciPy version (if used); operating system; CPU model/core count; working dtype (e.g., float64). No GPU required.
4. **Raw measurements** — KE, PE, and total energy at every recorded checkpoint (per-step or per-checkpoint as defined in advance), not only a final aggregate.
5. **Numerical verification** — conservation residuals (KE+PE vs total), component reconciliation (each component's own computation vs its reported value), and finite-value checks (no NaN/Inf).
6. **Independent reproduction** — a second execution with a distinct execution_id, independently recomputing the results from the same input fingerprint, compared against the first.

---

## 3. Numerical tolerance (explicit derivation, not "assert equality")

Machine-precision agreement must carry an **explicit tolerance derived from the computation and floating-point precision**, recorded with the run. The rule: compare with a tolerance, never with bare equality.

**Derivation method (to be computed and recorded before the run):**

Let:
- `eps` = machine epsilon of the working dtype (for float64, eps = 2^-52 ≈ 2.22e-16).
- `S` = the scale of the quantities being compared, e.g. S = max(|KE|, |PE|, |total|) or the sum of absolute term magnitudes, whichever the comparison involves.
- `n_ops` = the number of floating-point operations in the relevant summation/comparison path (recorded, not guessed).

A defensible tolerance bound is:

```
tol = C * eps * S
```

where `C` is a safety factor derived from the operation count — for a summation of n terms, a worst-case bound is on the order of n, and a typical/random-rounding bound is on the order of sqrt(n); `C` must be stated (worst-case or typical) and justified, not chosen after seeing the result.

**Acceptance uses:** `|computed - recomputed| <= tol` (and conservation residual `|KE + PE - total| <= tol` with its own S and n_ops), not `== 0`.

**Required recording:** the actual `eps`, `S`, `n_ops`, chosen `C`, the resulting `tol`, and the observed residuals — so the tolerance is auditable and was fixed before the outcome was known. If the observed residual exceeds `tol`, the run fails; the tolerance is not relaxed afterward.

**Note:** for a single deterministic evaluation (no sampling), the tolerance reflects floating-point accumulation in the energy computation and the comparison path, not statistical variance. A second independent execution uses the same derived tolerance (or its own, recorded) for its comparison.

---

## 3b. Backend discovery and multi-backend execution gate (mandatory, before execution)

Two separate questions are investigated together but not conflated:

1. **Can the computation be independently verified?** (Can a third party recompute it from pinned inputs?)
2. **Can the same computation be executed through different hardware backends and compared?** (CPU vs GPU vs hybrid, with numerical equivalence.)

**Backend discovery must precede backend exclusion.** Before any execution classification, search the repository and its dependencies for existing implementations — **by mathematical operation and data flow, not by filenames containing `gpu` or `cuda`**:

- NumPy/SciPy CPU implementations.
- CuPy equivalents.
- CUDA kernels and custom GPU operators.
- Existing CPU/GPU dispatch mechanisms.
- Hybrid CPU/GPU execution paths.
- GPU verification and parity tests.
- Existing benchmark and numerical evidence for the same equations.

Record what was searched, what was found, and, if GPU execution is unavailable, why it could not execute and what remains unverified. **Do not silently classify D27.3 as CPU-only because the first script inspected happens to use NumPy.** If GPU execution is unavailable, the exclusion is documented — search performed, implementations found, reason no execution, residual unverified scope.

**Three execution classifications (each requires actual execution evidence, not a flag):**

| Backend | Required evidence |
|---------|-------------------|
| CPU | Actual NumPy/SciPy execution |
| GPU | Actual CUDA device execution: kernel launch, synchronization, and readback |
| Hybrid | Explicit identification of which operations execute on which device, plus transfer boundaries |

A GPU availability flag is not proof of GPU execution. Neither is a successful CuPy import. (This matters given the earlier QuantumLab attribution problems: CPU fallback mislabeled as GPU, misleading environment flags, and CUDA configuration that did not establish actual device execution.)

**Numerical comparison and equivalence (not bit-identical):**

- **CPU** — reference execution.
- **GPU** — independent execution.
- **Hybrid** — record operation-level device attribution and transfer boundaries.
- Reconcile KE, PE, total energy, conservation residual, precision, and error bounds across backends.

Do **not** require bit-identical CPU/GPU results: different reduction orders, fused operations, and floating-point behavior can produce legitimate differences. Establish numerical equivalence using **pre-registered tolerances appropriate to each dtype and backend** (the §3 derivation, applied per backend).

**Performance kept separate from correctness.** A GPU implementation can be numerically correct but slower; a CPU implementation can be faster but numerically equivalent. Neither result determines the other's classification. Maintain separate evidence for: (a) numerical correctness, (b) hardware attribution, (c) execution reproducibility, (d) performance measurements.

**If GPU execution is unavailable:** document the search, the implementations found, why they could not execute, and what remains unverified. The run proceeds on the backends that can actually execute, with the unexecuted backends recorded as unverified — not silently dropped.

### 3b.1 Discovery record (2026-12-11) — scope: audit repo

**Scope confirmed:** all search hits are in `C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20` (the audit lab), not the production repo.

**"toolkit" search (user-reported 1197 hits / 59 files):** low-specificity term. My probe of the audit repo (case-insensitive substring, common dirs excluded) returned 781 hits / 103 files; the difference is matching rule (whole-word vs substring, case, included dirs). The hits are dominated by JSON inventory/register files (~160 hits each in `cpd_authoritative_evidence_register.json`, `workspace_inventory_quick.json`, `cache\scripts\fl.txt`) — data/registry noise, **not** evidence of a CUDA toolkit implementation. A raw "toolkit" count cannot establish toolkit or kernel presence.

**Discriminating term scan (audit repo, own files):**

| Term | Hits | Files |
|------|-----:|------:|
| cupy | 23,465 | 286 |
| cuda | 12,002 | 214 |
| dispatch | 3,620 | 371 |
| kernel | 783 | 133 |
| cp.cuda / cupy ops | 844 | 95 |
| hybrid | 248 | 20 |
| nvcc | 110 | 25 |
| nvidia-smi | 88 | 33 |
| parity | 77 | 31 |

These are a map of where to look, not proof of executable GPU paths — the audit repo is report/register-heavy, so mention counts are inflated by prose and data.

**Executing vs mention (own non-venv files):** ~67 files match an execution pattern, but that classifier is loose (JSON data files match `.get()`/`cp.` as strings). The genuine GPU-executing Python is concentrated in `nvidia_validation/` domain probes (domain19_cuda_residency, domain20_fft_performance, domain21_precision_zero_floor, domain22_memory_scaling, domain23_power_thermal, domain24_architecture_comparison, domain27_zero_floor/physics_integration.py + zero_floor_classification.py, nvml_diagnostic.py), `benchmarks/` (g9l, cpu_gpu_crossover, clock_state, warmup_characterization, p2_profiling_harness, perf_comparison, gpu_split_operator, reconciliation_env_probe), `scripts/` (phase37_instrument_solver, phase37_multi_step, run_lineage_instrumentation, verify_environment_contract, tmp_def002_gpu_test), `probes/probe_13_performance.py`, `usage_parser/`, and `evidence/hw_measurement_contract/`. The ~232 mention-only files are docs/reports/registers.

**D27.3-specific GPU execution:** `nvidia_validation/domain27_zero_floor/physics_integration.py` and `zero_floor_classification.py` are the D27.3-relevant GPU-executing probes. There is no single canonical D27.3 production GPU implementation in the audit repo; these are audit probes. (The production quantumlab CUDA source lives in the production repo, outside this search scope.)

**Open questions for the forward run:** (a) Use the existing `domain27_zero_floor` GPU probes as the GPU reference, or write a clean D27.3 GPU execution under the baseline? (b) Run a CPU reference alongside for numerical reconciliation? (c) Confirm whether the production quantumlab CUDA source should be the GPU authority even though the search hits are in the audit repo.

### 3b.2 Treatment decision and examination outcome (2026-12-11)

**Read-only examination completed** (`cpd_d273_backend_examination_2026-12-11.md`). The probes are **test harnesses around the production `SplitOperatorSolver`**, not competing implementations. They are preserved as historical verification evidence; neither is promoted to the canonical D27.3 GPU reference.

**Treatment table (locked):**

| Component | Treatment | Evidence classification |
|-----------|-----------|------------------------|
| `physics_integration.py` | Historical 27.3 GPU/CPU harness | Historical verification evidence |
| `zero_floor_classification.py` | Historical 27.2 GPU/CPU harness | Historical verification evidence |
| Production `SplitOperatorSolver(backend="cupy")` | Candidate GPU computational authority (1D D27.3 path) | Candidate authority; not yet adopted |
| New CPU implementation | Independent numerical reference | New execution, same input fingerprint |
| New GPU implementation | Contract-compliant forward execution | New execution, pre-registration |
| Reconciliation | Separate cross-backend evidence | Separate evidence population |

**Correction:** the candidate GPU authority for 1D D27.3 is `SplitOperatorSolver(backend="cupy")` (ArrayBackend; `evolve` keeps ψ on-device between steps, copies back for callbacks/end), **not** `SplitStep3DGPU` (which is the 3D-specific solver). `SplitStep3DGPU` would apply only to a 3D variant.

**Pinned historical configuration** (from `cpd_independent_recomputation.py`): Grid1D(256, −8.0, 8.0); HarmonicOscillator(omega=1.0, m=1.0); gaussian(0.0, 0.5, 1.0).normalize(); dt=0.01; hbar=1.0; m=1.0; 200 steps; backend numpy vs cupy device_id=0; total_energy_expectation(psi, V, hbar=1.0, m=1.0). Reported cpu_energy 0.7499948325323975 / gpu_energy 0.7499948325323964 (~1e-15).

**Three issues to resolve before implementation (per the examination):**
1. **Mathematical equivalence** — the new experiment must establish its component calculations use the same definitions, normalization and boundary conditions as the production `total_energy_expectation` (KE k-space Σp²|ψ̂|²/2m + PE ΣV|ψ|²dV).
2. **Historical configuration** — the Gaussian (x0=0, k0=0.5, σ=1) is pinned; grid/dt/hbar/m/potential/boundary are now pinned from the recomputation script (grid 256/−8/8, dt 0.01, hbar 1, m 1, HarmonicOscillator omega 1, default no absorber). Boundary must be explicitly stated (historical default = no absorber).
3. **Hardware authority** — production `SplitOperatorSolver(backend="cupy")` is the candidate GPU authority; its automatic CPU fallback must be accounted for. A GPU execution must establish actual device residency, kernel execution, synchronization and readback — a flag or CuPy import is not proof.

**Additional examination finding:** `cpd_independent_recomputation.py` is same-code-two-backends (calls the production solver/observable on numpy and cupy), not an independent implementation — the script's own docstring says it verifies producers against the actual implementation, not that values match. True implementation independence is NOT established by it.

**Not asserted:** that the probes, a clean GPU implementation, and the production solver are equivalent. Equation/input/boundary equivalence must be demonstrated before reuse is preferred over independence.

---

## 4. Acceptance criteria (separate for execution and reproduction)

**Precondition (applies to A and B):** the §3b backend-discovery gate has been completed and recorded — search performed, implementations found, execution classification (CPU/GPU/Hybrid per backend) established with actual execution evidence, and any unavailability documented. A CPU-only classification is valid only after this discovery is documented; it is not inferred from the first script being NumPy.

**A. New execution acceptance** — all must hold:
1. All six record fields present and internally consistent (execution/input/environment identities; raw measurements at every checkpoint; numerical verification results).
2. Conservation residual within tolerance (KE+PE vs total).
3. Component reconciliation within tolerance.
4. All raw values finite (no NaN/Inf).
5. The input fingerprint matches the documented D27.3 configuration (including the k0=0.5 Gaussian signature).

**B. Independent reproduction acceptance** — a second execution, distinct execution_id, independently recomputed:
1. Its raw measurements agree with the first within the derived tolerance.
2. Its record is complete to the same six fields.
3. The independent-reproduction field is populated with the second execution_id and the comparison result.

**C. VALIDATED gating:** the D27.3 forward result is **not VALIDATED** until **both A and B pass**. Passing A alone establishes the new execution; passing B alone is not sufficient without A. Until both pass, the status is at most "execution complete / reproduction pending" or "not validated," never VALIDATED.

**D. No inheritance:** neither A nor B inherits any status from the historical D27.3 record or from any prior execution. Each earns its own classification.

---

## 5. What this pre-registration does

- Fixes the record requirements, the tolerance method, and the acceptance criteria before execution.
- Keeps the historical D27.3 record frozen and separate.
- Defines VALIDATED as requiring both the new execution and independent reproduction to pass — not one, and not inheritance.
- Requires backend discovery before any backend exclusion, and keeps numerical correctness, hardware attribution, execution reproducibility, and performance as separate evidence streams.
- Does not perform the run, and does not modify any frozen artifact.

---

## Related Artifacts

- `cpd_forward_research_target_2026-12-11.md` — the target selection (D27.3 as first forward candidate).
- `cpd_g9_provenance_coverage_map_2026-12-11.md` — frozen historical boundary (G9).
- `cpd_benchmark_provenance_execution_identity_2026-12-11.md` — identifier schema and clean-execution lineage.
- `MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md` — E0 (Windows CPU) environment definition for the forward run.
- `cpd_d273_energy_reconciliation.md` — the frozen historical record this run does not inherit.
