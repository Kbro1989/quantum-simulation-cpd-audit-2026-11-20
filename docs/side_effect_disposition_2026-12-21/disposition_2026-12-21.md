# Side-Effect Disposition Record — 2026-12-21

Status: READ-ONLY SIDE-EFFECT ATTRIBUTION AUDIT COMPLETE; DISPOSITION ACCEPTED 2026-12-22
with an explicit Gate 8 exception (see acceptance_decision_2026-12-22.md).
No PERFATT file, tracked evidence report, protected file, historical report, implementation
evidence, or postimplementation baseline was changed. This directory contains new audit and
disposition artifacts only.

## 1. Scope and constraint

This record closes the evidence loop for the nine `PERFATT-20261221-*` directories and the one
modified tracked evidence report. It follows the review recommendation to preserve all generated
evidence, establish provenance, and avoid a clean-status-driven deletion or restore.

The audit did not run another full suite. It used the existing full-suite reports, file timestamps,
hashes, and the writer/caller code paths.

## 2. Inventory

Nine directories, 15 files total: six complete records (2 files each) and three partial records
(1 file each). Full per-file sizes, UTC mtimes, and SHA-256 values are in
`perfatt_inventory.tsv`. Per-directory manifest hashes are in `perfatt_manifests.tsv`.

| Run ID | Files | Status | Manifest SHA-256 |
|---|---:|---|---|
| PERFATT-20261221-003531-a58f1944 | 1 | partial/incomplete | 3d196f9172844710209378b27f3ccdd914792aca0ff8ff819ff6ac1ee1f3ee6d |
| PERFATT-20261221-003716-4db43942 | 2 | complete | d1bedfc00f2b76ab03b8865eb683b00ac367e722558f59212620ab5c876d4591 |
| PERFATT-20261221-003808-ad05cf31 | 2 | complete | 78fa91fb3ca2517eb766fcdb17b404973f18f851978de1d3957172ae3d6ee055 |
| PERFATT-20261221-003845-65159816 | 1 | partial/incomplete | fdc3b1a355f1ad0d64d6a1285ad813b02221d9d2b9cd00246ac506bcad890df4 |
| PERFATT-20261221-003915-c536ce47 | 2 | complete | d920170cd05c050e06e7acbe17910a671838418760c878ab5fd4bdbe2b3d8415 |
| PERFATT-20261221-004013-a296f448 | 1 | partial/incomplete | 06bc149b883cec9e980c64c9a3f94dba98843aa6e22f18671b1d4c9b34a2b10a |
| PERFATT-20261221-004429-9c7f24a9 | 2 | complete | 09a9a66d762610f832cefeddbda8ff1faae51eb9196554affe922859410cb54f |
| PERFATT-20261221-004555-404b77ce | 2 | complete | 756e094dfb022ab3b957a5d8a4dd29d7210bc459734a4c8d26007ce897c28aa4 |
| PERFATT-20261221-004846-b60a300a | 2 | complete | 974ab75354b61b81ba66f7c119ecabc20e9d653f9a82b289d942a42f4ced89dd |

Complete records contain `environment_identity.json` and `performance_attribution_report.json`.
Partial records contain only `environment_identity.json`; no performance report was written.

Audit verification: re-hashed all 15 inventory files and 9/9 directory manifests with 0 errors
(see `audit_verification.txt`).

## 3. Writers and invocation attribution

### 3.1 PERFATT records

Writer: `forward/perf_attribution/attribute_performance.py`

- Lines 51-53: create `RUN_ID` and `RUN_DIR` under `forward/perf_attribution/records`.
- Lines 92-93: write `environment_identity.json` early.
- Lines 295-313: build the report and write `performance_attribution_report.json` near the end.

Caller: `tests/workspace_tests.py`, `PerformanceAttributionWorkspaceTest._test_attribute_performance`
(lines 389-400). It invokes the absolute workspace path
`C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/forward/perf_attribution/attribute_performance.py`
with a 60-second timeout. Each test invocation creates one PERFATT record. Because the caller uses an
absolute path, full-suite runs from the clean copy also write into the workspace records directory.

Attribution evidence is in `perfatt_invocation_attribution.tsv`. Direct timestamp matches:

| Run ID | Record status | Related full-suite event | Delta |
|---|---|---|---|
| 003531 | partial | `/tmp/rc_full.json` `attribute_performance_runs` FAIL at 00:35:31.814485Z | +80.283 ms |
| 003845 | partial | `/tmp/rc_full2.json` `attribute_performance_runs` FAIL at 00:38:45.874096Z | +62.197 ms |
| 003915 | complete | `/tmp/rc_full3.json` `attribute_performance_runs` PASS at 00:39:20.241808Z | +219.934 ms |
| 004013 | partial | `/tmp/rc_full4.json` `attribute_performance_runs` FAIL at 00:40:13.539411Z | +46.281 ms |
| 004846 | complete | final full-suite window; evidence report updated at 00:48:45.955192Z | 8.499 s before |

The three partial records are the environment-identity writes from failed invocations: the process
wrote `environment_identity.json` and then did not write the performance report before the test
result was recorded as FAIL. The six complete records are from successful or intervening full/filtered
runs. For 003716, 003808, 004429, 004555, and 004846, no per-invocation report timestamp was
preserved; their timestamps are consistent with intervening full-suite or clean-copy runs, but the
exact command line for those five is not recoverable from the retained logs. This is a limit of
available evidence, not an uncertainty about the writer. The referenced `/tmp/rc_full*.json` reports
are ephemeral and may be pruned; this record preserves the matching timestamps and conclusions.

### 3.2 Tracked evidence report

Writer: `forward/hw_telemetry/evidence_qualification.py`

- Lines 12-18: `RUN_DIR` is the latest HWTEL record directory under `forward/hw_telemetry/records`.
- Lines 170-172: rewrite `evidence_qualification_report.json` in that directory with a fresh
  `date`.

Caller: `tests/workspace_tests.py`, `HardwareTelemetryWorkspaceTest._test_evidence_qualification`
(lines 343-353). It invokes the absolute workspace path
`C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/forward/hw_telemetry/evidence_qualification.py`
with a 30-second timeout. Every hw-telemetry full-suite run rewrites the latest record's report.
The tracked report is the latest HWTEL record:
`forward/hw_telemetry/records/HWTEL-20261212-215131-21c43a80/evidence_qualification_report.json`.

The exact diff is one line: the `date` field changed from
`2026-12-16T03:52:41.694446+00:00` to `2026-12-21T00:48:45.955192+00:00`. All other content is
unchanged. Before SHA-256: `37adcd3d816fb3bb88dabeadc90a5063033b24f42999852f771a1610fae3f80f`.
After SHA-256: `dd9e4e9a849d5ecb2086160e88ffb9f144a4dcb80fc503974769284733fed945`.

The final timestamp 00:48:45.955192Z is 8.499 s before the last PERFATT record (004846, 00:48:54.454710Z),
consistent with the hw-telemetry test running before the perf-attribution test in the same final full-suite
invocation.

The reporting-contract diff does not modify either caller or writer. `git diff` for
`tests/workspace_tests.py` contains runner/report/CLI changes only; the `_test_evidence_qualification`
and `_test_attribute_performance` methods are unchanged. These side effects pre-existed the
reporting-contract change and are triggered by running the full suite, including clean-copy runs
because the callers use absolute paths.

## 4. Inventory reconciliation

- Tracked inventory before: 1,190 files.
- Tracked inventory after: 1,190 files.
- Only-before: 0. Only-after: 0.
- Changed tracked hashes: 2
  - `tests/workspace_tests.py`: intended reporting-contract implementation
    `91dd8ee1056358d2df2312554392918ff1ec95f933fb0f6307aa947db8f3c6ae` ->
    `625dbd23db61b3b2ab80549f5ffc086c68987aa8b0811f36d81f1eecbafd04bf`
  - `forward/hw_telemetry/records/HWTEL-20261212-215131-21c43a80/evidence_qualification_report.json`:
    side effect, only `date` changed
    `37adcd3d816fb3bb88dabeadc90a5063033b24f42999852f771a1610fae3f80f` ->
    `dd9e4e9a849d5ecb2086160e88ffb9f144a4dcb80fc503974769284733fed945`
- PERFATT directories are untracked and are not in the tracked inventory. They are absent from
  `git_status_before.txt` and appear as nine untracked entries in `git_status_after.txt`.
- HEAD remains `ef28ed40bdef5252a8de5f21bb909d26eed664a8`; staged changes remain 0.
- Protected hashes reconfirmed:
  - `tests/hardware_baseline.py`: `3c955148ea17194c16697db872f99745ef0c807817a2fc59884379668021c292`
  - `cpd_phase35_environment_probe.py`: `ef2e1c72d545847774db95325f6e7d1dd45fa8a679b4e76026e2b69480d77c3a`
  - historical report: `183c8b4b87f1d4b2b7705b81e9c9e32177c488b4cf2e3b5a05141d96df6f1882`
  - frozen verifier: `e4140a5697fb0612b382d635d340d6a8cc4a41a2f21afa4f037f3d94b5a4f82d`

## 5. Disposition recommendation

| Item | Classification | Recommendation |
|---|---|---|
| Six complete PERFATT records (003716, 003808, 003915, 004429, 004555, 004846) | Legitimate generated evidence | Retain. They are reproducible test outputs from successful/intervening runs, not required for the reporting-contract implementation. Do not stage, commit, or delete. Preserve hashes and this disposition. |
| Three partial PERFATT records (003531, 003845, 004013) | Incidental test residue from failed invocations | Preserve hashes and provenance; retain for now. They contain only `environment_identity.json` and no performance report. Remove only with explicit approval. If removed, record the removal and re-run inventory/hashes. |
| Tracked evidence report | Incidental test side effect | Retain with annotation. Only the `date` field changed; content is otherwise identical. Restoring the old date is permissible only with explicit approval. This is not the historical December 16 report and must not be confused with it. |
| Implementation evidence, postimplementation baseline, historical report, protected files | Preserve unchanged | Do not modify. Hashes reconfirmed above. |
| New audit/disposition files in this directory | Governance evidence | Retain as the independent disposition record. |

Recommended disposition: accept the six complete records as generated evidence and retain the three
partial records as incidental residue with their hashes; retain the evidence report with an
annotation that only its timestamp changed. No deletion or restore. This closes Gate 8 as
"accepted residual test side effects" only after the user accepts this disposition.

If a clean `git status` is required instead, the only authorized path is explicit approval to remove
the three partial PERFATT directories and/or restore the evidence-report date. That would be a new,
explicitly authorized action, not part of this read-only audit.

## 6. Process deviation

The authorization grant preceded implementation, but the authorization entry was added to the
decision record at closeout. This is recorded as a process deviation, not an implementation failure.
No timestamps were altered and no claim is made that the entry existed before implementation. The
decision record section 6 contains the same sequencing note.

## 7. Closeout status

TECHNICAL ACCEPTANCE — CONDITIONAL CLOSEOUT

- Reporting-contract implementation: implemented.
- CF-01/02/06/07/08: technically accepted.
- Gate 8: closed — explicit exception accepted 2026-12-22; strict cleanliness CONDITIONAL.
- Side-effect disposition: ACCEPTED — retain all nine PERFATT directories and the annotated
  evidence-report timestamp; no deletion or restore.
- Authorization documentation: process deviation recorded.
- CF-03: separate. CF-04: separate. Phase 2c.2: FROZEN. P0 / CPQ-1: PROPOSED / NOT AUTHORIZED.

Disposition directory contents: `perfatt_inventory.tsv`, `perfatt_manifests.tsv`,
`perfatt_invocation_attribution.tsv`, `evidence_report_diff.txt`, `writer_trace.txt`,
`inventory_reconciliation.txt`, `status_reconciliation.txt`, `audit_verification.txt`,
`acceptance_decision_2026-12-22.md`, this record, and `disposition_manifest.sha256`.

No staging, commit, or push was performed. No side-effect file was deleted, restored, or modified.
