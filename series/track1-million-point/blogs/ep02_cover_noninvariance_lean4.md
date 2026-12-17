# Episode 02: Why Naive Logic Minimizers Silently Break Topology (Zero-Axiom Lean 4 Proof)

**Track 1 (Million-Point & Million-Cube Trace) — Blog Article 2 of 6**  
**Whiteboard:** `series/track1-million-point/whiteboards/wb02_cover_noninvariance_q4.jpg`  
**Manim Scene:** `series/track1-million-point/manim/ep02_cover_noninvariance_q4.py`  
**Lean 4 Proof:** `lean/TopoSpine/CoverNonInvariance.lean` (0 custom axioms, 0 `sorry`)  
**Claim Ledger:** C62

---

## The Tempting Myth of Cover Invariance

Ask ten engineers or applied topologists the following question:

> Suppose two sets of cubes $\mathcal{M}_A$ and $\mathcal{M}_B$ in $\{0,1\}^n$ cover the **exact same set of ON-minterms** $U \subseteq \{0,1\}^n$. Even stronger: suppose **both** $\mathcal{M}_A$ and $\mathcal{M}_B$ consist exclusively of prime implicants and achieve the **global minimum cardinality** $\mathrm{opt}(U)$. Must their cubical complexes have the same connected components ($\beta_0$) and loops ($\beta_1$)?

It *feels* like the answer should be yes. After all, the vertex set $U$ is identical!

In reality, the answer is **provably FALSE**—and the smallest possible counterexample occurs in just **$n = 4$ Boolean variables** ($Q_4 = \{0,1\}^4$, only 16 total vertices!). Even better: we checked all $2^8 = 256$ Boolean functions in $Q_3$ exhaustively and confirmed $n = 4$ is **strictly minimal**.

---

## Theorem 1 (Lean 4 Machine-Checked): Minimum Prime Covers Break $\beta_0$

In `lean/TopoSpine/CoverNonInvariance.lean` (`q4_min_prime_cover_noninvariance_b0`), consider the 10-minterm ON-set $U_{10} \subset \{0,1\}^4$ and the two **4-cube minimum prime-implicant covers**:

\[
  \mathcal{M}_A = \{\texttt{00**},\; \texttt{0*01},\; \texttt{1*1*},\; \texttt{*0*0}\},
  \qquad
  \mathcal{M}_B = \{\texttt{0*01},\; \texttt{1*1*},\; \texttt{*01*},\; \texttt{*0*0}\}.
\]

Look at the side-by-side face vectors and homology—verified both in Python and by kernel `decide` in Lean 4 with **zero custom axioms**:

| Cover | ON-Minterms Covered | All Prime? | Size (Global Min $\mathrm{opt}=4$?) | $(V, E, F)$ | Euler $\chi$ | Betti $\beta = [\beta_0, \beta_1, \beta_2]$ |
|---|---:|---|---|---|---:|---|
| $\mathcal{M}_A$ | Exact same $U_{10}$ (`10`) | Yes | Yes (`4`) | `(10, 12, 3)` | **`1`** | **`[1, 0, 0]`** (1 connected piece) |
| $\mathcal{M}_B$ | Exact same $U_{10}$ (`10`) | Yes | Yes (`4`) | `(10, 11, 3)` | **`2`** | **`[2, 0, 0]`** (2 disconnected pieces!) |

Switching a single optimal prime implicant (`00**` $\leftrightarrow$ `*01*`) splits a connected complex into **two disconnected components** without changing a single truth-table bit!

---

## Theorem 2 (Lean 4 Machine-Checked): Vertex-Irredundant Covers Break $\beta_1$

It gets even wilder in dimension 1. On the 12-minterm ON-set $U_{12} = \{0,1\}^4 \setminus \{0101, 0110, 1001, 1010\}$ (`q4_vertex_irred_cover_noninvariance_b1`), compare two strictly vertex-irredundant covers:

\[
  \mathcal{C}_{\mathrm{ring}} = \{\texttt{00**},\; \texttt{**11},\; \texttt{11**},\; \texttt{**00}\},
  \qquad
  \mathcal{C}_{\mathrm{tree}} = \{\texttt{00**},\; \texttt{11**},\; \texttt{**00},\; \texttt{*111},\; \texttt{1*11}\}.
\]

| Cover | ON-Minterms | $(V, E, F)$ | Euler $\chi$ | Betti $\beta$ | Topology |
|---|---:|---|---:|---|---|
| $\mathcal{C}_{\mathrm{ring}}$ | Exact same $U_{12}$ (`12`) | `(12, 16, 4)` | **`0`** | **`[1, 1, 0]`** | **Genuine 1-cycle (hole!)** |
| $\mathcal{C}_{\mathrm{tree}}$ | Exact same $U_{12}$ (`12`) | `(12, 14, 3)` | **`1`** | **`[1, 0, 0]`** | **Contractible tree (hole destroyed!)** |

---

## Why This Matters for Industrial Engineering

Whenever you take a point cloud, a thresholded decision-rule table, a CAD voxel set, or a Boolean truth table and compress it with an *unconstrained* covering heuristic (standard Quine–McCluskey, Espresso, or greedy set cover):

1. **You cannot assume topology survived.** Even an *exact* minimum prime cover can split connected components or destroy loops.
2. **You MUST separate two contracts:**
   - **Boolean equivalence (`EXACT` SAT `cec`):** Preserves the truth table $U$, certified by SAT equivalence checking.
   - **Topological equivalence (`EXACT` Horn / `APPROX-EPS`):** Preserves homology/Euler characteristic via free-face Horn retractions, certified by an auditable trace or fail-closed `ApproxHomologyCertificate`.

In **Episode 03**, we show how to put Horn retractions directly inside **native C11 Berkeley Espresso** and **patched Berkeley ABC**—unlocking faster, tighter, formally certified CAD logic minimization without prime explosion.
