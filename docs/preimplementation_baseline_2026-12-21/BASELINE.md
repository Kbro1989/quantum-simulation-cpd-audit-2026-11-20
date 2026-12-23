# Reporting-Contract Pre-Implementation Baseline — 2026-12-21

Status: baseline captured before implementation. Authorization: explicit, limited to
`tests/workspace_tests.py` and CF-01/02/06/07/08. No staging, commit, or push.

## Repository state

- HEAD: `ef28ed40bdef5252a8de5f21bb909d26eed664a8`
- Branch: `main`
- Upstream: `origin/main`
- HEAD commit: `2026-12-16T18:18:38-06:00` — `Add comprehensive workspace hardware validation tests with classification and provenance`

## Git state before

`git_status_before.txt` contains the full pre-implementation `git status --short --branch`.

Summary:
- One modified tracked file: `scripts/reacquire_hardware_baseline.py` (pre-existing, outside this scope).
- No staged changes (`staged_before.txt` is empty).
- Untracked workstream/evidence files and the pre-implementation baseline directory are present.
- The audited files are unmodified:
  - `tests/workspace_tests.py`
  - `tests/hardware_baseline.py`
  - `cpd_phase35_environment_probe.py`
  - `tests/reports/test_report_20261216-035246.json`

Relevant diff before implementation is empty (`relevant_diff_before.txt`, 0 bytes).

## Inventory and hashes

- `tracked_inventory_before.sha256`: SHA-256 for all 1,190 tracked files.
- `relevant_hashes_before.txt`: SHA-256 for the audited, excluded, and governance files relevant to this workstream.

Relevant hashes:

```
91dd8ee1056358d2df2312554392918ff1ec95f933fb0f6307aa947db8f3c6ae  tests/workspace_tests.py
3c955148ea17194c16697db872f99745ef0c807817a2fc59884379668021c292  tests/hardware_baseline.py
ef2e1c72d545847774db95325f6e7d1dd45fa8a679b4e76026e2b69480d77c3a  cpd_phase35_environment_probe.py
183c8b4b87f1d4b2b7705b81e9c9e32177c488b4cf2e3b5a05141d96df6f1882  tests/reports/test_report_20261216-035246.json
0bd177cf944e64a49efff1b1eed415cb031ada613296400905ccc7d6eff68e81  docs/classification_framework_audit_2026-12-21.md
38f75f9b2cda474a7cb39f9e08f1852173b58b06d00a7f3019052db9fd6d1a91  docs/reporting_contract_remediation_spec_2026-12-21.md
61302bb87f828a06b0556313c69284f0475c13224ea7a53ce9f8c6e57e3b2304  docs/reporting_contract_decision_record_2026-12-21.md
```

## Scope and exclusions

Implementation scope: `tests/workspace_tests.py` only, for CF-01, CF-02, CF-06, CF-07, and CF-08.

Excluded:
- `tests/hardware_baseline.py` unless strictly required and separately justified.
- Phase 3.5 probe.
- December 16 report (immutable regression fixture).
- CF-03 classification semantics.
- CF-04 portability.
- CPQ-1 / P0.
- Phase 2c.2 (FROZEN).

No staging, commit, or push is authorized.