# QuantumLab CPD Audit — Additive Task Register (v1)

**Date:** 2026-12-09
**Status:** ADDITIVE / VERSIONED — new file; does not modify any historical artifact, register, or report.
**Scope:** Reconstruct and reconcile the task inventory from existing evidence. This register does NOT execute remediation.
**Governance honored:** production read-only; no commits/pushes; no regeneration or overwriting of historical artifacts; no fabricated measurements; missing measurements remain null with explanation; gates not promoted without evidence.

---

## 0. How to read this register

Each task row carries 10 fields: identifier, original name, source artifact/provenance, historical status, current verified status, acceptance criteria, dependencies, outstanding evidence, completion evidence, failure explanation.

Status vocabulary: COMPLETED / OPEN / PARTIAL / BLOCKED / DEFERRED / SUPERSEDED / NOT_VERIFIED.

**Important correction to the source reconstruction:** the pasted reconstruction named several artifacts that do **not exist** in this workspace (see §2). This register records only what is on disk. A filename in a reconstruction is not evidence of a deliverable.

---

## 1. Current verified state (grounded in disk, 2026-12-09)

**Defect register** — `cpd_defect_register.json`: 17 defects total; 4 FIXED, 13 OPEN. By severity: P0=2, P1=5, P2=4, P3=6. `cpd_remediation_plan.md` is an authorization-gated plan for the 13 open defects only; it states no production code has been modified and that the remediation branch was an error (fixes target production main directly).

**Domain verdicts** — `cpd_domain_verdict_register.json`: 28 domains. Classification: R1=18, R6=8, R2=1, R4=1. Statuses include "Verified through execution records" (12), "Verified through execution records + run" (4), "No probe scripts found in evidence/" (6), "Not found" (2), and others.

**Domain execution manifest** — `cpd_domain_execution_manifest.json`: domains_verified = D1–D12, D19–D20, D22, D24, D27.3_physics (17). domains_unchecked = D13–D18, D21, D23, D25, D26, D27.3_visualization (11).

**Variable provenance** — `cpd_variable_provenance_register.json`: 16 entries.

**Domain variable evidence matrix** — `cpd_domain_variable_evidence_matrix.md`: covers D27.3 (zero-floor taxonomy), D27.3 visualization (R4, cannot support evidence), D27.3 vs D19–D24 population, and D13–D18 (Extended Validation — Unverified). It does NOT cover mesh topology or non-manifold validation.

**Environment** — `environment_contract.json`/`.md` (Phase 3.5.2, 2026-11-29), `environment_fingerprint.json`, `environment_dependency_inventory.json`, `phase35_environment_report_v2..v6.json`, and `environment_qualification_matrix_2026-11-29.md`. The matrix documents actual on-disk probes (CUDA/driver/VRAM/runtime) but its environment table lists both venvs as "AWAITING QUALIFICATION". It explicitly records two drift issues: (a) `environment_fingerprint.json` was generated with Python 3.14.9 (Hermes) while the test venvs use 3.11.9; (b) transient PATH/PYTHONPATH contamination affecting PIL (remediation-recommended, not a code defect).

**DEF-002** — `benchmarks/def002_convergence/def002_temporal_convergence_results_2026-11-30.json`: `numerical_acceptance_passed = "YES - second-order temporal convergence demonstrated"`; 1D/2D/3D CPU convergence ratio 4.01 (in [3,6]); implementation corrected and a bug fixed during acceptance. This is the only DEF-002 numerical artifact on disk — there is no separate DEF-002 report .md.

**Manifest integrity** — `benchmarks/manifest_integrity_audit_report_2026-11-26.md` and `..._v8_addendum_2026-11-25.json` cover **benchmark** manifests, not 3D asset manifests. `benchmarks/reconciliation_audit_report_2026-11-26.md` + `.provenance.json` also exist.

**3D assets** — `quantum_3d_assets/manifest.json` (3 artifacts: level 0.5/0.15/0.03; each has PLY sha256 + `readback_matches=True`; OBJ sha256 present but `readback_matches=None`). `quantum_3d_asset_suite/` has A_vortex_line (22 files), B_bec_ground_state (10), C_gpu_parity (6). Standalone PNGs: `A-Vortex-line.png`, `B—BEC_ground_state.png`, `C—GPU_parity.png`. `phase39_vortex_line_report.md` establishes A_vortex_line geometry bit-identical, renderer divergent, visual quality improved relative to historical reference.

**CPU/GPU parity** — evidence exists as `C—GPU_parity.png`, `quantum_3d_asset_suite/C_gpu_parity/*` (PLY/OBJ for rho 0.03/0.15/0.5), `evidence/probe_11_cpu_gpu.txt`, `probes/probe_11_cpu_gpu.py`, `validation_artifacts/domain11_cpu_gpu.png`, `validation_artifacts_ext/domain18_cpu_gpu_precision.png`. There is **no** consolidated CPU/GPU parity report .md.

**December 9 deliverables** (untracked, additive): `gpu_execution_path_trace_2026-12-09.md` (20,659 B, 9 sections + governance appendix), `recovered_producer_reproduction_report.md` (8,433 B), `reproduction_amendment_addendum.md` (4,033 B). Repo HEAD `06a4cac1ddfc`, 946 tracked files, pre-existing `DU LICENSE`, plus these three untracked files.

---

## 2. Corrections to the source reconstruction (named artifacts that do NOT exist)

The pasted reconstruction named the following. None exist at these paths in this workspace. They are recorded here so they are not mistaken for deliverables or re-created by assumption.

| Reconstruction name | Exists? | What actually exists instead |
|---|---|---|
| `environment_fingerprint_v1.json` | NO | `environment_fingerprint.json` (no _v1) |
| `environment_qualification_baseline_v2.json` / `_v2.1` | NO | `phase35_environment_report_v2..v6.json` |
| `Environment_qualification_contract_v2.md` / `_v2.1` | NO | `environment_contract.md`/`.json` (Phase 3.5.2) |
| `DEF002_numerical_acceptance_report.md` | NO | `benchmarks/def002/def002_temporal_convergence_results_2026-11-30.json` |
| `CPU_GPU_parity_report.md` | NO | `C—GPU_parity.png`, `quantum_3d_asset_suite/C_gpu_parity/`, `evidence/probe_11_cpu_gpu.txt` |
| `scientific_qualification_inventory.md` | NO | — (no equivalent found) |
| `scientific_software_comparison.md` | NO | — (no equivalent found) |
| `qualification_gap_matrix.json` | NO | — (no equivalent found) |
| `recommended_verification_suite.md` | NO | — (no equivalent found) |
| `manifest_reconciliation_report.json`/`.md` | NO (for 3D assets) | `benchmarks/manifest_integrity_audit_report_2026-11-26.md` covers **benchmark** manifests only |
| `qc_manifest_candidate_corrected.json` | NO | `quantum_3d_assets/manifest.json` |
| `combined_asset_integrity_report.json` | NO | — (no equivalent found) |
| `mesh_topology_validation_report.json`/`.md` | NO | — (no topology/non-manifold validation anywhere on disk) |

Also absent: any stage-2 structural/fragmentation validation record for the A_vortex_line meshes (no "connected component", "multi-component mesh", or "k040/k010 fragmentation" report). The k040/k010 PLY files exist, but the fragmentation finding is not documented in a report on disk.

---

## 3. Task register

Legend for "Current verified status": grounded in the disk evidence listed in §1. "Not verified" means no on-disk artifact establishes it; it is not a claim that the work was not done historically.

### Environment qualification (8)

| ID | Name | Historical status | Current verified status | Acceptance criteria | Outstanding evidence |
|----|------|------------------|------------------------|--------------------|----------------------|
| ENV-001 | Inventory host/interpreter/venvs/deps | Historical; reconcile | PARTIAL — `environment_contract.md`, `environment_fingerprint.json`, `environment_dependency_inventory.json`, `environment_qualification_matrix_2026-11-29.md` exist | Inventory matches actual on-disk probes | Reconcile Python 3.14.9 fingerprint vs 3.11.9 venvs (drift explicitly flagged); venvs still marked "AWAITING QUALIFICATION" |
| ENV-002 | Reconcile env records vs dependency origins | Pending | PARTIAL — `environment_contract.json`/`.md`, `environment_dependency_inventory.json` | Records match dependency origins | No per-dependency origin reconciliation artifact found |
| ENV-003 | Trace Pillow import provenance/contamination | Pending | PARTIAL — matrix flags transient PATH/PYTHONPATH contamination affecting PIL | Provenance traced; contamination isolated | No dedicated Pillow provenance artifact found |
| ENV-004 | Qualify CUDA/driver/NVRTC/kernel separately | Pending qualification | PARTIAL — matrix has CUDA/driver/VRAM/runtime rows and a verdict that CUDA_PATH warning is cosmetic | Separate qualification of runtime/driver/NVRTC/kernel | NVRTC/kernel-level qualification not separately evidenced; matrix verdict says do not claim GPU missing |
| ENV-005 | Verify CPU backend independently | Historical; reconcile | NOT_VERIFIED — no CPU-backend verification artifact found | Independent CPU execution evidence | No artifact found |
| ENV-006 | Verify GPU backend using actual operations + device evidence | Not established | PARTIAL — `C—GPU_parity.png`, `quantum_3d_asset_suite/C_gpu_parity/`, `evidence/probe_11_cpu_gpu.txt`; Dec 9 trace classifies GPU verified = NOT ESTABLISHED | Actual operations + device evidence | No independent device attestation (UUID/readback/sync); see `gpu_execution_path_trace_2026-12-09.md` §9 |
| ENV-007 | Compare venvs and dependency parity | Pending | PARTIAL — `environment_contract.json`/`.md`, matrix | Parity established | No explicit parity-diff artifact found |
| ENV-008 | Produce qualification baseline v2.1 without overwriting v1 | Pending | NOT_VERIFIED — no baseline v2/v2.1 artifact exists (`phase35_environment_report_v2..v6.json` are not a baseline) | New versioned baseline, v1 preserved | No baseline artifact; v1 baseline identity itself unclear |

### Numerical qualification (7)

| ID | Name | Historical status | Current verified status | Acceptance criteria | Outstanding evidence |
|----|------|------------------|------------------------|--------------------|----------------------|
| NUM-001 | Investigate DEF-002 CPU/GPU convergence | Pending | PARTIAL — `benchmarks/def002/..._2026-11-30.json` shows CPU O(dt^2) ratio 4.01 PASS; implementation corrected during acceptance | CPU/GPU convergence established | The JSON evidences CPU convergence and implementation correction; no separate CPU/GPU convergence comparison artifact found |
| NUM-002 | Establish CPU/GPU numerical parity across equivalent configs | Pending | PARTIAL — `C—GPU_parity.png`, `quantum_3d_asset_suite/C_gpu_parity/` PLY/OBJ, `evidence/probe_11_cpu_gpu.txt` | Equivalent-config parity established | No consolidated parity report; parity not quantified in a single artifact |
| NUM-003 | Grid-refinement / GCI evidence | Pending | NOT_VERIFIED — no GCI artifact found | GCI established | No artifact found |
| NUM-004 | Physical validity / uncertainty bounds | Pending | NOT_VERIFIED (for a dedicated artifact) — `cpd_physics_validation_matrix.md`, `cpd_independent_physics_validation.md` exist under benchmarks/ | Validity + uncertainty bounds established | Dedicated top-level artifact not found; matrices exist under benchmarks/priority2 |
| NUM-005 | Investigate energy drift / conservation | Pending | NOT_VERIFIED (dedicated artifact) — energy conservation appears in `benchmarks/validation_report.md` and `validation_suite.py` | Drift/conservation characterized | Dedicated drift investigation artifact not found |
| NUM-006 | Verify vortex topology / expected core counts | Pending | PARTIAL — `cpd_vortex_*` scripts, `phase39_vortex_line_report.md` (geometry bit-identical), `A_vortex_line/` | Topology + core counts verified | No dedicated topology/core-count report found; phase39 covers geometry provenance, not topology counts |
| NUM-007 | Independent analytical oracle for extracted numerics | Historical open | NOT_VERIFIED — no oracle artifact found | Independent analytic oracle established | No artifact found |

### Visualization and temporal evidence (6)

| ID | Name | Historical status | Current verified status | Acceptance criteria | Outstanding evidence |
|----|------|------------------|------------------------|--------------------|----------------------|
| VIS-001 | Reconcile temporal checkpoint coverage | Historical open | NOT_VERIFIED (dedicated artifact) — `temporal_simulation_evidence_pipeline.py` corrected T=1.0→1.5; 30 checkpoints / 31 states / sequence 0..28,30 | Checkpoint coverage reconciled | No reconciliation artifact found on disk |
| VIS-002 | Investigate missing checkpoint index 29 | Historical open | NOT_VERIFIED — no index-29 artifact found | Index 29 gap explained | No artifact found |
| VIS-003 | Resolve pix2text_extraction_report.json page error | Historical open | NOT_VERIFIED — no such artifact found | Page error resolved | No artifact found |
| VIS-004 | Verify raw-array → metric → image lineage | Pending | PARTIAL — `phase37_g2_acceptance_report.md`, `phase37_numerical_transformation_lineage/` (in evidence/) | Lineage verified | Need confirm lineage JSON coverage; phase37 G2 report exists |
| VIS-005 | Verify GIFs assemble from exact PNG checkpoints | Pending | PARTIAL — `phase39_vortex_line_report.md` (frames/GIFs divergent, meshes bit-identical) | GIF↔PNG correspondence verified | Correspondence not asserted as verified; phase39 says renderer divergent |
| VIS-006 | Preserve actual 3D volume data, not merely projections | Required | PARTIAL — `quantum_3d_asset_suite/` has PLY/OBJ meshes (not just projections); `quantum_3d_assets/manifest.json` has sha256 + PLY readback | Volume data preserved (not projections) | OBJ readback not verified (`readback_matches=None`) |

### 3D asset qualification (5)

| ID | Name | Historical status | Current verified status | Acceptance criteria | Outstanding evidence |
|----|------|------------------|------------------------|--------------------|----------------------|
| AST-001 | Investigate missing A_vortex_line OBJ files | Pending | PARTIAL — `quantum_3d_asset_suite/A_vortex_line/` has 22 files incl. PLY; `quantum_3d_assets/` has OBJ for 3 levels; `phase39_vortex_line_report.md` | Missing OBJs accounted for | No explicit missing-OBJ investigation artifact found |
| AST-002 | Investigate k040/k010 mesh fragmentation | Pending | NOT_VERIFIED (dedicated record) — k040/k010 PLY files exist; no fragmentation/connected-component report found | Fragmentation characterized | No report on disk (see §2) |
| AST-003 | Add non-manifold topology detection to validation suite | Pending | NOT_VERIFIED — no topology/non-manifold validation anywhere on disk | Non-manifold detection present/absent with evidence | No artifact found; genuinely outstanding |
| AST-004 | Verify OBJ color and phase mapping | Pending | NOT_VERIFIED — no OBJ color/phase mapping artifact found | Color/phase mapping verified | No artifact found |
| AST-005 | Reconcile asset manifests with actual file hashes/sizes | Pending | PARTIAL — `quantum_3d_assets/manifest.json` has sha256 + PLY readback; but `benchmarks/manifest_integrity_audit_report_2026-11-26.md` covers benchmark manifests only | Manifest↔file hash/size reconciliation | 3D asset manifest↔disk reconciliation not found; OBJ readback absent |

### Governance and reproducibility (6)

| ID | Name | Historical status | Current verified status | Acceptance criteria | Outstanding evidence |
|----|------|------------------|------------------------|--------------------|----------------------|
| GOV-001 | Preserve historical environment fingerprints/dependency inventories | Required | PARTIAL — `environment_fingerprint.json`, `environment_dependency_inventory.json`, `phase35_environment_report_v2..v6.json` exist | v1 preserved, not overwritten | No explicit v1-preservation record; fingerprint drift (3.14.9 vs 3.11.9) documented |
| GOV-002 | Record source commit, dirty state, working directory | Required | PARTIAL — `cpd_domain_execution_manifest.json` has environment/head; Dec 9 reports record HEAD `06a4cac1ddfc`, 946 tracked, `DU LICENSE`, untracked Dec 9 files | Commit/dirty/cwd recorded per artifact | Per-artifact provenance not uniform |
| GOV-003 | Record interpreter and dependency origins | Required | PARTIAL — `environment_contract.json`/`.md` records interpreters/base prefixes | Origins recorded | Per-execution origins not uniform |
| GOV-004 | Record input and solver-configuration hashes | Required | PARTIAL — `quantum_3d_assets/manifest.json` records config; `cpd_provenance_audit_corrected_2026-11-27.json` exists | Hashes recorded per run | Not uniform across all runs |
| GOV-005 | Preserve failed and partial experiment records | Required | PARTIAL — defect register preserves 13 OPEN; `cpd_mock_fixture_forensics.md`, `cpd_artifact_classification_forensics.md` exist | Failures/partials preserved | Preserved in registers; not a single index |
| GOV-006 | Verify acceptance criteria before changing any gate classification | Required | PARTIAL — `cpd_remediation_plan.md` is authorization-gated; `cpd_evidence_classification_corrected.md` exists | No gate changed without evidence | Ongoing discipline; depends on reviewer dispositions |

---

## 4. Cross-cutting observations

1. **The reconstruction overstates the archive.** At least 13 named artifacts do not exist. Any downstream plan that assumes them will fail on first use. §2 is the correction to apply before acting.

2. **Status drift in the environment matrix.** The matrix documents real probes but lists both venvs as "AWAITING QUALIFICATION" while also issuing verdicts ("CUDA_PATH warning is cosmetic", "do NOT claim GPU capability is missing"). The qualification state is internally inconsistent; ENV-001/ENV-004/ENV-008 depend on resolving it.

3. **GPU verification remains NOT ESTABLISHED.** Dec 9 trace: requested=yes, initialized=partial, executed=partial (self-reported `backend=="cupy"`), synchronized=implicit only, **verified=not established**, numerically validated=partial. ENV-006 inherits this.

4. **3D manifest is partial.** PLY sha256 + readback verified for 3 levels; OBJ sha256 present but `readback_matches=None`; no manifest↔disk reconciliation report; no topology/non-manifold validation. AST-002/003/004/005 and VIS-006 inherit these gaps.

5. **DEF-002 numerical acceptance is recorded** (JSON, ratio 4.01, implementation corrected during acceptance), but there is no separate report .md and no dedicated CPU/GPU convergence comparison artifact. NUM-001/NUM-002 are partial at best.

6. **No stage-2 structural/fragmentation record** exists for the A_vortex_line meshes despite k040/k010 PLY files being present. AST-002 is not verified.

---

## 5. What this register does NOT do

- It does not execute remediation, change gates, modify production, commit/push, or regenerate/overwrite any historical artifact.
- It does not promote any classification. Items marked NOT_VERIFIED are not evidence of historical absence of work — only of no on-disk artifact establishing current status.
- It does not treat the pasted reconstruction's filenames as deliverables.

## 6. Provenance

- Workspace: `C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20`
- Audit lab HEAD `06a4cac1ddfc`, 946 tracked files, pre-existing `DU LICENSE`; three untracked additive Dec 9 reports listed in §1.
- Production repo (read-only, not modified): `C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main`.
- Evidence sources: the on-disk artifacts named in §1/§2, plus `gpu_execution_path_trace_2026-12-09.md`.
- This register is additive and versioned; future discoveries extend it without altering this record.
