# Track 2: The Weighted Hodge-Laplacian Trace — DEFERRED

**Status:** `DEFERRED` (intentionally paused until Track 1 — the Million-Point & Million-Cube practical workflow across CAD, CompBio, and Quantum — is published, explained, and battle-tested on real user problems).

**Existing Ground-Truth Assets Ready for Activation Later:**
* **Full arXiv Preprint (Paper G):** `papers/G-weighted-hodge-laplacians/main.pdf` (`papers/G-weighted-hodge-laplacians/main.tex`)
* **Core Implementation & Tests:** `python/topospine/core/sparse_hodge.py`, `python/topospine/embeddings/cubical_embed.py`, `tests/test_sparse_hodge_and_embeddings.py`
* **Executable Tutorial 10:** `tutorials/10_sparse_hodge_offgrid_tda.md` & `tutorials/run_tutorial_10.py`
* **SIAM Figures Ready:** `docs/talks/figures/fig3_offgrid_skeletonization.png` & `fig4_weighted_hodge_decomposition.png`
* **Claim Ledger:** C63, C64

---

## Planned 4-Episode Track-2 Arc (To Be Built After Track 1 Ships)

| Ep | Working Title | Technical Core (Already Verified in Paper G) |
|---|---|---|
| **H1** | **The Missing-$W_k$ Bug: Why Naive Weighted Hodge Laplacians Break Self-Adjointness** | $L_k^{(W)} = W_k^{-1}\partial_{k+1}W_{k+1}\partial_{k+1}^T + \partial_k^T W_{k-1}^{-1}\partial_k W_k$; $\le 1.8\times 10^{-15}$ SA error vs. `0.53–2.35` bug; symmetric congruence $\widetilde{L}_k^{(W)}$. |
| **H2** | **3-Way $W_k$-Orthogonal Flow Decomposition on Horn-Minimized Spines** | $f = f_{\mathrm{grad}} + f_{\mathrm{curl}} + f_{\mathrm{harm}}$ ($\le 9.4\times 10^{-14}$ orthogonality), `961.3×` CSC+collapse compression on $14\times 14$ 9-hole grids. |
| **H3** | **Off-Grid Point Clouds & Threshold Rules ($\Phi_{\mathrm{bool}}, \Phi_{\mathrm{box}}, \Phi_{\mathrm{rule}}$)** | Deterministic cubical skeletonization preserving exact $\beta=[1,1]$ on 7-pt pinch, 9-pt collar + whisker, and overlapping 4-box rules. |
| **H4** | **Spectral Guidance for Million-Point Seam & Cut Partitioning (Bridging Track 2 → Track 1)** | Welsh–Powell conflict-colored lock-free CSC matvecs (`2–6` waves, $\le 8.9\times 10^{-16}$ error) + matrix-free LSQR/LOBPCG Fiedler modes guiding Mayer–Vietoris seams and ABC $k$-cuts. |

---

## Activation Gate
Unpause Track 2 only after:
1. Track 1 Episodes 01–06 are published (blog + YouTube + seminar) and external users have run `reduce_volume_native()` on real CAD / CompBio / Quantum datasets.
2. ABC co-selected factoring (Step 1 of Paper H §5) is live on industrial PLAs/AIGs.
