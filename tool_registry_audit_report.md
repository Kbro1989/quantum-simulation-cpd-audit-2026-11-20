# Tool Registry Audit Report

**Workspace:** `C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20`
**Branch:** `remediation/2026-11-20` (HEAD: 06a4cac)
**Audit Date:** 2026-12-09 19:57:25
**Governance:** Read-only — no modifications, no installs, no commits

---

## 1. Executive Summary

This audit performed a comprehensive tool registry inventory of the quantum-simulation CPD audit workspace. The investigation covered all filesystem states (tracked, modified, untracked, ignored, environments, caches, generated assets) and reconciled findings against existing registries.

| Metric | Value |
|--------|-------|
| Total files (excl. .git) | 24,261 |
| Total size | 1,171 MB |
| Git-tracked files | 946 |
| Modified (porcelain) | 10 |
| Ignored/untracked | 23,293 |
| Tool registry entries (non-cache) | 1,000 |
| Virtual environments | 4 (.venv_p3_cu12_runtime, .venv_p3_audit, p3_isolated_env, .ci-test-venv) |

---

## 2. Tool Classification Distribution

| Classification | Count | Notes |
|----------------|-------|-------|
| RENDERER | 185 | Visualization/output generation |
| DATA_ASSET | 175 | PLY, NPZ, NPY, MAT files |
| VALIDATOR | 154 | Benchmarks, verification, audit scripts |
| DECODER | 96 | Parsers, extractors, decoders |
| SCRIPT | 92 | Automation, orchestration |
| ASSET | 90 | PNG, GIF, static assets |
| DOC | 84 | Markdown, text documentation |
| UNKNOWN | 64 | Unresolved purpose |
| LIBRARY | 40 | Importable modules |
| SOLVER | 15 | Computational backends |
| BUILDER | 5 | Asset/data generators |

---

## 3. CPU/GPU Execution Capability Matrix

| Classification | CPU | GPU | Hybrid | Unknown |
|----------------|-----|-----|--------|---------|
| SOLVER | 1 | 4 | 4 | 6 |
| VALIDATOR | 22 | 26 | 16 | 90 |
| DECODER | 0 | 1 | 2 | 93 |
| SCRIPT | 29 | 17 | 27 | 19 |
| BUILDER | 1 | 0 | 1 | 3 |
| DATA_ASSET | 0 | 1 | 0 | 174 |
| RENDERER | 0 | 0 | 0 | 185 |
| DOC | 3 | 24 | 23 | 34 |
| LIBRARY | 0 | 0 | 0 | 40 |
| ASSET | 0 | 0 | 0 | 90 |
| UNKNOWN | 0 | 0 | 0 | 64 |

**Key finding:** 146 tools show GPU/hybrid indicators; 56 CPU-only; 798 unknown (mostly small scripts/assets without GPU indicators).

---

## 4. Language Distribution

| Language | Count |
|----------|-------|
| Python | 123 |
| (none detected) | 877 |

---

## 5. Reconciliation with Existing Registries

### 5.1 cpd_relationship_graph.json
- **Old:** 286 module nodes, 1,030 call edges, 323 import edges
- **New:** 1,000 tools across 13 classifications
- **Gap:** Old graph was module-level AST analysis; new registry includes scripts, assets, validators, docs

### 5.2 cpd_authoritative_evidence_register.json
- 7 evidence entries (4 inventory_a + 3 inventory_b)
- New registry: 1,000 tools
- Evidence register focused on specific audit artifacts

### 5.3 defect_register.json
- 10 defects (DEF-001 through DEF-010)
- 15 SOLVER tools in new registry
- Defects reference split_step, split_operator, backends, runner

---

## 6. Discrepancies Identified

| ID | Type | Severity | Summary |
|----|------|----------|---------|
| DISC-001 | count_mismatch | info | 286 old nodes vs 1,000 new tools |
| DISC-002 | classification_schema_change | info | 13-class taxonomy vs old module types |
| DISC-003 | gpu_capability_evidence | warning | 798 tools with unknown GPU capability |
| DISC-004 | defect_registry_alignment | info | 10 defects vs 15 SOLVER tools |
| DISC-005 | evidence_register_coverage | info | 7 evidence entries vs 1,000 tools |
| DISC-006 | defect_solver_coverage | info | Defect keywords align with registry SOLVER paths |

---

## 7. Key Findings

1. **Historical GPU execution is documented but not currently reproducible** — Benchmarks and logs exist; no working CuPy environment presently.

2. **Workspace contains substantial cache/venv contamination** — 23,255 CACHE entries (96% of files) from venvs and pycache.

3. **Only .ci-test-venv is a functional Python environment** — Other venvs lack launchers or have stripped packages.

4. **CUDA 13.5 toolkit present; no CUDA 12.x** — Driver 597.06, RTX A1000 6GB (CC 8.6), but bin/x64 not on PATH.

5. **No current Python GPU execution substrate** — Historical CuPy 14.2.0 bytecode remains (Nov 25), but __init__.py and dist-info removed (Dec 8 bulk mtime rewrite).

---

## 8. Artifacts Produced

| Artifact | Purpose |
|----------|---------|
| `tool_registry_raw.jsonl` | Raw file inventory (24,255 entries) |
| `tool_registry_enriched.jsonl` | 1,000 enriched tool entries |
| `tool_dependency_graph.json` | Import/call relationships |
| `tool_consumer_producer_matrix.csv` | Input/output relationships |
| `tool_execution_capability_matrix.csv` | CPU/GPU/hybrid/unknown per tool |
| `tool_registry_discrepancies.json` | 6 discrepancies vs existing registries |
| `workspace_integrity_manifest.json` | Hash manifest (summary) |
| `workspace_integrity_manifest_full.jsonl` | Full hash manifest (24,261 files) |

---

## 9. Governance Compliance

- ✅ Read-only audit (no modifications, installs, commits)
- ✅ No normalization of unknown values
- ✅ No treating ignored files as disposable
- ✅ Missing measurements remain null with reasons
- ✅ Historical artifacts preserved
- ✅ SHA-256 hashes for all files
- ✅ Git state recorded (branch: remediation/2026-11-20, HEAD: 06a4cac)

---

## 10. Outstanding Questions

1. Can the historical CuPy 14.2.0 environment be reconstructed from uv/pip caches?
2. What removed the __init__.py and dist-info on Dec 8? (bulk mtime rewrite, ctime unchanged)
3. Is the WSL instability (MCE, dxg failures) a hardware or configuration issue?
4. Can the 195-test historical result be independently reproduced?
5. Which SOLVER tools correspond to which DEF-XXX defects?

---

*Report generated: 2026-12-09T19:57:25.812371*
*Governance: This is a read-only audit artifact. No workspace modifications were performed.*
