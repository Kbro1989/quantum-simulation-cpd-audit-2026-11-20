# Phantom Artifact Warning Index

**Companion to:** `task_register_2026-12-09.md` (32 rows) — this index is a separate, additive artifact and does not modify the register.

**Discovery date:** 2026-12-09
**Workspace:** `C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20`
**Originating source:** reconstruction paste
`AppData/Local/hermes/composer-pastes/pasted_content_2026-12-09_19-21-51-376_722c94.txt`
SHA-256 `4f3d31e3b5efb5115db0fbba7f5008cac6dd72eb4d6ed50a5bca8876f7e0426b` (16,399 bytes)
**Register SHA-256:** `86f491d487cbce98718e0295144b37b7ad28d49ac09d81a82eddea86b8752ff3` (19,837 bytes, untracked in git)

---

## 1. Purpose

This index exists because the reconstruction asserted non-existence for a set of artifact paths. Asserting non-existence is a historical claim, and a historical claim needs its own evidence standard. Without one, a proposed filename becomes an apparently established "not found" — and later work builds on the absence.

Every entry below records: a stable identifier, the exact path as written, SHA-256 where established, discovery date, and the originating source.

**This index does not remediate anything.** It records classification and provenance only.

---

## 2. Classification

| Classification | Meaning |
| ------------------------- | ------------------------------------------------------ |
| `CONFIRMED_PRESENT` | Exact artifact found on disk |
| `RENAMED_OR_EQUIVALENT` | Related artifact exists under another name |
| `NOT_FOUND` | Exact artifact not found in searched scope |
| `PROPOSED_ONLY` | Mentioned as a recommendation, never established |
| `HISTORICALLY_UNVERIFIED` | May have existed, but provenance is unavailable |
| `SCOPE_MISMATCH` | Similar filename exists but covers a different domain |
| `SUPERSEDED` | Replaced by a newer artifact with traceable provenance |

**One proposed addition:** `DELETED_RECOVERABLE` — the artifact existed, was removed by a named commit, and its content is recoverable with a recorded SHA-256.

This row is added because the seven above have no accurate label for that state. `SUPERSEDED` requires a *successor* artifact; these were removed by a cleanup commit with no replacement. Forcing them into `SUPERSEDED` would assert a replacement that did not occur, and forcing them into `NOT_FOUND` would assert non-existence — the exact failure this index exists to prevent.

`HISTORICALLY_UNVERIFIED` is not used in this index: every name either has a trace or does not, and "no trace found" is recorded as `NOT_FOUND` or `PROPOSED_ONLY` with the search scope stated, rather than upgraded to "may have existed."

---

## 3. Three rules

1. Never create an artifact merely to satisfy a reference in a reconstruction.
2. Never equate `NOT_FOUND` with `NEVER_EXISTED`.
3. Never equate a similarly named artifact with equivalent evidence.

Rule 3 is the operative one here. Several current files are similarly named to reconstruction names but establish different things. They are listed in §7 explicitly as **not satisfying any reconstruction name**.

---

## 4. Stable identifier and required fields

Format: `PA-<CLASS>-<nnn>`, where `<CLASS>` is a short classification token.

Each entry carries:

- **ID** — stable, never reused, never renumbered
- **Reconstruction name** — the path exactly as the reconstruction wrote it
- **Classification**
- **Exact path** — absolute, and the repo-relative path where it differs
- **SHA-256** — or `none established`
- **Bytes** — or `n/a`
- **Discovery date** — 2026-12-09 for all entries in this index
- **Originating source** — the reconstruction paste, or a later commit for recovered artifacts
- **Notes** — what the record does and does not establish

---

## 5. The chain

```
TASK → EVIDENCE REQUIREMENT → ARTIFACT → HASH → VERIFICATION → ACCEPTANCE GATE
```

Example for a recovered artifact:

`DEF-002 numerical acceptance` → evidence requirement: convergence result for the legacy 3D solver → `docs/def002_baseline.*` (recovered) → SHA-256 recorded → verification: content read at `124e5e6` → acceptance gate: **not passed by this index**; numerical acceptance is recorded separately in `benchmarks/def002_convergence/def002_temporal_convergence_results_2026-11-30.json` and is a different claim.

This index establishes artifact existence and identity. It does not establish that any acceptance gate passed.

---

## 6. Entries

### 6.1 `DELETED_RECOVERABLE` — existed, removed by `554ff9d`, content recoverable

All 13 entries below were present at commit `124e5e6cda29db5d096d949d009be1861ea6377f` and at the two backup refs `a7c7889ba707cb25e51fba05039f76eb19fabbe0` and `af6b37d0d62184bba020aa291704602199700c68`. SHA-256 is identical across all three refs for every entry. All 13 are absent from the current working tree and from `HEAD` (`06a4cac1ddfc3de0e353601d82eb5486b6899b70`).

Deletion commit: `554ff9d69acd0c0bfe91b3d7f6de4a3c534382be`, 2026-12-08, subject *"chore: scrub Rasidi ownership language from README; clarify audit targets Kbro1989/quantum-simulation production repo"*. This commit is an ancestor of `HEAD` and is reachable from it. The removal was a repo-hygiene cleanup, not evidence destruction.

Recovery command (read-only, no checkout):

```
git show 124e5e6cda29db5d096d949d009be1861ea6377f:<path>
```

| ID | Reconstruction name | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `PA-DEL-001` | `docs/manifest_reconciliation/manifest_reconciliation_report.md` | 2,957 | `3795a61579e2ca1a7b966052330d351a087aa54b2a5a24a21a1b9898a50e1c29` |
| `PA-DEL-002` | `docs/manifest_reconciliation/manifest_reconciliation_report.json` | 5,513 | `0df5dcd4c9805fc6aa76f927c68f20a4bb7aaaf67cde63c021d30431b6c92505` |
| `PA-DEL-003` | `docs/manifest_reconciliation/combined_asset_integrity_report.json` | 5,664 | `f397a96d73ea58c8fbac2e5d2e13fc0a5daf72fe640359a4803383dc24b0be48` |
| `PA-DEL-004` | `docs/manifest_reconciliation/qc_manifest_candidate_corrected.json` | 8,849 | `7ba541eb69f6a57e8d969f9ad28aebc1cdabac33bbc6d1ac26a222231861f91f` |
| `PA-DEL-005` | `docs/topology_validation/mesh_topology_validation_report.md` | 1,795 | `40543a193d2f4e98ec338085198f8ca955e0f9665e16ef7cd715a3400f00eb2b` |
| `PA-DEL-006` | `docs/topology_validation/mesh_topology_validation_report.json` | 2,587 | `215419a0d7f72a009784d9f5dfae70697024de8ebeb7f505e0ec015a1b324730` |
| `PA-DEL-007` | `docs/def002_baseline.md` | 2,735 | `1f948ca6247df085595d751bfc3876eb51eb365328ea30ce2c4290d945a13b89` |
| `PA-DEL-008` | `docs/def002_baseline.json` | 3,200 | `3ae8b8f93335df9f48e7e889bc39a2d84baa96c0921a086f13359cf38dd1fe6c` |
| `PA-DEL-009` | `docs/def002_test_pattern.md` | 4,297 | `3088fbb260aa8a02f4260796c5573293588aa1cef9c69ac7042a7a573a739bc3` |
| `PA-DEL-010` | `docs/def002_verification_status.md` | 4,158 | `ec910edb38522eb42387085296ee878c51c5fdd714cfc2a7d4de7e50e6b51de0` |
| `PA-DEL-011` | `docs/environment_matrix_2026-11-30.json` | 2,730 | `b6c8825f3ff169c111a3bbb1dbc9decb054a34ad2a077654e5f790207976c251` |
| `PA-DEL-012` | `docs/execution_reality_audit_2026-11-30.json` | 4,453 | `5eaa83414feed723a421474f246fca0167f3bbcfedbf7882f59afaa4ed99380a` |
| `PA-DEL-013` | `docs/repository_environment_and_artifact_contract.md` | 10,567 | `09f79a00ac02b45717c862cc1b4c632fb20aa51ffb0a65c9cd95c16c1cd292e7` |

**What these establish:** that these 13 documents were produced and committed, and that their content is recoverable byte-identically. `PA-DEL-005` records a mesh topology validation over 21 files (19 valid, 2 invalid, non-manifold/f winding/self-intersection not tested). `PA-DEL-010` records DEF-002 code correction verified with numerical acceptance *pending*. Neither establishes that a gate passed.

**What these do not establish:** that any of them is current, that they were consulted during the audit, or that they satisfy the register's evidence requirements. They were removed after their period of use.

---

### 6.2 `PROPOSED_ONLY` — path proposed in the reconstruction, never established

These six root-level names were written by the reconstruction but no file exists at any of them. Each has a `docs/` counterpart that does exist and is classified above. The reconstruction drifted the directory.

| ID | Reconstruction name | Note |
| --- | --- | --- |
| `PA-PROP-001` | `qc_manifest_candidate_corrected.json` | Root path never existed; `docs/manifest_reconciliation/qc_manifest_candidate_corrected.json` did (PA-DEL-004) |
| `PA-PROP-002` | `combined_asset_integrity_report.json` | Root path never existed; `docs/manifest_reconciliation/combined_asset_integrity_report.json` did (PA-DEL-003) |
| `PA-PROP-003` | `mesh_topology_validation_report.md` | Root path never existed; `docs/topology_validation/mesh_topology_validation_report.md` did (PA-DEL-005) |
| `PA-PROP-004` | `mesh_topology_validation_report.json` | Root path never existed; `docs/topology_validation/mesh_topology_validation_report.json` did (PA-DEL-006) |
| `PA-PROP-005` | `manifest_reconciliation_report.md` | Root path never existed; `docs/manifest_reconciliation/manifest_reconciliation_report.md` did (PA-DEL-001) |
| `PA-PROP-006` | `manifest_reconciliation_report.json` | Root path never existed; `docs/manifest_reconciliation/manifest_reconciliation_report.json` did (PA-DEL-002) |

These four have no trace at all — not on disk, not in any commit, not in any ref:

| ID | Reconstruction name | Note |
| --- | --- | --- |
| `PA-PROP-007` | `scientific_qualification_inventory.md` | No trace; treated as a proposal never produced, not an established artifact |
| `PA-PROP-008` | `scientific_software_comparison.md` | No trace; same treatment |
| `PA-PROP-009` | `qualification_gap_matrix.json` | No trace; same treatment |
| `PA-PROP-010` | `recommended_verification_suite.md` | No trace; same treatment |

For 007–010, if these were proposed for a different workspace, that provenance is unavailable here. They are not recorded as never having existed anywhere.

---

### 6.3 `SCOPE_MISMATCH` — similar filename, different document or scope

| ID | Reconstruction name | What actually exists | Why not equivalent |
| --- | --- | --- | --- |
| `PA-SCOPE-001` | `Environment_qualification_contract_v2.md` | `environment_contract.md` (8,899 B), `environment_contract.json` (1,470 B), `MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md` (6,354 B) | `environment_contract.md` is the Phase 3.5.2 environment contract; it is not a "qualification contract v2". Different document. |
| `PA-SCOPE-002` | `Environment_qualification_contract_v2.1.md` | Same three files | Same as 001; no v2.1 revision exists |
| `PA-SCOPE-003` | `environment_qualification_baseline_v2.json` | `phase35_environment_report_v2.json` (15,008 B) | That file is an environment report, not a qualification baseline |
| `PA-SCOPE-004` | `environment_qualification_baseline_v2.1.json` | `phase35_environment_report_v6.json` (15,027 B) | Same as 003; v6 is the latest report, not a v2.1 baseline |

`MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md` is a distinct document covering multi-environment execution. It is not a substitute for any of the above.

---

### 6.4 `RENAMED_OR_EQUIVALENT` — the artifact exists, the name did not

| ID | Reconstruction name | What exists | Note |
| --- | --- | --- | --- |
| `PA-RENAME-001` | `environment_fingerprint_v1.json` | `environment_fingerprint.json` | The current file carries no `_v1` suffix. No versioned variant ever existed. Equivalent capability, different name. |

---

### 6.5 `NOT_FOUND` — exact artifact absent from searched scope

Search scope for every entry in this section: working tree, `HEAD` tree, all local branches, all refs including `backup-pre-cleanup-20261209`, `pre-cleanup-20261209`, `backup-pre-rebase-20261208`, and full history (`git log --all -- <path>`). No match.

Per rule 2, `NOT_FOUND` here means **not found in this workspace's tree and history**. It does not assert the artifact never existed anywhere.

| ID | Reconstruction name | Evidence that exists elsewhere (not equivalent) |
| --- | --- | --- |
| `PA-NOTF-001` | `DEF002_numerical_acceptance_report.md` | `benchmarks/def002_convergence/def002_temporal_convergence_results_2026-11-30.json` (2,461 B) records the numerical result. That JSON is a result record, not a report document. |
| `PA-NOTF-002` | `CPU_GPU_parity_report.md` | `C—GPU_parity.png` (100,045 B), `evidence/probe_11_cpu_gpu.txt` (297 B), `quantum_3d_asset_suite/C_gpu_parity/` outputs. These are evidence artifacts, not a consolidated report. |

---

## 7. Current artifacts — recorded for orientation only, satisfying no reconstruction name

The following are real, current, tracked files. They are listed so that a later reader does not mistake them for answers to the reconstruction's names. **None of them is equivalent to any reconstruction name** under rule 3.

| Path | Bytes | SHA-256 | What it actually is |
| --- | --- | --- | --- |
| `quantum_3d_asset_suite/manifest.json.correction_candidate` | 31,209 | `ae9ab72a5089560c438f1023353a12c182812604e102e9c5653e78f8acb30a3b` | A correction candidate covering 38 cases. The deleted `qc_manifest_candidate_corrected.json` (PA-DEL-004) covered 3. Different scope, different artifact. |
| `quantum_3d_assets/manifest.json` | 3,204 | `e9f69c8fd803e9fb97d88e3c756f1f67b7a756a5f1c41d281884270db3f8b7f3` | A suite manifest. Not a correction candidate. |
| `quantum_3d_asset_suite/manifest.json` | 13,951 | `39e120c54d8b2b146c543d7969c9568f6abc6364802bdb29569b1b6316489318` | A suite manifest. Distinct from the file above by directory. |
| `evidence/remediation_ledger.json` | 6,706 | `a874a0d123fd89765a2a6172fc783855fa33eea40adec68b8ce2520b4337226f` | A remediation ledger. Not an integrity report. |
| `benchmarks/manifest_integrity_audit_report_2026-11-26.md` | 6,809 | `727627e7c3ff5b24ff32c55eed15a8a04db17c32c2086787ef48741c36ad4c05` | Audits `cpd_certification_manifest.json`. Does not cover 3D asset manifests. |
| `evidence/probe_11_cpu_gpu.txt` | 297 | `1b9fdfa2facaa695a76f9b3c6fb530a7780f93ad58f97822ef5b86aea3d26843` | A probe transcript. Not a parity report. |
| `C—GPU_parity.png` | 100,045 | `fdfb7aad20640bfa1bcd9f509c37cf83204cae1b5484b3bd8a68b11dcc084be4` | A figure. Not a report. |
| `benchmarks/def002_convergence/def002_temporal_convergence_results_2026-11-30.json` | 2,461 | `6973988f7b37d8f8d5dc85f10aaafad19622f6f18679308e65965f772ebca2dc` | Convergence results. Not an acceptance report. |
| `phase35_environment_report_v2.json` | 15,008 | `d78dfbb2ed86bd1d71a6f7b95d8570a4f80a4580107d346acc81620e88e02d9b` | Environment report. Not a qualification baseline. |
| `phase35_environment_report_v6.json` | 15,027 | `f1c224182d60b824c3ae9c5aeb22f5b566317e039796e5af94c284e33ee30ea6` | Environment report. Not a baseline. |
| `environment_contract.md` | 8,899 | `e80328b594257f6eac4b0df57340181cf92106ea3e61955c2aa697e5d1b09885` | Phase 3.5.2 environment contract. Not a qualification contract v2. |
| `environment_contract.json` | 1,470 | `31de60c517544fe6cbd0fabf0fa12a00745b69ace98ce68173da957d02c8f3ea` | Machine-readable counterpart of the above. |
| `MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md` | 6,354 | `5d1d58b0d91e293ea7dad87528d65aa4d40bb0293f34391e19e6231cdac118` | Multi-environment execution contract. Distinct document. |
| `environment_qualification_matrix_2026-11-29.md` | 6,822 | `29e258ee2d7e03eb00ff4ba279d7285af67006e843e0c263e252d379825c2095` | A qualification matrix dated 2026-11-29. Not a v2 baseline JSON. |

---

## 8. The correction this index forces on the register

The register's §2 states that the 13 `docs/...` paths "do not exist at these paths."

That is true of the current working tree and of `HEAD`. It is **not** a historical claim, and it was not established as one. All 13 existed, were committed, and were removed by `554ff9d`, which is an ancestor of `HEAD`. Content is recoverable byte-identically from three refs.

Reading the register's wording as "never existed" would be wrong. The accurate statement is: **absent from the current tree; present and recoverable at `124e5e6` and two backup refs; removed by `554ff9d`.**

The register is left unchanged per the instruction to keep it as it is. This index records the correction so it is not lost. A register v2 correction would need: (a) replace "do not exist" with "absent from current tree; recoverable at <ref>," and (b) cross-reference `PA-DEL-001`–`PA-DEL-013`.

---

## 9. Method and limitations

**Method:** filesystem existence checks; `git ls-tree`/`git cat-file` against `HEAD`; `git log --all --diff-filter=D` for deletion history; blob SHA-256 computed from `git show` at three refs; `git merge-base --is-ancestor` for ancestry; `git branch --contains` for reachability.

**Limitations:**

1. Scope is this workspace's git repository and working tree. Artifacts from other workspaces, other machines, or other repositories are outside this index.
2. SHA-256 is recorded for the three refs where content was compared. It is not a record of what any file contained at any commit other than those refs.
3. Deletion commits are identified by `git log --diff-filter=D`. A file deleted and later restored would appear in more than one deletion pass; none was observed here.
4. `NOT_FOUND` reflects the searched scope, not universal non-existence (rule 2).
5. This index makes no claim about whether any acceptance gate passed. Gate outcomes are separate records.

**No commits, no pushes, no working-tree modifications** were made in producing this index.