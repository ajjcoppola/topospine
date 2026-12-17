# Episode 05: One Million Points, Three Industries — Live Workflows for CAD, CompBio & Quantum

**Track 1 (Million-Point & Million-Cube Trace) — Blog Article 5 of 6**  
**Whiteboard:** `series/track1-million-point/whiteboards/wb04_industrial_1M_workflow.jpg` & `wb05_three_pillar_cad.jpg`  
**Live Code:** `python/topospine/applications/million_point.py`, `series/examples/run_industrial_million_point.py`  
**Live Figure:** `series/examples/fig_industrial_million_point.png`

---

## Turning a Fast C11 Engine into a Drop-In Practical Tool

A fast benchmark binary is only half the battle. To make TopoSpine immediately useful on real engineering, biological, and physics data, we added **zero-copy raw binary volume I/O** (`--in-mask`, `--in-filt`, `--out-mask`, `--shape`) to `third_party/espresso/tools/horn_geo.c` and wrapped it in a single Python call:

```python
from topospine.applications.million_point import reduce_volume_native

cert, skeleton = reduce_volume_native(
    mask,                # any 3D NumPy bool/uint8 array (e.g. 100x100x100)
    filtration,          # optional 3D float32 density/SDF map in [0, 1]
    eps_persistence=0.15,
    nthreads=8,
    name="my_industrial_volume",
)
# Automatically verified by fail-closed verify_approx_homology_cert(cert)!
```

No special mesh converters, no fragile Python object graphs—just pass any 3D NumPy volume and get back both the **reduced topological skeleton** and a **fail-closed `ApproxHomologyCertificate`**.

---

## Live Results Across Three Industries ($100^3 = 1{,}000{,}000$ Points Each)

Run `python series/examples/run_industrial_million_point.py` on any laptop to reproduce every single row below:

| Industry | Problem ($100^3 = 10^6$ grid) | Active Voxels | Exact $\varepsilon=0$ | Horn $\varepsilon=0.15$ (8T) | Savings | 8T Wall Time (Speedup) | Exact $\chi$ |
|---|---|---:|---:|---:|---:|---:|---:|
| **CAD** | Genus-3 Heat-Exchanger Cooling Manifold | 252,304 | 3.3% | **974** | **99.6%** | **17.33 ms** (`3.81×`) | `-2 → -2` |
| **CompBio** | Cryo-EM Protein Capsid + Binding Pore | 184,064 | 0.5% | **4,657** | **97.5%** | **16.59 ms** (`3.53×`) | `0 → 0` |
| **CompBio** | 3D Vascular Anastomosis Tree ($\beta_1=1$) | 12,217 | 0.4% | **1,342** | **89.0%** | **2.99 ms** (`1.47×`) | `0 → 0` |
| **Quantum** | 3D Surface-Code Spacetime Syndrome Lattice | 34,728 | 0.7% | **1,170** | **96.6%** | **4.21 ms** (`2.34×`) | `-1 → -1` |

---

## Why Each Industry Cares

### 1. Three-Pillar CAD (Physical, VLSI, Functional) — Claim C67
TopoSpine now ships a dedicated CAD package at `python/topospine/applications/cad/`. Reproduce with:
`python series/examples/run_cad_three_pillars.py`.

* **Physical CAD (3-manifolds):** Genus-3 cooling manifold, TPMS gyroid heat sink, and aerospace flange bracket (plus pure-Python STL voxelizer). Live $64^3$ Horn reductions preserve exact $\chi$ (`-2`, `-15`, `-4`) at **`46.0–99.1%`** savings in **`3.6–5.8 ms`**.
* **VLSI CAD (Placement & Routing):** A $128\times128\times16 = 1{,}048{,}576$-gcell M1–M16 free-space stack compresses **`218,285 → 16,706` (`92.3%`) in `21.5 ms`** with exact $\chi$ preserved; macro floorplan channel extractor; ISPD `.gr` parser with skeleton-vs-full NetworkX routing (**`12/12` nets**, **`56×`** graph-search speedup on the certified corridor skeleton).
* **Functional CAD (Boolean / Compilers / CPU·GPU·TPU):** Real Verilog RTL (`cpu_rv32i_decoder`, `gpu_warp_arbiter`, `tpu_systolic_ctrl`, `compiler_fsm_hazard`) → Yosys → BLIF → patched ABC `horn_sop` with **100% SAT `cec`** on all 4 designs and co-selected fuzzy-DC AIG gating. Layer-0 Boolean controllers at $n=20$ and $n=32$ solve **`18 → 9` exact cubes** (3 blobs) without minterm enumeration.

### 2. Computational Biology: Cryo-EM & Vascular Centerlines
* **Cryo-EM Protein Cavities & Binding Channels:** Drug-discovery pipelines inspect 3D electron-density maps for internal binding pockets and transmembrane tunnels. Noise stalls exact filtration collapses at `0.5%`, whereas $\varepsilon=0.15$ Horn collapse strips **`97.5%`** of bulk density (`184,064 → 4,657`) in **`16.6 ms`** while certifying exact shell/pore topology ($\chi = 0 \to 0$).
* **Vascular / Bronchial Trees:** Arterial anastomoses (closed collateral blood-flow loops, $\beta_1 = 1$) determine stroke resilience. Horn collapse extracts a clean **`1,342`-voxel certified centerline (`89.0%` reduction) in `2.99 ms`** while proving the collateral loop was neither broken nor fabricated!

### 3. Quantum Computing: Surface-Code Spacetime Decoding & CSS Homology
* **3D $(x,y,t)$ Spacetime Syndrome Lattices:** In fault-tolerant quantum error correction (surface codes / 3D toric codes), repeated syndrome measurements form a 3D cubical spacetime complex. Local Pauli error bursts are *contractible 3D noise blobs*, whereas logical errors correspond to **non-trivial homology classes**! On a $100^3$ spacetime defect lattice with two logical error loops ($\chi = -1$), Horn retraction collapses **`96.6%`** of trivial error clutter (`34,728 → 1,170`) in **`4.21 ms`** while strictly preserving $\chi = -1 \to -1$.
* **CSS Stabilizer Check:** Our companion `quantum_toric_css_check(L=4)` verifies $H_X H_Z^T = 0 \pmod 2$ and exact logical qubit count $k = \dim H_1(\mathbb{T}^2; \mathbb{F}_2) = 2$ directly over $\mathbb{F}_2$.

---

## Up Next: Lifting This to Million-Gate Industrial ABC Netlists

In **Episode 06**, we lay out the exact 4-step engineering roadmap from today's verified $10^6$-voxel volumes and ABC `horn_sop` to **million-gate industrial AIG netlists** (Conjecture E1)—and introduce our deferred **Track 2 (Weighted Hodge Laplacians)** once Track 1 is battle-tested in the wild.
