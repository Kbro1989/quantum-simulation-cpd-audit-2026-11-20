# Publication-Oriented Evidence Architecture

## One Experiment, Four Levels of Communication

**Repository:** `Kbro1989/quantum-simulation-cpd-audit-2026-11-20`
**Established:** 2026-12-11
**Governs:** All future experiment records, work packages, and research returns in this workspace
**Relationship to existing artifacts:** Additive. Does not modify `MASTER_COMPUTATIONAL_RESEARCH_ATLAS.md` (R01-R14), `RESEARCH_RETURN_REGISTRY.md` (RR-001-RR-015), or `cpd_evidence_index.json`. Extends them.

---

## 1. Purpose

The audit workspace publishes work to a multidisciplinary audience: mathematicians, computational scientists, data scientists, hardware engineers, software engineers, game developers, educators, and legal professionals. The same artifact is read differently by each. This architecture defines how each experiment is recorded so that:

- A casual reader gets an entry point (Level 1).
- A technical reviewer gets the method and limitations (Level 2).
- An independent investigator gets everything needed to reproduce or challenge (Levels 3-4).

It also enforces the research-to-delivery discipline from the 2026-12-11 guidance:

1. **A result** — demonstrated, implemented, measured, or discovered.
2. **An evidence package** — enough for another person to inspect, reproduce, or challenge.
3. **A public-facing explanation** — what was attempted, what was learned, what remains unresolved, and why it matters.

Not every script needs a formal report. Not every hypothesis needs a month of investigation. Significant work leaves a usable record.

---

## 2. The Four Levels

Each experiment or work package produces four levels. Levels accumulate; a later level does not replace an earlier one.

### Level 1 — Discovery Summary

**Question answered:** What happened? What was discovered? Why should anyone care?

**Contents:**

- One-paragraph plain-language summary (no equations required).
- What was tried, what was found, what was surprising or expected.
- Status label (see Section 4).
- Pointer to Level 2 for method, Level 3 for evidence.

**Length:** one paragraph, plus a short status line.
**Audience:** anyone, including non-specialists.

### Level 2 — Technical Explanation

**Question answered:** How was it done, and what are the limitations?

**Contents:**

- Mathematical derivation or algorithmic description (as applicable).
- Experimental design: inputs, parameters, populations, conditions.
- Architecture or implementation description (file/function paths).
- Stated limitations and unresolved questions.
- Explicit distinction between measured, observed, and inferred claims.

**Length:** structured, with headings. No length cap beyond readability.
**Audience:** technical peers, reviewers, anyone who needs to judge method quality.

### Level 3 — Evidence Package

**Question answered:** What raw material supports the claims, and can it be verified?

**Contents:**

- Raw data, scripts, environment capture, hashes, benchmark populations, test results.
- Failure records and partial runs preserved (not deleted or normalized).
- SHA-256 provenance for generated artifacts.
- A machine-readable index (`cpd_evidence_index.json` or per-experiment equivalent).
- Environment fingerprint where execution-dependent.

**Length:** as large as the experiment requires. Volume is acceptable when it is raw material.
**Audience:** independent investigators, hardware engineers, data scientists, QA.

### Level 4 — Independent Reproduction

**Question answered:** Can someone else execute the experiment, verify the measurements, and challenge the conclusions?

**Contents:**

- A reproduction procedure: environment, commands, expected outputs.
- Explicit statement of what has been independently reproduced (by whom, when) versus what remains unverified.
- Gap analysis: what cannot be reproduced from the provided artifacts, and why.
- For hardware-dependent experiments: device attribution requirements and what happens when the device is absent.

**Length:** procedure-oriented, not narrative.
**Audience:** independent reproducers, external reviewers, collaborators.

**Relationship to levels:**

- Level 1 does not require Level 2 or 3 to exist, but a claim promoted beyond DISCOVERED must have Level 2.
- Level 2 does not require Level 3, but any VALIDATED or GENERALIZED status requires Level 3 evidence with hashes.
- Level 4 is optional for discovery and method work; it is required for any claim intended to travel outside the workspace (OEIS, publication, collaboration).

---

## 3. Experiment Record Template

Every experiment or work package gets a record. The record is the container; the four levels are its sections.

```
# <Experiment Name>

Status: DISCOVERED | OBSERVED | ENV VERIFICATION | HISTORICALLY MEASURED |
        VALIDATED | PARTIAL | METHOD | APPLIED | EXPERIMENTAL | NOT VALIDATED | UNRESOLVED

Date: <YYYY-MM-DD>
Work package: <WP-01..WP-04 or ad hoc>
Breakthrough link: <R01-R14> (if applicable)
Return link: <RR-xxx> (if applicable)

## Level 1 — Discovery Summary
<one paragraph>

## Level 2 — Technical Explanation
### Method
### Design
### Limitations
### Claims by status

## Level 3 — Evidence Package
### Artifacts (paths + SHA-256 where generated)
### Environment (fingerprint or "not execution-dependent")
### Failures and partial runs (preserved, not deleted)
### Index entry (if added to cpd_evidence_index.json)

## Level 4 — Independent Reproduction
### Procedure
### Status of reproduction (performed / not performed / blocked / not applicable)
### Gaps

## Completion Check (five questions)
1. What did we actually accomplish?
2. What evidence supports it?
3. What did we learn that wasn't part of the original objective?
4. What remains unverified?
5. What is the smallest meaningful next step?
```

The five questions are a gate, not a formality. Answering them is required before an experiment record is marked complete. They also prevent "repository completion" from being mistaken for "research completion."

---

## 4. Status Labels (consistent with existing atlas)

| Status | Meaning | Minimum level required |
|--------|---------|------------------------|
| DISCOVERED | A new pattern, value, or relationship was observed | Level 1 |
| OBSERVED | A measurement or count was recorded | Level 1 + Level 2 |
| ENV VERIFICATION | An environment capability was checked | Level 2 |
| HISTORICALLY MEASURED | A measurement exists from a prior record | Level 2 + pointer to original evidence |
| METHOD | A procedure or framework was established | Level 2 |
| APPLIED | The method or principle was used in a concrete artifact | Level 2 + Level 3 pointer |
| EXPERIMENTAL | An experiment was run; result is preliminary | Level 2 + Level 3 |
| VALIDATED | Passed defined acceptance criteria | Level 3 with hashes |
| GENERALIZED | Verified beyond original conditions | Level 3 + Level 4 pointer |
| NOT VALIDATED | Tested and failed, or criteria unmet | Level 3 (failure record preserved) |
| PARTIAL | Some criteria met, some not | Level 3 with explicit gap list |
| UNRESOLVED | Insufficient evidence to classify | Level 1 + reason |

Status escalation rules:

- A status never moves backward in this table without an explicit failure record.
- HISTORICALLY MEASURED does not become VALIDATED by reuse; it requires the original evidence plus an independent check.
- A successful historical experiment does not become a currently validated capability. The separation is preserved: historical evidence and current probe findings are different populations.

---

## 5. Mapping R01-R14 to the Four Levels

Current state from `MASTER_COMPUTATIONAL_RESEARCH_ATLAS.md` and `RESEARCH_RETURN_REGISTRY.md`. This is a survey, not an upgrade.

| ID | Breakthrough | Status | L1 Summary exists? | L2 Method? | L3 Evidence? | L4 Reproduction? |
|----|--------------|--------|-------------------|-----------|--------------|-----------------|
| R01 | Core mathematical validation (12 domains) | VALIDATED (11/12) | Yes (cpd_mathematical_validation_report.md) | Yes (cpd_physics_validation_matrix.md) | Yes (probe_01-12, cpds) | Partial — probes exist, no independent re-run recorded |
| R02 | Gaussian & vortex numerical experiments | EXPERIMENTAL | Yes (pks_vortex_detector_v3.md) | Yes (detector design) | Yes (probes, domain27) | Partial — not reproduced externally |
| R03 | Device residency vs transfer | OBSERVED | Yes (g9l_report.md) | Yes (step vs evolve separation) | Yes (g9l/g9n reports) | No |
| R04 | FFT performance characterization | HISTORICALLY MEASURED | Yes (g9l_report.md L4) | Yes (plan caching) | Yes (g9l report) | No |
| R05 | Float32 GPU FTZ vs CPU subnormal | DISCOVERED | Yes (d273_energy_reconciliation.md) | Yes (zero-floor taxonomy) | Yes (domain27_zero_floor/) | No |
| R06 | Float64 CPU/GPU agreement | VALIDATED | Yes (crossover_report.md) | Yes (error budget method) | Yes (crossover, d273) | Partial — paired blocks recorded, no external re-run |
| R07 | Density threshold exclusion (0.187 vs 0.2) | OBSERVED | Yes (vortex_detector_v3.md D1) | Yes (threshold rationale) | Yes (probe_09_vortex.txt) | No |
| R08 | CUDA environment & DLL resolution | ENV VERIFICATION | Yes (environment_qualification_matrix_2026-11-29.md) | Yes (probe scripts) | Yes (matrices, DLL hashes) | Partial — loadable via ctypes, no kernel execution |
| R09 | CPU/GPU paired performance scaling | HISTORICALLY MEASURED | Yes (crossover_report.md) | Yes (paired-block bootstrap) | Yes (crossover, clock_state) | No |
| R10 | Vortex detector bias | NOT VALIDATED | Yes (pks_vortex_gate1_d3.md) | Yes (Gate 1-2 design) | Yes (v1-v4 remediation) | No |
| R11 | Mathematical vortex reconstruction | EXPERIMENTAL | Yes (pks_printed_math_recovery.md) | Yes (Ei-Kurve method) | Yes (schauberger_sources, pks index) | No |
| R12 | Numerical-to-geometric transformation | DISCOVERED (architectural) | Yes (phase37/38/39 reports) | Yes (pipeline architecture) | Yes (phase37_g2, phase38, phase39) | Partial — SHA chain verified locally, no external re-run |
| R13 | Provenance & reproducibility | APPLIED | Yes (manifest_unified_cross_domain.json) | Yes (build_unified_manifest.py) | Yes (provenance_audit/) | Partial — manifest built, not independently rebuilt |
| R14 | Renderer as scientific instrument | APPLIED | Yes (phase38_attribution_report.md) | Yes (30/30 checkpoints) | Yes (phase38/39) | Partial — attribution verified, renderer divergence explained |

### What the mapping shows

- **L1 is broadly covered.** Most R-nodes have a summary-level document.
- **L2 is broadly covered** where the node has a method or architecture claim.
- **L3 is broadly covered** for validated/discovered nodes, with hashes and probes.
- **L4 is the weakest layer.** No R-node has a recorded independent reproduction. This is expected for a first pass, but it is the main gap the architecture must track.

The absence of L4 is not a defect in the experiments; it is the next measurable step. The architecture records it rather than implying it away.

---

## 6. Work Package Mapping and Expected Returns

The four work packages from the 2026-12-11 guidance map to the next research returns, pre-registered in `RESEARCH_RETURN_REGISTRY.md`.

| Work Package | Scope | Expected return (pre-registered) | Level emphasis |
|--------------|-------|----------------------------------|----------------|
| WP-01 | Hardware measurement evidence contract (HME-001..007) | RR-016: measurement contract → numerical verification gates | L1: contract summary; L2: contract design; L3: `evidence/hw_measurement_contract/` (17/17 tests, SHA-256); L4: not yet — contract, not execution |
| WP-02 | CUDA execution verification | RR-017: CUDA execution verification → kernel-level profiling | L1: verification result; L2: execution-path design; L3: execution traces and environment capture; L4: required for any kernel-level claim |
| WP-03 | Numerical measurement verification | RR-018: numerical measurement verification → uncertainty quantification | L1: verification result; L2: method; L3: recomputation records; L4: required for numerical claims |
| WP-04 | Asset transformation integrity | RR-019: asset transformation integrity → geometric provenance chain | L1: integrity result; L2: transformation rules; L3: hashes and manifests; L4: required for geometric claims |

WP-01 is complete at the contract level: `evidence/hw_measurement_contract/` implements HME-001 through HME-007 and passes 17/17 pytest tests on the real environment (Python 3.11.9, numpy 2.4.6, scipy 1.17.1, cupy 14.2.0). Its Level 1 summary is in `HME_WORK_PACKAGE_1_COMPLETE.md`; Level 2 is the contract code and README; Level 3 is the code plus the 17 passing tests; Level 4 is not applicable yet because the contract is not an execution — it is the instrument that future executions will use.

RR-016 is therefore the expected return for WP-01: the hardware measurement contract feeds numerical verification gates. The contract itself is the evidence, not the result of a GPU execution.

---

## 7. Discovery Record Rule

Record discoveries when they happen. Do not depend on reconstructing reasoning months later.

- A discovery entry is written at the time of the observation, with: date, what was observed, what was expected, what surprised, what remains unresolved.
- Retroactive reconstruction is allowed only when labeled as reconstruction, and the reconstruction must cite the original record or state that no original record exists.
- The 2026-12-11 chronology reconstruction is an example of a labeled reconstruction: it explicitly separates retained evidence from reconstructed response.

Template for a discovery record (minimal):

```
# Discovery: <short title>
Date: YYYY-MM-DD
Observed: <what was seen>
Expected: <what was expected>
Surprise: <what was unexpected>
Implication: <what changes>
Unresolved: <what remains open>
Evidence pointer: <file or "none yet">
Status: DISCOVERED
```

---

## 8. Evidence vs Interpretation Separation

Preserve raw measurements, hypotheses, conclusions, and unresolved questions independently.

- Evidence: data, scripts, hashes, environment, test output. Never annotated with conclusions in the same field.
- Interpretation: claims, status, significance. Never overwritten by later interpretation; new interpretations are appended with a date and a link to the evidence they rest on.
- When an interpretation changes, the change is recorded, not silently applied. The 2026-12-09 timeline correction (Dec 8 cluster is a bulk mtime rewrite, not a deletion chronology) is an example: the original interpretation was retained, the correction was added, and the mechanism remains undetermined.

---

## 9. Publication Milestones

Publish meaningful milestones. Do not wait until an entire research branch is finished before showing progress.

- A milestone is a completed Level 1 + Level 2 for one experiment, or a completed Level 1 + Level 3 for one work package.
- Milestones are announced in the repository (README or a MILESTONES index) with links to the records.
- Not every milestone is a publication. The OEIS Users Group and direct connections are audiences; neither implies endorsement or adoption.
- When a milestone is shared outside the workspace, Level 4 status is stated explicitly: "not independently reproduced" is a valid and honest statement.

Suggested milestone index (to be maintained):

| Milestone | Date | Experiment / WP | Levels complete | External share? |
|-----------|------|-----------------|-----------------|-----------------|
| M-001 | 2026-12-11 | WP-01 HME contract | L1, L2, L3 (17/17 tests) | No — internal contract |
| M-002 | (proposed) | WP-02: actual CUDA execution evidence | to be completed | to be determined |
| M-003 | (proposed) | WP-03: apply evidence contract to numerical measurements | to be completed | to be determined |
| M-004 | (proposed) | WP-04: verify numerical-to-geometric asset lineage | to be completed | to be determined |

---

## 10. Guardrails

1. **Documentation is not the experiment.** A clean repository, passing tests, or a large atlas are milestones, not scientific progress.
2. **No silent promotion.** Status changes require the evidence that supports them. UNRESOLVED stays UNRESOLVED until evidence arrives.
3. **No fabrication.** Missing measurements are null with an explanation, not zero. Missing reproductions are "not performed," not "reproduced."
4. **No infinite excavation.** The fifth completion question (smallest meaningful next step) bounds the next branch. If there is no smallest next step, the branch is closed or deferred explicitly.
5. **Additive only.** This document extends existing artifacts. It does not modify the R01-R14 registry, the RR-001-RR-015 returns, the evidence index, or any frozen baseline.
6. **Historical and current remain separate populations.** Historical GPU evidence and current probe findings are recorded separately and never merged into a single "current capability" claim.

---

## 11. Compliance Checklist (per experiment)

Before marking an experiment record complete:

- [ ] Level 1 summary written in plain language.
- [ ] Level 2 method and limitations stated, with claims by status.
- [ ] Level 3 artifacts listed with paths and SHA-256 where generated; failures preserved.
- [ ] Level 4 status stated: performed / not performed / blocked / not applicable, with reason.
- [ ] Five completion questions answered.
- [ ] Status label matches evidence minimum (see Section 4).
- [ ] Discovery record written or explicitly deferred with reason.
- [ ] Evidence/index entry added if the artifact is a deliverable.
- [ ] Research return registered if the work enabled an application or method (RR-xxx).
- [ ] Historical/current separation preserved if the work touches prior evidence.

---

## 12. Next Actions

1. Maintain this document as the workspace's publication architecture; update the milestone index as milestones complete.
2. WP-01 is complete at contract level; record RR-016 with the contract as evidence and "not an execution" status.
3. WP-02 (CUDA execution verification) is the next branch; its Level 4 requirement is mandatory for any kernel-level claim.
4. Track L4 gaps across R01-R14 in a single gap table; the table is the honest measure of how much of the work can leave the workspace.
5. Do not expand documentation beyond the four levels unless a specific external audience demands a different format.

### Open research question (keep visible)

Can the existing historical benchmark populations be independently reconstructed without conflating their measurement protocols? Keep the two benchmark populations separate until this is answered. This is a research question, not a milestone, and does not advance by documentation alone.

### Mirror provenance note (2026-12-11)

The 13 differing files between `evidence/simulation_visualization/` and `scripts/evidence/simulation_visualization/` are a stale earlier generation (2026-11-24 ~15:45, 10 frames/dimension) superseded by the evidence/ tree (~16:05, 30 frames/dimension). Full provenance in `cpd_mirror_provenance_2026-12-11.md`. No action taken; the scripts/ tree is either a stale mirror to refresh or a frozen snapshot to label.

### Priority-1 reconciliation status (2026-12-11)

Priority 1 (Vortex detection) inventory complete. Discrepancy list frozen as a dated snapshot at `cpd_claim_reconciliation_discrepancies_p1_2026-12-11.md`: 8 entries (V-001 to V-008).

- Resolved by examination: V-004 (30 = 10 plain + 20 timed; metrics cover the 20 timed), V-007 (evaluator regression confirmed; v4 C2 is 48→64-only; no N=96 data exists).
- Residual open: V-008 (manifest checkpoint indices [0–18,20] vs data 0–19), plus V-001/V-002/V-003/V-006 claim-scoping and V-003 artefact-classification follow-ups.
- Evaluator integrity is tracked as a separate dimension from experiment integrity (Section 13.5).
- Original findings immutable; resolutions appended.
- Next: freeze this snapshot, then move to Priority 2 (benchmarking).

---


---

## 13. Research Claim Reconciliation (backward audit)

**Purpose:** Establish what is genuinely demonstrated versus what is claimed, preserving the history of each experiment while presenting only the latest defensible version as current capability. This is a backward audit, not a forward development project.

**Governing principle:** Distinguish what exists, what ran, what passed, what was demonstrated, and what can be independently reproduced. These are five different things.

A newer version does not automatically invalidate an older result, and a newer version does not automatically validate itself.

### 13.1 Classification scheme

| Classification | Meaning | Required treatment |
|---------------|---------|-------------------|
| VERIFIED | Evidence supports the stated claim | Retain claim |
| PARTIALLY_VERIFIED | Some conditions passed | Narrow the claim |
| HISTORICALLY_EXECUTED | Execution evidence exists, but not independently reproduced | Preserve historical status |
| FAILED | Defined acceptance criteria were not met | Preserve failure and reason |
| NOT_VALIDATED | Insufficient evidence to establish correctness | Explicitly withhold claim |
| SUPERSEDED | Newer approach exists | Preserve old version and comparison |
| DISCONTINUED | Deliberately abandoned | Exclude from active capability |
| UNVERIFIED | No adequate evidence found | Do not imply capability |

### 13.2 Claim record schema

Each research claim carries:

| Field | Purpose |
|-------|---------|
| Claim ID | Stable identifier |
| Original statement | What was initially claimed |
| Current statement | What evidence supports now |
| Supporting evidence | Paths, hashes and test records |
| Counterevidence | Failures, contradictory measurements |
| Version history | Relevant implementations and testing grounds |
| Acceptance criteria | What constitutes passing |
| Confidence/status | Current defensible classification |
| Remaining gap | What would change the classification |

### 13.3 Priority areas for reconciliation

| Priority | Research area | What needs checking |
|----------|---------------|-------------------|
| 1 | Vortex detection | D1–D4 acceptance, D3 limitations, v1–v4 comparisons |
| 2 | Benchmarking | Two populations, timing scopes, initialization and transfer overhead |
| 3 | CUDA execution | Actual device execution versus environment detection and fallback |
| 4 | Numerical physics | Validated domains versus planned or historically executed tests |
| 5 | Asset generation | NPZ source, transformation parameters, hashes, frame coverage and renderer differences |

### 13.4 Read-only execution order

1. Inventory every existing acceptance report and test version.
2. Identify repeated experiments and shared datasets.
3. Compare stated acceptance criteria against actual test assertions.
4. Identify passing tests that do not establish the broader claim.
5. Identify failed tests whose findings were never carried into later versions.
6. Reconcile the research atlas and return registry.
7. Produce a discrepancy list before changing any classifications.

Corrections are additive and traceable. Original reports are preserved.

### 13.5 Six separate audit dimensions (not one aggregate PASS)

The audit distinguishes these dimensions independently; an aggregate PASS is not used:

| Dimension | Question |
|-----------|----------|
| Repository inventory integrity | Do the files exist and match their manifests? |
| Documentation reference integrity | Do documented references resolve and match their descriptions? |
| Experimental provenance integrity | Which scripts, commits, inputs and environments produced each result? |
| Measurement integrity | Were the measurements taken as claimed, and do they support the claim? |
| Evaluator integrity | Did the acceptance machinery enforce the criteria it claimed? |
| Independent reproducibility | Can someone else reproduce the result from the provided artifacts? |

A finding can be VERIFIED in one dimension and OPEN in another. README integrity (D-001) is verified while documentation coverage (D-002) is open — these do not collapse into one status.

### 13.6 Evaluator integrity as a separate dimension

Experiment integrity and evaluator integrity are tracked independently:

| Dimension | Checks |
|-----------|--------|
| Experiment integrity | Inputs, execution, measurements, outputs, reproducibility |
| Evaluator integrity | Acceptance criteria, test assertions, version changes, coverage, regression history |

A valid experiment can be incorrectly accepted by a defective evaluator; a valid evaluator can reject an experiment for legitimate reasons. The V-007 finding (v4 evaluator C2 checks only 48→64 while its docstring claims both transitions, and no N=96 data exists) is an evaluator-integrity finding, not an experiment-integrity finding. This distinction extends to all four work packages.

### 13.6 Starter discrepancy list — Priority 1 (Vortex detection)

The first batch is recorded in `cpd_claim_reconciliation_discrepancies_p1_2026-12-11.md`. Provisional entries from reading the v1–v4 remediation reports and the detector v3 report:

- **D4 qualification:** D4 (circulation = h/m) passes "wherever the winding is 1", but the v3 measurements show two contaminated readings at r = 5 in later steps (winding 2.0 then 0.0). The passing claim is scoped to uncontaminated radii; the contaminated readings are counter-evidence that must travel with the claim.
- **v4 "0.0002 at step 200":** configuration-specific (N=64, dt=0.0025). The N=64, dt=0.005 row at step 200 is 0.0150. A claim without the dt qualifier overstates.
- **v1 status:** v1 measurements are marked superseded (global density minimum at box corners; windings 0/±1/±3) but remain on disk; the superseded status must be attached to the artefact, not only to the narrative.
- **CSV vs manifest coverage:** evidence/ `frame_metrics.csv` has 20 data rows per dimension while its manifest lists 30 `frame_files`. Explicit coverage discrepancy, unresolved.
- **Mirror staleness:** `scripts/evidence/simulation_visualization/` is generation A (10 frames, 15:45) superseded by generation B (30 frames, 16:05) in `evidence/`. Not a divergence; a sync gap.
- **D3 operating envelope:** v4 passes C1/C2/C3 but fails C5 (blind holdout: 2 ungated failures) and C6 (sector-drop). The passing claim is scoped to the operating envelope (coverage ≳ 0.9 for sub-0.1 accuracy), not general localization.

Full discrepancy list with claim IDs, evidence paths, and classification proposals: `cpd_claim_reconciliation_discrepancies_p1_2026-12-11.md`.

### 13.7 Measurement lineage (many-to-many, not one-to-one)

**Principle:** measurement lineage is many-to-many. One experiment execution can produce several measurement populations (kernel-only, transfer-only, end-to-end, per-size, per-run), and one report can combine measurements from different stages or different runs. Files from the same experiment family are not necessarily the same measurements.

The G9-L case is the worked example: `benchmarks/g9l_measurement.py` was run once and committed in `6a243ad`, but it produced at least two populations — the report (`results_g9l_report.md`) and the artifacts (`g9l_results.json` + `g9l_raw_timing.jsonl`) — and those two runs disagree at every stage (L2, L3, L7). Within the artifact run, L2 is kernel-only, L3 is a single E2E plus transfer, and L7 is separate single E2E runs per size. They are distinct populations and must not be compared or substituted across boundaries.

**Required treatment:**

- Every timing value carries its producing script, its run identity, and its scope (kernel / transfer / E2E / single / distribution).
- A report table is a claim about a population; it must be traceable to the raw observations of that same population, not assumed to match neighboring artifacts.
- "Same family" is not evidence of "same measurements." Reconciliation must establish a defensible lineage before any cross-population comparison.

**Status:** worked example recorded in `cpd_priority2_reconstruction_2026-12-11.md` (F-002 deep) and `cpd_benchmark_provenance_execution_identity_2026-12-11.md`. Principle adopted; the A/B/C reconciliation remains deferred until F-002 lineage is complete.

### 13.7.1 Execution-identity record schema (adopted)

Future benchmark records must carry: `experiment_id → execution_id → {source_commit, environment_fingerprint, input_fingerprint, execution_status}` and `measurement_populations → {population_id, measurement_scope, raw_observations, aggregation_method, report_references}`. A report is never the identity of a measurement. Missing fields are recorded as absent, not inferred. G9-L is the worked counterexample: the raw JSONL carries no timestamp/execution_id/environment/input fingerprint, the script was executed inline (committed copy not provably identical), and the audit-repo copies differ in SHA-256 and size from the production-repo hashes recorded by the G9-O audit (2026-11-25). R1 (report) and R2 (artifacts) are different executions; R1 is not recoverable and is recorded as an evidence gap rather than reconstructed from reported averages.

### 13.8 Provenance coverage and the three-way classification

**Three-way rule:** every historical result carries one of three independent labels — *historically executed* (evidence an execution occurred), *artifact verified* (content consistent and/or hash-matched), *independently reproduced* (recomputed from raw observations by a separate run). No label implies another. A dataset can be artifact-verified and numerically consistent while its execution identity is absent; a report can be historically present while its numbers lack raw backing.

**G9 family coverage** (`cpd_g9_provenance_coverage_map_2026-12-11.md`): only `results_g9i_32_64_96.json` is byte-identical across the audit tree and G9-O's production hashes (`24cd5141…`). G9-K/L/M/N differ in size and SHA from G9-O's recorded hashes. G9-L carries a hash-identity tangle — the JSONL and results JSON each circulate three revisions (G9-O / G9-M+N / current audit), and the report hash is stable across G9-O/M/N but the audit copy is a fourth. G9-L R1 (report-only) and R2 (anonymous but consistent) both have permanent execution-identity gaps; the script was inline-executed; the G9-O report itself reconciled G9-I vs "G9-L" using R1 report values, not the R2 JSONL it had hashed.

**Permanent findings:** (1) G9-L has an unrecoverable historical execution gap — R1 no raw, R2 consistent but identity absent, G9-O hashes of different revisions; neither population substitutes for the other. (2) Provenance and numerical consistency are independent — R2 recomputes exactly yet execution identity (script, source revision, environment, time) is absent. (3) The sweep tests the whole family on the six audit dimensions; historical execution, artifact verification, and independent reproduction are distinct. (4) G9-O exhibits the report/artifact conflation it audited. Independently reproduced: none across the family.

### 13.9 Frozen historical boundary and the clean-execution baseline

**Freeze:** the G9 provenance coverage map (`cpd_g9_provenance_coverage_map_2026-12-11.md`) is the frozen historical boundary for the G9 family — a record of what was examined, not a repair. Historical results remain historical; corrections append and link, never substitute; no unsupported claim is rehabilitated by retroactive edits. Forward work proceeds on the clean-execution baseline without rehabilitating G9.

**Five established working conclusions** (see the coverage map §6): (1) the G9 family cannot support a unified performance claim — each family survives only its SHA-anchored artifact / reported remeasurement / multiple revisions / third-revision hash basis / audit artifacts, with the corresponding unproven dimensions listed per family; (2) G9-O is part of the discrepancy — its O2 PASS used R1 report values while hashing R2 artifacts, so it cannot establish report-to-raw agreement, and this stays visible in any publication; (3) three evidence states stay separate — artifact integrity (file matches recorded hash), execution integrity (code/environment/inputs attributable), and measurement validity (raw observations support the conclusion) — passing one does not establish another; (4) the next milestone is forward-looking: a clean execution baseline under the new evidence contract (unique execution IDs, source commit + script hashes, environment/hardware fingerprints, input fingerprints, raw observations preserved at acquisition, separate kernel/transfer/e2e populations, reproducible aggregation, independent reproduction recorded separately); historical stays historical, new measurements become independently identifiable; (5) the Atlas audits both the computational discoveries and the machinery behind them — a mathematical result can survive while its benchmark evidence fails, a bit-identical visualization can have unvalidated interpretation, and a passing suite can carry an evaluator coverage regression; classify correctly rather than discard.

**Forward contract** (`cpd_g9_provenance_coverage_map_2026-12-11.md` §6.5): every new timing measurement carries `execution_id → {source_commit, script_sha256, environment_fingerprint, hardware_fingerprint, input_fingerprint, execution_status}` and per-population `{population_id, measurement_scope, raw_observations (at acquisition), aggregation_method (reproducible, unit stated), independent_reproduction (recorded separately)}`. The contract governs new measurements only; historical artifacts are not retrofitted with it.

### 13.10 Two research tracks and the no-inheritance rule

**Two tracks:**
- **Historical research** — frozen evidence, preserved discrepancies, append-only corrections. No retroactive rehabilitation. G9 is the frozen boundary.
- **Forward research** — new experiments under the clean-execution baseline, with execution identity and measurement provenance captured from the beginning.

**No-inheritance rule (governance):** a new experiment must not inherit the confidence classification of an earlier experiment merely because it uses the same script, solver, hardware, or research node. Each execution earns its own evidence status. Sharing code, hardware, or a node is not evidence; only the new execution's captured identity and measurements are.

**Research Atlas publication structure (six parts, in order):**
1. What was discovered.
2. What was experimentally demonstrated.
3. What survived adversarial examination.
4. What remains unresolved.
5. What has been independently reproduced.
6. What changed in subsequent research.

Parts 1–2 are claims of discovery/demonstration; part 3 is adversarial examination; part 4 is explicit withholding; part 5 is the strongest status (separate run); part 6 is the change log. A claim occupies only the parts its evidence supports — passing part 2 does not fill part 5, and part 6 never retroactively upgrades an earlier part.

**Pre-registration and VALIDATED gating:** acceptance criteria and the numerical-tolerance method are fixed BEFORE execution (see `cpd_d273_forward_run_pregistration_2026-12-11.md`), so they cannot be tuned after seeing results. A forward result is VALIDATED only when BOTH the new execution and the independent reproduction pass their acceptance criteria; execution alone is not VALIDATED, and neither inherits any status from a historical record or prior execution. Machine-precision agreement is always an explicit derived tolerance (eps × scale × operation-count factor), never bare equality.

**Backend discovery precedes backend exclusion.** CPU is not the default by ease. Before any execution classification, search by mathematical operation and data flow (not filenames containing `gpu`/`cuda`) for NumPy/SciPy, CuPy, CUDA kernels, dispatch, hybrid, and parity evidence. Execution classification (CPU / GPU / Hybrid) requires actual execution evidence — a GPU flag or CuPy import is not proof. Numerical comparison across backends uses pre-registered per-dtype/per-backend tolerances, not bit-identity. Performance is a separate evidence stream from correctness. If GPU execution is unavailable, document the search, what was found, why it could not execute, and what remains unverified; never silently classify CPU-only from the first script inspected. See `cpd_d273_forward_run_pregistration_2026-12-11.md` §3b.

---

## Related Artifacts

- `MASTER_COMPUTATIONAL_RESEARCH_ATLAS.md` — R01-R14 node registry.
- `RESEARCH_RETURN_REGISTRY.md` — RR-001 through RR-015; pre-registered RR-016 through RR-019.
- `cpd_evidence_index.json` — machine-readable SHA-256 index of deliverables (built by `evidence/make_evidence_index.py`).
- `evidence/hw_measurement_contract/` — WP-01 implementation (HME-001 through HME-007, 17/17 tests).
- `chronological_findings_and_decisions.md` — labeled reconstruction of the investigation arc (reconstruction, not original record).
- `cpd_benchmark_provenance_execution_identity_2026-12-11.md` — G9-L provenance/execution-identity investigation and the adopted identifier schema.
- `cpd_g9_provenance_coverage_map_2026-12-11.md` — G9-I/K/M/N sweep, hash-identity tangle, coverage summary, three-way classification.
- `cpd_priority2_reconstruction_2026-12-11.md` — A/B/C reconstruction, F-002 deep, Population A recalculation.
