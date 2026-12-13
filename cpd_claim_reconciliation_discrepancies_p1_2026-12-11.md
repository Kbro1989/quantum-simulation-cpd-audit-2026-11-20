# Claim Reconciliation — Discrepancy List, Priority 1 (Vortex Detection)

**Date:** 2026-12-11
**Status:** Read-only audit output. No classifications changed; no reports modified. This list is the discrepancy inventory before any classification decision.
**Scope:** Priority 1 — Vortex detection (D1–D4, remediation v1–v4, detector v1–v3 lineage).
**Sources read:** `pks_research_index/pks_vortex_detector_v3_2026-11-22.md`, `pks_vortex_d3_remediation_2026-11-22.md` (v1 base, referenced), `pks_vortex_d3_remediation_v2_2026-11-22.md`, `pks_vortex_d3_remediation_v3_2026-11-22.md`, `pks_vortex_d3_remediation_v4_2026-11-22.md`, plus the measurement JSONs they reference.

---

## Summary

Seven discrepancy entries identified. None changes a classification yet; each is proposed for review with the evidence that would settle it.

| ID | Claim area | Problem class | Discrepancy | Proposed classification |
|----|-----------|---------------|-------------|------------------------|
| V-001 | D4 circulation | Boundary contamination | Passes "wherever winding is 1", but two r=5 readings at steps 20/30 were contaminated (winding 2.0 then 0.0) | PARTIALLY_VERIFIED (claim already scoped; counter-evidence must travel with it) |
| V-002 | v4 headline error | Parameter dependence | "0.0002 at step 200" is true only for N=64/dt=0.0025; dt=0.005 gives 0.0150 at step 200 (and 0.0002 at step 100) | Claim narrowing required: quote configuration |
| V-003 | v1 superseded status | Classification inconsistency | Detector v3 says v1 measurements are superseded, but no SUPERSEDED classification is attached to the v1 artefacts in the registry | SUPERSEDED to be attached to artefacts |
| V-004 | CSV vs manifest coverage | Manifest coverage | evidence/ frame_metrics.csv has 20 data rows per dimension; manifests list 30 frame_files (resolved as 10 plain + 20 timed; residual index mismatch is V-008) | Partially resolved; residual is V-008 |
| V-005 | Mirror staleness | Generation staleness | scripts/evidence/ is generation A (10 frames, 15:45) vs evidence/ generation B (30 frames, 16:05) | HISTORICAL (superseded generation), not divergence |
| V-006 | v4 "improved localization" | Acceptance envelope | Passes C1/C2/C3 but fails C5 (2 ungated holdout failures) and C6 (4 ungated sector degradations); claim scoped to coverage ≳0.9 envelope | PARTIALLY_VERIFIED (operating envelope, not general localization) |
| V-007 | C2 refinement criterion | Evaluator regression | v3 added 64→96 refinement check (neither estimator passes); v4 reports C2 PASS for 48→64 only — the 64→96 direction is absent from the reported C2 and the v4 evaluator code | CONFIRMED EVALUATOR REGRESSION (historical reconstruction complete) |
| V-008 | Manifest checkpoint indices | Manifest coverage (residual) | Manifest metadata.checkpoints.indices = [0–18, 20] (t=1.0) but CSV/timed frames are indices 0–19 (t=0.95); index 19 absent from manifest, index 20 absent from data | UNRESOLVED manifest/data mismatch |

---

## V-001 — D4 scope and contaminated readings

**Original statement (detector v3 §3):** "Circulation Γ = (ℏ/m)·ΣΔφ = 2πℏ/m = h/m exactly whenever the winding is 1."

**Current statement:** D2/D4 pass on the analytical axis (4 radii × 3 slices × 5 steps).

**Supporting evidence:** `pks_vortex_detector_v3_2026-11-22.md` §3 table; winding = 1.0 at r=2,3,4 for all steps and slices.

**Counterevidence:** at r=5, step 20 winding = 2.0 and step 30 winding = 0.0 (the loop reaches r=5 against a box half-width of 6, density ~1e-4, phase noisy). These are outside the "winding is 1" condition, so the claim's own qualifier excludes them — but the contaminated readings must be recorded, not just implied.

**Proposed classification:** PARTIALLY_VERIFIED — the claim as written is defensible; the evidence package must include the two contaminated readings so the boundary of the claim is visible.

**Remaining gap:** none for the claim as scoped; a denser-box run would separate phase noise from boundary effect.

---

## V-002 — v4 headline error is configuration-specific

**Original statement (as summarized in v4 §2):** "At N=64 the fit recovers the vortex to ~0.0002 with R_fit = 2.0000 exactly."

**Current statement:** the 0.0002 figure is the N=64, dt=0.0025, step-200 entry. The N=64, dt=0.005 row at step 200 is 0.0150; the dt=0.005 row reaches 0.0002 at step 100.

**Supporting evidence:** `pks_vortex_d3_remediation_v4_2026-11-22.md` §2 table (N=64 dt=.0025: 0.0000 / 0.0000 / 0.0002; N=64 dt=.005: 0.0000 / 0.0002 / 0.0150).

**Counterevidence:** quoting 0.0002 without the dt qualifier overstates the dt=0.005 case by ~75× at step 200.

**Proposed classification:** claim narrowing required — the claim must carry (N=64, dt=0.0025, step 200).

**Remaining gap:** none; the report itself contains both rows. The risk is in downstream paraphrase.

---

## V-003 — v1 superseded status not attached to artefacts

**Original statement (detector v3 §5):** "The earlier v1 measurements (cores at box corners, windings 0/±1/±3) were artefacts of locating the global density minimum... They are superseded."

**Current statement:** v1 is described as superseded in the detector v3 narrative.

**Supporting evidence:** the narrative is explicit and dated.

**Counterevidence:** no SUPERSEDED classification is recorded against the v1 measurement artefacts in the return registry or atlas; the status exists only in prose.

**Proposed classification:** SUPERSEDED to be attached to the v1 artefacts (and to any v1-derived numbers reused elsewhere).

**Remaining gap:** identify the v1 measurement artefact paths and confirm none are still referenced as current by any consumer.

---

## V-004 — CSV vs manifest coverage discrepancy (explicit, unresolved)

**Original statement:** evidence/ per-dimension manifests list 30 `frame_files`; `frame_metrics.csv` contains 20 data rows per dimension.

**Current statement:** 10 frames per dimension have no metrics row.

**Supporting evidence:** per-dimension manifests (`frame_files` length 30) and `frame_metrics.csv` (20 data rows) in `evidence/simulation_visualization/{1d,2d,3d}/`.

**Counterevidence:** none — this is a coverage gap, not a conflict.

**Proposed classification:** UNRESOLVED coverage discrepancy. Either the CSV is a 20-of-30 subsample by design (then the design must be documented) or the CSV is incomplete.

**Remaining gap:** confirm whether the CSV is intentionally downsampled; if not, the manifest overstates metrics coverage.

---

## V-005 — Mirror staleness (generation A vs B)

**Original statement:** `scripts/evidence/simulation_visualization/` and `evidence/simulation_visualization/` differ in 13 files.

**Current statement:** scripts/ is generation A (2026-11-24 15:45, 10 frames/dimension); evidence/ is generation B (16:05, 30 frames/dimension). The scripts/ copy predates the regeneration and was not refreshed.

**Supporting evidence:** embedded `generated_at` in both manifests; frame counts (10 vs 30); CSV row counts (10 vs 20); GIF hash cross-checks.

**Counterevidence:** none — this is a sync gap, not provenance divergence.

**Proposed classification:** HISTORICAL (superseded generation) for the scripts/ tree; evidence/ is current.

**Remaining gap:** decide whether scripts/ is a stale mirror to refresh or a frozen snapshot to label. No action taken.

---

## V-006 — v4 improvement is operating-envelope-scoped

**Original statement (v4 §2):** circle fitting "confirms the hypothesis" and recovers the vortex to ~0.0002 in the centred case.

**Current statement:** v4 passes C1 (bounded ≤1.0, max 0.547), C2 (48→64 refinement, 0.5023→0.5473), C3 (radius gate 7/7, R ∈ [1.94, 2.17]), but fails C5 (reserved blind holdout: 14 pass, 4 gated-out, 2 ungated failures) and C6 (sector-drop sensitivity: 4 ungated degradations the ±0.35 gate misses).

**Supporting evidence:** `pks_vortex_d3_remediation_v4_2026-11-22.md` §4 acceptance table, §5 operating-envelope table (coverage 0.5→1.8149, 0.6→1.0688, 0.7→0.4199, 0.8→0.5473, 0.9→0.0000, 1.0→0.0897; "needs coverage ≳ 0.9 for sub-0.1 accuracy, degrades through 0.6–0.8, fails below ~0.6").

**Counterevidence:** the two ungated holdout failures and four ungated sector degradations are direct counter-evidence to any general-localization reading; the ±0.35 radius gate also misses R_fit=1.69/error 1.04.

**Proposed classification:** PARTIALLY_VERIFIED — real improvement, scoped to the operating envelope; D3 remains NOT VALIDATED per the report's own disposition.

**Remaining gap:** a residual/conditioning-based gate (instead of fixed ±0.35 tolerance) and a larger-domain run would extend the envelope; both change the experiment, not the estimator.

---

## V-007 — C2 refinement criterion appears to change between v3 and v4

**Original statement (v3 §5):** "The evaluator now checks refinement in both directions (48→64 and 64→96) for both timesteps and both replacement estimators... Neither estimator refines monotonically, so C2 fails for both."

**Current statement (v4 §4):** "C2 refinement 48→64 | PASS (0.5023 → 0.5473)."

**Supporting evidence:** v3 reports C2 failing for both estimators once 64→96 is included; v4 reports C2 PASS for the 48→64 direction only.

**Counterevidence / question:** the 64→96 direction that v3 added is absent from v4's reported C2. Either the v4 evaluator dropped it, or the report only reports the 48→64 subset. The reports do not say.

**Proposed classification:** acceptance-criteria change between v3 and v4 — verify against the actual evaluator scripts (`cpd_vortex_d3_acceptance_2026-11-22.py` vs `cpd_vortex_d3_acceptance_v4_2026-11-22.py`) before accepting v4's C2 PASS.

**Verification (2026-12-11, line-level):** CONFIRMED.

- v3 evaluator (`cpd_vortex_d3_acceptance_2026-11-22.py` lines 127–139): C2 requires both transitions — `ok1` (48→64) and `ok2` (64→96), `c2 &= (ok1 and ok2)`.
- v4 evaluator (`cpd_vortex_d3_acceptance_v4_2026-11-22.py` lines 70–79): the docstring (line 9) claims "both transitions (48->64 and 64->96)", but the code only computes `ok1` (48→64) and applies `c2 &= ok1`. The string "96" appears exactly once in the entire v4 evaluator — in the docstring — and no N=96 data is read in the C2 block.

**Conclusion:** the v4 C2 PASS (0.5023 → 0.5473) is a 48→64-only pass. The v3-added 64→96 transition is absent from the v4 evaluator. Whether this is an intentional scope reduction or a dropped check is not documented. v4 C2 PASS must be labelled as 48→64-only until the evaluator is corrected or the scope reduction is recorded.

---

---

## V-004 Resolution (2026-12-11) — the 30-vs-20 gap is composition, plus a residual index mismatch

**Verified by enumeration** (`evidence/simulation_visualization/{1d,2d,3d}/frames/`):

- 30 actual PNGs per dimension = 10 plain `frame_NNN.png` (indices 000–009) + 20 timed `frame_NNN_tX.XXXs.png` (indices 000–019, t=0.000–0.950).
- Manifest `frame_files` = 30 — matches actual exactly (alternating plain/timed for 000–009, timed-only for 010–019).
- Manifest `frame_metrics` and `frame_metrics.csv` = 20 entries — these cover the 20 timed checkpoints (CSV checkpoint_index 0–19, times 0.0–0.95).

**Conclusion:** the 30-vs-20 gap is explained by composition — 10 plain supplementary snapshots without metrics rows, 20 timed frames with metrics. Not missing frames. However, the manifest does not label the series split, which is what made the counts look like a discrepancy.

**Residual inconsistency (new, V-008):** the manifest's `metadata.checkpoints` records 20 times (0.0–1.0) and indices `[0–18, 20]` — i.e., it includes index 20 (t=1.0) and omits index 19 (t=0.95). The CSV and the timed frames are indices 0–19 (t=0.0–0.95). So the manifest metadata records a t=1.0/index-20 checkpoint that has no frame and no metrics row, and omits index 19 which has both. The manifest metadata and the actual data disagree by one index.

---

## V-008 — Manifest checkpoint index mismatch (new)

**Original statement:** manifest `metadata.checkpoints.indices` = [0,1,...,18,20] (20 entries, skips 19, includes 20); times 0.0–1.0.

**Current statement:** actual data (CSV rows and timed frames) is indices 0–19, times 0.0–0.95.

**Supporting evidence:** `evidence/simulation_visualization/1d/manifest.json` metadata.checkpoints vs `frame_metrics.csv` checkpoint_index column vs actual filenames in `frames/`.

**Counterevidence:** none — this is a direct manifest/data mismatch.

**Proposed classification:** UNRESOLVED manifest/data mismatch. The manifest documents a checkpoint (index 20, t=1.0) that does not exist in the frames or metrics, and omits index 19 (t=0.95) which does.

**Remaining gap:** determine whether the generation wrote 20 checkpoints with an off-by-one in the index list (20 instead of 19) or whether a t=1.0 frame was dropped. Requires the generation script's checkpoint logic — not yet inspected.

---

## V-007 Historical Reconstruction (2026-12-11) — evaluator regression confirmed and attributed

**Commit attribution (git):**

| Evaluator | Last commit | Message |
|-----------|-------------|---------|
| `cpd_vortex_d3_acceptance_2026-11-22.py` (v3) | `9e06858` | D3 remediation revision 3: preserve bisection diagnostics, test the directional assumption |
| `cpd_vortex_d3_acceptance_v4_2026-11-22.py` (v4) | `2a55c5a` | D3 remediation revision 4: circle fitting as a distinct estimator |

The v4 evaluator was authored in `2a55c5a` (2026-11-22 02:57:43 -0600). That commit message's acceptance summary lists "C2 refinement 48->64 PASS" only — not the both-transitions C2.

**Data availability:** neither `quantum_vortex_d3_remediation_v3.json` nor `..._v4.json` contains any N=96 record (0 occurrences of "96"). The 64→96 transition was never measured in the recorded artifacts.

**Conclusion:** the v4 evaluator's C2 is 48→64-only (code: `c2 &= ok1`; "96" appears once, in the docstring). The v3 evaluator's C2 is both-transitions (`c2 &= (ok1 and ok2)`). The v4 result is a valid historical pass for its actual 48→64 criterion; it is not evidence of 48→64→96. The docstring's "both transitions" claim is stale relative to the code. Intentional scope reduction vs accidental drop cannot be fully determined from the commit alone — the commit message lists only 48→64, which is consistent with either.

**Remaining gap:** inspect the v4 generation script's C2 logic and the pre-v4 evaluator lineage to determine whether the 64→96 check was intentionally dropped or lost. Not yet done.

---

---

## Targeted Examinations B and C (2026-12-11)

### B. V-002 parameter sensitivity — centred time evolution evidence table

From `pks_vortex_d3_remediation_v4_2026-11-22.md` §2 (centred time evolution, circle-fit centre error vs step):

| Run | step 0 | step 100 | step 200 |
|-----|-------:|---------:|---------:|
| N=48, dt=0.005 | 0.0231 | 0.1451 | 0.0937 |
| N=48, dt=0.0025 | 0.0231 | 0.0420 | 0.1451 |
| N=64, dt=0.005 | 0.0000 | 0.0002 | 0.0150 |
| N=64, dt=0.0025 | 0.0000 | 0.0000 | 0.0002 |

Parameter dependence is explicit: the 0.0002 headline occurs at (N=64, dt=0.0025, step 200) and at (N=64, dt=0.005, step 100); the dt=0.005 N=64 case degrades to 0.0150 at step 200. N=48 never reaches 0.0002. A general accuracy claim is not supported; the claim is configuration-scoped (V-002).

### C. V-006 operating envelope — demonstrated vs fitted

From `pks_vortex_d3_remediation_v4_2026-11-22.md` §5 (accuracy by angular coverage):

| coverage | n | max error | mean error |
|---------:|--:|---------:|-----------:|
| 0.5 | 2 | 1.8149 | 1.8149 |
| 0.6 | 6 | 1.0688 | 0.6215 |
| 0.7 | 8 | 0.4199 | 0.3711 |
| 0.8 | 20 | 0.5473 | 0.3166 |
| 0.9 | 2 | 0.0000 | 0.0000 |
| 1.0 | 10 | 0.0897 | 0.0312 |

**Characterization:** the ~0.9 boundary is data-derived from a swept coverage grid (6 points, 0.5–1.0), not fitted to a single threshold — error falls sharply between 0.8 (max 0.5473) and 0.9 (max 0.0000). But the sweep is coarse and the boundary cells are thin (0.9 has n=2; 1.0 has n=10). So it is a **demonstrated operating condition within the tested grid**, with thin sampling at the boundary — not a universal threshold and not a fitted cutoff. The report's own wording ("needs coverage ≳ 0.9 for sub-0.1 accuracy, degrades through 0.6–0.8, fails below ~0.6") matches the table. Whether the coverage values were designed or incidental is not documented in the report.

---

---

## Documentation findings (2026-12-11) — recorded separately from P1 discrepancies

These are documentation-coverage findings, not vortex discrepancies. They are recorded here so the three findings are not collapsed into one "documentation gap."

### D-001 — README integrity: VERIFIED

The base `README.md` (59,664 B, 468 lines) is an asset and status index, not a benchmark or timing report. Checked:

- 56 distinct file-like references resolve to existing files (bare filenames resolve under their actual directories, e.g. `nvidia_validation/domain27_zero_floor/`, `pks_research_index/`).
- `cpd_producer_inventory.md` and `cpd_consumer_inventory.md` exist (165,089 / 58,727 B) and are accurately described as having zero `domain27` rows.
- `pix2text_extraction_report.json` (375 B) contains exactly three entries, each with `"error": "'Page' object is not subscriptable"` — the README's characterization is accurate.
- Vortex revision 4's limitations in the README (§3.4: passes C1/C2/C3, fails blind holdout and sector-drop, coverage ≥ 0.9 envelope) agree with V-006.
- No benchmark timing or speedup claims appear in the README (no matches for timing/speedup/crossover/g9l/clock_state).

**Conclusion:** the README is not the source of any benchmark discrepancy. Its references resolve; its two cautionary descriptions match the artifacts.

### D-002 — Documentation coverage gap: OPEN (discoverability, not missing experiments)

The benchmark reports exist under `benchmarks/priority2/` (crossover_report.md, g9l/g9m/g9n reports, clock_state), but the base README does not expose that research branch. This is a discoverability issue, not evidence of missing experiments.

**Future documentation action (not during forensic examination):** add a README pointer to the `benchmarks/priority2/` branch and its reports. The README is not to be modified during the forensic examination; the action is deferred and recorded here.

### D-003 — Priority 2: benchmark claim reconstruction (next substantive investigation)

Structured per the examination table (Population A/B scripts+commits+raw observations; execution scope kernel-only vs end-to-end; initialization cold/warm/cached plans; hardware identity/clocks/runtime; CPU baseline revision/config/path; statistical method samples/pairing/CI; independent recalculation). Original reported speedups are preserved even if recalculation differs. A report can be internally consistent without its underlying scientific claim being independently established. Populations remain separate until a defensible relationship is established.

---

## What this list does not do

- It does not change any classification in the atlas or return registry.
- It does not modify any report.
- It does not resolve V-004 or V-007; both require a decision (documented subsample vs incomplete CSV; evaluator diff) that is a separate, authorized step.

## Next

1. Verify V-007 by diffing the two acceptance evaluators (read-only).
2. Resolve V-004 by checking whether the CSV downsampling is documented anywhere.
3. After V-001–V-007 are dispositioned, extend the same method to priorities 2–5 (benchmarking, CUDA execution, numerical physics, asset generation).
