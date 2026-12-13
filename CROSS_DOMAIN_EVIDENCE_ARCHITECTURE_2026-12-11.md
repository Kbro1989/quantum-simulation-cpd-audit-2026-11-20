# Cross-Domain Evidence Architecture — charter (2026-12-11)

**Status:** Research-program charter (seed for a separate governed project). Read-only; no manifests modified, no generation scripts run, no commits. Grounded in the manifest-family read-only audit (`provenance_audit/manifest_family_readonly_audit_2026-12-11.md`), the GPU execution manifest, the Schauberger volume records, and the D27.3 I0–I3 reference model. Findings describe the working tree; the cited snapshot `df55185ce2c67ae2e4a3d28a89441f8d4df1a52f` was not independently verified as equal to the working tree.

## 0. Core problem (the through-line)

How do we distinguish an **observed** result, a **mathematically derived** result, an **implementation** result, and a **physically verified** result — without allowing evidence from one category to silently become evidence for another?

The recurring failure is **false equivalence**: numerically close outputs with unresolved differences in what was actually computed, measured, or established.

## 1. The same failure pattern across domains (false equivalences)

| Domain | Appeared established | Examination revealed |
|---|---|---|
| QuantumLab GPU/CPU | GPU-qualified execution | Qualification, backend selection, actual device execution, and measurement are separate |
| D27.3 | CPU/GPU energy agreement | Both paths used the same production implementation; energy measured on CPU |
| Schauberger geometry | Matching mathematical volume | Arithmetic reproduction of 0.4045 did not establish the 3D geometry |
| Schauberger vs quantum fluids | Similar vortex structures | Similarity does not establish equivalent governing equations |
| Manifest archaeology | Unified, complete provenance | Hardcoded duplication, incorrect counts, missing hashes, unresolved references survived aggregation |

### Specific anchors
- **QuantumLab:** `SplitOperatorSolver(backend="cupy")` evolves on the device, copies the wavefunction back, and `total_energy_expectation` runs on NumPy — legitimate architecture, but GPU **evolution** and GPU **measurement** are different claims. Qualification (8-stage CUDA) ≠ device execution ≠ measurement location.
- **D27.3:** I3 = independent analytical Gaussian reference; I1 = production implementation via two backends; I2 = proposed independent Hermite eigenbasis; I0 = reused results not yet earning reference status. Energy conservation alone is insufficient to validate the evolved wavefunction. Needed separately: initial energy, energy conservation, kinetic/potential exchange, wavefunction evolution, numerical convergence, CPU/GPU implementation agreement. Two backends using the same solver are **not** two independent implementations.
- **Schauberger:** published 0.4045; recovered formula arithmetic reproduction 0.4045419071; tested meridional model 0.678808; closed-curve 7.736654; printed 5.986906816. The arithmetic match is excellent; the geometric derivation is incomplete. GEO-A/GEO-B/GEO-C remain separate constructions (GEO-A vs GEO-B equivalence not demonstrated).
- **Manifest:** Bee Marley summary claimed 18/8/5/5 while the `fields` array is 16/6/5/5; `build_unified_manifest.py` hardcodes rather than derives; phase2 `verified_dead: 22` contradicts its own `no_consumer_found_in_scope`-based counts (19 = 8+11, not 22); GPU manifest is "draft - hashes not yet computed" with null evidence hashes while the unified manifest claims "complete"; GPU qualification is separate from the recorded (CPU) execution; `artifact_001..004` are referenced but not on disk.

## 2. Shared evidence model with independent domain manifests

Do **not** build one unified manifest that flattens domains. Build a shared evidence model with independent domain-specific manifests; a cross-domain index connects them without overwriting differences.

**Layers (per domain):**
1. **Original observations** — raw values, equations, source files, hardware reports, measurements.
2. **Structural reconstruction** — identifiers, relationships, coordinate systems, dependencies, consumers.
3. **Independent verification** — analytical solutions, alternative implementations, direct measurements, source verification.
4. **Reconciliation** — differences, residuals, tolerances, equivalence tests, unresolved discrepancies.
5. **Evidence-backed conclusions** — verified / partially verified / analogous / unresolved / contradicted.

Each domain retains its own manifest, schema, and validation rules. A cross-domain index provides discovery, not permission to merge implementations.

## 3. Standardized manifest fields (proposal)

`object_id` (stable identity) · `source_id` · `raw_observation` (unmodified) · `resolved_reference` · `unresolved_semantics` · `consumer_edges` (actual downstream usage) · `execution_id` · `input_fingerprint` · `environment_fingerprint` · `transformation_history` (derivation lineage) · `verification_class` · `independence_class` · `evidence_hash` · `limitations` · `status` (evidence-backed disposition).

**Status ladder — never collapse into one "complete":**
`inventory_complete` → `hashes_computed` → `execution_verified` → `scientifically_validated`.

A manifest's own hash ≠ the hashes of the evidence it references. The unified `manifest_id_hash` (SHA-256 of the ID string) is not evidence integrity.

## 4. Six durable research rules

1. **Preserve before interpreting.** Never destroy raw information during normalization, classification, or reconstruction. (Bee Marley: 4 sound slots stay 4 slots; unknown_B3 stays an ordered 6-element list; raw IDs kept alongside resolved targets.)
2. **Unknown is a valid result.** No consumer found in scope ≠ dead; an unresolved equation ≠ incorrect; an unverified physical relationship ≠ nonexistent. Zero is a value; unknown is an epistemic state.
3. **Independent evidence matters more than repeated agreement.** Same-solver backends are one implementation, not two.
4. **Geometry, mathematics, implementation, and physical observation are separate evidence layers.** A successful derivation does not validate a physical apparatus; matching numbers do not establish matching mathematics.
5. **Provenance must be executable and inspectable.** A manifest must be derived from authoritative sources, checked against them, and refuse to claim completeness when evidence is missing. Independently verified summary counts, not self-declared ones.
6. **Negative findings must survive.** 0.678808, unresolved GEO-A/GEO-B, failed equivalence tests, GPU attribution caveats, and the 16/6/5/5 correction are results — not clutter to clean up.

## 5. Bee Marley as the methodological example

Bee Marley (NPC 32237) demonstrates the transferable technique: raw object → observed → resolved references (raw ID kept beside resolved target) → preserved structures (4-slot ambient_sound, ordered unknown_B3/unknown_A4) → unresolved semantics retained without invented interpretation. Its defect (self-declared 18/8 vs actual 16/6) is itself the lesson: even a well-structured manifest needs **independently verified summary counts** and a generator that **derives rather than duplicates**.

## 6. Priority sequence (read-only first; corrections await authorization)

| # | Investigation | Status this pass |
|---|---|---|
| 1 | Manifest family + generator reconciliation | **Read-only audit done** (findings A–G confirmed). Corrections (fix summary to 16/6/5/5; derive unified from sources; replace `verified_dead:22`; define `inventory_complete` vs `hashes_computed` and compute real hashes; resolve `artifact_001..004`) are **recommended, not applied** |
| 2 | GPU execution provenance | Partially established: qualification ≠ CPU execution ≠ measurement (per `manifest_gpu_execution_001.json`). Actual run logs/device attribution for real executions: not yet audited |
| 3 | D27.3 I3/I2 reference separation | Not started (protect independence: I3 analytical vs I1 same-solver vs I2 proposed vs I0 reused) |
| 4 | Schauberger GEO-A/B/C lineage | Geometry reconstruction exists; lineage/equivalence evidence not consolidated |
| 5 | Modern vortex comparison | Comparison written (Donepudi / Taylor–Couette–Dean / quantum reconnection); measurable definitions partly pinned |

Rule: the first audit is read-only; frozen reports and historical evidence stay intact; corrections are separate, append-only, and authorized.

## 7. Governance

- Separate project authorities (QuantumLab, King Wen, Schauberger, 3D assets, Godot/Blender). The shared registry provides discovery/provenance, not merge authority.
- Append-only corrections; a correction creates a new version/amendment, never a silent rewrite of original evidence.
- Independently verified summary counts; generators derive from sources and refuse to write when sources are missing or inconsistent.
- Domain-specific schemas and validation rules; cross-domain index only for discovery.
- No silent promotion: a passing test or a numeric match cannot promote an entire domain.

## 8. References (from the synthesis)

- Learning from reproducing computational results (2021), PMC8059663 — reproduction packages and provenance.
- Computational reproducibility checklist (qm.qft.org) — independent validation and evidence packets.
- Testing scientific software (gjbex.github.io) — software, numerical, and scientific testing are distinct targets.
- Best Practices for Scientific Computing (PMC3886731) — single authoritative representations, incremental verification.
- NSF, Improving Trustworthiness of Computational Results (2022) — data, environments, computational steps.
- W3C PROV-O — interoperability layer (Entity/Activity/Agent; derivation/attribution/usage/generation), not a schema replacement.
