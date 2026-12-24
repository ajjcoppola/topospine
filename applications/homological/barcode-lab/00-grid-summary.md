# 01 · When does a gap become a hole? (Cubical grid & Horn moves)

[Interactive study](index.html#grid) · [32-second film](00-grid.mp4)

Fifteen synthetic sites sit on a 13 × 10 grid in ℝ². Each unit square enters
the cubical filtration when its center reaches the nearest site's growing
disk. Three enclosed gaps—A, B and C—appear and fill at staggered radii:
`[1.265, 1.612)`, `[1.414, 2.300)` and `[1.503, 2.102)`.

The full doubled lattice contains 567 cubical cells (vertices, edges and
squares). TopoSpine removes 181 equal-grade free-face/coface Horn pairs
(362 cells, or 63.8% of the complex), leaving a 205-cell spine. Switch to
**Horn moves** to see the surviving spine in emerald and the removed Horn
pairs in rose, then drag **Peel pairs** from 0 to 181 to watch the rose
pairs disappear one by one while all 16 H₀ and H₁ intervals stay fixed.

Independent boundary reduction over F₂ before and after the 181 Horn moves
matches GUDHI `CubicalComplex` identically on every positive-length and
essential interval.
