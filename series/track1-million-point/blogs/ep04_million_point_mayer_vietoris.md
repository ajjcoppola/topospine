# Episode 04: Breaking the Million-Point Barrier — $\varepsilon$-Persistence & Mayer–Vietoris Tile Parallelism

**Track 1 (Million-Point & Million-Cube Trace) — Blog Article 4 of 6**  
**Whiteboard:** `series/track1-million-point/whiteboards/wb01_horn_to_million_point.jpg` & `wb04_industrial_1M_workflow.jpg`  
**Manim Scene:** `series/track1-million-point/manim/ep04_million_point_mayer_vietoris.py`  
**Native Engine:** `third_party/espresso/tools/horn_geo.c`  
**Claim Ledger:** C61, C65

---

## Why Exact Collapses Freeze on Real-World Noisy Data

Take a noisy 3D volume—say $100^3 = 1{,}000{,}000$ voxels of a CT scan, a cryo-EM density map, or a CAD mesh with $\pm 0.08$ sensor noise on its scalar filtration $g: K \to [0,1]$.

Try running **exact filtration-preserving Horn collapses** ($\varepsilon = 0$, requiring $g(f) = g(p)$ on every collapsed free-face pair). What happens?

**It stalls almost immediately.** On four canonical $100^3$ and $128^3$ 3D topologies under $\pm 0.08$ noise (Claim **C65**), exact $\varepsilon = 0$ removes only **`0.6%–2.9%`** of active voxels! Microscopic sensor ripples break exact filtration equality almost everywhere on the surface.

---

## The Two-Part Breakthrough: $\varepsilon$-Persistence + 2-Pass Mayer–Vietoris Tiling

### 1. Persistence-Relaxed Horn Pairs (`|g(p) - g(f)| <= eps`)
Instead of requiring exact equality $g(f) = g(p)$, allow a genuine **3D simple-point Horn collapse** whenever $|g(p) - g(f)| \le \varepsilon$. Look at what this contract (`APPROX-EPS`) guarantees:
- **Exact total-space homology $H^*(K; \mathbb{F}_2)$ and Euler characteristic $\chi(K)$ are STILL 100% preserved!** Every single step is still a valid topological simple-point collapse.
- **Explicit bottleneck shift certificate:** Recording $\Delta_{\max} = \max |g(p) - g(f)| \le \varepsilon$ gives an auditable upper bound $d_B \le \Delta_{\max} \le \varepsilon$ on persistence diagram perturbation.
- **Fail-closed verification (`verify_approx_homology_cert`):** If any run claims `exact_persistence_isomorphism = true` when $\varepsilon > 0$, or breaks $\chi_{\text{before}} = \chi_{\text{after}}$, the checker immediately rejects the certificate!

### 2. Race-Free 2-Pass Mayer–Vietoris Tile Parallelism
How do you parallelize 3D simple-point collapses across 8 CPU cores without corrupting topology at tile boundaries?
- **Pass 1 (Parallel Tile Interiors):** Split the $100^3$ or $128^3$ volume into $2\times 2\times 2 = 8$ tiles and freeze a **1-voxel halo** (`seam_lock`) along internal tile planes. Every tile collapses its interior independently with **zero locks and zero atomics**.
- **Pass 2 (Mayer–Vietoris Seam Reconciliation):** Unlock the thin seam planes and run a single fast reconciliation sweep over the residual skeleton. Because $\sim 95\%$ of voxels vanished in Pass 1, Pass 2 finishes in just a couple of milliseconds!

---

## Live Benchmarks: Shattering 1,000,000 and 2,097,152 Points (Claim C65)

Every row below was executed live on `third_party/espresso/build/horn_geo` ($\pm 0.08$ filtration noise, $\varepsilon = 0.15$, 8 threads) and passed fail-closed `ApproxHomologyCertificate` verification:

| Grid Size | Topology | Active Voxels | Exact $\varepsilon=0$ | Horn $\varepsilon=0.15$ (8T) | Savings | 8T Runtime | 8T vs 1T Speedup | Exact $\chi$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **$100^3$ (1.00M)** | `blob` | 189,792 | 2.9% | **586** | **99.7%** | **18.42 ms** | `3.24×` | `1 → 1` |
| **$100^3$ (1.00M)** | `torus` | 76,096 | 1.6% | **992** | **98.7%** | **8.05 ms** | `3.25×` | `0 → 0` |
| **$100^3$ (1.00M)** | `hollow_shell` | 213,064 | 0.6% | **8,769** | **95.9%** | **18.38 ms** | `3.42×` | `2 → 2` |
| **$100^3$ (1.00M)** | `double_torus` | 37,432 | 1.2% | **1,098** | **97.1%** | **4.77 ms** | `2.29×` | `-1 → -1` |
| **$128^3$ (2.10M)** | `blob` | 399,904 | 2.8% | **938** | **99.8%** | **30.92 ms** | `3.55×` | `1 → 1` |
| **$128^3$ (2.10M)** | `torus` | 160,088 | 1.6% | **1,331** | **99.2%** | **13.63 ms** | `3.26×` | `0 → 0` |
| **$128^3$ (2.10M)** | `hollow_shell` | 450,096 | 0.7% | **13,326** | **97.0%** | **33.49 ms** | **`3.79×`** | `2 → 2` |
| **$128^3$ (2.10M)** | `double_torus` | 78,592 | 1.1% | **1,498** | **98.1%** | **8.47 ms** | `2.63×` | `-1 → -1` |

Notice the best scaling property of all: **as the grid grows from $64^3 \to 100^3 \to 128^3$, both compression ratio AND 8-core speedup get strictly better** (`2.79× → 3.42× → 3.79×` on `hollow_shell`) because the volume-to-seam ratio improves with scale!

---

## Up Next: Making It Practical Across CAD, CompBio & Quantum

In **Episode 05**, we move beyond benchmark spheres and tori—plugging real external 3D NumPy volumes directly into `reduce_volume_native()` across **CAD cooling manifolds**, **Cryo-EM protein channels & vascular trees**, and **3D Quantum surface-code spacetime lattices**.
