# GEO-A Plane and Volume Derivation (read-only w.r.t. existing research)

**Date:** 2026-12-11
**Status:** DERIVATION ATTEMPT. Does not modify prior reports/frozen findings. The recovered formula's arithmetic reproduction and the tested meridional result are recorded separately; neither is yet proof that the formula is the volume of the reconstructed 3-D egg.

**Sources (primary):** Harthun & Rennert, *Die Ei-Kurve als Schnitt des Hyperbolischen Kegels* — PKS original PDF (`Berechnung_Ei-Kurve.pdf`, 157,656 B, 10 pp; downloaded to scratch, byte-identical to the archived capture) and the Jimdo copy. Additional rendering preserved: geobiologie-sachsen.de Sonderheft supplement (incl. inclined-cone construction). The memo's distinction is central: **cone's original revolution axis (y) ≠ inclined cutting plane ≠ in-plane axes ≠ the axis about which the egg is revolved for volume** — these are not automatically the same.

---

## 1. Original cone equation (derived, not assumed)

The Tongesetz hyperbola is x·y = 1 (original system: x = l, y = f). Rotating the positive branch about the **y-axis** gives the hyperbolic cone. A point (x, y) on the curve has x = 1/y; after rotation about y, the perpendicular distance from the axis (originally |x|) becomes sqrt(x² + z²). Hence:

**x² + z² = 1/y²,  i.e.  y²(x² + z²) = 1**,  axis = **y**,  y > 0.

Check: at y = 1 the radius is 1/y = 1, and x² + z² = 1 ✓. (The new system's Tongesetz is y·z = 1 in the y-z plane; rotating that about y gives the same form x² + z² = 1/y² — axis y.)

## 2. Bild 3 cutting plane

Text (p.6–7): x,y are the **new coordinates in the cutting plane**; **z0 = plane ∩ z-axis**; **α = plane angle to the horizontal**; the plane cuts the z-axis at z0. The **exact plane equation/orientation is in Bild 3 (the figure)**; the text does not fully fix which direction the plane slopes. Working model (labeled, not asserted as the printed form):

`plane:  z = z0 − y·tanα`  (cuts the z-axis at z0; inclination to horizontal = α, verified: normal (0, tanα, 1), cosθ = cosα).

**Open:** the exact Bild 3 plane equation/orientation requires the figure (vision blocked); the working model is a labeled assumption, not the printed form.

## 3. Coordinate transformation into the inclined plane

Working model: 3D point on the plane is (x, y, z0 − y·tanα). In-plane coordinates (x, y) map to 3D as above. The cone condition x² + z² = 1/y² becomes, on the plane:

x² + (z0 − y·tanα)² = 1/y².

## 4. Intersection curve derived independently

From the working model: **x² = 1/y² − (z0 − y·tanα)²**.

Compare to the source's explicit form **Eq (1)** (p.6): `x² = sec²α/(z0 − y·sinα)² − y²·cos²α`.

**The two forms differ** (different plane orientation / axis convention). The source Eq (1) does not reduce to the simple `z = z0 − y·tanα` model. This indicates the exact Bild 3 plane equation and/or revolution-axis convention differs from the working model — **exact agreement requires Bild 3**, which is image-dependent (vision blocked). Recorded as an open discrepancy, not forced.

## 5. Cross-sectional area and solid-of-revolution definition

The source revolves the Ei-Kurve "um ihre Hauptachse" (about its principal axis). The memo's distinction governs: the cone axis (y), the inclined plane, the in-plane axes, and the **volume revolution axis** are not automatically identical. Working model (labeled): revolve the Ei-Kurve area about the **cone axis y** in the meridional approximation (x = radius, y = axial), i.e. V = π∫ x² dy. The correct revolution axis for the actual 3-D egg is the open item (Bild 3).

## 6. Independent integration (tested meridional model)

Using the source's explicit form Eq (1) as the intersection curve, V = π∫ x² dy over the y-range where x² ≥ 0 (y ≈ 0 to 0.7024 for z0=5/3, tanα=−2/3):

**V_meridional = 0.678808** (matches the memo's 0.678809).

**This is labeled a result for the TESTED MERIDIONAL MODEL, not a general failure of GEO-A.** Units: cm³ when the reference length 0→1 = 1 cm (source p.9). Limits: the y-range where the curve exists (x² ≥ 0). The correct inclined-plane model (Bild 3 plane equation + correct revolution axis) is required for the actual 3-D egg; the meridional model is a labeled approximation.

## 7. Comparison against the three historical values

| Value | Status |
|-------|--------|
| **0.4045** (published) | Arithmetic reproduction of the recovered formula = **0.4045419071** (§13) — verified arithmetically; NOT yet proof of the 3-D egg volume |
| **7.736654** (closed-curve) | Still unexplained |
| **5.986906816** (printed) | Still unexplained |
| 0.678808 (meridional model) | Tested-model result; ≠ 0.4045 |

**Conclusion:** the recovered formula's arithmetic is verified (0.4045419071), but an independent geometric integration under the tested meridional model gives 0.678808 ≠ 0.4045. The formula is therefore **not yet shown to follow from the reconstructed geometry**; the inclined-plane model (Bild 3 exact plane equation + correct revolution axis) is the remaining blocker. The other two volume streams (7.736654, 5.986906816) remain unexplained and are not closed.

**Status:** cone equation DERIVED; Bild 3 plane equation OPEN (figure); intersection form differs from Eq (1) under the working model; independent geometric integration NOT established (meridional model tested = 0.678808; inclined-plane model pending); arithmetic reproduction of the published formula VERIFIED (0.4045419071); three historical values UNRECONCILED.

**Preserved separately (not merged):** the rejected formula + its negative result (§13); the arithmetic reproduction 0.4045419071 (§13); the meridional 0.678808 (this note). Append-only; prior files unmodified.
