# D27.3 Mathematical Examination and Closest Relatives — Read-Only

**Date:** 2026-12-11
**Status:** READ-ONLY. No benchmark, no execution, no new code, no status promotion.
**Purpose:** Establish the exact split-operator equations, DFT conventions/normalization, harmonic-oscillator potential, expected energy for the pinned Gaussian, expected time evolution, and which quantities are analytic vs require independent numerical integration — before writing any independent reference. Also identify the closest relatives in other experiments.

**Sources examined:** production `quantumlab/core/grid.py`, `core/wavefunction.py`, `observables/expectation.py`, `potentials/oscillator.py`, `solvers/split_operator.py`; audit `cpd_independent_recomputation.py`, `probes/probe_08_energy_momentum.py`, `scripts/independent_verification_report.md`, `scripts/domain27_ieee754_reference.py`, `benchmarks/priority2/reports/independent_physics_validation_matrix.md`.

---

## 1. Split-operator equations (as implemented)

Strang splitting, order 2 (default; the solver uses a single substep per dt when `order == 2`, else Yoshida W1/W0/W1). Per step of size dt:

```
ψ → exp(−i V dt / 2ħ) · exp(−i T dt / ħ) · exp(−i V dt / 2ħ) · ψ
```

- T = ħ²k²/2m, diagonal in k-space (applied via FFT: multiply by exp(−i T dt/ħ), inverse FFT).
- V = ½mω²(x−x₀)², diagonal in x-space (multiply by exp(−i V dt/2ħ) before and after).
- `split_operator.py`: `_kinetic_step` = backend FFT → multiply `_U_T` (exp(c·T_k·h/hbar), c=−i for real time) → inverse FFT. `_potential_half_step` = multiply `_U_V_half` (exp(c·V·h/2ħ)). `_strang` = V-half → T → V-half. `_advance` loops substeps and applies the absorber mask if present.
- The D27.3 recomputation uses the default `order` (2) → single Strang step per dt; dt=0.01, 200 steps (total t=2.0).

## 2. DFT conventions and normalization (verified consistent)

- `Grid1D`: `x = linspace(x_min, x_max, N, endpoint=False)`, `dx = L/N`, `L = x_max−x_min`, `k = 2π·fftfreq(N, dx)` (= 2πm/L), `dk = 2π/L`.
- `WaveFunction1D.fourier_transform()` = `np.fft.fft(psi) · (dx/√(2π))` — the unitary continuous-FT convention, φ(k) ≈ (1/√(2π))∫ψ e^{−ikx}dx, sampled at k_m = 2πm/L.
- `momentum_squared_expectation` = Σ_m (ħ k_m)² |φ_m|² dk with dk=2π/L. With the unitary convention this equals ⟨p²⟩_ψ (Parseval-consistent). The executed `independent_verification_report.md` confirms FFT kinetic energy == analytical Gaussian KE to ~1e-14, validating the convention.

## 3. Harmonic oscillator potential

`HarmonicOscillator(omega, m, position=0).evaluate(grid)` = ½·m·ω²·(x−position)². For D27.3: ω=1.0, m=1.0, position=0 → V(x) = ½x².

## 4. Expected energy for the pinned initial Gaussian (analytic)

Gaussian ψ(x) = N·exp(−x²/4σ²)·exp(i k₀ x) with x₀=0, k₀=0.5, σ=1, ħ=m=1. |ψ|² ∝ exp(−x²/2σ²), variance σ².

- ⟨p⟩ = ħk₀; ⟨p²⟩ = ħ²k₀² + ħ²/(4σ²).
- KE = ⟨p²⟩/2m = ħ²k₀²/2m + ħ²/(8mσ²) = 0.25/2 + 1/8 = 0.125 + 0.125 = **0.25**.
- ⟨x²⟩ = σ²; PE = ½mω²⟨x²⟩ = ½·1·1·1 = **0.50**.
- **E(0) = 0.75** (analytic).

This matches the recomputed value 0.7499948325323975 (the ~5e-6 difference is finite-grid + split-step discretization after 200 steps, consistent with the documented drift).

## 5. Expected time evolution and energy conservation

- The Hamiltonian is time-independent, so for the exact continuous dynamics **⟨E⟩(t) = ⟨E⟩(0) = 0.75 for all t** (energy conserved). The Gaussian is not an energy eigenstate; it breathes/oscillates (width and phase evolve), but the energy expectation is constant.
- Analytic time evolution: a Gaussian in a harmonic oscillator remains Gaussian with time-dependent width/phase (closed form). So ψ(t) has an analytic form; ⟨E⟩(t) is analytically constant.
- The split-operator numerics carry O(dt²) local error, accumulating to the observed drift (~5e-6 over 200 steps; the independent_verification_report showed ~0.013% energy drift for its pipeline). Numerical ⟨E⟩(t) ≈ 0.75 + drift.

## 6. Analytic vs requires-independent-numerical-integration

| Quantity | Analytic reference available? | Independent check needed |
|----------|:----------------------------:|--------------------------|
| Initial energy E(0) = 0.75 | **Yes** (closed form, §4) | Analytic suffices; compare to numerical |
| Energy conservation ⟨E⟩(t)=0.75 | **Yes** (constant, §5) | Analytic suffices for the claim; drift is discretization error |
| Numerical energy drift vs dt | No (discretization) | dt-refinement / convergence study (numerical) |
| Evolved wavefunction ψ(t=2.0) | **Yes, in principle** (Gaussian breathing closed form for HO) | Comparing numerical ψ(t) to analytic ψ(t) requires the analytic formula + split-step error; OR independent numerical integration (fine dt / alternate splitter) to verify the numerical evolution |
| Full numerical wavefunction state | Analytic form exists but split-step is approximate | Independent numerical integration or careful analytic comparison |

**Implication for new code:** the ENERGY track (initial and conserved) has closed-form analytic references (0.75, constant) — the independent CPU mathematics for energy can be largely analytic, reducing new code. The WAVEFUNCTION track has an analytic Gaussian-breathing form but the numerical evolution is O(dt²)-approximate; verifying the numerical wavefunction needs either the analytic formula with split-step error accounted, or independent numerical integration (dt refinement / alternate splitter). So the independent reference can be **partial-analytic**: analytic for energy, analytic-form-or-numerical for the evolved state.

---

## 7. Closest relatives in other experiments

1. **`probes/probe_08_energy_momentum.py` (Domain 8) — closest in kind.** Same `SplitOperatorSolver` + `HarmonicOscillator` + `total_energy_expectation`. Computes an **analytic HO coherent-state energy** `E_analytic = 0.5(p0² + (mωx0)²)/m + 0.5ħω` and compares to E0, tracks energy-conservation drift over 400 `sol.step()`, and checks free-particle **Ehrenfest** analytic relations (⟨x⟩(t)=x₀+p₀t/m, ⟨p⟩=const). Different parameters (coherent state x₀=1.5, p₀=1, σ=1/√2; 400 steps) vs D27.3 (x₀=0, k₀=0.5, σ=1; 200 steps) — but it is the existing model for an analytic energy reference plus drift/ Ehrenfest checks on the same solver/observable. **Primary template for the independent CPU mathematics track.**
2. **`scripts/independent_verification_report.md` (2026-11-24) — executed three-path independent verification.** Computes kinetic energy via `T_fourier` (FFT from solver output), `T_analytical` (closed-form Gaussian wavepacket), and `T_realspace` (finite differences); shows Fourier==Analytical to ~1e-14 (1D/2D/3D), plus Parseval, norm conservation, and energy conservation <0.1% across checkpoints. **Template for the independent-reference methodology** (analytical + FFT + real-space cross-check), though for a different pipeline (`temporal_simulation_evidence_pipeline`, Gaussian barrier, N=512).
3. **`benchmarks/priority2/reports/independent_physics_validation_matrix.md` (v2.0, planning) — governance framework.** Separate status fields (implementation / execution / acceptance / `reference_independence_status` = INDEPENDENT|SHARED_ASSUMPTIONS / evidence_class R1–R6), with the rule that every physics test must produce R2 (independent reference) evidence or document why it is unavailable. **Template for the independent-verification layer's status discipline** — directly encodes the "genuinely independent, not same implementation twice" requirement.
4. **`scripts/domain27_ieee754_reference.py` — CPU reference for the zero-floor taxonomy** (Domain 27.1), not for energy/evolution. Relevant to the zero-floor claims, not the D27.3 energy reference.

---

## 8. What this reduces / what remains

- **Energy track:** largely analytic (E(0)=0.75, constant). The independent CPU mathematics can be an analytic reference plus drift characterization — less new numerical code.
- **Wavefunction track:** analytic Gaussian-breathing form exists, but the split-step numerics are approximate; verifying the numerical evolved state needs either the analytic form with error accounted or independent numerical integration (dt refinement / alternate splitter). Not fully reducible to analytic.
- **Independence gap remains:** no existing artifact computes an independent D27.3 energy/evolution for the pinned (0, 0.5, 1) / 200-step config; the relatives use different parameters or a different pipeline. The independent reference must be built (or adapted from probe_08 / the three-path method) for the pinned config.

This examination is read-only and does not write the reference, execute, or promote any status.

---

## Related Artifacts

- `cpd_d273_implementation_equivalence_2026-12-11.md` — source-level GPU dynamics / host-side energy / independence-gap examination.
- `cpd_d273_forward_run_pregistration_2026-12-11.md` — pre-registration (§3b.2 treatment decision).
- `probes/probe_08_energy_momentum.py` — closest relative (analytic HO coherent-state energy + Ehrenfest + drift).
- `scripts/independent_verification_report.md` — executed three-path independent verification template.
- `benchmarks/priority2/reports/independent_physics_validation_matrix.md` — R1–R6 / reference-independence governance framework.
