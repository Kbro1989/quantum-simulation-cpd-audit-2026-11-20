# Forward Research Target — Strongest Independently Verifiable Result

**Date:** 2026-12-11
**Status:** Identification only. No experiment run. G9 remains frozen and untouched.
**Constraint:** No new historical reconstruction loop; no retroactive rehabilitation; forward work under the clean-execution baseline.

---

## 1. Two tracks (governance)

- **Historical research** — frozen evidence, preserved discrepancies, append-only corrections. No retroactive rehabilitation.
- **Forward research** — new experiments under the clean-execution baseline, with execution identity and measurement provenance captured from the start.

**No-inheritance rule:** a new experiment does not inherit an earlier experiment's confidence classification merely because it shares a script, solver, hardware, or research node. Each execution earns its own evidence status.

---

## 2. Assessment of candidate families

The clean-execution contract rewards: determinism, CPU-only (no GPU dependency for the verifier), pinned inputs, a clear pass/fail, and an independent recomputation path. Candidates assessed against the existing record:

| Family | Determinism | CPU-only verifier? | Clear pass/fail? | Independent recompute path? | Assessment |
|--------|:-----------:|:------------------:|:----------------:|:---------------------------:|------------|
| D27.3 energy reconciliation (quantum domain 27) | High (fixed params/grid) | Yes (numpy/scipy) | Yes (energy agreement ~1e-15) | Yes — recompute gaussian + energy from pinned parameters | **Strongest** |
| Vortex gate derivation | Medium — consumes development profiles (L=6,8,12) | Yes | Partly (circle fit error vs true) | Needs the profiles pinned as inputs | Secondary |
| 3D asset pipeline | High transforms | Yes for CPU path | Geometry integrity checks | Asset lineage gaps weaken it | Not preferred |
| G9 benchmarks | Low (historical) | n/a | n/a | Frozen; no new run | Excluded (frozen) |

**Recommendation: the D27.3 energy-reconciliation domain (quantum-simulation, domain 27) is the strongest independently verifiable target.**

Why:
1. **Deterministic, with a CPU verification path — but backend-neutral.** The D27.3 case reduces to a fixed initial-state energy computation: `WaveFunction1D.gaussian(grid, x0=0.0, k0=0.5, sigma=1.0)` then total energy. CPU (numpy/scipy) is the baseline verification path, but backend discovery must first establish whether GPU/hybrid implementations exist (by math operation/data flow, not filenames). CPU-only is an outcome of documented discovery, not a presupposition; a GPU/hybrid path, if it exists and executes, is compared with pre-registered per-backend tolerances.
2. **A documented, checkable resolution.** The 0.75 vs 0.625 discrepancy was resolved by the `gaussian` signature (k0=0.5, not k0=0). A clean run re-derives this: it recomputes the energy with the pinned signature and confirms the agreement at machine precision (the existing record shows 0.00e+00 agreement). The parameter fact (k0=0.5) is independently checkable by reading the call and the signature.
3. **Clear pass/fail.** Conservation/agreement to machine precision is an unambiguous criterion; a mismatch is a real failure, not a judgment call.
4. **Independent reproduction is natural.** A second implementation (or a second clean run with a fresh execution_id) recomputes the same number from the same pinned inputs — exactly what the contract's independent-reproduction field is for.
5. **No unattested historical dependency.** The forward run is new; it does not inherit any G9 or D27.3 historical classification. It earns its own status.

**Secondary candidate: vortex gate derivation** — analytically strong (closed-form closure r*=1.6018862051 recorded as PROVEN) but the current script consumes development profiles (L=6,8,12). It becomes a strong candidate only if those profiles are pinned as first-class inputs (fingerprints) so the derivation is reproducible from inputs alone.

**Not preferred: 3D asset pipeline** — deterministic transforms, but asset-lineage gaps (manifest vs correction candidate, mirror revisions) make independent verification harder without first resolving provenance.

---

## 3. Clean-execution baseline for a D27.3 forward run

The forward run would carry, from acquisition:

```
execution_id: <new, unique>
  source_commit: <commit or explicit uncommitted>
  script_sha256: <hash of the energy computation script>
  environment_fingerprint: {Python, numpy/scipy versions, platform, E0 Windows CPU}
  hardware_fingerprint: {CPU model, core count; no GPU required}
  input_fingerprint: <hash of grid definition + gaussian params (x0, k0, sigma) + potential>
  execution_status: completed
  measurement_populations:
    - population_id: initial_state_energy
      measurement_scope: single (deterministic, no sampling)
      raw_observations: per-component energies (KE, PE, total) at the pinned grid
      aggregation_method: sum (KE+PE=total), unit stated; machine-precision agreement vs independent path
      independent_reproduction: recorded separately when a second run/implementation matches
```

**Pass/fail:** total energy equals the independently recomputed value to machine precision, and the KE+PE decomposition sums to the total. The k0=0.5 signature is confirmed by the input fingerprint matching the documented call.

**Independent verification:** a second party (or a second clean run under a new execution_id) recomputes from the pinned input fingerprint and compares. Because the computation is CPU-only and deterministic, this is feasible without the RTX A1000.

---

## 3b. Read-only examination outcome (2026-12-11)

`cpd_d273_backend_examination_2026-12-11.md` (read-only) established:

- The two existing `domain27_zero_floor` probes are **test harnesses around the production `SplitOperatorSolver`**, not competing implementations. They are preserved as historical verification evidence; neither is promoted to the canonical D27.3 GPU reference.
- **The candidate GPU computational authority for 1D D27.3 is `SplitOperatorSolver(backend="cupy")` (ArrayBackend; ψ kept on-device between steps), NOT `SplitStep3DGPU`** (which is the 3D-specific solver). `SplitStep3DGPU` applies only to a 3D variant.
- **Historical configuration is pinned** from `cpd_independent_recomputation.py`: Grid1D(256, −8, 8); HarmonicOscillator(omega=1.0, m=1.0); gaussian(0.0, 0.5, 1.0).normalize(); dt=0.01; hbar=1.0; m=1.0; 200 steps; total_energy_expectation(psi, V, hbar=1.0, m=1.0). Reported cpu_energy 0.7499948325323975 / gpu_energy 0.7499948325323964 (~1e-15).
- **Boundary:** the historical default is no absorbing boundary (`absorber=None`); any absorbing/renormalization setting must be explicitly pinned for a clean run.
- **The "independent recomputation" is same-code-two-backends** (it calls the production solver/observable on numpy and cupy), not an independent implementation. The script's own docstring says so. True implementation independence is not established by it.
- **Equivalence not asserted:** equation/input/boundary equivalence between the probes, a clean GPU implementation, and the production solver must be demonstrated before reuse is preferred over independence.

**Decision rule (per the user):** do not write a new GPU solver yet. First determine whether the existing production machinery (`SplitOperatorSolver` cupy path + `total_energy_expectation`) provides correct computational machinery. Reuse is preferable when equivalence is demonstrated; independence is preferable when it is not. The objective is a defensible CPU/GPU comparison whose mathematical and computational lineage can be independently examined — not another GPU implementation.

---

## 4. What this does not do

- It does not run the experiment (identification only).
- It does not modify or reinterpret any frozen G9 artifact.
- It does not retroactively classify any historical result; a forward D27.3 run earns its own status and is not labeled by the prior D27.3 record.

---

## Related Artifacts

- `cpd_g9_provenance_coverage_map_2026-12-11.md` — frozen historical boundary.
- `cpd_benchmark_provenance_execution_identity_2026-12-11.md` — identifier schema and G9-L lineage.
- `MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md` — E0–E3 environment definitions (the forward run's E0 is the Windows CPU audit environment).
- `cpd_d273_energy_reconciliation.md` — the documented D27.3 resolution the forward run would re-derive.
- `cpd_d273_forward_run_pregistration_2026-12-11.md` — pre-registered record requirements, tolerance derivation, and acceptance criteria (historical record frozen and separate).
