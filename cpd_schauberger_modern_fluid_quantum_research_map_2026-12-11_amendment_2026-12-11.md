# Amendment record — Fonda et al. 2019 promotion + Galantucci 2019 (2026-12-11)

**Status:** APPEND-ONLY correction record. The map `cpd_schauberger_modern_fluid_quantum_research_map_2026-12-11.md` is FROZEN and unmodified (its original classification table stands). This file records the corrections and verified additions so the frozen baseline is preserved and every update is traceable.

## Correction 1 — Fonda, Sreenivasan & Lathrop (2019): NEW-LEAD → EXAMINED

Verified independently this session (user-provided, then confirmed against PNAS/PMC text):
- **Fonda, S.; Sreenivasan, K. R.; Lathrop, D. P. "Reconnection scaling in quantum fluids." PNAS 116(6):1924–1928 (2019). DOI 10.1073/pnas.1816403116. Open access: PMC6369748.**
- **Result (measured):** 20 reconnection events in superfluid ⁴He (T ≈ 1.9 K, quiet system, no imposed heat flux, almost straight vortices, parallel configuration, intermediate-asymptotic regime). Intervortex distance follows the 1/2 scaling: **δ = A κ^{1/2} t_a^{1/2} (1 + c t_a)**, t_a = |t − t0|, κ = h/m. Prefactor **Ā = 2.14** (vs Ā = 1.1 pulsed-counterflow, 0.4 simulations); 4 events with A > 3, none with A < 1. Correction **c is negative for every event** (median −0.10 s⁻¹, mean −0.15 s⁻¹), peaking near 0 — in contrast to the broader, partly-positive c of pulsed-counterflow runs. Core size a0 ≈ 10⁻¹⁰ m; vortex length l ≈ 1 mm; 2×10⁻² s < t_a < 2 s; line density ≈ 10⁶ m⁻² (≈ 1 mm mean spacing); laser sheet 150 μm thick.
- **Evidence class:** experimental (observed reconnection events + measured δ(t)).

## New lead — Galantucci, Baggaley, Parker & Barenghi (2019): NEW-LEAD → EXAMINED

- **Galantucci, L.; Baggaley, A. W.; Parker, N. G.; Barenghi, C. F. "Crossover from interaction to driven regimes in quantum vortex reconnections." PNAS 116(25):12204–12211 (2019-06-18). arXiv:1812.00473v2.**
- **Result (two regimes):** **δ = (C₁ κ)^{1/2} t^{1/2}** (interaction regime — κ is the only relevant parameter) vs **δ = C₂ (κ/ℓ) t** or **δ = C₃ (κ ∇ρ/ρ) t** (driven regime — extrinsic factors: curvature, density gradients, boundaries/images). The crossover is set by the balance between interaction-dominated and individually driven motion. Confirms the two-regime description (square-root from mutual interaction; linear when externally driven).
- **Evidence class:** numerical (GP simulations) + literature synthesis.

## Comparison quantity locked (candidate cross-system axis)

The reconnection **scaling exponent and the interaction-vs-driven crossover** — δ(t) exponent 1/2 (interaction) vs 1 (driven), prefactor A, correction c, and the crossover scale — is recorded as the candidate axis for the focused three-system comparison. It is a quantum-vortex reconnection quantity; its transferability to the other two systems is **not assumed** and is the point of the comparison.

## Donepudi PDF extraction (this session; corpus file, already EXAMINED)

`schauberger_sources_2026-11-22/donepudi_2024_physics_of_fluids.pdf` (12 pp, 3,993,275 B) read for measurable quantities. Confirms: 3 regimes (Twisted / Straight / Restricted); evaluation via hydraulic retention time (HRT), water volume, air–water interfacial area (SAE, kg O₂/kWh), bulk mixing, average vorticity per unit mass, flow rate (L/min), outlet back pressure; multiphase Euler–Euler/VOF + URANS (k–ω with curvature correction); Twisted has lower HRT and water volume than Straight but higher interfacial area and vorticity → higher gas-transfer efficiency; exiting water remains undersaturated (short HRT); mass transfer (parameter 4) not included in the numerical model; cites Water 14, 771 (2022) "Enhanced oxygen volumetric mass transfer in a geometrically constrained vortex." No classification change (Donepudi already EXAMINED); extraction recorded.

## Next-investigation scope (locked)

Focused comparison of **three physically distinct systems with measurable quantities**: (1) Donepudi hyperbolic funnel (classical free-surface multiphase vortex), (2) Taylor–Couette / Dean secondary flow (classical pipe/channel), (3) quantum vortex-filament reconnection (Fonda 2019; Galantucci 2019). The map baseline stays frozen.
