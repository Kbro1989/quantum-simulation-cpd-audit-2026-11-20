# Reporting-Contract Remediation Specification — 2026-12-21

Status: PROPOSED SPECIFICATION, IMPLEMENTED 2026-12-21 under explicit authorization. The audit record is
`docs/classification_framework_audit_2026-12-21.md`. This document remains the design record; the
authorization entry is in `docs/reporting_contract_decision_record_2026-12-21.md` section 6.

Scope: CF-01, CF-02, CF-06, CF-07, and CF-08 only.

Out of scope:
- CF-03 classification semantics (`testable`, `NOT_EXECUTABLE`, missing evidence versus unsupported capability).
- CF-04 absolute-path portability and Windows/WSL probe portability.
- CF-05 Phase 3.5 reference material.
- CPQ-1, P0, Phase 2c.2, producer identity, and ledger work.

## 1. Purpose

Make a test run produce a valid, internally consistent report even when execution fails, without
changing the underlying test results or the separate classification semantics.

The reporting contract must answer:
- What outcome was recorded for every test and every workspace?
- Do the counts reconcile to `total_tests`?
- Does the summary expose every declared outcome, or explicitly state that it is partial?
- What exit status means for FAIL, ERROR, PARTIAL, BLOCKED, NOT_RUN, and other non-PASS outcomes?
- When a test or workspace raises unexpectedly, is the original exception preserved and does the run continue?

## 2. Current defects in scope

- CF-01: `TestOutcome` has no `ERROR`; the exception handler assigns it and raises `AttributeError`.
- CF-02: `blocked_count` sums `BLOCKED` and `NOT_RUN`.
- CF-06: `main()` returns nonzero only when `FAIL` is present; ERROR and other non-PASS outcomes can exit 0.
- CF-07: the summary omits several declared outcomes and is not reconcilable to `total_tests`.
- CF-08: `run_all` calls `test.run()` without a per-workspace exception boundary.

## 3. Proposed outcome vocabulary

Keep the existing execution outcome enum and add `ERROR`. The full proposed vocabulary:

```
PASS
FAIL
PARTIAL
BLOCKED
NOT_RUN
UNAVAILABLE
NOT_EXECUTABLE
TEST_ASSERTION_FAILURE
DEPENDENCY_UNAVAILABLE
MISSING_EVIDENCE
EXPLICITLY_BLOCKED
ERROR
```

Definitions to record in the implementation:
- `PASS`: the check completed and its expectation was satisfied.
- `FAIL`: the check completed and its expectation was not satisfied.
- `PARTIAL`: the check ran but did not produce a complete pass/fail determination; missing evidence or incomplete observations may be the reason.
- `BLOCKED`: the check could not proceed because of an external precondition or explicit block.
- `NOT_RUN`: the check was not executed.
- `UNAVAILABLE`: the capability or measurement could not be established in this environment.
- `NOT_EXECUTABLE`: the operation cannot be executed in this environment.
- `TEST_ASSERTION_FAILURE`: a dedicated assertion-style failure, if retained separately from `FAIL`.
- `DEPENDENCY_UNAVAILABLE`: a required dependency is unavailable.
- `MISSING_EVIDENCE`: required evidence or an artifact is absent.
- `EXPLICITLY_BLOCKED`: an explicit policy or operator block prevented execution.
- `ERROR`: an unexpected exception prevented the normal completion path.

This specification does not decide when `NOT_EXECUTABLE`, `MISSING_EVIDENCE`, or
`DEPENDENCY_UNAVAILABLE` should be assigned. Those mapping decisions remain CF-03. This spec only
requires that every assigned value is counted and that `ERROR` is distinguishable.

## 4. Result-record requirements

Each result should retain:
- `workspace`
- `test_name`
- `outcome` (a declared `TestOutcome`)
- `classification` (optional; evidence/capability annotation)
- `details`
- `duration_ms`
- `timestamp_utc`
- `phase` (`test`, `workspace`, or `report_generation`)
- For an unexpected exception: `exception_type`, `exception_message`, `traceback`, and the original
  workspace/test identity.

Exception handling:
- Per-test boundary: `_run_with_timing` catches `Exception` and records an `ERROR` result. It must not
  reference an undeclared enum member. Catch `Exception`, not `BaseException`; let
  `KeyboardInterrupt`/`SystemExit` propagate.
- Per-workspace boundary: `run_all` wraps each `test.run()` in a try/except. A workspace-level exception
  records a synthetic `ERROR` result with `phase="workspace"` and a stable test identity such as
  `<workspace>:run`, then continues with the remaining workspaces.
- If `_record_result` or report serialization itself fails, the runner should emit a clear error and exit
  with the ERROR code rather than producing a partial report that looks complete.
- Preserve the original exception type, message, and traceback. Do not replace them with a generic
  "unknown" or a bare string unless a separate structured field is also present.
- The error record must include enough context to identify the workspace, test, phase, and execution order.

## 5. Count and summary requirements

Canonical counts:
- `by_outcome` must include every declared outcome key, including zero counts, or a separate complete
  `counts` object must be provided.
- Invariant: `total_tests == len(results) == sum(by_outcome.values())`.
- Each result must contribute to exactly one outcome bucket.
- `summary` must not silently omit a declared outcome. Either make `summary` complete or add an explicit
  `summary_partial: true` plus `omitted_outcomes`.

Recommended summary shape:
- `total_tests`
- `counts`: a complete object keyed by every `TestOutcome` value
- `pass_count`, `fail_count`, `partial_count`, `blocked_count`, `not_run_count`, `error_count`,
  `unavailable_count`, `not_executable_count`, `missing_evidence_count`,
  `dependency_unavailable_count`, `test_assertion_failure_count`, `explicitly_blocked_count`
- `blocked_count` = `BLOCKED` only
- `not_run_count` = `NOT_RUN` only
- If a combined count is retained, name it explicitly, e.g. `blocked_or_not_run_count`, and document it
  as non-reconcilable by itself.
- `missing_evidence_count` should be explicitly defined as a classification count, not an outcome count,
  or moved under `by_classification`.
- `by_classification` must count every observed classification and include `unclassified_count`; its sum
  equals the number of results with a classification, not `total_tests`.
- `pass_rate` should be defined as `PASS / total_tests * 100`; for an empty run, use `null` or an explicit
  `not_defined` marker rather than a misleading 0.

## 6. Exit-code semantics

Recommended default:

| Exit | Meaning |
|---:|---|
| 0 | `total_tests > 0` and every result is `PASS` |
| 1 | At least one `FAIL` and no `ERROR` |
| 2 | At least one `ERROR` (highest severity; takes precedence over FAIL) |
| 3 | Any other non-PASS outcome (PARTIAL, BLOCKED, NOT_RUN, UNAVAILABLE, NOT_EXECUTABLE, MISSING_EVIDENCE, DEPENDENCY_UNAVAILABLE, TEST_ASSERTION_FAILURE, EXPLICITLY_BLOCKED) and no FAIL/ERROR |
| 4 | Empty run / no results / runner cannot initialize / no valid report can be emitted |

This treats PARTIAL and BLOCKED as operationally unsuccessful by default. If the project prefers
missing-evidence runs to be CI-green, add an explicit, documented `--allow-non-pass` mode; do not leave
the default implicit. ERROR must always be nonzero, and FAIL must remain nonzero.

Precedence: ERROR > FAIL > other non-PASS > PASS.

### 6.1 Runner-level failure precedence

A runner-level failure is a failure outside the per-test and per-workspace boundaries: report
construction/serialization failure, report write/output-path failure, runner initialization failure, or
an unexpected exception in `run_all` orchestration.

Exit status depends on whether a valid report can be emitted, not merely on where the failure occurred:

- Exit 2: any recorded `ERROR`, including a synthetic runner-stage `ERROR` with `phase="report_generation"`,
  provided a valid report is emitted. If a runner-level failure occurs after some tests have executed,
  record the failure as `ERROR` and emit the report; exit 2.
- Exit 4: no valid report can be emitted (output path invalid/unwritable, serialization failure with no
  fallback, runner cannot initialize), or the run is empty/no results. Emit a useful failure to stderr
  with the original exception type/message/traceback; do not emit a false success.

A valid report is a JSON object containing the reporting-contract/schema version, `total_tests`,
`by_outcome`, and `results`. If the full summary cannot be produced, a minimal summary is acceptable only
when the report also sets `summary_partial: true`, lists `omitted_outcomes`, and records
`runner_error: true` with the failure stage. A fallback report that omits outcomes without that marking
is not valid.

If a runner-level failure occurs after some tests and a valid fallback report can be written, exit 2;
if no valid report can be written, exit 4. Exit 4 is therefore not a generic post-test failure code; it
means no usable report or run.

### 6.2 Opt-in non-pass policy

If `--allow-non-pass` is introduced:

- It changes only the process exit policy for PARTIAL, BLOCKED, NOT_RUN, UNAVAILABLE, NOT_EXECUTABLE,
  MISSING_EVIDENCE, DEPENDENCY_UNAVAILABLE, TEST_ASSERTION_FAILURE, and EXPLICITLY_BLOCKED.
- It must not rewrite recorded outcomes, summary counts, classification values, evidence, or underlying
  results.
- The report must include `exit_policy: {allow_non_pass: true, ...}` and retain the actual outcomes.
- FAIL and ERROR remain nonzero.
- The default remains exit 3 for those outcomes; the opt-in is explicit and visible in the report.

## 7. Historical-report compatibility

- Do not modify `tests/reports/test_report_20261216-035246.json`.
- Keep the old report as a byte-for-byte regression fixture.
- Compatibility must be demonstrated by a separate regression test that compares bytes/hash and the
  original counts. That test must not normalize, rewrite, regenerate, or re-serialize the historical
  artifact.
- New reports should carry an explicit reporting-contract/schema version. If the summary shape changes,
  use a new version rather than silently changing the meaning of existing fields.
- Preserve old field names and meanings where possible: `total_tests`, `by_outcome`, `by_classification`,
  `results`, `summary`.
- Include a compatibility note mapping old fields to the new complete counts.
- The historical report's verified baseline: 25 total, 16 PASS, 9 PARTIAL, 6 `missing_evidence`,
  2 `dependency_unavailable`, 1 `representation_or_environment_difference`; `by_outcome` sums to 25,
  `by_classification` sums to 9.

## 8. Required synthetic tests

These tests should use synthetic in-memory results and must not depend on the nine absolute Windows paths
or on the separate CF-03/CF-04 decisions.

1. Every declared outcome, including `ERROR`, produces a valid result and is counted.
2. One unexpected test exception records `ERROR` with exception type/message/traceback, does not abort
   the runner, and exits 2.
3. One workspace-level exception records a synthetic `ERROR` result, continues with remaining workspaces,
   and exits 2.
4. Mixed `BLOCKED` and `NOT_RUN` results produce separate counts; `blocked_count` and `not_run_count`
   do not combine.
5. All outcome counts reconcile to `total_tests`; the summary contains every declared outcome key.
6. Exit-code behavior for the defined combinations:
   - all PASS -> 0
   - FAIL only -> 1
   - ERROR only -> 2
   - PARTIAL only -> 3
   - FAIL + PARTIAL -> 1
   - ERROR + FAIL -> 2
   - ERROR + PARTIAL -> 2
   - empty run -> 4
7. The December 16 report remains byte-for-byte unchanged and still parses with its original counts.
8. A test that returns a non-dict or an undeclared outcome is treated as `ERROR` rather than crashing
   report generation.
9. A runner-level failure after some tests, with a writable fallback report, records a synthetic `ERROR`
   with `phase="report_generation"`, emits a valid report, and exits 2.
10. A runner-level failure with no writable or valid report emits stderr, exits 4, and does not claim success.
11. `--allow-non-pass` changes only the process exit code; recorded outcomes, summary counts,
    classifications, and evidence remain unchanged, and the report identifies the exit policy.

Deferred to separate specifications:
- CF-03: missing evidence versus unsupported capability, including the meaning of `NOT_EXECUTABLE` and
  the `testable` Boolean.
- CF-04: path portability and Windows/WSL probe portability.
- Any three-dimension schema split (execution outcome, evidence availability, capability classification),
  if the project chooses a larger contract change.

## 9. Implementation boundaries

If this specification is authorized:
- Minimal changes to `tests/workspace_tests.py` for the reporting contract, exception boundaries, counts,
  and exit status.
- No change to `tests/hardware_baseline.py` classification semantics in this phase.
- No change to `cpd_phase35_environment_probe.py`.
- No change to the historical report.
- New synthetic tests in `tests/`, preferably platform-neutral.
- A schema/version note for new reports.

## 10. Acceptance criteria

- Every declared outcome is representable and countable, including `ERROR`.
- `total_tests == len(results) == sum(by_outcome.values())`.
- The summary contains every declared outcome or explicitly identifies omitted keys.
- `blocked_count` and `not_run_count` are separate.
- An unexpected test exception produces a valid ERROR result and a valid report.
- A workspace-level exception produces a valid ERROR result and the remaining workspaces still run.
- Exit codes follow the table above.
- A runner-level failure after some tests exits 2 only when a valid report is emitted; otherwise it exits 4 with stderr and no false success.
- `--allow-non-pass` changes only the exit code; recorded outcomes, counts, classifications, and evidence remain unchanged.
- The historical report is unchanged and remains a valid regression fixture, demonstrated by a separate byte/hash regression test rather than normalization or rewriting.
- No CF-03 or CF-04 behavior is changed or presumed correct.

## 11. Decision record and freeze

Resolved contract decisions:

- D-01 runner-level failure precedence: exit 2 when any `ERROR` is recorded and a valid report is emitted;
  exit 4 only when no valid report can be emitted or the run is empty/no results. A post-test
  runner-level failure with a valid fallback report is exit 2, not exit 4.
- D-02 PARTIAL/BLOCKED policy: exit 3 by default. `--allow-non-pass` changes only the process exit
  policy, not recorded outcomes, summary counts, classifications, or evidence; the report must identify
  the exit policy.
- D-03 exception provenance: `phase` is `test`, `workspace`, or `report_generation`; a report-generation
  failure emits stderr and uses the defined runner-error status.
- D-04 historical compatibility: the December 16 report remains byte-for-byte unchanged; a separate
  regression test demonstrates compatibility; no normalization, rewriting, or regeneration.

Specification status: FROZEN FOR REVIEW — IMPLEMENTED 2026-12-21 under explicit authorization. The
decision record is `docs/reporting_contract_decision_record_2026-12-21.md` (section 6).

The implementation scope and exclusions are unchanged: `tests/workspace_tests.py` only for
CF-01/02/06/07/08; `tests/hardware_baseline.py`, the Phase 3.5 probe, and the December 16 report
unchanged; CF-03 and CF-04 excluded; Phase 2c.2 FROZEN; P0 and CPQ-1 remain PROPOSED / NOT AUTHORIZED.