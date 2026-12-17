# Episode 03: H3 Complement Duality & Breaking `sccc`-Lock in Berkeley Espresso & ABC

**Track 1 (Million-Point & Million-Cube Trace) — Blog Article 3 of 6**  
**Whiteboard:** `series/track1-million-point/whiteboards/wb03_cad_abc_h3_duality.jpg` · three-pillar follow-on: `wb05_three_pillar_cad.jpg`  
**Claim Ledger:** C48, C51, C54, C59, C60

---

## Two Classic Walls in CAD Logic Synthesis

If you have ever looked inside **Berkeley Espresso** (1984/1988) or **Berkeley ABC** (`sop` / `fx` / `strash`), you quickly run into two famous bottlenecks:

1. **The Prime Enumeration Wall:** Classical exact minimization enumerates all prime implicants $P(F)$ before solving a huge unate covering table. At $n = 20$ to $n = 32$ variables ($10^6$ to $4\times 10^9$ minterms), enumerating primes or minterms is dead on arrival.
2. **The `sccc`-Lock Wall (Claim C54):** Espresso's workhorse `REDUCE → EXPAND → IRREDUNDANT` loop relies on the *smallest cube containing the complement* (`sccc`) to shrink cubes. On cyclic cores, irredundant prime covers can lock `REDUCE` into a suboptimal plateau—even when a single free-face Horn split immediately drops the cost!

---

## Mechanism 1: H3 Complement-Boundary Free-Face Duality (Zero Prime Enumeration!)

To check whether a codimension-1 face $f < p$ is a **free face** in the full prime complex $\mathcal{C}(F)$, the naive way is to enumerate all neighboring primes and test whether any other prime contains $f$.

**Theorem (H3 Complement Duality, Claim C51, Lean 4 `HornChains.extension_blocked_iff_meets_complement`):**  
For a prime $p \in P(F)$ and codimension-1 face $f < p$, $f$ is free in $\mathcal{C}(F)$ **if and only if** every external normal reflection of $f$ across each bound coordinate $j$ of $p$ intersects the OFF-set $F^c$:
\[
  f \text{ is free in } \mathcal{C}(F)
  \;\Longleftrightarrow\;
  \forall j \notin \mathrm{free}(p),\quad f\big|_{x_j := 1 - p_j} \cap F^c \neq \emptyset.
\]

Why is this a game-changer inside Espresso and ABC?
- **Espresso ALREADY stores the OFF-set cover $R$!**
- Deciding whether $f$ is free takes at most **$n - \dim(p)$ cube-intersection checks against $R$**—completely bypassing prime enumeration!
- Verified with **0 / 14,682 mismatches** on $n=5$ cores and exhaustively on $n=3$.

---

## Mechanism 2: Thread-Safe Native C11 Espresso-Horn (`ESP_TLS`) & Patched Berkeley ABC

We took the 1988 Berkeley Espresso C codebase (`third_party/espresso/`) and refactored its global mutable state (`cube`, `cdata`, freelists, sparse-matrix pools) into C11 `_Thread_local` (`ESP_TLS`), verified **zero data races under ThreadSanitizer**, and verified **369 / 369 bit-identical Berkeley PLA regressions** matching the exact upstream SHA-256 hash (Claim **C59**).

On top of that clean thread-safe core, we added:
- `horn_gasp` (H1) + H3 complement free-face testing + multi-threaded H4 $K$-chain portfolios (`-H -j 8 -K 4`)
- Parallel bit-identical `make_sparse` (**`1.81×`** speedup on `pdc`, **`1.41×`** on `ex4`)
- Native patched **Berkeley ABC 1.01** (`third_party/abc_horn/`, command `horn_sop` and internal `espresso -Dhorn`) with `ABC_THREAD_LOCAL` raw-buffer handoff and **100% formal SAT `cec` certification** (Claim **C60**).

---

## Live Verified CAD Results (Zero Regressions, Honest Tradeoffs)

### Native C11 Exact Espresso-Horn (10 Hard Berkeley PLAs, Claim C59)

| PLA | Inputs / Outputs | Classic Espresso | Native Horn 1T | Native Horn 8T-$K4$ | Exact Cube Savings |
|---|---:|---:|---:|---:|---:|
| `misex3` | 14 / 14 | 690 | 682 | **680** | **`-10` cubes** |
| `ex1010` | 10 / 10 | 284 | 277 | **277** | **`-7` cubes** |
| `pdc` | 16 / 40 | 145 | 139 | **139** | **`-6` cubes** |
| All 10 hard PLAs | — | — | **0 regressions** | **0 regressions** | **100% exact** |

### Patched Berkeley ABC 1.01 `horn_sop` (Live Turn 2 & Claim C60)

| Benchmark PLA | Exact Horn 8T-$K4$ `cec` | Parallel Chain Throughput | Fuzzy-DC 5% AIG AND Delta (vs. Classic SOP `fx; strash`) |
|---|---|---:|---:|
| `table5.pla` | **`EQ` (100% SAT)** | **`3.59×`** | **`-15` ANDs** (`698 → 683`, dist `0.0006`) |
| `table3.pla` | **`EQ` (100% SAT)** | **`3.58×`** | **`-14` ANDs** (`848 → 834`, dist `0.0053`) |
| `ex1010.pla` | **`EQ` (100% SAT)** | **`4.51×`** | **`-13` ANDs** (`1734 → 1721`, dist `0.0338`) |
| `alu4.pla` | **`EQ` (100% SAT)** | **`3.02×`** | **`-12` ANDs** (`933 → 921`; **`-131`** vs raw `1052`) |

> **Honest Engineering Note:** On `misex3` (`+29` ANDs) and `5xp1` (`+7` ANDs), fewer SOP cubes do not always guarantee fewer post-`fx; strash` AIG ANDs because algebraic factoring is non-monotone. That observation directly drives Step 1 of our Episode 06 roadmap: **co-selected factoring** gating every proposal on post-`fx` AIG cost!

### Million-Minterm Implicit Boolean Cube Solving (`n = 20`, Live Turn 2)

Using Layer-0 blob partitioning (`minimize_cube_array`), TopoSpine solved a 3-block controller in $\{0,1\}^{20}$ (**`1,048,576` ambient minterms, `344,064` ON-minterms**) from **`18 → 9` exact optimal cubes** without ever enumerating a single minterm (`verified = True`).

### Three-Pillar CAD Expansion (Claim C67)

Episode 03's CAD/ABC story now expands into three cleanly separated industrial pillars under `python/topospine/applications/cad/`:

1. **Physical CAD** — 3-manifold geometries (cooling manifold, TPMS gyroid, aerospace flange) + pure-Python STL voxelizer → `horn_geo`.
2. **VLSI CAD** — 1M-gcell M1–M16 routing stack, macro floorplan channels, ISPD `.gr` parser, skeleton-vs-full routing (12/12 nets, ~56× speedup).
3. **Functional CAD** — Real Verilog RTL (CPU / GPU / TPU / compiler FSM) → Yosys → BLIF → ABC `horn_sop` with 100% SAT `cec` + co-selected `fx` gating; Layer-0 $n=20$/$n=32$ Boolean cubes.

Reproduce: `python series/examples/run_cad_three_pillars.py` → `series/examples/cad_three_pillars_results.json` + `fig_cad_three_pillars.png`.

---

## Up Next: Breaking One Million 3D Voxels in Under 19 Milliseconds

In **Episode 04**, we cross from symbolic Boolean cubes into **1,000,000 and 2,097,152 noisy 3D geometric cells**—and show why naive exact persistence collapses stall at 0.6%, while **$\varepsilon$-persistence + 2-pass Mayer–Vietoris tile parallelism** shatters the barrier in milliseconds.
