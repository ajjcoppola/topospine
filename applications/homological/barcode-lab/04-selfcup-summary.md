# 04 · Same barcode, same a ∪ b. Now check the diagonal (Cup product II)

[Interactive study](index.html#selfcup) · [24-second film](04-selfcup.mp4)

Two surfaces can share identical Betti numbers, nearly identical F₂
barcodes, and even a nonzero cross-cup `a ∪ b ≠ 0`—yet still differ
topologically. Over F₂, both the torus (ℝ³) and the Klein bottle (embedded
without self-intersection in ℝ⁴) have 240 points, Betti numbers (1, 2, 1)
across `[0.60, 0.80]` with zero bar endpoints inside the window, and nearly
identical H₁ and H₂ bar endpoints.

Restricting an H¹ basis from 0.80 to 0.60 separates them on the diagonal of
the cup-product matrix:

- **Torus:** `[[0, 1], [1, 0]]` — `a ∪ b ≠ 0`, both self-cups vanish (orientable).
- **Klein bottle:** `[[0, 1], [1, 1]]` — `b ∪ b ≠ 0` (nonzero self-cup detecting non-orientability, Stiefel–Whitney class w₁ ≠ 0).

Toggle **Switch to ℝP² vs. S² ∨ S¹** to inspect a rank-one self-cup pair
(180 points each, β = (1, 1, 1) across `[0.48, 0.65]` with zero endpoints in
the window): the Veronese projective plane in ℝ⁴ yields cup matrix `[1]`
(`a ∪ a ≠ 0`), while S² ∨ S¹ in ℝ³ yields `[0]`.

All filtrations and cohomology restrictions run in exact ambient Euclidean
coordinates (ℝ⁴ for the Klein bottle and ℝP²; perspective-projected to 3D
only for display). Equal-grade Horn moves remove 4,297 pairs (−68.0%) on the
Klein bottle and 2,667 pairs (−62.0%) on ℝP² with zero barcode change.
