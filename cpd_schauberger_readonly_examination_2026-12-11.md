# Schauberger Research — Read-Only Examination & Inventory (2026-12-11)

**Status:** READ-ONLY examination and inventory. This document does **not** modify, reclassify, or replace any prior report. It records what is on disk, what was actually read/verified this session, and what remains inventoried-only. It is **not** a completed examination of all 48 source files, 92 PKS index entries, or 10 PDFs — those are inventoried, not individually read.

Governance honored: no new solver, no benchmark, no modifications to existing reports, no classification changes.

---

## 1. Corpus inventory (actual disk)

### 1.1 `schauberger_sources_2026-11-22/` — 48 files, 20.96 MB
- 10 indexed source PDFs/HTML: `arxiv_1711.02814_yui.pdf`, `arxiv_2001.01616_galantucci.pdf`, `arxiv_2108.04013_lyra.pdf`, `arxiv_2211.01560_vortex_rings.pdf`, `arxiv_2607.22244_turbulence.pdf`, `arxiv_cond-mat_0102003_fetter.pdf`, `arxiv_cond-mat_9806038_dalfovo.pdf`, `arxiv_cond-mat_9906144_castin_dum.pdf`, `donepudi_2024_physics_of_fluids.pdf`, `fetter_vortices_yale.pdf`.
- Patent/source HTML: `patent_AT138296B.html`, `patent_GB1084286A.html`, `schaubergerfiles_vortex.html`, `tudelft_thesis_record.html`, `wolfram_coordinate_systems.html`, `wolfram_vector_analysis.html`.
- PKS extracted text / blocked captures: `pks_ei-kurve_extracted_text.md`, `pks_patent_inventory_extracted.md`, `pks_viktor_biography_extracted.md`, `pks_walter_biography_extracted.md`, plus `*_BLOCKED_js_challenge.html` / `pks_ei-kurve_retry_BLOCKED_js_challenge.html` (JS-challenge captures), `pks_url_histories.json`, `_manifest.json`.

### 1.2 `pks_research_index/` — 92 files, 4.93 MB
Key math/research artifacts: `pks_equation_audit.json` (8,371 B), `pks_equation_inventory.json` (4,263 B), `pks_geometry_inventory.json` (2,094 B), `pks_printed_math_recovery_2026-11-22.md` (6,030 B), `pks_reconstruction_report.md` (6,790 B), `pks_source_provenance.json`, `pks_citation_index.json/.md`, `pks_claim_evidence_matrix.csv`, `pks_capture_content_index.json`, `pks_capture_fetch_log.csv`, `pks_sampling_frame.json`, `pks_retrieved_references_2026-11-22.json`, `pks_temporal_change_map.csv` (361,986 B), `pks_temporal_claim_history.csv`, `pks_temporal_content_diffs.json`, `quantum_vortex_core_analysis.json` (1,550 B), `quantum_vortex_domain_experiment.json` (cited by the 2026-11-23 comparison), and the `pks_vortex_d3_remediation` v1–v4, `pks_vortex_detector_v3`, `pks_vortex_gate1_d3`, `pks_vortex_gate_derivation`, `pks_vortex_regularized` series.

> Size note: the memo quoted ~19.99 MB / ~4.71 MB; actual disk is 20.96 MB / 4.93 MB. File counts (48 / 92) match exactly. The delta is MB-vs-MiB and/or manifest inclusion.

### 1.3 The three prior reports (preserved, untouched)
- `cpd_schauberger_research_atlas_2026-11-22.md` — 23,896 B, 470 lines (memo cited 471; off by one).
- `cpd_vortex_provenance_2026-11-22.md` — 13,946 B (memo cited 13,740 chars; bytes-vs-chars).
- `cpd_vortex_fluid_vs_quantum_comparison_2026-11-23.md` — 5,863 B (memo cited 5,685 chars; bytes-vs-chars).

---

## 2. Core mathematical artifacts VERIFIED on disk this session

### 2.1 `pks_research_index/pks_equation_audit.json` — equation findings preserved (exact)
| ID | Finding | Status (on disk) |
|----|---------|-----------------|
| PKS-EQ-03 | `xy = 1` (equilateral hyperbola) | **ALGEBRAICALLY_VERIFIED** — "an algebraic identity, not a physical law" |
| PKS-EQ-04 | `x̄ = ±sqrt(1/(z0−ȳ sinα)² − (ȳ cosα)²)`, half-branch | **ALGEBRAICALLY_VERIFIED_UNDER_STATED_INPUTS** (high confidence after printed recovery) |
| PKS-EQ-05 | Egg-profile closure (Eq. 2 parametrisation) | **CLOSURE_PROVEN** — endpoints coincide, gap/ε = 1.601886 constant, removable singularities r→1/z0 = 7/6, radicand ≥ 0 (min 0.163265306) |
| PKS-EQ-07 | `z0 = 6/7` (z1=1, z2=2) | **ALGEBRAICALLY_VERIFIED_UNDER_STATED_INPUTS** |
| PKS-EQ-08 | `tan α = 1/7` → α = 8.130102354° | **ALGEBRAICALLY_VERIFIED_UNDER_STATED_INPUTS** |
| PKS-EQ-09 | `tan α = −4/7` → α = −29.744881297° | **SIGN_CONVENTION_UNRESOLVED** (disagrees with EQ-08 unless α entered opposite sign; source says α "wird negativ eingesetzt"; needs page-8 diagram) |
| PKS-EQ-10 | Volume: printed 5.986906816, closed-curve integral 7.736654, source 0.4045 | **DISCREPANCY_PRESERVED** (three-way; not forced) |

7 checks; 4 agree, 3 flagged/disagreed. EQ-09 and EQ-10 are **preserved open**, not reclassified.

### 2.2 `pks_research_index/pks_geometry_inventory.json` — geometries and the open discrepancy
- **GEO-A** Walter egg curve: rotate `xy=1` about y → hyperbolic cone; project hyperbolic spiral; intersect inclined plane. Construction high; explicit/parametric equations partial.
- **GEO-B** Donepudi hyperbolic funnel: `z = 0.079 / r²`; regimes Straight / Twisted Schauberger; high confidence.
- **GEO-C** Elliptic-coordinate vortex: closed elliptic streamlines; exact nonlinear solution of compressible Euler (arXiv:2108.04013 Lyra); high.
- **open_discrepancy (OPEN):** GEO-A's `xy=1`-rotated surface is **not demonstrably the same** as GEO-B's `z = 0.079/r²`. Unresolved: coordinate mapping, exponent, dimensional scaling, surface definition. Possible explanations: different hyperbolic geometry / later engineering adaptation / coordinate transformation / shared description only.
- **comparison_plan:** geometry-only analytical → classical Navier–Stokes → Gross–Pitaevskii (separate branch).
- **separation_rule:** new Schauberger hypotheses must not be merged into existing quantum-solver evidence.

### 2.3 `pks_research_index/pks_printed_math_recovery_2026-11-22.md` — printed authority
- Source: `Berechnung_Ei-Kurve.pdf` — Harthun & Rennert, *Die Ei-Kurve als Schnitt des Hyperbolischen Kegels*; archived capture SHA-256 `ec4358df4aabe6f5c588…`, 157,656 B, **byte-identical across 2020-10-29 / 2024-04-15 / 2026-07-11 captures** (fixed reference, not a moving target).
- Recovered Eq. (1) (EQ-04, high confidence), Eq. (2) parameterisation (supersedes glyph fragments), and the unnumbered Volume equation (page 9; source states V = 0,4045 for the "Oktav-Ei", z1=1, z2=2, unit 0→1 = 1 cm ⇒ cm³).
- Eq. (2) closure **PROVEN** (endpoint gap/ε = 1.601886 at every scale; analytic r* = 1.6018862051; removable singularities r→7/6; radicand non-negative). 
- Volume: **three-way disagreement preserved** (printed 5.9869…, closed-curve 7.736654, source 0.4045) — requires page 7–8 diagram conventions.
- Pages read visually: 6, 7, 9. **Page 8 not recovered** (rate-limited) — still on text-layer transcription. This is the missing printed diagram blocking EQ-09 and the volume reconciliation.

### 2.4 `pks_research_index/quantum_vortex_core_analysis.json` — Referent B core
Vortex-core density at origin 0.25197943642298104; circulation h/m = 6.283185307179586; frames 0–40 with quantization_ratio (1.0, 8.0, 0.0). This is the **QuantumLab phase-winding** implementation (Referent B), not Referent A.

### 2.5 The angular-coverage hypothesis (in the 2026-11-23 comparison, preserved)
Half-width L vs angular coverage / centre error / domain exits: L=6 → 0.75–1.00, error up to **0.5473**, exits 7–9; L=8 → 1.0000 (all 7), ≤ **0.0534**, exits 0; L=12 → 1.0000, ≤ **0.0394**, exits 0. The comparison cites `pks_research_index/quantum_vortex_domain_experiment.json` (fresh re-run) and the d3-remediation/detector/gate series. EQ-09 resolution is **blocked on the missing printed diagram**; EQ-10 `DISCREPANCY_PRESERVED` is recorded as **existing counter-evidence**.

---

## 3. The four distinct claims (must not collapse)

1. `xy = 1` is a valid **algebraic identity** (EQ-03, verified) — not a physical law.
2. The Tonal Law's proposed **universal physical interpretation** is a separate **hypothesis**.
3. The egg-curve construction is a **geometric derivation** (GEO-A; closure proven for the parametrisation).
4. The performance of an actual egg-shaped hydraulic apparatus is an **experimental question**.

These are four different claims at four different evidence tiers.

---

## 4. Vortex provenance (Referent A vs Referent B) — preserved
- **Referent A** (introducing usage; Kbro1989, intended, omitted from the PR): Viktor Schauberger's natural fluid flow — fish holding station in moving streams, centripetal flow, egg geometry, implosion not explosion, a flow form not a topological defect.
- **Referent B** (merged, now in the repository): quantum topological defect — phase winding of a condensate order parameter, density-depleted core, quantized circulation. Legitimate physics; should keep its name.
- The provenance report's remedy: a **second, distinct representation** of Referent A (a geometric model of the Referent-A flow form as a field on the same grid), **not** a rename or replacement of Referent B. A passing quantum winding test does **not** validate a Schauberger hydraulic mechanism.

---

## 5. Patent status — corrected
- **AT 196680** ("Pipeline for liquid and gaseous media"): filed 1951-05-30, published 1957, issued 1958-03-25; co-inventors Viktor and Walter Schauberger; egg-shaped (several arcs, indentation), screw/helically wound, twisted before coiling; purpose = prevent encrustation / reduce flow losses. Construction, not performance.
- **AT 134543** (Conduction of Water in Tubes & Channels, 1933): corroborated by secondary sources.
- **AT 113487** (river regulation) and **AT 138296** (water conduction): now **identifiable** in the corpus — `schaubergerfiles_vortex.html` contains 113487 (10×) and 138296 (8×); `patent_AT138296B.html` contains 138296 (39×); `pks_url_histories.json` and `schaubergerfiles_vortex.html` contain "121" (32× / 3×). `pks_patent_inventory_extracted.md` (8,642 chars) is the patent inventory. The Schauberger Files source manifest reports a larger archive (121 indexed source records per the memo; the "121" figure is present in the manifests — exact record semantics to be confirmed by reading them). **Official legal-status verification remains a separate question.**
- `pks_url_histories.json` (30,126 chars) and `pks_source_provenance.json` (2,982 B) are present for source/provenance tracing.

---

## 6. The unresolved geometric correspondence (the research question)
GEO-A (`xy=1` rotated → hyperbolic cone → inclined-plane egg section) vs GEO-B (`z = 0.079/r²`, Donepudi 2024). **Not the same surface by visual resemblance.** Required reconciliation: coordinate mapping, exponent differences, dimensional scaling, surface definition; reconstruct both surfaces in compatible coordinates and compare geometric invariants. Whether the later funnel is an engineering adaptation or an independently specified geometry remains open.

---

## 7. Seven-family examination plan (read-only, next)

| Family | Existing material | Target |
|--------|-------------------|--------|
| A. Viktor | biography, patents, hydraulic material | original observations/mechanisms |
| B. Walter | biography, Ei-Kurve, Tonal Law | mathematical construction |
| C. Egg geometry | PKS equations/diagrams | independent geometric derivation; resolve EQ-09 (page-8 diagram); reconcile volume |
| D. Hydraulic apparatus | AT 113487/134543/138296/196680, GB1084286A | actual construction and claimed function; legal status separate |
| E. Modern CFD | TU Delft, Donepudi 2024 | measured regimes / numerical models |
| F. Classical vortices | Euler, Navier–Stokes, elliptic vortices | independent physical comparison |
| G. Quantum fluids | BEC, GP, turbulence, vortex rings | genuine mathematical correspondence (separate branch; do not merge) |

Preserve the distinction: **original source** → **extracted transcription** → **mathematical reconstruction** → **experimental evidence**.

## 8. Next steps (read-only; no new solver/benchmark; no report modifications)
1. Complete the inventory and mark each item read vs indexed (this document is the inventory core; the 48/92/10 are not all individually read).
2. Recover page 8 of the Ei-Kurve to resolve EQ-09 and the volume three-way disagreement.
3. Reconstruct the egg geometry (GEO-A) and reconcile against GEO-B `z = 0.079/r²` in compatible coordinates.
4. Reconstruct patent geometry (113487/134543/138296/196680, GB1084286A); separate legal-status verification.
5. Revisit the quantum comparison — preserve Referent A/B, the angular-coverage hypothesis, counter-evidence, and all unresolved discrepancies; do not restart or reclassify.
6. Build the comparative mathematical map: shared / analogous / physically different / testable.

---

## 9. Honesty statement
This session **read/verified**: the two directory inventories (48 / 92 files, sizes), `pks_equation_audit.json`, `pks_geometry_inventory.json`, `pks_printed_math_recovery_2026-11-22.md`, `pks_research_index/quantum_vortex_core_analysis.json`, key findings via grep in the three prior reports, and patent-number presence in `schaubergerfiles_vortex.html` / `patent_AT138296B.html` / `pks_url_histories.json`. It did **not** individually read all 48 sources, all 92 index entries, all 10 PDFs, or the full bodies of the Wolfram/TU Delft/Schauberger-Files HTMLs. This is an inventory + core verification, not a completed examination.

---

## Related Artifacts (preserved, not modified)
- `cpd_schauberger_research_atlas_2026-11-22.md`, `cpd_vortex_provenance_2026-11-22.md`, `cpd_vortex_fluid_vs_quantum_comparison_2026-11-23.md`
- `pks_research_index/pks_equation_audit.json`, `pks_geometry_inventory.json`, `pks_printed_math_recovery_2026-11-22.md`, `quantum_vortex_core_analysis.json`, `pks_patent_inventory_extracted.md`, `pks_url_histories.json`
- `schauberger_sources_2026-11-22/` (48 files), `pks_research_index/` (92 files)
- Prior synthesis: `cpd_schauberger_vortex_research_synthesis_2026-12-11.md` (this examination supersedes its scope claim but does not edit it)


---

## 10. Alternate-source recovery record (2026-12-11)

**Source:** independently hosted copy of Harthun & Rennert, *Die Ei-Kurve als Schnitt des Hyperbolischen Kegels — Das „Tongesetz" nach Walter Schauberger* (10 pages).
**URL:** https://s189c2d64cae2addb.jimcontent.com/download/version/1743585541/module/18491451225/name/Die%20Ei-Kurve%20als%20Schnitt%20des%20Hyperbolischen%20Kegels.pdf
**Retrieved:** 2026-12-11. **Document identity:** Norbert Harthun & Ines Rennert; pages 6–9 carry the equations, Bild 5 (p.8), and the volume section (p.9). Bibliographic refs [1]–[8] (Schauberger 1972; Harthun 1972/1973; Riffer 1973; Kirfel 1976/1978; v. Hasselbach 1982/1990; Radlberger 1999, ISBN 3-9500686-1-9).

**What the alternate source establishes (text recovery — NOT a byte-for-byte page-image recovery):**
- **Two-Punkte-Form** (heights z1,z2 of the sharp P1 / blunt P2 vertices given): `z0 = (z1²+z2²)/(z1+z2)` and `tanα = −z1z2(z2−z1)/(z1+z2)`. (The PDF text layer garbles the math typography; these are the transcribed forms — the page image should be consulted for exact typography.)
- **Punkt-Anstiegsform A** (z1 of P1 and α given): angle α **wird negativ eingesetzt** (entered negative).
- **Punkt-Anstiegsform B** (z2 of P2 and α given): angle α **wird negativ eingesetzt**.
- `z1 = 1/y1`, `z2 = 1/y2` (Tongesetz y·z = 1 in the y-z plane).
- Oktav-Ei: z1 = 1, z2 = 2 (octave frequency ratio).
- **Bild 5** (p.8): Spitzer (P1) and stumpfer (P2) Hauptscheitel.
- **Volume** (p.9): solid-of-revolution formula; for the Oktav-Ei, **V = 0.4045**; unit 0→1 = 1 cm ⇒ cm³ (dm ⇒ dm³ = L, etc.).

**Reconciliation required — page recovery does NOT automatically resolve EQ-09:**
For z1 = 1, z2 = 2, the alternate Two-Punkte-Form gives:
- z0 = 5/3 ≈ 1.6667 (vs the audit's EQ-07 z0 = 6/7 ≈ 0.8571);
- tanα = −2/3 ≈ −0.6667 (vs the audit's EQ-08 +1/7 ≈ +0.1429 and EQ-09 −4/7 ≈ −0.5714).

So **both z0 and tanα differ**, and the sign convention differs (the alternate source enters α negative; the audit's EQ-08 is positive). This indicates different parametrizations and/or different coordinate definitions for z1,z2,z0,α — not a transcription error to be forced into agreement. The exact Eq (5)/(6) point-slope algebra is garbled in the PDF text layer and must be read from the page image.

**Volume — three independent evidence streams, do not force agreement:**
1. Published formula / stated result: V = 0.4045 (alternate source, p.9).
2. Independent solid-of-revolution integration from the reconstructed curve (to be computed).
3. Previously recovered closed-curve volume: 7.736654 (and printed 5.986906816 from the earlier recovery) — the DISCREPANCY_PRESERVED record.

The closure proof (EQ-05) does not by itself resolve the volume discrepancy.

**Governance:** this record establishes that the missing mathematical TEXT is recoverable from an alternate source. It does **not** establish that the original printed page image is recovered byte-for-byte. The original frozen findings (`pks_equation_audit.json`, `pks_geometry_inventory.json`, `pks_printed_math_recovery_2026-11-22.md`, and the three prior reports) remain **intact and unmodified**.

**Next steps (reconciliation, not simulation):**
1. Recover/read page 8 (Bild 5) and page 9 from the alternate source's page images; fix the exact two-point and point-slope typography.
2. Reconcile the alternate Two-Punkte-Form (z0=5/3, tanα=−2/3, α negative) against the audit (z0=6/7, tanα=+1/7/−4/7) by establishing the precise coordinate definitions and source inputs for z1,z2,z0,α in each construction.
3. Reconstruct GEO-A from the actual cone and cutting-plane equations (z0, α, z1, z2).
4. Independently integrate the solid of revolution to produce stream 2; compare with streams 1 and 3 without forcing agreement.
5. Compare GEO-A with GEO-B (`z = 0.079/r²`) only after transforming both into compatible coordinates.


---

## 11. Correction record — Form B sign error (2026-12-11)

**Source:** fully-indexed copy of Harthun & Rennert, *Die Ei-Kurve als Schnitt des Hyperbolischen Kegels* (same Jimdo PDF), preserving page 8 and equations (3)–(6).

**Printed equations (recovered):**
- (3)  `z0 = z1 − (1/z1)·tanα`
- (4)  `z0 = z2 + (1/z2)·tanα`

For the octave example z1 = 1, z2 = 2, tanα = −2/3:
- (3): `z0 = 1 − (−2/3)/1 = 1 + 2/3 = 5/3`
- (4): `z0 = 2 + (−2/3)/2 = 2 − 1/3 = 5/3`

**Both close exactly to z0 = 5/3.** Back-solving tanα from each also gives −2/3.

**What this corrects:** the prior GEO-A reconstruction (§3) recorded "Form B does not close under the same reading." That was **my sign-convention error**, not a source-equation discrepancy: I had used the guessed point-slope form `tanα = −(z0−zv)/zv`, which does not match the printed forms. With the printed (3)/(4), Form B closes. **Form B is therefore NOT an unresolved source-equation failure** and should not remain classified as one.

**Governance:** the original reconstruction is preserved as a historical examination (unedited); this correction supersedes its Form B classification. Append-only; no prior file modified.

**Updated conclusions:**
1. Form A closes algebraically under the negative-angle convention. (stands)
2. Form B also closes — the earlier "does not close" was my sign error, not a source-equation discrepancy. (corrected)
3. The two constructions are **not** equivalent under simple similarity transformations; general coordinate equivalence remains untested. (stands)

**Source-confirmed geometry (Bild 3/5):** Bild 3 = the new 3D coordinate system — x,y are coordinates in the cutting plane; z0 = plane ∩ z-axis; α = plane angle to the horizontal; original hyperbola `z = 1/y`; cone = rotate the positive branch about the y-axis. Bild 5: P1 = pointed apex, P2 = blunt apex.


---

## 12. Gap-fill status (2026-12-11)

**Method:** pymupdf direct text extraction of the downloaded PDF (pages 5, 8, 9). `vision_analyze` was attempted but is **blocked this session (insufficient credits for the vision model)**, so page-image reading (Bild 3 plane equation, clean volume formula) is unavailable. Text-layer math is partly garbled.

**FILLED this pass:**
- **Eq (3)/(4) / Form B gap CLOSED** (see §11). The printed forms `z0 = z1 − (1/z1)tanα` and `z0 = z2 + (1/z2)tanα` both give **z0 = 5/3** for z1=1, z2=2, tanα=−2/3; verified. Form B is not an unresolved source-equation failure.
- **Source Two-Punkte-Form confirmed (p.8):** `z0 = (z1²+z2²)/(z1+z2)`, `tanα = −z1z2(z2−z1)/(z1+z2)`. The (3)/(4) forms are algebraically equivalent rearrangements (verified: z1−(1/z1)tanα ≡ (z1²+z2²)/(z1+z2) given that tanα; likewise for z2).
- **Coordinate dictionary (from p.5/p.8 text):** x,y are coordinates in the cutting plane; z0 = plane ∩ z-axis; α = plane angle to the horizontal; original hyperbola `z = 1/y`; cone = rotate the positive branch about the y-axis; P1 pointed / P2 blunt apex (Bild 5); z1=1/y1, z2=1/y2; Oktav-Ei z1=1,z2=2; α entered negative in point-slope forms.

**STILL OPEN (precisely bounded):**
- **Exact Eq (5)/(6) point-slope parsing:** text-layer math garbled; the (3)/(4) forms are the reliable ones. Not separately asserted.
- **Volume formula:** garbled. An attempted parse `V = (π/cosα)[ 1/((z1z0−tanα)(z2z0+tanα)) − (1/3)(1/z1³+1/z2³) ]` with z0=5/3, tanα=−2/3 yields a **negative** value (impossible for a volume) → the parse is **not trusted**; **no volume asserted**.
- **Independent solid-of-revolution integration:** requires the clean volume formula / pinned curve → blocked.
- **Reconciliation of published 0.4045 vs closed-curve 7.736654 vs printed 5.986906816:** pending the clean formula.
- **Blocker:** `vision_analyze` insufficient-credits (model google/gemini-3.6-flash) → page-image reading unavailable. Needs credit top-up or a clean formula extraction to finish the cone/plane intersection and volume reconciliation.

**Net:** Eq (3)/(4)/Form B gap and the coordinate dictionary are filled; the volume-formula gap and independent integration remain open and precisely bounded — no fabricated volume. Append-only; prior files unmodified.


---

## 13. Volume-formula recovery, arithmetic verification, and independent-integration test (2026-12-11)

**Recovered equation** (from a searchable transcription of the original Harthun–Rennert paper, scribd doc 34871218):
`V = (π/cosα) [ (z1+z2) / ((z1·z0 − tanα)(z2·z0 + tanα)) − (1/3)(1/z1³ + 1/z2³) ]`

**Exact substitution (Oktav-Ei):** z1 = 1, z2 = 2, z0 = 5/3, tanα = −2/3, cosα = 3/√13.
**Computed result:** V = 0.4045419071121059 → **matches published 0.4045 to 4 decimal places.** (Recomputed this session.)

**REJECTED formula preserved as historical evidence (do not repair by sign changes):** an earlier parse
`V = (π/cosα)[ 1/((z1z0−tanα)(z2z0+tanα)) − (1/3)(1/z1³+1/z2³) ]` (missing the `(z1+z2)` numerator factor)
yielded a **negative** value for the same substitution — impossible for a volume. That parse is rejected and retained; the recovered equation's `(z1+z2)` numerator is what makes it positive. Sign-flipping the rejected form to force a plausible answer is forbidden.

**Independent geometric-integration test (does the formula FOLLOW from the geometry?):**
Attempted `V = π∫ x² dy` from the explicit form Eq (1), `x² = (1/cos²α)/(z0−y sinα)² − y² cos²α`, under a simple **meridional** model (x = radius, y = axial). Result: **V = 0.678809 ≠ 0.4045.** So the formula is **not yet shown to follow from that simple geometry**; the inclined-plane / correct-axis model (Bild 3, which the `1/cosα` factor implies) is still required. Arithmetic reproduction ≠ independent geometric integration.

**Qualification:** the arithmetic reproduction is not an independent geometric integration; the recovered equation still needs visual confirmation against the original page 9 (vision_analyze blocked — insufficient credits). 

**Still unexplained (not closed):** closed-curve volume **7.736654**; printed **5.986906816**. The three historical values remain unreconciled.

**Updated status:**
| Component | Status |
|-----------|--------|
| Form A/B, Two-Punkte-Form, negative-angle convention | Verified |
| Original volume equation | Recovered from transcription (visual confirmation vs p.9 pending) |
| Oktav-Ei volume | Independently recalculated (arithmetic) = 0.4045419071, matches 0.4045 |
| Published 0.4045 | Reproduced (arithmetic) |
| Independent geometric integration | **Not established** — simple meridional model gives 0.6788 ≠ 0.4045; inclined-plane model (Bild 3) pending |
| Closed-curve 7.736654 / printed 5.986906816 | Still unexplained |
| Three historical values | Unreconciled |

Append-only; prior files unmodified; the rejected formula and its negative result are retained above.
