# GEO-A Independent Reconstruction (read-only w.r.t. existing research)

**Date:** 2026-12-11
**Status:** RECONSTRUCTION ATTEMPT. Does not modify prior reports or frozen findings. The four possible outcomes are deliberately left open — this document does **not** select one.
**Scope:** reconstruct the Walter Schauberger egg construction (GEO-A) independently from the recovered alternate source, without importing the audit's existing equations (EQ-03/07/08/09), and test whether the alternate construction is geometrically equivalent to the audit construction.

**Hard constraints observed:** no equivalence/inconsistency/erroneous classification until coordinate systems and constructions are reconstructed independently; parameterization change ≠ geometric change; numerical disagreement alone cannot establish sameness; Viktor and Walter kept distinct.

---

## 1. Source geometry (recovered, with a named page-image dependency)

The alternate source (Harthun & Rennert, *Die Ei-Kurve als Schnitt des Hyperbolischen Kegels*) recovers:
- The Tongesetz `y·z = 1` in the y-z plane; `z1 = 1/y1`, `z2 = 1/y2`.
- Rotating the **positive branch** about the **y-axis** yields a **hyperbolic cone**; a plane cuts it in the **Ei-Kurve**.
- The cutting plane is specified by **z0** (where it cuts the axis) and **α** (inclination to the horizontal); in the point-slope forms **α is entered negative** ("wird negativ eingesetzt").
- **Bild 5** identifies the sharp vertex **P1(y1,z1)** and blunt vertex **P2(y2,z2)**; the Oktav-Ei uses z1=1, z2=2 (octave).

**Named blocker:** the source introduces a *new 3D coordinate system (x;y;z)* (Bild 3) that is not fully recoverable from the text layer. Which axis is the cone axis (y vs z), the sign/orientation of z, and exactly where z0 sits (axis intersection vs something else) must be pinned from **Bild 3/5/6 page images**. The equations below are therefore reconstructed under explicitly stated provisional geometry; the definitive coordinate dictionary requires the page images.

## 2. Coordinate dictionary (as the source defines; items marked ▲ need page image)

| Symbol | Meaning (per source) | Status |
|--------|---------------------|--------|
| y, z | Tongesetz plane coordinates; `y·z = 1` | clear |
| y1, z1 | P1 sharp vertex; `z1 = 1/y1` | clear |
| y2, z2 | P2 blunt vertex; `z2 = 1/y2` | clear |
| z0 | plane ∩ axis (Schnitthöhe) | ▲ exact axis/orientation from Bild 3 |
| α | plane inclination to horizontal; **entered negative** in point-slope forms | clear convention; ▲ which axis it is measured from |
| Oktav-Ei | z1=1, z2=2 | clear |
| unit | 0→1 = 1 cm ⇒ cm³ (dm ⇒ dm³ = L) | clear |
| cone axis | y (per "rotate about the y-axis") | ▲ confirm in 3D system (Bild 3) |

## 3. Independent derivation (does not import the audit's equations)

The alternate source's own **Two-Punkte-Form** is used as the reconstruction target (it is the source's relation, not the audit's):
- `z0 = (z1² + z2²)/(z1 + z2)`
- `tanα = −z1z2(z2 − z1)/(z1 + z2)`

Algebraic consistency with the point-slope forms (reading `tanα = −(z0 − z_v)/z_v`, α negative):
- **Form A (P1, z1):** `−(z0 − z1)/z1` with z0=5/3, z1=1 → **−2/3** = tanα ✓
- **Form B (P2, z2):** `−(z0 − z2)/z2` with z0=5/3, z2=2 → **+1/6** ≠ tanα (−2/3) ✗

So the Two-Punkte-Form is internally consistent with form A under the negative-α convention, but **form B does not close under the same reading**. The exact Eq (5)/(6) algebra is garbled in the PDF text layer; **form B requires the page image**. This is recorded as an open item, not forced.

A full cone/plane intersection derivation (yielding the curve and then the volume) requires the pinned coordinate dictionary (§2 ▲) — i.e., the page images. It is **not** fabricated here.

## 4. Numerical reproduction (octave example z1=1, z2=2)

From the alternate Two-Punkte-Form:
- **z0 = (1+4)/(1+2) = 5/3 ≈ 1.6667**
- **tanα = −(1·2·1)/(3) = −2/3 ≈ −0.6667**

These reproduce the alternate source's stated values (and match form A above). The existing audit has z0 = 6/7 and tanα = +1/7 (EQ-08) / −4/7 (EQ-09).

## 5. Surface reconstruction

The cone is a surface of revolution of the positive Tongesetz branch about the y-axis: r = |z| = 1/|y| ⇒ r·y = 1 (y>0), i.e. y = 1/r. The Ei-Kurve is its intersection with the inclined plane. The exact surface parametrization and the plane equation in the 3D (x,y,z) system depend on the pinned axis/orientation (§2 ▲); the shape (a hyperbolic funnel, y ~ 1/r) is clear, the exact parametrization is provisional pending Bild 3.

## 6. Volume integration — three streams, do not force agreement

1. **Published formula / stated result:** V = 0.4045 (alternate source, p.9; Oktav-Ei).
2. **Independent solid-of-revolution integration** from the reconstructed curve: **blocked** — requires the pinned curve/coordinate dictionary (page image). Not fabricated.
3. **Previously recovered closed-curve volume:** 7.736654 (and printed 5.986906816 from the earlier recovery) — the DISCREPANCY_PRESERVED record.

The closure proof (EQ-05) does not by itself resolve the volume discrepancy. Independent integration is queued once the curve is pinned.

## 7. Transformation test (alternate vs audit)

Computed under simple maps:
- Scaling z0 5/3 → 6/7 (factor 0.5143) scales tanα to −0.3429, which is **neither** +1/7 (≈0.1429) **nor** −4/7 (≈−0.5714).
- Reflection −tanα = +2/3 (≈0.6667), which is **neither** +1/7 **nor** −4/7.
- **Conclusion:** no single scale/reflection maps BOTH z0 and tanα from alternate to audit. Equivalence under a **general** coordinate transformation is **undetermined** — a general transform has not been excluded, but none is established.

## Eight / Four outcomes — all remain possible; none selected

1. Same geometry, different coordinates.
2. Same geometry, different parameterization.
3. Different geometric constructions.
4. Insufficient evidence to decide.

This document does **not** select among them. Current evidence: the two constructions give different (z0, tanα) for z1=1,z2=2 under their own stated formulas, are not related by simple similarity, and the coordinate dictionary/Eq (5)/(6)/volume curve are not fully pinned from text. **"Insufficient evidence to decide" is a live outcome**, as is "different geometric constructions"; same-geometry-under-different-coordinates is not excluded but not demonstrated.

## Research safeguard — Viktor and Walter kept distinct

Walter's mathematical egg construction (GEO-A), the Viktor–Walter shared patent work (AT 196680 etc., construction not performance), and modern experimental funnel vortices (Klymenko 2023) have different documentary lineages. A shared surname or geometric resemblance does not establish shared authorship or physical equivalence. This reconstruction concerns only the Walter mathematical construction.

## Next

1. Pin the coordinate dictionary from Bild 3/5/6 page images (axis, z0 placement, α reference, Eq 5/6).
2. Complete the independent cone/plane intersection and volume integration once the curve is pinned.
3. Run the transformation test against the audit under the pinned coordinates; then, and only then, consider the four outcomes.
4. **Resolve GEO-A before revisiting the quantum-fluid comparison** — otherwise the modern comparison inherits an unresolved geometric definition.

---

## Related Artifacts (preserved, not modified)
- `cpd_schauberger_readonly_examination_2026-12-11.md` (incl. §10 alternate-source recovery record)
- `pks_research_index/pks_equation_audit.json`, `pks_geometry_inventory.json`, `pks_printed_math_recovery_2026-11-22.md`
- `cpd_schauberger_research_atlas_2026-11-22.md`, `cpd_vortex_provenance_2026-11-22.md`, `cpd_vortex_fluid_vs_quantum_comparison_2026-11-23.md`
- Alternate source: Harthun & Rennert, *Die Ei-Kurve…* (Jimdo copy, retrieved 2026-12-11)
