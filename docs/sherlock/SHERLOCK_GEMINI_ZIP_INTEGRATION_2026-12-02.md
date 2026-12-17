# Sherlock Mode Audit — Integration of `topospine-google-20261201 (1).zip`

**Date:** 2026-12-02  
**Branch:** `cursor/paper-a-mvp`  
**Source Archive:** `~/Downloads/topospine-google-20261201 (1).zip` (20 files: 4 `.tex`, 2 `.md` talks, 6 Gemini Canvas Google Docs protobufs, 8 PDF/HTML renders)

---

## Step 1: Reflect (7 Risk / Opportunity Vectors)
1. **Terminology drift on H1–H4:** Gemini Part I redefines H1–H4 (Closure, Free-Face Attachment, Confluence, Extremal Irreducibility), colliding with TopoSpine's established H1–H4 (C49–C52: Horn retraction, Cylinder/Prism, Complement Duality, Controlled Collapsible Chains).
2. **Axiomatic Lean 4 stubs:** Gemini Part II `Certs.lean` introduces `opaque Inv` and 4 unproved `axiom`s (`inv_refl`, `inv_trans`, `collapse_sound`, `horn_step_sound`), violating TopoSpine's zero-axiom / zero-`sorry` Lean gate (C22).
3. **Cover Non-Invariance counterexample validity:** Gemini Part II Theorem 3.1 claims $\mathcal{M}_A$ (7 edges) and $\mathcal{M}_B$ on a 6-vertex ON-set in $\{0,1\}^3$ are irredundant covers with $\beta_1 = 2$ vs $1$.
4. **Weighted Hodge Laplacian algebra:** Gemini `TopoSpine-TDA` spec writes $L_k(S) = W_k^{-1}\partial_{k+1}W_{k+1}\partial_{k+1}^T + \partial_k^T W_{k-1}^{-1}\partial_k$, potentially missing a weight factor needed for $W_k$-self-adjointness and orthogonality.
5. **Off-grid embedding gap & Example 4.1:** TopoSpine `embeddings/` only had Rips point-cloud loaders (`clouds.py`), lacking $\Phi_{\mathrm{bool}}$, $\Phi_{\mathrm{box}}$, $\Phi_{\mathrm{rule}}$. Also check whether Gemini's 7-point ring actually has $\beta_1 = 1$.
6. **Sparse Hodge / decomposition / conflict-coloring gap:** TopoSpine `core/laplacian.py` (C30) uses dense NumPy arrays and dense SVD, with no CSC boundaries, no metric weights, no 3-way Hodge decomposition, and no conflict-graph coloring.
7. **Part III AIG local transforms vs. existing native C/ABC:** Gemini Part III `aig_cone_to_cubes` / `local_horn_merge` vs. TopoSpine's native C11 Espresso-Horn + patched Berkeley ABC `horn_sop` (C59–C60).

---

## Step 2: Distill (Top 3 High-Impact Verification Targets)
1. **Verify Gemini's Cover Non-Invariance counterexample ($\mathcal{M}_A$ vs $\mathcal{M}_B$)** and search for strictly vertex-irredundant / minimum-cardinality prime witnesses in $Q_3$ and $Q_4$.
2. **Verify Gemini's weighted Hodge Laplacian formula** numerically for $W_k$-self-adjointness ($W_k L_k$ symmetric) and up/down orthogonality.
3. **Verify Gemini's Example 4.1 coordinates** and Part III `local_horn_merge` semantics.

---

## Step 3: Investigate (Empirical & Algebraic Evidence)

### Finding A — Gemini Part II Theorem 3.1 is NOT vertex-irredundant (and $n=4$ gives strictly stronger theorems)
- Testing $\mathcal{M}_A = \{\texttt{*00}, \texttt{1*0}, \texttt{*10}, \texttt{0*0}, \texttt{00*}, \texttt{10*}, \texttt{*01}\}$ on the 6-vertex ON-set $S$: **all 7 cubes in $\mathcal{M}_A$ are redundant for vertex coverage**, and 3 of 4 cubes in $\mathcal{M}_B$ are redundant.
- Structural reason: in ANY 1-dimensional edge cycle, every vertex has degree $\ge 2$, so no edge owns a private vertex; hence **no vertex-irredundant edge-only cover can ever have $\beta_1 > 0$**.
- Exhaustive search over all 255 nonempty Boolean functions in $Q_3$ proved **no** function in $Q_3$ has two *minimum-cardinality* prime-implicant covers with distinct Betti numbers (though $S_6$ has vertex-irredundant prime covers of sizes 3 vs 4 with $\beta_0 = 3$ vs $2$).
- In $Q_4$, we discovered and machine-checked in Lean 4 (zero custom axioms):
  - **Minimum-cardinality prime-only $\beta_0$ witness** ($|U|=10$, $\mathrm{opt}=4$): $\mathcal{M}_A = \{\texttt{00**}, \texttt{0*01}, \texttt{1*1*}, \texttt{*0*0}\}$ ($\chi=1, \beta=[1,0,0]$) vs $\mathcal{M}_B = \{\texttt{0*01}, \texttt{1*1*}, \texttt{*01*}, \texttt{*0*0}\}$ ($\chi=2, \beta=[2,0,0]$).
  - **Strictly vertex-irredundant $\beta_1$ witness** ($|U|=12$): $\mathcal{C}_{\mathrm{ring}} = \{\texttt{00**}, \texttt{**11}, \texttt{11**}, \texttt{**00}\}$ ($\chi=0, \beta=[1,1,0]$) vs $\mathcal{C}_{\mathrm{tree}} = \{\texttt{00**}, \texttt{11**}, \texttt{**00}, \texttt{*111}, \texttt{1*11}\}$ ($\chi=1, \beta=[1,0,0]$).

### Finding B — Gemini's Weighted Hodge Laplacian Formula Has a Missing Right-Hand $W_k$ Factor
- On a filled 4-cycle with non-uniform positive weights $W_0 = \operatorname{diag}(1,2,3,4)$, $W_1 = \operatorname{diag}(2,5,1.5,3.5)$, $W_2 = \operatorname{diag}(4)$:
  - Gemini's formula $L_1^{\mathrm{gem}} = W_1^{-1}\partial_2 W_2\partial_2^T + \partial_1^T W_0^{-1}\partial_1$ fails $W_1$-self-adjointness with $\|W_1 L_1^{\mathrm{gem}} - (W_1 L_1^{\mathrm{gem}})^T\|_\infty = 1.5000$.
  - Corrected cochain formula $L_k^{(W)} = W_k^{-1}\partial_{k+1}W_{k+1}\partial_{k+1}^T + \partial_k^T W_{k-1}^{-1}\partial_k W_k$ achieves $\|W_1 L_1^{(W)} - (W_1 L_1^{(W)})^T\|_\infty = 2.22 \times 10^{-16}$, satisfies $L_{\mathrm{up}} L_{\mathrm{down}} = 0$ to $1.78 \times 10^{-15}$, and is isospectral to the strictly symmetric PSD $\widetilde{L}_k^{(W)} = W_k^{1/2} L_k^{(W)} W_k^{-1/2}$.

### Finding C — Example 4.1 & Part III `local_horn_merge`
- Gemini's 7-point Example 4.1 actually yields $\beta = [1,1,0]$ via corner-pinch contact at $(2,1)$ and $(2,2)$; adding $(2.4, 0.4)$ and $(2.3, 2.4)$ yields a cleaner edge-connected 9-point manifold collar + outlier whisker with $\beta = [1,1,0]$. Both are provided in `cubical_embed.py`.
- Gemini Part III `local_horn_merge` checks `a.is_face_of(cand) and b.is_face_of(cand) and witness.is_face_of(cand)`, which is a tautology for Boolean consensus (and destroys $\beta_1 = 1 \to 0$ on its own whiskered 4-cycle example!). Dropped in favor of TopoSpine's real C11 `horn.c` and patched ABC `horn_sop` (C59–C60).

---

## Step 4: Analysis — KEEP / UPGRADE / DROP Summary

| Item from Gemini Zip | Decision | Artifact in TopoSpine |
|---|---|---|
| Part I H1–H4 rebranding | **DROP** | Preserved TopoSpine H1–H4 (C49–C52) |
| Part II `Certs.lean` (4 `axiom`s + `opaque Inv`) | **DROP** | Replaced by zero-axiom `lean/TopoSpine/CoverNonInvariance.lean` |
| Part II Thm 3.1 (non-vertex-irredundant 3D covers) | **UPGRADE** | `python/topospine/examples/cover_noninvariance.py` + Lean 4 `q4_min_prime_cover_noninvariance_b0` & `q4_vertex_irred_cover_noninvariance_b1` |
| `TopoSpine-TDA` Sparse CSC $\partial_k$, Weighted Hodge $L_k^{(W)}$, Hodge Decomposition, Conflict Coloring | **KEEP & FIX** | `python/topospine/core/sparse_hodge.py` (with fixed right-hand $W_k$) |
| Part I §4 Off-grid embeddings ($\Phi_{\mathrm{bool}}, \Phi_{\mathrm{box}}, \Phi_{\mathrm{rule}}$) | **KEEP & UPGRADE** | `python/topospine/embeddings/cubical_embed.py` + `skeletonize_point_cloud` |
| Part I Thm 3.4 Radial $\ell_\infty$ retraction | **KEEP** | `radial_horn_retraction` in `core/sparse_hodge.py` + property tests |
| Part III toy `aig_cone_to_cubes` / `local_horn_merge` | **DROP** | Kept native C11 `horn.c` + patched ABC `horn_sop` (C59–C60) |
| Part III Alan Mishchenko pitch & SIAM Slides v2 | **UPGRADE** | `docs/outreach/mishchenko-abc-horn-pitch.md`, `docs/talks/siam_topospine_tda.md` |

---

## Step 5: Verification & Regression Guards
- Added `tests/test_sparse_hodge_and_embeddings.py` (7 comprehensive tests covering sparse vs dense boundaries, $W_k$-self-adjointness, up/down orthogonality, 3-way Hodge decomposition, conflict-graph coloring + batched matvec, radial $\ell_\infty$ retraction, off-grid embeddings, and all 3 cover non-invariance witnesses).
- Added runnable `tutorials/run_tutorial_10.py` + `tutorials/10_sparse_hodge_offgrid_tda.md`.
- Verified `lake build` (zero `sorry`, zero custom `axiom`s via `#print axioms`) and full `pytest`.

---

## Step 6: Cleanup
- Removed temporary unpacking folder `.tmp_google_zip/` completely; confirmed clean `git status` with no stray artifacts.
