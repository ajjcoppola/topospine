# Tutorial 10 — Sparse Weighted Hodge Laplacians, Off-Grid Embeddings, and Cover Non-Invariance

Run the companion script:

```bash
PYTHONPATH=python python tutorials/run_tutorial_10.py
```

## What this tutorial demonstrates

1. **Machine-Checked Cover Non-Invariance (`topospine.examples.cover_noninvariance` + `lean/TopoSpine/CoverNonInvariance.lean`)**:
   - **Minimum-cardinality prime-implicant $\beta_0$ non-invariance ($n = 4$)**: Two minimum-size (4-cube) prime-implicant covers of the exact same 10-minterm Boolean function in $\{0,1\}^4$ have $\beta = [1,0,0]$ ($\chi=1$) vs $\beta = [2,0,0]$ ($\chi=2$).
   - **Strictly vertex-irredundant $\beta_1$ non-invariance ($n = 4$)**: Two strictly vertex-irredundant covers of the exact same 12-minterm ON-set have $\beta = [1,1,0]$ ($\chi=0$, 4-square ring) vs $\beta = [1,0,0]$ ($\chi=1$, contractible tree).
   - Both theorems are formally proved in Lean 4 with zero custom axioms and zero `sorry`.
2. **Off-Grid Cubical Embeddings (`topospine.embeddings.cubical_embed`)**:
   - $\Phi_{\mathrm{bool}}$ (`embed_bool`), $\Phi_{\mathrm{box}}$ (`embed_box_cover`), and $\Phi_{\mathrm{rule}}$ (`embed_rule_boxes`).
   - End-to-end `skeletonize_point_cloud` reducing a 9-point off-grid collar + outlier whisker while preserving $\beta = [1, 1]$.
3. **Sparse CSC Boundaries & Metric-Weighted Hodge Laplacians (`topospine.core.sparse_hodge`)**:
   - Uses the $W_k$-self-adjoint weighted cochain Hodge Laplacian
     \[
       L_k^{(W)} = W_k^{-1} \partial_{k+1} W_{k+1} \partial_{k+1}^T + \partial_k^T W_{k-1}^{-1} \partial_k W_k,
     \]
     whose symmetrically conjugated form $\widetilde{L}_k^{(W)} = W_k^{1/2} L_k^{(W)} W_k^{-1/2}$ is strictly symmetric PSD and recovers exact $\beta_k = \dim \ker(L_k^{(W)})$.
   - Computes the exact 3-way $W_k$-orthogonal discrete Hodge decomposition $f = f_{\mathrm{grad}} + f_{\mathrm{curl}} + f_{\mathrm{harm}}$.
4. **Conflict-Graph Coloring & Radial $\ell_\infty$ Retraction**:
   - Welsh-Powell coloring of cell conflict graphs for conflict-free parallel batches and exact batched matrix-vector evaluation.
   - Explicit radial $\ell_\infty$ strong deformation retraction onto the horn $\Lambda_0([0,1]^m)$ for any $m \ge 1$.
