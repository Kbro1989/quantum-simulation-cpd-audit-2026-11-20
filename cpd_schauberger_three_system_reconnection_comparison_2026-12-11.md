# Three-System Focused Comparison — Donepudi Funnel / Taylor–Couette–Dean / Quantum Vortex Reconnection (2026-12-11)

**Status:** Focused comparison (next investigation). Non-replacing; builds on the frozen research map and its amendment record. It compares **three physically distinct systems with measurable quantities**; it does **not** assert equivalence. The quantum reconnection scaling is the only explicit power law in this set; its transferability to the other two is the question being examined, not a premise.

Systems compared:
1. **Donepudi hyperbolic funnel** (classical free-surface multiphase vortex) — `donepudi_2024_physics_of_fluids.pdf`, Phys. Fluids 36, 095171 (2024), doi:10.1063/5.0222216 (in corpus; 12 pp / 3,993,275 B).
2. **Taylor–Couette / Dean secondary flow** (classical pipe/channel) — classical secondary-flow phenomenology; Donepudi explicitly invokes "Taylor vortices observed in Taylor–Couette flow systems" for its secondary instabilities.
3. **Quantum vortex-filament reconnection** — Fonda, Sreenivasan & Lathrop 2019 (PNAS 116(6):1924–1928) and Galantucci, Baggaley, Parker & Barenghi 2019 (PNAS 116(25):12204–12211; arXiv:1812.00473v2).

## 1. Measurable quantities per system

### 1.1 Donepudi hyperbolic funnel (classical, free-surface)
| Quantity | Symbol / units | Notes (from PDF) |
|---|---|---|
| Flow regimes | Twisted / Straight / Restricted | three stable regimes; Twisted & Straight most effective for aeration |
| Hydraulic retention time | HRT | Twisted lower HRT and water volume than Straight |
| Water volume | % | Twisted lower than Straight |
| Air–water interfacial area | A_L | Twisted higher than Straight |
| Oxygen transfer / gas-transfer efficiency | SAE (kg O₂/kWh) | Table I characterizes regimes by flow rate (L/min min/max), water volume %, SAE |
| Bulk mixing / secondary-flow strength | avg vorticity per unit mass | Taylor-like secondary instabilities facilitate turbulent mixing; qualitative analysis via avg vorticity per unit mass |
| Flow rate | L/min | Table I |
| Outlet back pressure | — | exit tubes cause back pressure; interface smoother in CFD than experiment |
| Modelling | multiphase Euler–Euler/VOF + URANS (k–ω, curvature correction) | 3D radially structured hexahedral mesh |
| Caveat | mass transfer (species concentration) not included in the numerical model | exiting water remains undersaturated due to short HRT |

### 1.2 Taylor–Couette / Dean secondary flow (classical, pipe/channel)
| Quantity | Symbol / units | Notes |
|---|---|---|
| Taylor vortices / secondary filaments | — | counter-rotating secondary structures; axial organization; instability transitions |
| Instability threshold | Taylor number Ta = Ω²a⁴/ν² (TC); Dean number De ~ Re·√(d/D) (curved) | onset of secondary flow; subcritical/supercritical transition |
| Secondary-flow strength | vorticity / streamfunction | curvature-induced secondary circulation (Dean); counter-rotating vortex pairs |
| Geometry dependence | curvature, torsion, cross-section | Dean flow sensitive to curvature/torsion and regime |
| Interface | none in standard TC (pipe); Dean in open channel/slurry may show a free surface | standard TC is closed-pipe, no free surface |

### 1.3 Quantum vortex-filament reconnection
| Quantity | Symbol / units | Notes (Fonda 2019; Galantucci 2019) |
|---|---|---|
| Intervortex distance vs time | δ(t) | Fonda: **δ = A κ^{1/2} t_a^{1/2}(1 + c t_a)**; 20 events, T ≈ 1.9 K, a0 ≈ 10⁻¹⁰ m, l ≈ 1 mm, 2×10⁻² s < t_a < 2 s, line density ≈ 10⁶ m⁻² |
| Scaling exponent | 1/2 (interaction) vs 1 (driven) | Galantucci: δ = (C₁κ)^{1/2} t^{1/2} (interaction) vs C₂(κ/ℓ)t or C₃(κ∇ρ/ρ)t (driven); crossover by interaction-vs-driven balance |
| Prefactor / correction | A; c (s⁻¹) | Fonda: Ā = 2.14 (vs 1.1 pulsed-counterflow, 0.4 simulations); 4 events A>3, none A<1; c all negative (median −0.10 s⁻¹, mean −0.15 s⁻¹) |
| Circulation quantum | κ = h/m | quantized; continuous classical analogue Γ |
| Reconnection angle | θ | A vs θ follows A = 4 − 2π ln(sin(θ/2)) (LIA, α=0) |
| Core / length | a0; l | a0 ≈ 10⁻¹⁰ m; l ≈ 1 mm |

## 2. Shared comparison axes (structural, not mechanistic)

1. **Separation/geometry vs time exponent.** Quantum: explicit 1/2 (interaction) or 1 (driven) power law. Funnel: not a reconnection power law — regime-dependent HRT / interfacial area / vorticity; no single δ(t) exponent. TC/Dane: no reconnection scaling; instability threshold + secondary-flow growth.
2. **Interaction-dominated vs extrinsic/driven crossover.** Quantum: Galantucci two regimes (mutual interaction vs curvature/density-gradient/boundary driving). Funnel: Twisted (interaction-like, high vorticity/interface) vs Restricted (back-pressure/extrinsic, smoother interface). TC/Dane: subcritical/supercritical onset of secondary flow.
3. **Secondary structure.** Quantum: vortex-filament interaction / reconnection. Funnel: Taylor-like secondary vortices in the secondary flow field. TC/Dane: Taylor vortices / Dean vortices (canonical secondary structures).
4. **Interface / transport.** Quantum: density-depleted core / phase singularity (no free interface). Funnel: air–water interface + gas transfer. TC/Dane: pipe flow, no free surface (Dean in open channel may).
5. **Order parameters / dimensionless groups.** Quantum: κ = h/m, A, c, exponent. Funnel: HRT, SAE, interfacial area, vorticity, flow rate. TC: Ta, Re. Dean: De, Re.

## 3. Explicit non-equivalences (must not collapse)

- Quantum reconnection is a **topological event**: vortex lines reconnect (exchange tails), circulation quantized (κ = h/m). The funnel is a **free-surface multiphase flow** with continuous vorticity and an air core. TC/Dane is **pipe/channel secondary flow** (no reconnection; standard TC has no free surface).
- The **δ ∝ t^{1/2} law is specific to quantum vortex reconnection** (intermediate asymptotic, almost straight vortices). It does **not** transfer to the funnel or TC/Dane — those are not reconnecting vortex lines.
- The funnel's "regimes" (Twisted/Straight/Restricted) are **hydrodynamic operating regimes**, not quantum interaction-vs-driven regimes. The analogy is structural (a crossover), not mechanistic.
- **Gas transfer / mass transfer** is specific to the free-surface funnel; TC/Dane do not have it (unless open-channel/slurry Dean). Fonda/Galantucci have no free-surface gas transfer.
- The funnel's "extrinsic/driven" factors (back pressure, short HRT) are **hydraulic/geometric**, not the quantum curvature/density-gradient/boundary drivers of Galantucci's driven regime — the analogy is at the level of "interaction vs extrinsic," not the same mechanism.

## 4. What would count as "equivalence demonstrated"

A shared governing equation, or a shared measured scaling law with the **same exponent under the same dimensionless groups**, independently verified. **None is established here.** This comparison is structural/analogy. The only explicit power law (quantum δ(t)) is system-specific and does not generalize to the funnel or TC/Dane.

## 5. Honesty statement / next

No new solver or benchmark. This is a qualitative comparison grounded in the Donepudi PDF (extracted this session) and the verified Fonda/Galantucci citations. The three systems are physically distinct; the defensible claim is a **shared structural theme** (vortex + secondary structure + an interaction-vs-driven crossover), not a shared mechanism or a demonstrated equivalence. Follow-ups: (a) extract Donepudi Table I values for a quantitative regime table; (b) if a classical reconnection scaling is wanted, ground it in classical vortex-reconnection literature (Crow/Schwarz lineage) rather than assuming the quantum law transfers; (c) keep the map baseline frozen; record any further classification changes in the amendment record, not the map.
