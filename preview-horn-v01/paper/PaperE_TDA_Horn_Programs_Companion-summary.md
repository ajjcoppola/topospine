# Summary: Paper E — Horn Retraction & Controlled Chains for Certified TDA Spines

- **Artifact:** `papers/E-tda-horn-programs/main.pdf` (`papers/E-tda-horn-programs/main.tex`)
- **Role:** Wave-1 Program-Level TDA Companion to Paper A (`v0.1-horn-springboard`, Part I)
- **Contract / Claims:** `EXACT` (Horn covering & filtration passes) · Claim Ledger **C56–C58**
- **Author:** Alan J. Coppola (`ajjcoppola@gmail.com`)

## 30-Second Summary

Wires Paper A's Theorems **H1–H4** and Espresso-Horn directly into runnable TopoSpine TDA and EDA programs, closing Paper B's historical single-face covering vacuity (`C21`) and introducing certified `(L, U)` SpineTower windows plus classic Espresso / ABC SOP refinement.

## Key Contributions

- **Non-Vacuous Horn Covering (C56):** `PassManager.covering_horn()` executes `132` steps on a synthetic $8^3$ medical voxel blob (reducing 3-cubes `81 -> 27`) and `9` steps on the Coppola–Weiss 2007 core (`max_dim: 2 -> 1`, exact $H^*$ preserved) where single-face covering collapse did `0` steps.
- **Filtration-Compatible Horn & SpineTower Windows (C57):** `spine_min(..., method="horn")` and `build_cover_tower(..., spine_method="horn")` attach certified windows $L = \max(L_{\mathrm{MIS}}, \lceil z_{\mathrm{LP}} \rceil) \le \mathrm{opt} \le U$ at each filtration scale.
- **Classic Espresso & ABC SOP Integration (C58):** Wraps Berkeley Espresso and `AbcHornSopRefinePass`, while explicitly marking full AIG simple-homotopy rewriting as **Conjecture E1** (not yet claimed in Wave 1).

## Best Audience

Applied TDA software developers, medical/3D cubical pipeline builders, and EDA engineers evaluating how Paper A runs inside real programs.
