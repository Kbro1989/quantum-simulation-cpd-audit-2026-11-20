# Reporting-Contract Implementation Evidence — 2026-12-21

Status: IMPLEMENTED for CF-01/02/06/07/08 within the authorized boundary. The authorization entry is
`docs/reporting_contract_decision_record_2026-12-21.md` section 6. No staging, commit, or push.

## 1. Scope and baseline

- Implementation file: `tests/workspace_tests.py`
- Before hash: `91dd8ee1056358d2df2312554392918ff1ec95f933fb0f6307aa947db8f3c6ae`
- After hash: `625dbd23db61b3b2ab80549f5ffc086c68987aa8b0811f36d81f1eecbafd04bf`
- Size after: 1,045 lines / 45,996 bytes; diff 379 insertions, 66 deletions.
- Protected files re-verified after implementation:
  - `tests/hardware_baseline.py`: `3c955148ea17194c16697db872f99745ef0c807817a2fc59884379668021c292`
  - `cpd_phase35_environment_probe.py`: `ef2e1c72d545847774db95325f6e7d1dd45fa8a679b4e76026e2b69480d77c3a`
  - `tests/reports/test_report_20261216-035246.json`: `183c8b4b87f1d4b2b7705b81e9c9e32177c488b4cf2e3b5a05141d96df6f1882`
  - `scripts/verify_reacq_pair.py`: `e4140a5697fb0612b382d635d340d6a8cc4a41a2f21afa4f037f3d94b5a4f82d`
- HEAD remained `ef28ed40bdef5252a8de5f21bb909d26eed664a8`; staged changes remained empty.

The pre-implementation baseline is in `docs/preimplementation_baseline_2026-12-21/`. The
post-implementation inventory and manifests are in
`docs/postimplementation_baseline_2026-12-21/`.

## 2. Implementation summary

The change adds the reporting-contract behavior required by CF-01/02/06/07/08:

- `TestOutcome.ERROR` declaration and `phase` provenance on results.
- Per-test and per-workspace exception isolation with original exception type/message/traceback.
- A rebuilt report with all declared outcomes, complete counts, classification reconciliation,
  `exit_policy`, and a complete summary.
- `save_report_fallback()` for a valid partial report when full report writing fails.
- `compute_exit_code()` implementing the D-01/D-02 exit contract.
- Expanded synthetic self-test covering every outcome, exceptions, mixed BLOCKED/NOT_RUN,
  fallback behavior, exit-code matrix, and `--allow-non-pass` invariance.
- CLI `--self-test` and `--allow-non-pass`; `main()` fallback wiring and exit codes.

No test function bodies were changed. `git diff` shows changes only to the runner/report/CLI layer.

## 3. Verification runs

All runs below were executed in a clean copy at
`C:/Users/krist/AppData/Local/Temp/rc_clean` containing HEAD content plus the patched
`tests/workspace_tests.py`. This isolates the patch from test-harness side effects.

| Check | Command/result |
|---|---|
| Compile | `python3 -m py_compile tests/workspace_tests.py` — exit 0 |
| Self-test | `python3 tests/workspace_tests.py --self-test` — exit 0, `reporting-contract self-test: PASS` |
| Full suite | `PYTHONPATH=tests python3 tests/workspace_tests.py --output verification/full_suite.json` — exit 3, 25 total, 16 pass, 9 partial, no FAIL |
| QuantumLab partial | `--workspace quantumlab` — exit 3, 2 partial |
| QuantumLab allow-non-pass | `--workspace quantumlab --allow-non-pass` — exit 0, same 2 partial outcomes |
| Forced full-report failure | Make `out.summary.json` a directory so full summary write fails; fallback succeeds — exit 2, `runner_error: true`, `summary_partial: true`, `omitted_outcomes: ["summary"]`, total 2, outcome sum 2 |
| Invalid output directory | `--output .../no_such_dir/report.json` — full and fallback both fail — exit 4 |
| Unknown workspace | `--workspace does-not-exist` — exit 4 with stderr |

Machine-readable reports and raw outputs are in
`docs/postimplementation_baseline_2026-12-21/verification/`.

The full suite result is 25/16/9 with `classification_total: 9` and `unclassified_count: 16`
(the 16 PASS results are not classified; the 9 PARTIAL results carry classifications). The
`quantumlab` partial run is 2/0/2 with both results classified `dependency_unavailable`. An
in-workspace full suite also reported 25/16/9, but it created the side effects listed in
section 5; the clean-copy run is the authoritative full-suite result.

`--allow-non-pass` invariance: outcomes, classifications, summary counts, and semantic result
fields (excluding `duration_ms` and `timestamp_utc`) are identical; only `exit_policy` and the
execution timestamps/durations differ. The self-test now asserts this normalization explicitly.

Historical report: SHA-256 remains `183c8b4b87f1d4b2b7705b81e9c9e32177c488b4cf2e3b5a05141d96df6f1882`.
It remains 25 total with `by_outcome` 16 pass / 9 partial, matching the clean full-suite
`by_outcome`. Its `summary.counts` is empty because it is the legacy pre-fix summary shape; that
is not rewritten or normalized. The new full report carries the complete summary counts.

## 4. Acceptance-gate disposition

| Gate | Disposition | Evidence |
|---|---|---|
| 1. Every declared outcome represented and counted correctly | PASS | Self-test asserts all 12 outcomes present with count 1; full suite 25 total, 16/9, summary counts equal `by_outcome`, classification total 9 + unclassified 16 = 25 |
| 2. Test and workspace exceptions produce valid reports with original provenance | PASS | Self-test: `ZeroDivisionError` test exception -> ERROR with traceback and `phase=test`; workspace `RuntimeError` -> ERROR with `phase=workspace`; runner-stage synthetic ERROR path; remaining workspaces still run |
| 3. Report-generation failures follow D-01, including fallback behavior | PASS | Forced full-summary write failure -> valid fallback exit 2 with `runner_error`/`summary_partial`/omitted `summary`; invalid output directory -> exit 4; `save_report` failure without fallback -> exit 4 |
| 4. Exit codes follow the frozen D-01/D-02 contract | PASS | Self-test matrix: PASS 0, FAIL 1, ERROR 2, PARTIAL 3, FAIL+PARTIAL 1, ERROR+FAIL 2, ERROR+PARTIAL 2, empty 4; actual runs: full 3, allow 0, fallback 2, invalid/unknown 4 |
| 5. `--allow-non-pass` changes only process exit policy | PASS | Partial vs allow reports: outcomes/classifications/summary counts/semantic results identical; only `exit_policy` and execution timestamps/durations differ; self-test asserts semantic invariance |
| 6. Historical report hash and counts remain unchanged | PASS | Hash `183c8b4b...f1882` unchanged; total 25 and `by_outcome` 16/9 unchanged; legacy `summary.counts` empty preserved as-is |
| 7. Synthetic tests cover every specified failure path | PASS | Self-test covers every outcome, test/workspace/report-generation exceptions, mixed BLOCKED/NOT_RUN, exit matrix, fallback, allow-non-pass, and report invariance; e2e fallback/invalid/unknown runs |
| 8. No unrelated files, dependencies, or workstreams change | GAP (strict); code scope PASS | `git diff --name-only` shows `tests/workspace_tests.py` (intended), the pre-existing `scripts/reacquire_hardware_baseline.py` (outside scope), and a test-harness timestamp side effect in one hardware evidence report. No dependency/manifest/build/CF-03/CF-04/Phase 2c.2/producer/ledger changes. However, in-workspace full-suite runs also created nine untracked `PERFATT-20261221-*` records and updated the evidence-report `date` field. Clean-copy full suite (HEAD + patch) passes 16/9 with no side effects. Because the in-workspace full suite is not side-effect-free, strict gate 8 is not clean; side effects are documented and left uncommitted. |

Critical invariant: a successful report-generation operation must never convert an unsuccessful test
execution into a successful run. Verified by the fallback path: the execution remains two PARTIAL
results, the report is flagged `runner_error: true` / `summary_partial: true`, and the process exits 2.
The full-suite run remains exit 3 with 9 PARTIAL; `--allow-non-pass` exits 0 only by changing exit
policy, while the recorded outcomes remain PARTIAL.

## 5. Unrelated files, dependencies, and workstreams

- Intended source change: `tests/workspace_tests.py` only.
- Pre-existing and untouched by this work: `scripts/reacquire_hardware_baseline.py` (modified before
  the baseline; outside scope).
- Test-harness side effects (not implementation changes, not staged/committed):
  - `forward/hw_telemetry/records/HWTEL-20261212-215131-21c43a80/evidence_qualification_report.json`
    — only its `date` field changed; content otherwise identical.
  - Nine untracked `forward/perf_attribution/records/PERFATT-20261221-*` directories generated by
    `attribute_performance_runs` during in-workspace full-suite runs.
- No dependency, manifest, build, packaging, CI, CF-03/CF-04, Phase 2c.2, producer, or ledger files
  were changed by this work.
- Frozen verifier `e4140a56...f82d`, 2c test set `649a7216...842`, and 2d test set
  `19d4b519...ed2b` were not modified.

See `side_effect_inventory.txt` and `BASELINE_AFTER.md`.

## 6. Remaining gaps / uncertainty

1. Gate 8 strict disposition: the in-workspace full suite writes evidence records and updates one
   tracked evidence report's timestamp. This is a test-harness side effect, not a code effect; the
   clean-copy full suite is side-effect-free and passes 16/9. The user must decide whether to accept
   the generated records/timestamp or require removal before closeout. Removal was not performed
   (no destructive action without authorization).
2. The full suite was not run in a side-effect-free way inside the workspace; the clean copy is the
   authoritative full-suite result. If a clean in-workspace full-suite run is required, the harness
   must be isolated or the side-effect records removed first.
3. New report consumers were not tested externally; compatibility is demonstrated by self-test,
   full-suite reports, filtered reports, and the preserved historical fixture, not by an external
   consumer suite.
4. The decision-record authorization entry was added at closeout after implementation began, although
   the user required it before implementation. The grant preceded implementation; this process
   deviation is recorded in the decision record section 6 and is not hidden.
5. CPQ-1/P0 remain PROPOSED / NOT AUTHORIZED; CF-03/CF-04 remain separate decisions; Phase 2c.2
   remains FROZEN.

## 7. Closeout

Implementation for the authorized CF-01/02/06/07/08 reporting contract is complete and verified.
No staging, commit, or push was performed. The remaining decision is the disposition of the
test-harness side-effect files for gate 8.
