# Summary: Paper A — Horn Retraction, Roth Extremals, and Espresso-Horn

- **Artifact:** `papers/A-cyclic-core/main.pdf` (`papers/A-cyclic-core/main.tex`)
- **Role:** Primary Breakthrough Paper — Core Horn Theory for Certified Cyclic-Core Covering (`v0.1-horn-springboard`, Part I)
- **Contract / Claims:** `EXACT` + bounded `(L, U)` certification · Claim Ledger **C45–C55**
- **Authors:** Alan J. Coppola (`ajjcoppola@gmail.com`) & Bala Krishnamoorthy *(proposed co-author)*

## 30-Second Summary

Treats the cyclic core of two-level Boolean minimization as a **Layer-0 cubical complex** (cubes in $\{0,1,-\}^n$, no grid surrogates) and elevates **codimension-1 free faces** as higher-dimensional Roth extremals—surviving in **>95%** of nontrivial $n=5$ cyclic cores after $0$-dimensional essentials vanish. Establishes Theorems **H1–H4** and **E1** with zero-`sorry` Lean 4 formalizations.

## Key Contributions

- **Layer-0 Foundations (C45–C48):** Clean cube-array definitions (legal expansions, blob partitioning, zero-loss push-down) and exact counterexamples proving why blind 1-recursion fails on $n=5$/$n=6$ cyclic cores.
- **Theorem H1 (Horn Retraction, C49):** $\mathcal{C} \mapsto (\mathcal{C}\setminus\{f_{\mathrm{top}}\}) \cup \Lambda_f(f_{\mathrm{top}})$ preserves 100% residual coverage and $H^*(K; \mathbb{F}_2)$, with Exact Horn IFF (0/2,519 mismatches on $n=5$ cores) and strict dominance over single-face swaps.
- **Theorem H2 (Cylinder & Cone-Prism, C50):** $\mathcal{C}\times I^m$ preserves primes, free faces, $H^*$, and $\mathrm{opt}$; cone-prism roof adds exact offset $+1$.
- **Theorem H3 (Complement-Boundary Duality, C51):** Decides free faces in $\le n - \dim(p)$ OFF-set queries without enumerating prime implicants (0/14,682 mismatches on $n=5$).
- **Theorem H4 & E1 (Controlled Chains & Espresso-Horn, C52–C54):** Preserves $H^*$ and filtration persistence curves; escapes Espresso `REDUCE`/`sccc` plateaus (`5×4` witness: cost `3 -> 2`) with tightened certified window $L = \max(L_{\mathrm{MIS}}, \lceil z_{\mathrm{LP}} \rceil) \le \mathrm{opt} \le U$.
- **Lean 4 Verification:** `Layer0CubeArray`, `HornChains`, and `RothEspressoHorn` build cleanly with zero `sorry`.

## Best Audience

Combinatorialists, applied topologists, EDA / logic-synthesis researchers, and prospective Paper A co-authors & reviewers.
