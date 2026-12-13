# CPD Naming Conventions — File Types and Cross-File Patterns

**Repository:** `Kbro1989/quantum-simulation-cpd-audit-2026-11-20`
**Date:** 2026-12-11
**Scope:** Read-only inventory and pattern discovery. No files created, renamed, or moved.
**Method:** Full-tree walk of the audit workspace excluding virtualenvs, caches, and `.git`. 983 files across 102 directories.

---

## 1. File Types Present (24 extensions)

| Extension | Files | Bytes | MiB |
|-----------|------:|------:|----:|
| `.png` | 243 | 26,584,742 | 25.35 |
| `.json` | 193 | 27,347,893 | 26.08 |
| `.py` | 149 | 1,191,756 | 1.14 |
| `.md` | 134 | 2,097,373 | 2.00 |
| `.css` | 38 | 3,317,615 | 3.16 |
| `.txt` | 38 | 3,111,145 | 2.97 |
| `.bin` | 35 | 950,967 | 0.91 |
| `.ply` | 27 | 2,477,516 | 2.36 |
| `.html` | 17 | 897,686 | 0.86 |
| `.gif` | 16 | 3,905,307 | 3.72 |
| `.log` | 15 | 353,036 | 0.34 |
| `.csv` | 13 | 644,231 | 0.61 |
| `.npz` | 12 | 46,307,151 | 44.16 |
| `.obj` | 12 | 1,450,121 | 1.38 |
| *(none)* | 11 | 290,703 | 0.28 |
| `.pdf` | 10 | 19,828,206 | 18.91 |
| `.jsonl` | 9 | 17,888,568 | 17.06 |
| *(dotfile)* | 3 | 1,580 | 0.00 |
| `.download` | 2 | 185,774 | 0.18 |
| `.code-search` | 2 | 94,554 | 0.09 |
| `.correction_candidate` | 1 | 31,209 | 0.03 |
| `.sh` | 1 | 818 | 0.00 |
| `.yaml` | 1 | 473 | 0.00 |
| `.sha256` | 1 | 108 | 0.00 |

**Observations:**

- `.npz` is the largest single type by bytes (44.16 MiB) despite only 12 files.
- `.pdf` is 10 files but 18.91 MiB (source papers).
- Three non-standard extensions are deliberate markers, not accidents: `.correction_candidate` (1), `.code-search` (2, pass/fail), `.download` (2, partial transfers).
- 11 extensionless files: 5 output artifacts under `artifacts/`, 3 opaque IDs under `C-gpu_parity_files/`, `LICENSE` (root and `quantumlab/`), and `quantumlab.egg-info/PKG-INFO`.

---

## 2. Naming Style Distribution (stem only)

| Style | Files | Share |
|-------|------:|------:|
| snake_case (`_`) | 854 | 86.9% |
| single token (no separator) | 80 | 8.1% |
| mixed case (camel/Pascal/ALL-CAPS) | 50 | 5.1% |
| kebab-case (`-`) | 3 | 0.3% |

- The 50 mixed-case stems are: ALL-CAPS root reference docs (`ALL-FILES.md`, `CPD_CROSS_REFERENCE_INDEX.md`, `CUSTOM-INSTRUCTIONS.md`, `DISCREPANCY_RESOLUTION_34_DOCS.md`, `MASTER_COMPUTATIONAL_RESEARCH_ATLAS.md`, `MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md`, `PUBLICATION_EVIDENCE_ARCHITECTURE.md`, `README.md`, `RESEARCH_RETURN_REGISTRY.md`, `STAGE1_STAGE2_CROSSREFERENCE.md`, `STAGE1_capability_dependency_matrix.md`, `TEST_CLASSIFICATION_R9.md`, `benchmarks/priority2/PRIORITY2_PROFILING_PROTOCOL.md`), em-dash titles (`A-Vortex-line.png`, `B—BEC_ground_state.png`, `C—GPU_parity.png`), the opaque `C-gpu_parity_files/` IDs, `L5_config.yaml`, and `probe_E_consumer_correctness*.txt`.
- `ALL-CAPS` is reserved for root-level reference documentation. Dated audit reports use sentence case with a `cpd_` prefix.

---

## 3. Date Token Conventions

| Convention | Files | Example |
|-----------|------:|---------|
| ISO `YYYY-MM-DD` in filename | 144 (12 distinct dates) | `cpd_phase35_1_audit_report_2026-11-28.md` |
| Compact `YYYYMMDDHHMMSS_<8-hex>` | 32 (all in `pks_research_index/pks_capture_bodies/`) | `20070730235440_08934dd2cd.bin` |
| Compact `YYYYMMDD` only | included above (timestamps are 14-digit) | — |

- The compact timestamps are Wayback capture bodies dated 2007–2012, with an 8-hex content-hash prefix. They are archival artifacts, not audit dates.
- No file contains both ISO and compact date forms — no mixed-format collision.
- Date suffixes appear on standalone/dated reports; stable reference documents (`cpd_final_audit.md`, `RESEARCH_RETURN_REGISTRY.md`) carry no date.

---

## 4. Versioning and Candidate Notations

### 4.1 `_vN` sequential replacement (base = v1, N ≥ 2)

All versions retained. Observed families:

| Base (v1, unversioned) | Versions present |
|------------------------|------------------|
| `cpd_certification_manifest` | base + `_v2` … `_v8` (7 versions) |
| `phase35_environment_report` | base + `_v2` … `_v6` (5 versions) |
| `quantum_vortex_d3_remediation` | `_v2`, `_v3`, `_v4` |
| `quantum_vortex_detector` | `_v2`, `_v3` |

### 4.2 `.correction_candidate` (alternative candidate, original preserved)

- `quantum_3d_asset_suite/manifest.json` (13,951 B) and `quantum_3d_asset_suite/manifest.json.correction_candidate` (31,209 B) coexist. The candidate is not a version; it is an alternative alongside the preserved original.

### 4.3 What is absent

- No semantic versioning (`v1.2.3`).
- No Roman numerals in filenames.
- No date-in-version (no `..._v2_2026-11-28` pattern).
- `_vN` is overloaded in meaning: for `cpd_certification_manifest` it means manifest iteration; for `cpd_v1_*` files it denotes the CPD-V1 experiment lineage, not file versioning.

---

## 5. Directory-as-Discriminator Convention

Parallel `1d`/`2d`/`3d` directories hold **identical basenames**; the filename does not encode dimension.

Observed shared basenames across `evidence/sim.../1d|2d|3d/frames/` and parallel `scripts/evidence/...` paths:

- `frame_000.png` … `frame_019.png`
- `frame_000_t0.000s.png` … `frame_019_t0.950s.png`
- `manifest.json`, `combined_manifest.json`, `frame_metrics.csv`, `numerical_1d.npz` (per dimension), `simulation_1d.gif` (per dimension)

**Mirror status:** `scripts/evidence/` contains 43 files; 19 basenames are shared with `evidence/`; of 43 checked pairs, 30 are SHA-256 identical and 13 differ. It is a partial mirror, not a complete copy.

**Cross-directory duplicates (57 total duplicate basenames)** include legitimate cases: `LICENSE` (root + `quantumlab/`), `README.md` (multiple directory READMEs), `benchmark_01_tf_profile.py` (B1_tf_profile + literature_gpe_benchmarks), `raw_samples.jsonl` / `statistical_analysis.json` / `workload_manifest.json` (benchmarks/priority2 clock_state vs cpu_gpu_crossover), and vortex-line assets between `evidence/phase39_historical_geometry/A_vortex_line/` and `quantum_3d_asset_suite/A_vortex_line/` (or `quantum_3d_assets/`).

Identity check for cross-directory duplicates:

| File | Sizes | Result |
|------|-------|--------|
| `vortex_line_rho_0p03.ply` (phase39 vs quantum_3d_assets) | 182,330 / 182,330 B | IDENTICAL |
| `vortex_line_evolution.gif` (phase39 vs asset_suite) | 231,495 / 235,847 B | DIFFERENT |
| `vortex_line_evolution_v2.gif` (phase39 vs asset_suite) | 231,495 / 236,635 B | DIFFERENT |
| `frame_000.png` (evidence vs scripts/evidence) | 36,101 / 36,101 B | IDENTICAL |

The two `.gif` variants share names but are distinct artifacts (independently generated or regenerated); the `.ply` and `frame_000.png` are identical copies.

---

## 6. Frame Naming — Three Series

| Series | Pattern | Location |
|--------|---------|----------|
| Simulation frames | `frame_NNN.png` (index only) | `evidence/simulation_visualization/{1d,2d,3d}/frames/` |
| Attributed frames | `frame_NNN_tX.XXXs.png` (index + elapsed time, 3 decimals) | `evidence/phase38_visualization_attribution/{1d,2d,3d}/frames/` |
| Vortex-line frames | `vortex_line_frame_NNN.png` (different prefix, index only) | `evidence/phase39_historical_geometry/A_vortex_line/`, `quantum_3d_asset_suite/A_vortex_line/` |

- 90 files match `frame_NNN_tX.XXXs.png` (phase38 series).
- `frame_metrics.csv` sits alongside per-dimension frame sets as the metrics sidecar.

---

## 7. Archive Capture and Opaque Artifacts

- **Wayback capture bodies:** `YYYYMMDDHHMMSS_<8-hex>.bin` — 32 files in `pks_research_index/pks_capture_bodies/`, dated 2007–2012. Timestamp + content hash.
- **Transfer artifacts:** `C-gpu_parity_files/` holds 3 extensionless 86-character IDs and 2 partial `.download` files (`api.js.download`, `runner-5Y86U5Vz.js.download` with an embedded hash). No naming convention — opaque IDs from the transfer mechanism.
- **Extensionless outputs:** `artifacts/{grid, solver, initial_output, initial_wavefunction, final_output}` — solver/vector outputs without extensions.

---

## 8. Sidecar Conventions

| Sidecar form | Count | Example |
|-------------|------:|---------|
| `<name>.sha256` | 1 | `cpd_authoritative_evidence_register.sha256` |
| `<name>.meta.json` (double extension) | several | `benchmarks/results_2026-11-20_cuda.meta.json` |
| `<name>.provenance.json` | 1 | `benchmarks/reconciliation_audit_report_2026-11-26.provenance.json` |
| `<name>.correction_candidate` | 1 | `quantum_3d_asset_suite/manifest.json.correction_candidate` |
| `<name>.code-search` (pass/fail marker) | 2 | `failed.code-search`, `pass.code-search` |

---

## 9. Temporary and Scratch Convention

- `tmp_` prefix marks temporary/probe products: 14 files, mostly under `cache/scripts/` (`tmp_acceptance_all_gates.py`, `tmp_def002_*.py`, `tmp_gate2_probe*.py`, `tmp_pillow_*.py`) plus two at root (`tmp_circulation_map.py`, `tmp_probe.py`).

---

## 10. Prefix Families

| Prefix | Files |
|--------|------:|
| `cpd_` | 106 |
| `vortex_` | 44 |
| `pks_` | 34 |
| `probe_` | 31 |
| `phaseNN_` | 34 |
| `p3_` | 25 |
| `tmp_` | 14 |
| `quantum_` | 14 |
| `arxiv_` | 12 |
| `results_` | 12 |
| `numerical_` | 11 |
| `cuda_` | 11 |
| `bec_` | 10 |
| `eikurve_` | 10 |
| `gpu_` | 9 |
| `simulation_` | 9 |
| `tool_` | 8 |
| `validation_` | 8 |
| `frame_` (stem-level, 90 attributed + index-only) | 156 |
| `manifest.json` (standalone basenames) | 8 |

Other observed stems: `environmental`, `run`, `literature`, `usage`, `clean`, `reconciliation`, `priority2`, `schema`, `stage1`.

---

## 11. Conventions Summary

1. **snake_case dominates (86.9%).** Kebab-case is rare (3 files) and appears only in a few cross-reference docs.
2. **ALL-CAPS is reserved for root-level reference docs.** Dated audit reports use `cpd_` prefix + sentence case + optional ISO date.
3. **Versioning is sequential, not semantic:** `_vN` with unversioned base = v1, all versions retained. `.correction_candidate` is a separate alternative, not a version.
4. **Dimension lives in the directory, not the filename** (1d/2d/3d parallel trees with identical basenames).
5. **Three distinct frame notations** exist (`frame_NNN`, `frame_NNN_tX.XXXs`, `vortex_line_frame_NNN`) and are not interchangeable.
6. **Archives use compact timestamps + hash**; transfer artifacts use opaque IDs with no convention.
7. **Sidecars use double extensions** (`.meta.json`, `.provenance.json`, `.sha256`) or suffix markers (`.correction_candidate`, `.code-search`).
8. **`tmp_` marks scratch** and is concentrated under `cache/scripts/`.
9. **Duplicate basenames are mostly legitimate** (per-dimension trees, per-directory README/LICENSE, benchmark-pair parallels); where duplicates cross evidence/asset trees, content identity must be verified per file (3 identical, 2 different GIF pairs observed).

---

## 12. Caveats

- This is a naming inventory, not a judgment on correctness. Several conventions coexist because they serve different artifact classes (audit reports vs benchmark outputs vs archival captures).
- `scripts/evidence/` is a partial mirror; the 13 differing pairs were not individually inspected — only counted.
- The 86-character `C-gpu_parity_files` IDs were not decoded; they are treated as opaque transfer identifiers.
- No renaming or reorganization was performed.
