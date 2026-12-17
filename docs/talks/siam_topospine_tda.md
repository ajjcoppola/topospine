# TopoSpine: Horn-Minimized Cubical Spines for Certified Logic Synthesis and Sparse TDA

**SIAM / Applied Algebraic Topology Lecture Deck (Claim-Ledger Verified)**  
*Author: A. J. Coppola — TopoSpine Project (C0–C64)*

---

## Slide 1 — The Dual Bottleneck in Logic Synthesis and Cubical TDA

- **Boolean & EDA side:** High-dimensional cube arrays $\{0,1,\star\}^n$ suffer from dense prime enumeration, cyclic-core stalls (`sccc`-stall in Espresso `REDUCE`), and unconstrained covers that break topological invariants.
- **TDA side:** High-dimensional cubical complexes ($16^3$–$64^3$ volumes, off-grid box covers) suffer from dense cell blowup and $O(N^3)$ boundary/Hodge matrix reductions.
- **Unified thesis:** Replace blind cell deletion with **Horn retractions** $\Lambda_f(p) = \partial p \setminus \{f\}$ — preserving homology/cohomology exactly (or within a declared $\varepsilon$ bottleneck bound) while compressing both Boolean covers and 3D cubical complexes.

---

## Slide 2 — Why Unconstrained Minimization Fails Topology (Machine-Checked in Lean 4)

- **Theorem (Cover Non-Invariance, `TopoSpine.CoverNonInvariance`, zero axioms):**
  1. **Minimum-cardinality prime-only $\beta_0$ non-invariance ($n=4$, $|U|=10$, $\mathrm{opt}=4$):**
     - $\mathcal{M}_A = \{\texttt{00**}, \texttt{0*01}, \texttt{1*1*}, \texttt{*0*0}\}$: $(V,E,F) = (10,12,3)$, $\chi = 1$, $\beta = [1,0,0]$.
     - $\mathcal{M}_B = \{\texttt{0*01}, \texttt{1*1*}, \texttt{*01*}, \texttt{*0*0}\}$: $(V,E,F) = (10,11,3)$, $\chi = 2$, $\beta = [2,0,0]$.
     *(Exhaustive search proves $n=4$ is minimal; impossible for minimum prime covers in $\{0,1\}^3$.)*
  2. **Strictly vertex-irredundant $\beta_1$ non-invariance ($n=4$, $|U|=12$):**
     - $\mathcal{C}_{\mathrm{ring}} = \{\texttt{00**}, \texttt{**11}, \texttt{11**}, \texttt{**00}\}$: $\chi = 0$, $\beta = [1,1,0]$.
     - $\mathcal{C}_{\mathrm{tree}} = \{\texttt{00**}, \texttt{11**}, \texttt{**00}, \texttt{*111}, \texttt{1*11}\}$: $\chi = 1$, $\beta = [1,0,0]$.
     *(No vertex-irredundant 1D edge cover can ever have $\beta_1 > 0$; dim $\ge 2$ cubes are essential.)*

---

## Slide 3 — The Four Horn-Chain Theorems (TopoSpine H1–H4, C49–C52)

- **H1 (Horn Retraction):** Removing a free face $f < p$ replaces $p$ by its horn $\Lambda_f(p) = \partial p \setminus \{f\}$, covering 100% of $p$'s ON-minterms, preserving $H^*(K; \mathbb{F}_2)$, and strictly dominating single-face swaps (`horn_beats_single_swap_5x4` in Lean 4).
  - *Analytic witness:* Explicit radial $\ell_\infty$ strong deformation retraction from focal point $(-\tfrac{1}{2}, \tfrac{1}{2}, \dots, \tfrac{1}{2})$ onto $\Lambda_0([0,1]^m)$.
- **H2 (Cylinder & Cone-Prism):** $\mathrm{opt}(CC \times I^m) = \mathrm{opt}(CC)$; $\mathrm{opt}((F\times\{0\}) \cup (Q_n\times\{1\})) = 1 + \mathrm{opt}(F)$.
- **H3 (Complement Free-Face Duality):** $f < p \in P(F)$ is free in $C(F)$ iff every external reflection $f|_{x_j := 1-p_j}$ meets $F^c$ ($\le n - \dim(p)$ queries, no global prime enumeration!).
- **H4 (Controlled Collapsible Chains):** Chained retractions preserve cohomology and filtration-compatible persistent homology while exposing certified optimality windows $L = \max(L_{\mathrm{MIS}}, \lceil z_{\mathrm{LP}} \rceil) \le \mathrm{opt} \le U$.

---

## Slide 4 — Sparse CSC Boundary Operators & Metric-Weighted Hodge Laplacians (C63)

- Assemble oriented CSC boundary matrices $\partial_k : C_k(\mathcal{S};\mathbb{R}) \to C_{k-1}(\mathcal{S};\mathbb{R})$ directly on the reduced spine ($\partial_{k-1}\partial_k = 0$).
- Given positive diagonal weights $W_k = \operatorname{diag}(w_c) \succ 0$ (e.g., $w_c = 2^{\dim(c)}$), the **$W_k$-self-adjoint** weighted cochain Hodge Laplacian is:
  $$L_k^{(W)} = W_k^{-1}\partial_{k+1} W_{k+1} \partial_{k+1}^T + \partial_k^T W_{k-1}^{-1}\partial_k W_k$$
  with symmetric PSD congruence $\widetilde{L}_k^{(W)} = W_k^{1/2} L_k^{(W)} W_k^{-1/2}$.
- Yields exact $W_k$-orthogonal **3-way Hodge decomposition** $f = f_{\mathrm{grad}} + f_{\mathrm{curl}} + f_{\mathrm{harm}}$ and $\dim \ker(L_k^{(W)}) = \beta_k(\mathcal{S};\mathbb{R})$.
- **Conflict-graph coloring** partitions cells into conflict-free parallel waves for lock-free updates and sparse matvecs.

---

## Slide 5 — Off-Grid Cubical Embeddings ($\Phi_{\mathrm{bool}}, \Phi_{\mathrm{box}}, \Phi_{\mathrm{rule}}$, C64)

- **$\Phi_{\mathrm{bool}}$:** Binary/ternary cube arrays $\to$ `BooleanCube` complexes.
- **$\Phi_{\mathrm{box}}$:** Off-grid Euclidean point clouds $X \subset \mathbb{R}^d$ $\to$ quantized $h$-grid cubes $\to$ elementary collapse $\to$ sparse Hodge $\beta_0, \beta_1$ (e.g., 9-point off-grid collar + outlier whisker compresses to exact 1-cycle preserving $\beta = [1,1]$).
- **$\Phi_{\mathrm{rule}}$:** Overlapping axis-aligned threshold / decision-tree rule boxes refined onto common breakpoint grids $\to$ face-aligned `GridCube` complexes.

---

## Slide 6 — Native C11 & Patched Berkeley ABC Performance (C59–C61)

- **Native C11 TLS Espresso-Horn (`horn.c`, `sparse.c`, `mincov.c`):**
  - 0 TSan races, 369/369 bit-identical Berkeley PLA baseline (exact SHA-256).
  - Exact cube reductions: `misex3` $690 \to 680$, `ex1010` $284 \to 277$, `pdc` $145 \to 139$ (0 regressions on 10 hard PLAs); bit-identical parallel `make_sparse` ($1.81\times$ on `pdc`).
- **Patched Berkeley ABC 1.01 (`horn_sop` + internal `espresso -Dhorn`):**
  - 100% formal `cec` equivalence on exact runs; $3.0$–$4.5\times$ parallel chain throughput; `misex3` $690 \to 681$ in $170\text{ ms}$; `-12` to `-15` AIG AND gates in bounded-distortion fuzzy-DC mode (`APPROX-EPS`).
- **3D Fuzzy / $\varepsilon$-Homological Geometry (`horn_geo`, $64^3$ noisy volumes $\pm 0.08$):**
  - Exact $\varepsilon=0$ stalls at $0.4$–$2.7\%$; $\varepsilon=0.15$ compresses **$94.2$–$99.5\%$** (`torus` $19{,}440 \to 504$, `hollow_shell` $54{,}968 \to 3{,}166$) with exact $\chi$ preserved and fail-closed `ApproxHomologyCertificate`.

---

## Slide 7 — Verification Discipline & Separation of Contracts

- **Lean 4 library (`lake build`, 15 modules):** Zero `sorry`, zero custom `axiom`s — heuristic search stays outside the trusted kernel.
- **Strict contract separation:** `EXACT` certificates (`cec`, exact homology, zero-gap `L=U`) are strictly separated from `APPROX-EPS` certificates (declared distortion/bottleneck bound $\le \varepsilon$); checkers fail closed on any dishonest upgrade.
