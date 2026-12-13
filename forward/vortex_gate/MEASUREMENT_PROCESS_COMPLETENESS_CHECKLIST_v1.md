# Vortex Gate — Measurement-Process Completeness Checklist (v1)

**Date:** 2026-12-12  
**Governance:** Read-only diagnostic baseline preserved. Frozen sources unchanged. Five reserved validation profiles untouched. Remediation unauthorized.  
**Reference:** Derived from 39-observation covariance diagnosis (structural rank deficiency in 3-parameter circle fit) and D27.3 cross-implementation agreement.

---

## Purpose

This checklist establishes the evidence required before any vortex-gate remediation is authorized. It separates **model adequacy**, **parameter identifiability**, and **measurement/acceptance validity** — three distinct questions that the original gate conflated.

**Critical principle:** Checklist completeness ≠ scientific validation. Every section may be represented while requirements still fail.

---

## Nine-Layer Checklist

Each entry must carry: Requirement ID, Layer, Requirement, Rationale, Evidence Required, Method, Status (PASS/FAIL/NOT_ESTABLISHED/NOT_RUN/N/A), Artifact Reference, Provenance, Reviewer.

### Layer 1 — Problem Definition & Measurement Contract

*Required before fitting*

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L1-01 | Define the measurand (physical/geometric quantity being measured) | Cannot validate what is not defined | Written definition with units | Inspection | NOT_ESTABLISHED | | |
| L1-02 | Define each model parameter and its physical meaning | Parameters are not just mathematical slots | Table: parameter → physical meaning | Inspection | NOT_ESTABLISHED | | |
| L1-03 | Define observed quantities independently of fitted quantities | Circular validation if observed = derived | List with source/derivation | Inspection | NOT_ESTABLISHED | | |
| L1-04 | Document coordinate systems, units, reference frames, sign conventions | Ambiguity propagates to all downstream math | Complete specification | Inspection | NOT_ESTABLISHED | | |
| L1-05 | Define observation-generation process | Provenance required for reproducibility | Process description + code references | Inspection | NOT_ESTABLISHED | | |
| L1-06 | Identify independent vs correlated observations | Covariance assumes independence | Correlation analysis or justification | Analysis | NOT_ESTABLISHED | | |
| L1-07 | Define model assumptions and applicable domain | Extrapolation beyond domain invalidates results | Domain specification | Inspection | NOT_ESTABLISHED | | |
| L1-08 | Identify valid observation criteria | Invalid observations must not enter fit | Explicit inclusion/exclusion rules | Inspection | NOT_ESTABLISHED | | |
| L1-09 | Record input provenance, source hashes, configuration | Reproducibility | Hash manifest + configuration record | Automation | PASS | `INPUT_PIN_2026-12-11.json` | PINNED |
| L1-10 | Distinguish measured/calculated/fitted/derived values | Prevents circular validation | Classification table | Inspection | NOT_ESTABLISHED | | |
| **L1-11** | **Is the acceptance quantity independent of the fit construction?** | **KE+PE-total showed derived identity cannot validate itself** | **Independence proof or counterexample** | **Analysis** | **FAIL** | **`REPRODUCIBILITY_DIVERGENCE_2026-12-11.md`** | **DERIVED** |

---

### Layer 2 — Structural Identifiability

*Current known failure area*

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L2-01 | Define parameter-to-observable mapping mathematically | Prerequisite for identifiability analysis | Mathematical statement | Derivation | NOT_ESTABLISHED | | |
| L2-02 | Determine if multiple parameter combinations produce identical observables | Structural non-identifiability | Proof or counterexample | Symbolic/numerical | FAIL | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L2-03 | Analyze Jacobian symbolically where feasible | Symbolic rank > numerical rank | Symbolic Jacobian + rank | SymPy/numerical | NOT_ESTABLISHED | | |
| L2-04 | Determine generic structural rank | Is deficiency universal or configuration-specific? | Rank across parameter domain | Analysis | FAIL (rank 1-2 of 3) | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L2-05 | Identify null spaces and physical interpretation | Null space = unconstrained directions | Null space basis + interpretation | SVD analysis | FAIL (cy+r coupling) | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L2-06 | Identify parameter symmetries and invariances | Symmetries create non-identifiability | Symmetry group or invariance proof | Analysis | NOT_ESTABLISHED | | |
| L2-07 | Test individual and joint identifiability | Some params identifiable, some not | Profile likelihood / SVD per param | Analysis | PARTIAL (cx identifiable) | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L2-08 | Determine if additional observations of same type resolve ambiguity | More data ≠ more information | Information content analysis | Experimental design | NOT_ESTABLISHED | | |
| L2-09 | Determine which independent measurements break ambiguity | What would make cy and r separable? | Experimental design proposal | Simulation | NOT_ESTABLISHED | | |
| L2-10 | Record identifiable combinations separately from individual params | Decisions may need combinations, not individuals | Table: identifiable combinations | Analysis | PARTIAL (cy+r, cy-r) | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L2-11 | Distinguish structural vs configuration-specific deficiency | Structural = model fix; config = experimental fix | Rank analysis across all 39 obs | SVD across domain | FAIL (all 39 rank-deficient) | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| **L2-12** | **Mathematically establish identifiable/unidentifiable labels** | **Labels must be proven, not assumed from SVD alone** | **Symbolic proof or exhaustive numerical proof** | **Symbolic/numerical** | **NOT_ESTABLISHED** | | |

---

### Layer 3 — Practical Identifiability & Conditioning

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L3-01 | Singular values of unscaled Jacobian | Baseline conditioning | SVD output per observation | Computation | PASS | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L3-02 | Numerical rank with documented tolerance | Rank depends on tolerance | Rank + tolerance value | Computation | PASS | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L3-03 | Singular values after parameter scaling | Scaling can mask or reveal structure | Scaled SVD + column norms | Computation | PASS | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L3-04 | Condition number of Jacobian | Sensitivity metric | cond(J) per observation | Computation | PASS (degenerate) | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L3-05 | Condition number of normal matrix JᵀJ | Normal matrix squares condition | cond(JᵀJ) = cond(J)² | Computation | PASS (1e30–1e64) | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L3-06 | Right singular vectors with parameter meaning | Weak directions must be interpretable | Vector + parameter mapping | Analysis | PASS | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L3-07 | Nearly collinear sensitivity columns | Column correlation = parameter coupling | Column correlation matrix | Computation | NOT_ESTABLISHED | | |
| L3-08 | Sensitivity across permitted parameter domain | Conditioning may vary with config | Domain sweep | Computation | NOT_ESTABLISHED | | |
| L3-09 | Repeat across development configurations | Deficiency may be config-specific | 39 observations × 3 L values | Computation | FAIL (all rank-deficient) | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L3-10 | Separate structural from config-specific deficiency | Different remediation paths | Analysis | Analysis | FAIL (structural) | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L3-11 | Record effective identifiable directions | Not all params equally constrained | Effective DOF count | Analysis | PASS | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L3-12 | **No universal condition threshold as proof of identifiability** | **Threshold must account for scaling, precision, noise, inference intent** | **Justified threshold per application** | **Analysis** | **NOT_ESTABLISHED** | | |

---

### Layer 4 — Parameter Estimation & Optimization

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L4-01 | Objective function mathematically defined | Cannot audit what is not stated | Mathematical formula | Inspection | NOT_ESTABLISHED | | |
| L4-02 | Residual definitions and weighting documented | Weighting affects covariance | Residual formula + weights | Inspection | NOT_ESTABLISHED | | |
| L4-03 | Assumed observation-noise model stated | Covariance depends on noise model | Noise model + justification | Inspection | NOT_ESTABLISHED | | |
| L4-04 | Initial guesses and bounds recorded | Convergence depends on start | Table per observation | Inspection | NOT_ESTABLISHED | | |
| L4-05 | Multiple starting points tested | Multiple local minima possible | Multi-start results | Computation | NOT_ESTABLISHED | | |
| L4-06 | Convergence status and termination recorded | Success ≠ meaningful result | Termination reason per fit | Logging | NOT_ESTABLISHED | | |
| L4-07 | Gradient norm and first-order optimality | Verify true convergence | Gradient at solution | Computation | NOT_ESTABLISHED | | |
| L4-08 | Residual norm and distribution | Check model adequacy | Residual statistics + plots | Analysis | NOT_ESTABLISHED | | |
| L4-09 | Check for multiple local minima | Non-convex problems | Multi-start / global opt | Computation | NOT_ESTABLISHED | | |
| L4-10 | Check parameter-boundary solutions | Boundary solutions often invalid | Bound hit report | Logging | NOT_ESTABLISHED | | |
| L4-11 | Distinguish optimizer convergence from identifiability | **Optimizer success ≠ scientific meaning** | Separate statements | Policy | NOT_ESTABLISHED | | |
| L4-12 | Preserve failed fits, don't silently drop | Drop bias = evidence loss | All fits retained | Policy | NOT_ESTABLISHED | | |

---

### Layer 5 — Uncertainty & Covariance

*Required remediation design area*

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L5-01 | Establish if covariance estimation is mathematically justified | Non-identifiable params → no covariance | Identifiability proof | Analysis | FAIL | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L5-02 | Establish assumed statistical error model | Covariance = f(noise model) | Noise model statement | Inspection | NOT_ESTABLISHED | | |
| L5-03 | Record residual variance estimator + DOF | σ² estimate affects scale | σ² formula + DOF count | Computation | NOT_ESTABLISHED | | |
| L5-04 | Record Jacobian rank used in covariance | Rank deficiency must be explicit | Rank per observation | Computation | PASS | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L5-05 | Check positive semidefiniteness + symmetry | Invalid covariance = invalid inference | Eigendecomposition check | Computation | NOT_ESTABLISHED | | |
| L5-06 | Check eigenvalues/eigenvectors of covariance | Reveals weak directions | Cov eigendecomposition | Computation | PARTIAL | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L5-07 | Record parameter correlations | Correlations affect derived uncertainty | Correlation matrix | Computation | NOT_ESTABLISHED | | |
| L5-08 | Detect singular/near-singular covariance | Must not be silently used | Explicit detection + handling | Analysis | PASS (detected) | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L5-09 | Detect non-finite results | NaN/Inf must not default | Explicit check | Computation | PASS (tracked) | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L5-10 | Compare direct inverse, QR, SVD approaches | Different methods → different results | Method comparison table | Computation | PASS | `covariance_diagnosis_2026-12-12.json` | DIAGNOSED |
| L5-11 | Document any truncation/regularization | Must be explicit, not silent | Truncation rule + justification | Policy | NOT_ESTABLISHED | | |
| L5-12 | Distinguish numerical stabilization from new information | **Pseudoinverse ≠ identifiability** | Explicit statement | Policy | NOT_ESTABLISHED | | |
| L5-13 | Provide intervals only when assumptions justified | False precision is worse than none | Assumption checklist | Policy | NOT_ESTABLISHED | | |
| L5-14 | Propagate uncertainty into derived observables | Gate decision needs propagated uncertainty | Propagation method + result | Analysis | NOT_ESTABLISHED | | |
| L5-15 | Preserve invalid covariance as explicit invalid state | Invalid ≠ zero ≠ infinite | State machine for covariance validity | Implementation | NOT_ESTABLISHED | | |

---

### Layer 6 — Independent Identifiability & Uncertainty Methods

*Move beyond local Jacobian diagnostics*

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L6-01 | Profile likelihood for each important parameter | Bounded intervals ≠ local covariance | Profile curves + intervals | Computation | NOT_RUN | | |
| L6-02 | Joint profile likelihood for coupled pairs | cy+r coupling is the key failure | Joint profile contours | Computation | NOT_RUN | | |
| L6-03 | Parameter-space contour analysis | Visualize identifiability landscape | Contour plots | Visualization | NOT_RUN | | |
| L6-04 | Multi-start optimization | Check for multiple minima | Multiple starts per obs | Computation | NOT_RUN | | |
| L6-05 | Synthetic-data recovery with known parameters | Ground-truth test | Recovery error distribution | Simulation | NOT_RUN | | |
| L6-06 | Parameter perturbation and recovery | Sensitivity to true value | Perturbation tests | Computation | NOT_RUN | | |
| L6-07 | Bayesian posterior exploration (if likelihood+prior) | Posterior geometry reveals identifiability | MCMC samples + diagnostics | Computation | NOT_RUN | | |
| L6-08 | Posterior correlation + marginal inspection | Correlations ≠ local linear | Posterior plots | Visualization | NOT_RUN | | |
| L6-09 | Sensitivity to prior assumptions | Prior can mask non-identifiability | Prior sensitivity analysis | Computation | NOT_RUN | | |
| L6-10 | Compare local vs nonlinear uncertainty | Local covariance can be wrong | Comparison table | Analysis | NOT_RUN | | |

---

### Layer 7 — Model Adequacy & Physical Validation

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L7-01 | Residuals checked for systematic structure | Random residuals = model adequacy | Residual plots + tests | Analysis | NOT_ESTABLISHED | | |
| L7-02 | Residuals checked for spatial correlation | Correlated residuals = missing physics | Spatial correlation test | Computation | NOT_ESTABLISHED | | |
| L7-03 | Residuals vs scale/displacement | Heteroscedasticity | Residual vs predictor plots | Analysis | NOT_ESTABLISHED | | |
| L7-04 | Sensitivity to observation noise | Noise robustness | Noise sweep | Computation | NOT_ESTABLISHED | | |
| L7-05 | Sensitivity to discretization | Grid convergence | Grid refinement study | Computation | NOT_ESTABLISHED | | |
| L7-06 | Sensitivity to timestep/numerical resolution | Numerical vs physical error | Resolution study | Computation | NOT_ESTABLISHED | | |
| L7-07 | Compare against analytical solutions | Gold standard | Analytical comparison | Validation | NOT_ESTABLISHED | | |
| L7-08 | Compare against independent implementations | Cross-implementation agreement | D27.3-style cross-check | Validation | PASS (D27.3) | `REPORT.md` | VERIFIED |
| L7-09 | Compare against experimental measurements | Physical truth | Experimental data | Validation | NOT_ESTABLISHED | | |
| L7-10 | Separate numerical agreement from physical validity | **D27.3 showed agreement ≠ correctness** | Explicit separation | Policy | NOT_ESTABLISHED | | |
| L7-11 | Document model discrepancy separately from measurement uncertainty | Different sources, different treatment | Discrepancy budget | Analysis | NOT_ESTABLISHED | | |

---

### Layer 8 — Acceptance-Gate Integrity

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L8-01 | Acceptance criteria defined before execution | Pre-registration prevents p-hacking | Pre-registration doc | Policy | PASS (D27.3) | `preflight_report_2026-12-11.json` | PINNED |
| L8-02 | Rejection criteria defined before execution | Symmetric to acceptance | Pre-registration doc | Policy | PASS (D27.3) | `preflight_report_2026-12-11.json` | PINNED |
| L8-03 | Invalid-measurement conditions defined | Must handle NaN/Inf/non-finite | Explicit conditions | Policy | NOT_ESTABLISHED | | |
| L8-04 | Insufficient-evidence conditions defined | NOT_ESTABLISHED ≠ FAIL | Explicit conditions | Policy | NOT_ESTABLISHED | | |
| L8-05 | Acceptance never depends on undefined/non-finite | Gate cannot read garbage | Guard clauses | Implementation | NOT_ESTABLISHED | | |
| L8-06 | Structural non-identifiability cannot produce false PASS | The core failure | Invalid state → reject | Implementation | FAIL (original gate) | `DIAGNOSIS_REPORT_2026-12-12.md` | DIAGNOSED |
| L8-07 | Regularization cannot silently convert invalid→valid | Pseudoinverse must not auto-PASS | Explicit invalid state | Implementation | NOT_ESTABLISHED | | |
| L8-08 | Missing data cannot default to zero | Zero is a value, not absence | Explicit handling | Implementation | NOT_ESTABLISHED | | |
| L8-09 | Thresholds not changed after observing results | Post-hoc tuning invalidates | Frozen thresholds | Policy | PASS | `tolerance_derivation.json` | PINNED |
| L8-10 | Preserve all intermediate gate decisions | Audit trail | Complete decision log | Logging | NOT_ESTABLISHED | | |
| L8-11 | Preserve PASS/FAIL/NOT_ESTABLISHED/NOT_RUN distinction | Four-state logic | State machine | Implementation | PARTIAL | `status_register` | VERIFIED |
| L8-12 | **Add NOT_IDENTIFIABLE status** | **More informative than numerical failure** | Status definition + handling | Policy | NOT_ESTABLISHED | | |

---

### Layer 9 — Reproducibility, Provenance & Independent Verification

| ID | Requirement | Rationale | Evidence Required | Method | Status | Artifact | Provenance |
|---|---|---|---|---|---|---|---|
| L9-01 | Pin source files and input hashes | Exact reproducibility | Hash manifest | Automation | PASS | `INPUT_PIN_2026-12-11.json` | PINNED |
| L9-02 | Pin environment and dependency versions | Environment = part of computation | Environment manifest | Automation | PARTIAL | `MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md` | CONTRACTED |
| L9-03 | Record hardware and numerical-library details | Hardware affects numerics | Hardware inventory | Inspection | NOT_ESTABLISHED | | |
| L9-04 | Preserve exact execution commands | Replay without guessing | Command log | Logging | NOT_ESTABLISHED | | |
| L9-05 | Preserve raw observations | Cannot re-derive from fitted | Raw data files | Storage | PASS | `records/*.json` | PRESERVED |
| L9-06 | Preserve intermediate calculations | Audit trail | Intermediate files | Storage | PARTIAL | `covariance_diagnosis_2026-12-12.json` | PRESERVED |
| L9-07 | Preserve failed and superseded runs | Drop bias = evidence loss | All runs retained | Policy | PASS | `*_prior_*, *_run1_*` | PRESERVED |
| L9-08 | Repeat executions to test determinism | Run1 == Run2 | Multiple runs | Computation | PASS | `REPRODUCIBILITY_DIVERGENCE_2026-12-11.md` | VERIFIED |
| L9-09 | Compare independent implementations | Not same code, different env | Independent code | Validation | NOT_ESTABLISHED | | |
| L9-10 | Record differences between environments | Env diffs explain numerical diffs | Environment diff report | Analysis | NOT_ESTABLISHED | | |
| L9-11 | Verifier must not reuse implementation being verified | Independence | Separate code paths | Policy | NOT_ESTABLISHED | | |
| L9-12 | Verify reserved holdout data remain untouched | Final validation integrity | Hash verification | Automation | PASS | `INPUT_PIN_2026-12-11.json` | PINNED |
| L9-13 | Independently reproduce final decision | End-to-end independence | Independent reproduction | Validation | NOT_ESTABLISHED | | |

---

## Status Summary

| Layer | PASS | FAIL | NOT_ESTABLISHED | NOT_RUN | N/A |
|-------|------|------|-----------------|---------|-----|
| 1. Problem Definition | 1 | 1 | 9 | 0 | 0 |
| 2. Structural Identifiability | 0 | 3 | 8 | 0 | 0 |
| 3. Practical Identifiability | 6 | 1 | 4 | 0 | 0 |
| 4. Parameter Estimation | 0 | 0 | 12 | 0 | 0 |
| 5. Uncertainty & Covariance | 4 | 1 | 10 | 0 | 0 |
| 6. Independent Methods | 0 | 0 | 0 | 10 | 0 |
| 7. Model Adequacy | 1 | 0 | 10 | 0 | 0 |
| 8. Gate Integrity | 3 | 1 | 8 | 0 | 0 |
| 9. Reproducibility | 4 | 0 | 8 | 0 | 0 |
| **TOTAL** | **19** | **6** | **67** | **10** | **0** |

---

## Governance Rules

1. **No remediation implementation until L2, L5, L8 have PASS on critical items.**
2. **New source version → new input pin → new execution records.** Original diagnostic baseline remains immutable.
3. **Five reserved validation profiles consumed only at L9-13 after all prior layers PASS.**
4. **Pseudoinverse usage requires explicit invalid-covariance policy (L5-12, L5-15, L8-07).**
5. **Checklist completeness is not scientific validation.** All sections may be represented while requirements fail.

---

## Remediation Candidates (unauthorized; for future evaluation)

| Candidate | Purpose | Addresses Layers |
|-----------|---------|------------------|
| Reparameterization | Remove structurally redundant DOF | L2, L3, L5 |
| SVD with explicit rank policy | Diagnose identifiable subspaces | L2, L3, L5 |
| Profile likelihood | Characterize uncertainty without local covariance | L5, L6 |
| Independent geometric constraints | Break cy-r coupling via new information | L2, L7 |
| Invalid-covariance policy | Prevent numerical artifacts → gate decisions | L5, L8 |

---

## Related Artifacts

- `covariance_diagnosis_2026-12-12.json` — 39-observation five-track diagnosis
- `DIAGNOSIS_REPORT_2026-12-12.md` — Findings summary
- `preflight_report_2026-12-11.json` — P1–P5 PASS
- `INPUT_PIN_2026-12-11.json` — Input contract (hashes, constants, two holdout sets)
- `REPRODUCIBILITY_DIVERGENCE_2026-12-11.md` — Prior vs current divergence
- `tolerance_derivation.json` — Pre-registered tolerance
- `pks_research_index/quantum_vortex_gate_derivation_prior_2026-12-11.json` — Prior output
- `pks_research_index/quantum_vortex_gate_derivation_run1_2026-12-11.json` — Run1
- `pks_research_index/quantum_vortex_gate_derivation.json` — Current (run2)
- Frozen sources: `cpd_vortex_gate_derivation_2026-11-22.py`, `cpd_vortex_d3_remediation_v4_2026-11-22.py`
- D27.3 evidence: `forward/d273/REPORT.md`, `forward/d273/records/comparison_record.json`