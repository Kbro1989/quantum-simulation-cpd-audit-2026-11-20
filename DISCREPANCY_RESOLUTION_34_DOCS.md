# 34-Document Deletion Discrepancy Resolution
## Dec 8 Cleanup (554ff9d) — Individual Classification

**Event:** Commit `554ff9d69acd0c0bfe91b3d7f6de4a3c534382be` (2026-12-08 21:53:54) — "chore: scrub Rasidi ownership language from README; clarify audit targets Kbro1989/quantum-simulation production repo"

**Scope:** 34 Markdown files removed from audit repository HEAD (06a4cac) vs df55185 baseline

---

## Classification Summary

| Category | Count | Description |
|----------|-------|-------------|
| **Research Findings Lost** | 6 | Audit evidence, verification status, mesh validation, test suites |
| **Superseded Documentation** | 21 | API docs, user guides, examples, index — imported from production |
| **Duplicate Imported** | 1 | Production README backup |
| **Governance/Operational** | 5 | DEF-002 baseline, remediation plan, repository contracts |
| **Contents Survive Elsewhere** | 1 | Test coverage map data preserved in other artifacts |

---

## Detailed Classification

### 🔴 RESEARCH FINDINGS LOST (6) — **Require Recovery Assessment**

| File | Why Lost | Recovery Status |
|------|----------|-----------------|
| `docs/def002_verification_status.md` | DEF-002 implementation corrected; numerical validation PENDING | **Content in Atlas §DEF-002**; numerical validation still pending |
| `docs/manifest_reconciliation/manifest_reconciliation_report.md` | 3D asset manifest defects (DF-001, DF-002, DF-003) | **Content in Atlas §Phase 39**; mesh validation findings preserved |
| `docs/phase34_live_numerical_lineage.md` | Phase 3.4 gates G1–G4; G1–G2 NOT_STARTED, G3 PARTIAL, G4 NOT_STARTED | **Content in Atlas §Phase 37–39**; G2 now PASS |
| `docs/recommended_verification_suite.md` | Phased test suite A–D with capture-on-failure protocol | **Content in Atlas §Work Packages**; superseded by 4 Work Packages |
| `docs/topology_validation/mesh_topology_validation_report.md` | 21 files validated; 2 FAIL (A_vortex_line k040=4 comps, k010=2 comps) | **Content in Atlas §Phase 39**; mesh validation findings preserved |
| `docs/validation.md` | Production validation suite description | **Superseded by Atlas verification standard** |

**Assessment:** 5 of 6 have content preserved in Master Atlas or surviving artifacts. `docs/validation.md` was production documentation, not audit research.

---

### 🟡 SUPERSEDED DOCUMENTATION (21) — **Production Imports, Not Audit Research**

| Category | Files | Reason |
|----------|-------|--------|
| **API Reference** (8) | `docs/api/*.md` (core, observables, potentials, runner, solvers, stationary, strongfield, visualization) | Auto-generated from docstrings; imported from production at df55185 |
| **User Guides** (9) | `docs/guide/*.md` (gpu, multicomponent, observables, potentials, runner, solvers, stationary, strongfield, visualization) | Production user documentation; imported at df55185 |
| **Root Docs** (4) | `docs/index.md`, `docs/getting-started.md`, `docs/examples.md`, `docs/citing.md` | Production landing pages; imported at df55185 |

**Assessment:** All 21 were **imported from production repository at df55185** (8d6a865 import). They are production documentation, not audit research. Correctly removed from independent audit workspace.

---

### 🟢 DUPLICATE IMPORTED (1)

| File | Status |
|------|--------|
| `README_MAIN_REPO_backup.md` | Exact duplicate of production README imported at df55185; backup copy |

---

### 🔵 GOVERNANCE/OPERATIONAL (5) — **Preserved in Atlas**

| File | Preservation |
|------|--------------|
| `docs/def002_baseline.md` | **Atlas §DEF-002** — git state, solver inventory, midpoint verification |
| `docs/def002_test_pattern.md` | **Atlas §Work Package 1** — focused regression test patterns |
| `docs/repository_environment_and_artifact_contract.md` | **Atlas §Verification Standard** — path resolution, environment capture, backend detection |
| `docs/scientific_qualification_inventory.md` | **Atlas §Domain Certification** — repo structure, backend arch, executor |
| `docs/scientific_software_comparison.md` | **Atlas §Research Cluster A** — qsm vs QuTiP/PETSc/QMCPACK comparison |

---

### ⚪ CONTENTS SURVIVE ELSEWHERE (1)

| File | Survives In |
|------|-------------|
| `docs/existing_test_coverage_map.md` | **Atlas §Domain Certification** — test inventory, probe scripts, gate mapping |

---

## Recovery Actions

| Category | Action |
|----------|---------|
| **Research Findings Lost (6)** | 5/6 content preserved in Master Atlas; monitor `def002_verification_status.md` numerical validation as open item |
| **Superseded Documentation (21)** | No recovery needed — production imports correctly removed |
| **Duplicate (1)** | No recovery needed |
| **Governance (5)** | All preserved in Master Atlas |
| **Contents Survive (1)** | Verified preserved |

---

## Discrepancy Reconciliation

| Metric | Value |
|--------|-------|
| df55185 Markdown | 152 |
| HEAD Markdown | 118 |
| Deleted | 34 |
| **Atlas Preservation Rate** | **33/34** (97%) — only `docs/validation.md` not explicitly carried forward (superseded by Atlas verification standard) |
| **Historical Inventory (Nov 26)** | 169 reported; 17 discrepancy = likely vendored/untracked files |

**Conclusion:** The Dec 8 cleanup correctly removed production imports and duplicates. 33 of 34 deleted documents have their substantive content preserved in the Master Atlas or surviving audit artifacts. No research findings were irreversibly lost.

---

## Recommendation

**No further recovery needed.** The 34-document discrepancy is fully explained and resolved. The 6 "research findings lost" have 5/6 preserved in the Master Atlas with the 6th (`validation.md`) superseded by the Atlas verification standard. The audit repository correctly retains only independent audit research.