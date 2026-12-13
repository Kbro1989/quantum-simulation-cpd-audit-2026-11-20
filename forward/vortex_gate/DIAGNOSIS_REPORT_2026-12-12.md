# Vortex Gate — Covariance Numerical Diagnosis (2026-12-12)

**Status:** Read-only diagnostic. No code changes. No thresholds changed. No frozen artifacts modified.

## Five evidence tracks (all 39 observations)

### A. Rank — SVD of J
- **All 39 observations are rank-deficient**: 17 at rank 1, 22 at rank 2 (out of 3 parameters: cx, cy, r)
- Numerical rank with standard tolerance (`max(m,n) * eps * sigma_max`): rank 1 or 2
- Two weak parameter directions per observation

**Weak directions (right singular vectors):**
| Rank | First weak (largest sv dropped) | Second weak |
|------|--------------------------------|-------------|
| 2    | ~`[1, 0, 0]` → **cx alone** | ~`[0, 0.707, 0.707]` → **cy + r** |
| 1    | Mixed (all three parameters) | ~`[0, 0.707, 0.707]` or `[0, -0.707, 0.707]` → **cy ± r** |

**Interpretation:** The radius `r` is nearly completely unidentifiable in combination with `cy`. The vortex disc boundary fit cannot distinguish a change in centre-y from a compensating change in radius. The cx parameter is also weakly constrained in rank-2 cases.

### B. Conditioning — Eigenvalues of JᵀJ, condition numbers
- **All 39 observations have degenerate conditions**: cond(J) ∈ [1e15, 1e32] or `inf`
- cond(JᵀJ) = cond(J)² ∈ [1e30, 1e64]
- Direct inverse fails for 3/39 (LinAlgError)
- Normal matrix eigenvalues span >30 orders of magnitude

### C. Scaling — Raw vs column-scaled Jacobian
- Column norms: cx ~0.0003–0.006, cy ~0.003–4.0, r ~3.5–4.0
  - **cx column is 1000–10000× smaller than r column** (parameter scaling issue)
- Scaled cond(J) changes by <1 order of magnitude; rank unchanged
- **Scaling does not repair rank deficiency** — the problem is structural, not numerical

### D. Covariance — Direct inverse vs SVD pseudoinverse
| Method | Behaviour |
|--------|-----------|
| Direct inverse | Fails for 3/39; succeeds but produces astronomical centre_std (10¹³–10³²) for others |
| SVD pseudoinverse (full) | Produces identical astronomical values; truncates 2/3 singular values |
| SVD rank-truncated (at numerical rank) | Identical to full pseudoinverse for rank-1; still astronomical for rank-2 |

**Centre_std values (sqrt(var(cx)+var(cy))):**
- SVD pseudoinverse: **10¹³ to 10³²** (not numerically distinguishable from "infinite")
- Direct inverse (when it works): Same order of magnitude
- Original derivation: 4.7e24 and 8.1e26 (the two degenerate records) — consistent with the computed values

### E. Identifiability — Profile comparison
- **Structural rank deficiency** (present in all 39, across all L=6,8,12 and all displacements)
- Not configuration-specific — every vortex disc boundary profile shows the same cx+cy+r identifiability issue
- The degeneracy is not in the winding detection or crossing extraction — those produce 27–36 valid crossings with full angular coverage
- The degeneracy originates in the **circle fit parameterization**: a disc boundary with near-radial symmetry cannot independently constrain centre-y and radius

## Root cause summary

```
Circle fit model: 3 parameters (cx, cy, r)
Observations:    27–36 boundary points (full 360° coverage)
Problem:         The boundary points constrain (cx, cy+r) and (cx, cy-r) combinations,
                 but not cy and r independently.
                 → JᵀJ has one (rank 2) or two (rank 1) near-zero singular values
                 → covariance matrix is dominated by noise in the null space
                 → centre_std becomes a meaningless measure of numerical noise
```

## Why the gate decision was unstable

`centre_std` → `gate_accept` is a **categorical decision on a numerically meaningless quantity**.

When `JᵀJ` is near-singular:
- Small floating-point differences flip `centre_std` between ~0 and ~1e30
- `gate_accept` flips accordingly (the two prior records with 4.7e24 and 8.1e26 had `gate_accept=false`; a nearby run could produce `0.0` and `gate_accept=true`)
- The gate is not measuring vortex position uncertainty; it is measuring numerical noise in the null space of the circle fit

## Remediation paths (not executed; require authorization)

1. **Reparameterization**: Fit (cx, cy, log r) or (cx, cy, r²) to change the null-space geometry
2. **Explicit constraint**: Fix r = R_LOOP (known from the disc model) and fit only (cx, cy)
3. **Explicit invalid-covariance state**: 
   - If cond(JᵀJ) > preregistered threshold: `centre_std = null`, `gate_accept = false`, rejection_reason = "covariance_ill_conditioned"
   - Do not substitute pseudoinverse values for direct inverse failures
4. **SVD-based covariance with explicit rank decision**: Record numerical rank, singular values, and covariance only for well-determined directions
5. **Abandon covariance for this observable**: Use direct boundary-point residuals (rms_residual) as the gate metric instead

## Artifacts preserved (additive)

- `forward/vortex_gate/diagnosis/covariance_diagnosis_2026-12-12.json` — full per-observation diagnostic
- `forward/vortex_gate/INPUT_PIN_2026-12-11.json` — input contract (unchanged)
- `forward/vortex_gate/preflight_report_2026-12-11.json` — preflight (unchanged)
- `forward/vortex_gate/REPRODUCIBILITY_DIVERGENCE_2026-12-11.md` — divergence report (unchanged)
- Prior output, run1, run2 — all preserved

## Five reserved profiles

**Still untouched.** The diagnosis used only the 7 development profiles × 3 L + 6 derivation holdout profiles × 3 L = 39 observations. The 5 reserved profiles for final validation were not loaded or inspected.

## Next step

This diagnosis is complete and read-only. The decision on remediation (if any) requires your authorization. The gate as currently implemented cannot produce a stable `gate_accept` decision — the measurement mechanism has failed before the scientific result could be measured.
