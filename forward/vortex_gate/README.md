# Vortex gate — pinned inputs

`INPUT_PIN_2026-12-11.json` pins everything the next vortex-gate experiment may consume:

- the frozen estimator (`cpd_vortex_d3_remediation_v4_2026-11-22.py`) with its constants and both profile sets,
- the gate implementation (`cpd_vortex_gate_derivation_2026-11-22.py`) with its thresholds, `DX_TARGET`, N rule, and the holdout set it actually used,
- the prior derivation output and its re-verified internal hashes.

Two holdout sets are recorded separately and must not be merged:

| Set | Profiles | Used by | Purpose |
|-----|---------:|--------|---------|
| v4 reserved | 5 | not used by the derivation | final validation only, per the estimator's own comment |
| derivation | 6 | `cpd_vortex_gate_derivation_2026-11-22.py` | gate development + frozen-gate evaluation (18 observations at L=6/8/12) |

Two development entries carry `centre_std` values of 4.69e24 and 8.10e26 (numerical degeneracy in the
Gauss-Newton covariance). They are preserved, not corrected; both are `gate_accept=false`.

The next experiment must not substitute any of this, re-use the old output with new inputs, or
merge the two holdout sets. Any change requires a new pin and a fresh derivation run.
