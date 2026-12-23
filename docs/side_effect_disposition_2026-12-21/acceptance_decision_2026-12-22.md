# Gate 8 Acceptance Decision — 2026-12-22

Decision: ACCEPT the documented residual side effects and close Gate 8 with an explicit exception.
Retain all nine PERFATT directories and the annotated evidence-report timestamp. No cleanup,
staging, commit, or push.

## Basis

- Attribution audit: 15/15 PERFATT files verified, 9/9 manifests verified, zero hash errors.
- Both pre-existing writers identified: `attribute_performance.py` and
  `evidence_qualification.py`, invoked by absolute-path callers in `tests/workspace_tests.py`.
- The tracked evidence-report modification is isolated to its `date` field; content is otherwise
  identical.
- Protected files and the historical December 16 report are unchanged.
- HEAD unchanged at `ef28ed40bdef5252a8de5f21bb909d26eed664a8`; zero staged changes.

## Key correction preserved

Clean-copy execution is not side-effect-free. The test callers use absolute workspace paths, so even
execution from a clean source copy can write into the original workspace. Future verification must
distinguish:

1. Clean source copy.
2. Isolated execution environment.
3. Isolated output destinations.

A clean source copy alone does not guarantee a side-effect-free run.

## Status

- Technical acceptance: PASS.
- Gates 1-7: PASS.
- Gate 8 strict cleanliness: CONDITIONAL — closed by explicit exception accepted 2026-12-22.
- Side-effect attribution: PASS.
- Side-effect disposition: ACCEPTED. Retain all nine PERFATT directories; retain the evidence-report
  timestamp with its existing provenance annotation; no deletion or restore.
- Repository commit/push: NOT AUTHORIZED.

## Conditions and follow-up

- No cleanup, staging, commit, or push as part of this decision.
- Future full-suite runs must use an isolated execution environment and/or isolated output
  destinations; a clean source copy alone is insufficient.
- If a clean working-tree status is later required, removal or restoration requires a new explicit
  authorization and a new inventory/hash reconciliation.
- The evidence-report timestamp remains annotated. It is not the historical December 16 report.

## References

- `docs/side_effect_disposition_2026-12-21/disposition_2026-12-21.md`
- `docs/side_effect_disposition_2026-12-21/perfatt_inventory.tsv`
- `docs/side_effect_disposition_2026-12-21/perfatt_manifests.tsv`
- `docs/side_effect_disposition_2026-12-21/perfatt_invocation_attribution.tsv`
- `docs/side_effect_disposition_2026-12-21/audit_verification.txt`

No side-effect file, protected file, historical report, implementation evidence, or baseline was
changed by this decision.
