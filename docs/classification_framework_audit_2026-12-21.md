# Shared Classification Framework Audit — 2026-12-21

Status: READ-ONLY AUDIT. No fixes. Audited files unchanged. Historical report unchanged. CPQ-1/P0 remain separate. Phase 2c.2 remains FROZEN.

## 1. Scope

Audited:
- `tests/workspace_tests.py` — shared workspace test runner, outcome/classification model, report generation, exit status.
- `tests/hardware_baseline.py` — `ReadingStatus`, `ArtifactStatus`, `classify_missing_artifact`.
- `cpd_phase35_environment_probe.py` and `cpd_phase35_acceptance_criteria.md` — reference precedent only.
- `tests/reports/test_report_20261216-035246.json` — regression reference, unchanged.

Repository state at audit: local and remote HEAD `ef28ed40bdef5252a8de5f21bb909d26eed664a8`; `origin/main` only. The audit read the working tree and did not modify it.

## 2. Method

- Source review with line references.
- Read-only probes importing `workspace_tests` and calling `_run_with_timing`, `generate_report`, and `classify_missing_artifact` with synthetic inputs.
- No test suite execution, no file writes to audited code, no repository changes.

Probe results reproduced in this record.

## 3. Confirmed findings

### CF-01 — `TestOutcome.ERROR` is referenced but not declared

Source:
- `tests/workspace_tests.py:59-70` — `TestOutcome` has 11 members and no `ERROR`.
- `tests/workspace_tests.py:164-167` — the exception handler assigns `TestOutcome.ERROR`.
- `tests/workspace_tests.py:692` — the summary references `TestOutcome.BLOCKED` and `TestOutcome.NOT_RUN`.

Reproduction:
- `_run_with_timing("boom", lambda: 1/0)` raised `AttributeError: type object 'TestOutcome' has no attribute 'ERROR'`.
- A workspace whose `run()` raised `RuntimeError("workspace boom")` propagated out of `TestRunner.run_all` without a report.

Impact:
- Any unexpected exception in a test function crashes the error-reporting path itself.
- Because the exception is not caught at the workspace level, it can abort the remaining workspaces and the report.
- The intended ERROR outcome cannot be represented.

Classification: confirmed defect.

### CF-02 — `blocked_count = blocked + not_run`

Source:
- `tests/workspace_tests.py:670` — `blocked_count` sums `blocked` and `not_run`.
- `tests/workspace_tests.py:692` — the machine-readable summary does the same.

Reproduction:
- Synthetic results with one `BLOCKED` and one `NOT_RUN` produced `by_outcome: {"blocked": 1, "not_run": 1}` and `summary.blocked_count: 2` with `total_tests: 2`.

Impact:
- Reports conflate a check that was blocked with one that was never executed.
- The summary cannot be reconciled to the distinct `by_outcome` counts.

Classification: confirmed defect.

### CF-03 — `testable=False` unconditionally maps to `NOT_EXECUTABLE`

Source:
- `tests/hardware_baseline.py:1185-1197` — `classify_missing_artifact`.
- `tests/hardware_baseline.py:1187-1188` — `if not testable: return NOT_EXECUTABLE`.
- Callers in `tests/workspace_tests.py:410, 424, 460, 469, 506, 520, 538` pass `testable=False` for missing execution records, tolerance files, probe/result files, lineage files, visualization directories, and PLY files.

Reproduction:
- `classify_missing_artifact("x", "file not found", testable=False)` returned `not_executable`.
- `classify_missing_artifact("x", "file not found", testable=True)` returned `missing_evidence`.

Impact:
- A missing artifact and an unsupported capability both map to `NOT_EXECUTABLE` at the individual classification level.
- The enclosing test result is often `PARTIAL` with `classification: missing_evidence`, so the two levels use different vocabularies for the same missing artifact.
- This blurs evidence availability and capability classification. Do not fix by blindly replacing `NOT_EXECUTABLE` with `UNAVAILABLE`.

Classification: confirmed semantic mismatch.

### CF-04 — Nine absolute Windows paths in workspace tests

Source:
- `tests/workspace_tests.py:309, 355, 366, 405, 420, 453, 503, 516, 530`.

Reproduction:
- `grep -c -F 'C:/Users/' tests/workspace_tests.py` returns 9.
- All nine are absolute paths under `C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/`.

Impact:
- All nine block WSL/Linux resolution as written.
- The paths are repository-root assumptions, not evidence of an intentional Windows-only API dependency.
- The underlying probes may have separate platform requirements (for example, `nvidia-smi`, CUDA, or hardware access); those are distinct from the path strings and were not established by this audit.

Classification: portability gap.

### CF-05 — Phase 3.5 per-capability reporting model

Source/reference:
- `cpd_phase35_environment_probe.py`.
- `cpd_phase35_acceptance_criteria.md:75-88`.

Assessment:
- Useful precedent: per-capability status, evidence, traceback, subprocess timeout, and environment-level completion.
- Existing vocabulary: `pass`, `fail`, `error`, `skip`, `not_tested`, `timeout`, `missing`, `complete`, `incomplete`.
- It is a reference model, not a defect. It does not supply the five-state P0 distinction by itself.

Classification: reference precedent, not a defect.

## 4. Additional findings from the focused audit

### CF-06 — Exit status only reflects `FAIL`

Source:
- `tests/workspace_tests.py:726-728` — `fail_count` counts only `TestOutcome.FAIL`; `main()` returns 1 only when that count is greater than zero.

Impact:
- `PARTIAL`, `BLOCKED`, `NOT_RUN`, `UNAVAILABLE`, `NOT_EXECUTABLE`, `ERROR`, `DEPENDENCY_UNAVAILABLE`, `MISSING_EVIDENCE`, and `EXPLICITLY_BLOCKED` all return exit code 0 under the current logic.
- A suite with an unexpected exception or missing evidence can therefore exit successfully.
- The comment at :726 says partial/blocked are missing evidence, but ERROR is not missing evidence; the exit policy is unclear and unsafe for CI as written.

Classification: policy defect / unclear intent.

### CF-07 — Summary omits most outcomes and is not reconcilable to total

Source:
- `tests/workspace_tests.py:666-672` — `summary` includes `pass_rate`, `fail_count`, `partial_count`, `blocked_count`, and `missing_evidence_count`.
- `tests/workspace_tests.py:684-694` — `save_report` writes a similar machine-readable summary.

Reproduction:
- Synthetic results using all 11 declared `TestOutcome` values produced `sum(by_outcome) = 11` and `total_tests = 11`, but the summary contained only pass/fail/partial and the combined blocked/not_run count.
- `UNAVAILABLE`, `NOT_EXECUTABLE`, `TEST_ASSERTION_FAILURE`, `DEPENDENCY_UNAVAILABLE`, `MISSING_EVIDENCE`, and `EXPLICITLY_BLOCKED` were absent from the summary.

Impact:
- `by_outcome` is mutually exclusive and sums to the total, but `summary` is not a complete distribution.
- The machine-readable summary loses reconciliation and makes `blocked_count` ambiguous.
- This is a reporting-contract gap independent of CF-02.

Classification: confirmed reporting defect.

### CF-08 — No per-workspace exception boundary in `run_all`

Source:
- `tests/workspace_tests.py:628-646` — `run_all` calls `test.run()` outside a try.
- `tests/workspace_tests.py:157-169` — `_run_with_timing` wraps only the individual test function.

Reproduction:
- A dummy workspace whose `run()` raised `RuntimeError("workspace boom")` propagated out of `TestRunner.run_all`.

Impact:
- One workspace-level failure aborts the remaining workspaces and the report.
- This is distinct from CF-01: CF-01 is the missing `ERROR` member inside the per-test handler; CF-08 is the missing per-workspace boundary around `test.run()`.

Classification: confirmed structural gap.

## 5. Answers to the five audit questions

1. Can every exception path produce a valid report?
   No. An unexpected exception in a test function raises `AttributeError` from the missing `ERROR` member. A workspace-level exception propagates out of `run_all`. Only exceptions caught inside individual test methods produce a result.

2. Are all outcome counts mutually exclusive and reconcilable to the total?
   `by_outcome` is mutually exclusive and sums to the total; the synthetic 11-outcome probe summed to 11. The `summary` is not complete or reconcilable: it omits several declared outcomes and conflates blocked/not_run. The historical report's `by_outcome` sums to 25, but its summary is partial by design and only exposes selected counts.

3. Can `BLOCKED`, `NOT_RUN`, `UNAVAILABLE`, `NOT_EXECUTABLE`, and `ERROR` be distinguished without inferring intent from a Boolean?
   Not reliably. `BLOCKED` and `NOT_RUN` are declared but never assigned by test functions; they appear only in summary logic. `UNAVAILABLE` is declared but never assigned. `NOT_EXECUTABLE` is reachable only through the Boolean `testable=False` path in `classify_missing_artifact`. `ERROR` is not declared. The Boolean infers an execution/availability state from testability, which is exactly the kind of intent inference the audit should remove.

4. Does the December 16 historical report retain its original interpretation under any proposed reporting changes?
   Yes, if changes are additive and do not remap outcomes or classifications. The report records 25 total, 16 PASS, 9 PARTIAL, 6 `missing_evidence`, 2 `dependency_unavailable`, and 1 `representation_or_environment_difference`; `by_outcome` sums to 25 and `by_classification` sums to 9. A remap would not preserve it. The report should remain a regression fixture and should not be modified.

5. Which absolute paths prevent WSL/Linux execution, and which are intentional Windows-specific dependencies?
   All nine path strings are Windows absolute repository-root paths and prevent WSL/Linux resolution as written. None is an intentional Windows-only API dependency. The underlying probes may have separate platform requirements; the path itself is not evidence of that.

## 6. Proposed remediation specification inputs — not a specification

The audit supports a three-dimension result model rather than one larger enum:
- Execution outcome: what happened when the check ran.
- Evidence availability: whether the required artifact or measurement was obtainable.
- Capability classification: whether the operation was supported in this environment.

Required design inputs:
- Add `ERROR` to `TestOutcome`; define explicit assignment paths for every state; remove Boolean-based inference of execution status.
- Make `summary` and the machine-readable summary complete and reconcilable to `total_tests`; separate `blocked_count` and `not_run_count`; expose `error_count`, `unavailable_count`, `not_executable_count`, and classification counts as appropriate.
- Define an exit-status policy: FAIL and ERROR should be nonzero; missing-evidence/partial policy should be explicit, not implicit.
- Add a per-workspace exception boundary so one failure cannot abort the remaining workspaces or the report.
- Replace absolute Windows paths with repository-relative paths or a configurable root; classify any genuinely Windows-only dependencies separately.
- Keep the historical report unchanged as a regression fixture.

Coordination question for the next step:
- CF-01, CF-02, CF-06, and CF-07 may form one reporting-contract change.
- CF-03 is a classification-semantics issue and may need a separate schema decision.
- CF-04 is portability and can be scoped independently.
- CF-05 is reference material only.

## 7. Governance and status

- `tests/workspace_tests.py`: audit only, unchanged.
- `tests/hardware_baseline.py`: audit only, unchanged.
- `cpd_phase35_environment_probe.py`: reference only, unchanged.
- `tests/reports/test_report_20261216-035246.json`: regression reference, unchanged.
- CPQ-1 and P0: separate; unchanged.
- Phase 2c.2: FROZEN.

No repository changes were made by this audit.