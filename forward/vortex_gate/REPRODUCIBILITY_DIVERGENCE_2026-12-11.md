# Vortex gate — reproducibility divergence (2026-12-11)

**Status:** STOP. No freeze performed. No implementation or threshold changed.

## Sequence

1. Read-only preflight `preflight_input_contract.py` → P1–P5 PASS (hashes, read/write inventory, single holdout collection, reserved profiles absent, degenerate records present). Report: `preflight_report_2026-12-11.json`.
2. Preserved the pinned output additively to `quantum_vortex_gate_derivation_prior_2026-12-11.json` (sha256 `966404b0ac3797a5aa5918312ca1f38d0968bd152978ff8eb181539438398595`, 29,184 bytes) before execution.
3. Executed `cpd_vortex_gate_derivation_2026-11-22.py` twice.
   - run1 sha256 `9b9730e0f779e4dbdda89aa0dbe6fb94aa49c8e5290c9e4746ba2637247f4b1b` (29,236 bytes)
   - run2 sha256 `9b9730e0f779e4dbdda89aa0dbe6fb94aa49c8e5290c9e4746ba2637247f4b1b` — identical to run1
   - current path content == run2
4. New output ≠ prior output. Preflight procedure required: STOP and report, do not freeze.

## Divergence (structural, not cosmetic)

- 21 development entries and 18 holdout entries; key sets identical in both.
- 114 development field differences, 86 holdout field differences.
- `centre_std` flips between `0.0` and values of order 1e24–1e29 across entries (e.g. (1.5, −1.0) at L=6: prior `0.0` / gate_accept `true`; new `8.854160685664058e+23` / `gate_accept false`).
- Holdout summary: prior pass=8 / rejected=10; new pass=6 / rejected=12; ungated 0 in both.
- Gate thresholds, estimator hash, and implementation hash are identical in both outputs.

## Diagnosis

The differences are not formatting: they are numerical. `centre_std` comes from inverting `J^T J` in the Gauss–Newton covariance; when that matrix is near-singular, the result is either ~0 or astronomically large depending on floating-point detail. Those values feed `gate_accept`, so the gate's accept/reject decisions are not numerically stable. Run-to-run in the current environment is deterministic (run1 == run2), but the prior output is not reproducible under the current environment/code pair — so the earlier record and the new record cannot both be treated as the same measurement.

## Artifacts preserved (additive; nothing deleted or overwritten by hand)

- `pks_research_index/quantum_vortex_gate_derivation_prior_2026-12-11.json` — prior content
- `pks_research_index/quantum_vortex_gate_derivation_run1_2026-12-11.json` — run1
- `pks_research_index/quantum_vortex_gate_derivation.json` — current (== run2)

## Pin state

`INPUT_PIN_2026-12-11.json` still lists `gate_output_json` with the prior hash `966404b0…`. That hash now resolves only to the preserved copy; the pinned path holds run2 (`9b9730e0…`). The pin is therefore **not satisfied** as written and must not be treated as satisfied until the user decides how to proceed (re-pin with an environment manifest and the new output, or another disposition).

## Decision required

The gate's central feature (centre_std as a gate input) is numerically unstable. Options, none of which have been taken:

1. Repair the conditioning (e.g. treat non-finite or degenerate covariance as invalid, or condition-number guard) — this changes the gated implementation, requiring a new pin and a fresh run; it is a post-result change to the implementation, so it needs explicit authorization.
2. Re-pin the current environment output with an environment manifest and mark the prior record not reproducible — also requires authorization, since it supersedes a prior artifact.
3. Hold the vortex gate here.

No thresholds were tuned. No frozen D27.3 artifact was touched.
