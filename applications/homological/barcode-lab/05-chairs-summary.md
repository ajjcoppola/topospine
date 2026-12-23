# 06 · One vertical slat splits one loop into two (Open vs. bridged chair)

[Interactive study](index.html#chairs) · [20-second film](05-chairs.mp4)

Compare two paired 3D chair point clouds in ℝ³ (seed 42, Gaussian jitter
σ = 0.018): an open rectangular backrest frame (119 points) and the same
chair bridged by one vertical center slat (130 points).

On the open chair, one dominant H₁ loop spans `[0.169, 0.984)`—nearly five
times longer than the small seat-grid loops. Adding the center slat cuts the
death radius in half, fracturing that single bar into two equal half-width
bars: `[0.167, 0.519)` and `[0.169, 0.510)`.

Switch to **Horn moves** to see equal-grade free-face/coface collapses peel
647 pairs (−66.3%, `1,951 → 657`) off the open chair and 742 pairs (−67.2%,
`2,209 → 725`) off the bridged chair—clearing redundant triangles across the
solid seat and legs in rose while the emerald spine preserves every barcode
interval identically.

Motivated by topology-aware 3D shape generation ([Guan et al., TopoDiT-3D](https://arxiv.org/html/2505.09140)).
