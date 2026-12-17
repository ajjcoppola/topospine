# YouTube Episode 05 — Full Teleprompter Script
**Title:** One Million Points, Three Industries: CAD, Cryo-EM Biology & Quantum Surface Codes  
**Target Length:** ~13–14 minutes  
**Thumbnail:** `../whiteboards/wb04_industrial_1M_workflow.jpg` ("CAD · BIO · QUANTUM · <18 ms")  
**Companion Blog:** `../blogs/ep05_industrial_cad_compbio_quantum.md`  
**Companion Seminar:** `../seminars/seminar3_million_point_industries.pdf`

---

## [0:00–1:30] COLD OPEN / LIVE RUN
**[TERMINAL B-ROLL: execute `python series/examples/run_industrial_million_point.py`]**

> "Watch one Python script crush **four million-point industrial volumes** across three completely different fields—mechanical CAD, computational biology, and quantum error correction—in less than one second total wall time!
>
> Today I'll walk through how we turned `horn_geo` into a drop-in zero-copy Python API—`reduce_volume_native(mask, filt)`—and show you the exact certified savings across all three industries."

---

## [1:30–5:00] INDUSTRY 1: CAD COOLING MANIFOLDS & MILLION-MINTERM LOGIC
**[SHOW WHITEBOARD: `wb04_industrial_1M_workflow.jpg` — Top Track & `series/examples/fig_industrial_million_point.png`]**

> "Start in mechanical & electronic CAD. First, take a $100^3$ (1,000,000-voxel) machined metal heat exchanger pierced by **three internal cooling tunnels** (genus 3, $\chi = -2$) with surface scan noise. Exact $\varepsilon = 0$ stalls at 3.3%. Our 8-thread `reduce_volume_native` collapses **252,304 metal voxels down to 974**—**99.6% savings in 17.3 milliseconds** (`3.81×` speedup)—while certifying $\chi = -2 \to -2$ so you know all three cooling tunnels are unobstructed!
>
> That CAD story now splits into **three pillars**—Claim C67. **[CUT TO `wb05_three_pillar_cad.jpg`]** Physical CAD adds gyroid heat sinks, aerospace flanges, and a pure-Python STL voxelizer. VLSI CAD runs a million-gcell M1–M16 free-space stack (`92.3%` in `21.5 ms`) and ISPD `.gr` skeleton routing with **twelve of twelve nets** and a **fifty-six-times** graph-search speedup. Functional CAD takes real Verilog—CPU, GPU, TPU, compiler FSM—through Yosys into ABC `horn_sop` with **100% SAT `cec`**. And Layer-0 still solves the $n=20$ controller from **18 down to 9** exact cubes without enumerating minterms."

---

## [5:00–8:45] INDUSTRY 2: COMPUTATIONAL BIOLOGY (CRYO-EM & VASCULAR TREES)
**[SHOW WHITEBOARD: `wb04_industrial_1M_workflow.jpg` — Middle Track]**

> "Next, computational biology! First, a $100^3$ noisy **cryo-EM density volume** of a hollow protein capsid pierced by a transmembrane ligand-binding pore and an external helix loop. Exact collapses stall at 0.5%. Horn collapse at $\varepsilon = 0.15$ compresses **184,064 voxels down to 4,657—97.5% reduction in 16.6 milliseconds** (`3.53×`), certifying exact $\chi = 0 \to 0$!
>
> Second, a $100^3$ **3D vascular branching tree with an arterial anastomosis loop** ($\beta_1 = 1$). In clinical imaging, accidentally breaking a collateral loop changes stroke diagnosis. Horn collapse extracts a clean **1,342-voxel centerline (89.0% reduction) in 2.99 milliseconds** while certifying the collateral loop stayed 100% intact!"

---

## [8:45–12:15] INDUSTRY 3: QUANTUM SURFACE-CODE SPACETIME LATTICES & CSS HOMOLOGY
**[SHOW WHITEBOARD: `wb04_industrial_1M_workflow.jpg` — Bottom Track]**

> "Finally, fault-tolerant quantum computing! When you run repeated syndrome measurement rounds on a 2D surface code, you get a **3D $(x, y, t)$ cubical spacetime complex**. Local Pauli errors form contractible 3D noise clusters, whereas logical errors are **non-trivial homology classes**!
>
> On a $100^3$ spacetime defect lattice containing two logical error loops surrounded by depolarizing bursts, `reduce_volume_native` strips **96.6% of the trivial error clutter** (`34,728 → 1,170`) in **4.21 milliseconds**, preserving the exact genus-2 logical worldline invariant $\chi = -1 \to -1$! And our companion CSS verifier checks $H_X H_Z^T = 0 \pmod 2$ and exact logical qubit count $k = \dim H_1(\mathbb{T}^2; \mathbb{F}_2) = 2$ on a $4\times 4$ toric code."

---

## [12:15–13:30] TRY IT ON YOUR OWN DATA TODAY
> "All you need is five lines of Python: pass any 3D NumPy mask and density map into `reduce_volume_native(mask, filt, eps_persistence=0.15, nthreads=8)` and you immediately get back both the reduced 3D skeleton and its fail-closed JSON certificate.
>
> In our finale—Episode 6—we lay out the exact 4-step roadmap to **million-gate industrial Berkeley ABC netlists** (Conjecture E1), and preview our deferred Track 2 on Weighted Hodge Laplacians!"

---

## YouTube Description & Chapters
```text
00:00 Live run: 4 million-point volumes across 3 industries in <1 second
01:30 Industry 1: CAD genus-3 cooling manifold (99.6%, 17.3 ms) + ABC logic
05:00 Industry 2: CompBio cryo-EM protein pore (97.5%) & vascular tree (89.0%)
08:45 Industry 3: Quantum surface-code spacetime lattice (96.6%, 4.2 ms) + CSS k=2
12:15 Drop-in 5-line Python API for your own 3D NumPy volumes
```
