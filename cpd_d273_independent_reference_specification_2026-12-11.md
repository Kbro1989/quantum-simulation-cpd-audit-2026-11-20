# D27.3 Independent-Reference Specification

**Date:** 2026-12-11
**Status:** Specification only. No solver, no benchmark, no execution, no status promotion. This defines what is analytically known, what must be independently calculated, and what remains a numerical measurement — before any independent reference is written.

**Pinned configuration (from the examination):**

| Parameter | Value |
|-----------|-------|
| Grid | `Grid1D(N=256, x_min=−8.0, x_max=8.0)`, endpoint=False, dx=16/256 |
| Initial state | `WaveFunction1D.gaussian(grid, x0=0, k0=0.5, sigma=1)`, then `.normalize()` |
| Potential | `HarmonicOscillator(omega=1.0, m=1.0, position=0)` → V(x) = ½x² |
| Solver | `SplitOperatorSolver(grid, V, dt=0.01, hbar=1.0, m=1.0)`, order 2 (Strang), 200 steps (t=2.0) |
| Backends | NumPy (reference) and CuPy `device_id=0` (GPU evolution) |
| Absorbing boundary | None (`absorber=None`) — periodic FFT |
| ħ, m, ω | 1, 1, 1 |

---

## 1. Analytic baseline (energy track)

For the pinned Gaussian (x₀=0, k₀=0.5, σ=1, ħ=m=1):

- ⟨p⟩ = ħk₀; ⟨p²⟩ = ħ²k₀² + ħ²/(4σ²).
- **E_KE = ⟨p²⟩/2m = ħ²k₀²/2m + ħ²/(8mσ²) = 0.25/2 + 1/8 = 0.125 + 0.125 = 0.25.**
- ⟨x²⟩ = σ²; **E_PE = ½mω²⟨x²⟩ = ½·1·1·1 = 0.50.**
- **E₀ = E_KE + E_PE = 0.75** (analytic).

**Conservation invariant:** the Hamiltonian is time-independent, so for the exact continuous dynamics ⟨E⟩(t) = E₀ = 0.75 for all t. This is an analytic invariant — not a numerical assumption.

**The Strang correction (must be preserved):** Strang splitting is **norm-preserving** (its substeps are unitary), but it does **not** generally conserve the original Hamiltonian's energy exactly. **Energy drift must be measured, not assumed zero.** The method is second-order globally in dt under the usual smoothness assumptions; the observed drift and its dt-dependence are part of the result, not noise to be explained away.

**The 0.75 invariant does not mean every numerical checkpoint equals 0.75 to machine precision.** The analytic energy is 0.75; the numerical energy will drift by a discretization-dependent amount. The residual and its timestep dependence are the result. The analytic value establishes the conserved target; it does not assert machine-precision agreement at every step.

---

## 2. Separate evidence tracks

| Track | Objective | Independence |
|-------|-----------|:-----------:|
| **1. Energy track** | Analytical initial energy (0.75); conservation invariant (⟨E⟩(t)=0.75); independent KE/PE decomposition; numerical residuals (and dt-dependence) | Analytic reference = independent; numerical residual = measurement |
| **2. Wavefunction track** | Gaussian evolution; phase/amplitude comparison; norm; timestep-refinement error | Analytic Gaussian-breathing form exists (approximate vs split-step); numerical integration or careful analytic comparison needed |
| **3. Production track** | Existing NumPy/CuPy split-operator execution | **Shared production code** — not independent |
| **4. Reconciliation track** | Compare final states and energy measurements across the above | **Not independent by itself** — comparing shared-code outputs is not independent verification |

**Energy verification and wavefunction verification are separate evidence tracks.** An analytic energy calculation verifies the expected energy without independently verifying the evolved wavefunction. Those remain separate claims.

---

## 3. Reference / independence matrix (the implementation gate)

| Reference | Purpose | Independence |
|-----------|---------|:-----------:|
| Analytic HO solution | Exact mathematical reference (E₀=0.75; conserved invariant; Gaussian-breathing form) | **Independent** |
| Independent CPU calculation | Numerical cross-check (separate implementation) | **Must establish separately** — not yet existing |
| Production NumPy | Existing implementation baseline | **Shared production code** |
| Production CuPy | GPU evolution | **Shared production code** |
| Cross-backend reconciliation | Compare numerical outcomes | **Not independent by itself** |

**Independence rule:** only the analytic HO solution and a separately-established independent CPU calculation count as independent verification. Production NumPy and CuPy are shared production code (the thing being checked, not a check). Cross-backend reconciliation compares outputs; it is not independent by itself. The existing `cpd_independent_recomputation.py` is same-code-two-backends — it is reconciliation, not independence.

---

## 4. What is analytically known / must be independently calculated / remains numerical

**Analytically known (independent):**
- E₀ = 0.75 (KE 0.25 + PE 0.50) for the pinned Gaussian.
- Conservation invariant ⟨E⟩(t) = 0.75 for the continuous Hamiltonian.
- The Gaussian remains Gaussian under HO evolution (analytic breathing form for ψ(t)); norm = 1 exactly (analytic).
- Strang substeps are unitary → norm-preserving (analytic).

**Must be independently calculated (separate implementation, not yet existing):**
- The evolved wavefunction ψ(t=2.0) computed by an independent method (or the analytic breathing form compared with split-step error accounted).
- An independent KE/PE decomposition reproducing 0.25/0.50 from a separate calculation.
- Energy drift and its dt-dependence characterized by the independent numerical path.

**Remains a numerical measurement:**
- The numerical energy at each checkpoint and its drift from 0.75 (discretization, O(dt²) global).
- The numerical wavefunction's deviation from the analytic breathing form (split-step error).
- Norm drift (should be ~0 if unitary substeps are correctly implemented; any deviation is a bug indicator, not expected drift).

---

## 5. What this specification does not do

- It does not write the independent reference (neither analytic-only nor a new numerical implementation).
- It does not run anything or promote any status.
- It does not treat the production solver as independent, nor reconciliation as independent.
- It records the governance rule: a mathematically correct result, a correctly executing GPU, and an independently reproduced result are three separate achievements.

**Next action (when authorized):** write the independent reference per this spec — analytic energy baseline first (cheap, closed-form), then a separately-implemented numerical cross-check for the wavefunction/energy, with the four tracks kept distinct and shared production code never counted as independent.

---

## Related Artifacts

- `cpd_d273_mathematical_examination_2026-12-11.md` — split-operator equations, DFT conventions, analytic E₀=0.75, analytic-vs-numerical classification.
- `cpd_d273_implementation_equivalence_2026-12-11.md` — GPU dynamics verified; energy host-side; independence gap unresolved.
- `cpd_d273_backend_examination_2026-12-11.md` — probes are harnesses; authority is SplitOperatorSolver; config pinned; recomputation is same-code.
- `probes/probe_08_energy_momentum.py` — closest relative (analytic HO coherent-state energy + Ehrenfest + drift).
- `scripts/independent_verification_report.md` — executed three-path independent verification template.
- `benchmarks/priority2/reports/independent_physics_validation_matrix.md` — R1–R6 / reference-independence governance framework.
