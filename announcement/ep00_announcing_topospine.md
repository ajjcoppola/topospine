# Announcing TopoSpine (Open Source on GitHub) — Certified Topology for CAD, CompBio & Quantum

**Open-Source Repository:** [github.com/ajjcoppola/topospine](https://github.com/ajjcoppola/topospine) (MIT License · Working Code, Papers, Lean 4 Proofs & Benchmarks)  
**Launch Release:** `v0.1-horn-springboard` (Wave 0 — Horn Theory Breakthrough & Springboard Kit)  
**Whiteboard:** `wb00_announcing_topospine.jpg` · `wb01_horn_to_million_point.jpg`  
**Contact for Co-Authors, Contributors & Datasets:** Alan J. Coppola (`ajjcoppola@gmail.com`) · [GitHub Issues](https://github.com/ajjcoppola/topospine/issues)  
**Date:** December 2026

---

> **An Open Invitation Up Front:**  
> **TopoSpine is a working, open-source project on GitHub — [github.com/ajjcoppola/topospine](https://github.com/ajjcoppola/topospine).** Right now it is a **community of one**, and the single goal of this launch is to turn it into a **community of more than one**.  
> We are actively looking for **co-authors**, **engineering & math contributors**, and **real-world datasets** across CAD, VLSI/EDA, computational biology, and quantum error correction. Everything we claim is backed by runnable code, a strict Claim Ledger (`EXACT` vs. `APPROX-EPS`), and machine-checked proofs.

---

## Why This Exists

Boolean covers, 3D voxel meshes, and logic netlists all look like “just compression” until a hole disappears, a cooling channel seals shut, a collateral artery loop breaks in a vascular tree, or a logical qubit worldline vanishes in a surface-code spacetime lattice.

**TopoSpine** is a certificate-carrying software and theory stack for cubical, Boolean, and geometric rewriting. Its core geometric move is **Horn retraction**: replace a free-face top cube by its active horn shell $\Lambda_f(p) = \partial p \setminus \{f\}$, preserving **100% coverage** and **exact cohomology $H^*(K; \mathbb{F}_2)$** simultaneously.

Instead of releasing everything in one overwhelming dump, we are splitting this rollout cleanly into **two parts**:

1. **Part I — What We Are Releasing Today (`v0.1-horn-springboard`):** the core Horn theory breakthrough paper, initial seminar decks, initial technical blog, and working code you can verify in five minutes.
2. **Part II — What Future Releases Look Like Over the Next Year:** the springboard roadmap (Waves 1–3, Q1–Q4) taking this core into formal Lean 4 Cover Non-Invariance, native C11 Espresso & Berkeley ABC, million-point 3D volumes, three-pillar CAD, CompBio, Quantum, and Weighted Hodge Laplacians.

---

## Part I — Releasing Today (`v0.1-horn-springboard`)

Today’s launch is intentionally focused. It ships the **foundational Horn-theory springboard** — the four artifacts everything else builds on:

| Today's Release Pillar | What It Contains | Role |
|---|---|---|
| **1. This Announcement + Whiteboards** | Overview of TopoSpine, open-source GitHub front door, Today vs. Future split, and studio whiteboards (`wb00`, `wb01`) | Public entry point & collaborator call |
| **2. Initial Breakthrough Paper (Paper A + Paper E)** | **Paper A:** *Horn Retraction, Roth Extremals, and Espresso-Horn for Certified Cyclic-Core Covering* (+ 2D intuition ancillary); **Paper E:** Wave-1 TDA program companion | Mathematical core: Theorems **H1–H4**, Espresso `sccc`-stall escape (**E1**), LP/MIS windows, zero-`sorry` Lean 4 lemmas |
| **3. Initial Seminars** | **Seminar 1** (*From Horn Retraction to Zero-Axiom Lean 4*, 16:9 Beamer PDF) + **Paper A Graduate Seminar** + speaker guide | Ready-to-present talks for math, TDA, formal-methods, and EDA groups |
| **4. Initial Technical Blog Article (Episode 01)** | *The Original Horn Idea: How Squeezing a Cube Preserves Every Hole* + Manim animation + runnable 10-second demo | Accessible technical walkthrough bridging intuition to Paper A |

### What Already Runs Today on GitHub

```bash
git clone https://github.com/ajjcoppola/topospine.git
cd topospine
cd python && pip install -e ".[dev]" && cd ..

# Run the live non-vacuous Horn covering demo (Coppola-Weiss 2007 cyclic core)
PYTHONPATH=.:python python -c "
from applications.medical.pipeline import reduce_2007_horn
print(reduce_2007_horn())
"

# Verify Horn theory & Espresso-Horn tests (H1-H4, E1, non-vacuous covering)
pytest tests/test_horn_chains.py tests/test_espresso_variants.py -q
```

### Our Scientific Honesty Contract

Every public claim in TopoSpine is logged in `docs/claim-ledger.md` and explicitly tagged:

* **`EXACT`** — Exact cohomology $H^*$, exact Euler characteristic $\chi$, exact ON-set coverage, SAT `cec` equivalence, or zero-`sorry` Lean 4 proof.
* **`APPROX-EPS`** — Persistence-relaxed ($\varepsilon > 0$) or bounded fuzzy-DC transforms with **exact total-space $\chi$** and a fail-closed upper bound ($d_B \le \varepsilon$ or declared distortion). Negative and non-monotone results are published alongside wins.

---

## Part II — What Future Releases Look Like (Next 12 Months)

From today’s Horn-theory release (`v0.1-horn-springboard`), TopoSpine springboards outward across three planned release waves over the coming year. Early prototypes and working branches for much of this pipeline are already visible in the public [GitHub repository](https://github.com/ajjcoppola/topospine) for collaborators who want to dig in early.

### Future Release Wave 1 (Q1–Q2) — Formal Cover Non-Invariance & Native EDA Engines
* **Episode 02 (Blog + Manim):** Zero-axiom Lean 4 proofs (`CoverNonInvariance.lean`) proving why even minimum-cardinality prime covers in $\{0,1\}^4$ silently alter $\beta_0$ and $\beta_1$ — motivating certified topological synthesis.
* **Episode 03 & Seminar 2 + Paper F:** Thread-safe C11 `ESP_TLS` Espresso-Horn (`369/369` SHA-256 bit-identical Berkeley PLAs, exact wins on hard PLAs like `misex3`, `ex1010`, `pdc`) and patched Berkeley ABC `horn_sop` with **100% SAT `cec`** verification and co-selected `fx; strash` factoring.

### Future Release Wave 2 (Q2–Q3) — Million-Point Geometry, Three-Pillar CAD, CompBio & Quantum
* **Episodes 04–05 & Seminar 3 + Paper H:** Native C11 `horn_geo` ($\varepsilon$-persistence + 2-pass Mayer–Vietoris halo-locked tiling) breaking $100^3$–$128^3$ ($1\text{M}$–$2.1\text{M}$ noisy 3D voxels) in milliseconds with fail-closed `ApproxHomologyCertificate` verification.
* **Three-Pillar CAD Expansion:** Dedicated open modules for **Physical CAD** (cooling manifolds, gyroids, flanges, pure-Python STL voxelizer), **VLSI CAD** (1M-gcell M1–M16 routing stack, macro floorplans, ISPD `.gr` skeleton routing), and **Functional CAD** (real Verilog RTL → Yosys → BLIF → ABC `horn_sop` with 100% SAT `cec`).
* **Cross-Domain Pilots:** Cryo-EM protein cavities, 3D vascular anastomosis trees, and 3D quantum surface-code spacetime defect lattices.

### Future Release Wave 3 (Q3–Q4) — Million-Gate ABC Netlists & Track-2 Weighted Hodge
* **Episode 06 — Conjecture E1:** Native AIG $k$-cut Forman/Horn rewriting (`&horn_cut` on `Gia_Man_t`) targeting $10^5$–$10^6$-gate industrial netlists, plus out-of-core $256^3$–$512^3$ ($10^8$-voxel) streaming and DRAT + Lean 4 proof export.
* **Activating Track 2 (Deferred Today):** Metric-weighted sparse Hodge Laplacians $L_k^{(W)}$ (**Paper G**) for spectral seam and cut selection once Track 1 is field-tested.
* **Year-End Audit:** Every published metric still maps to an `established` / `tested` claim-ledger row — or we retract it.

---

## Join In: Turning a Community of One into More Than One

If any part of this intersects your research or engineering stack, we would love to work with you:

* **Co-Authors:** Papers **A/E** (Horn theory, cyclic cores, TDA spines), **F/H** (native C11 Espresso/ABC, million-point Mayer–Vietoris), and **G** (weighted Hodge Laplacians) have natural extensions and open theorems ready for collaboration.
* **Contributors:** Python API design, C11/SIMD/ABC internals (`&horn_cut`), Lean 4 formalizations, and interactive notebooks.
* **Dataset & Benchmark Partners:** Send us real noisy 3D `.stl` parts, ISPD `.gr` / Verilog RTL blocks, cryo-EM / vascular volumes, or QEC syndrome lattices — we will run certified Horn benchmarks and publish the results honestly (wins and limits alike).

**Start here:**
* **GitHub Repository:** [https://github.com/ajjcoppola/topospine](https://github.com/ajjcoppola/topospine)
* **Open an Issue or Discussion:** [https://github.com/ajjcoppola/topospine/issues](https://github.com/ajjcoppola/topospine/issues)
* **Email:** `ajjcoppola@gmail.com`

**Next up in today’s launch kit:** Read **Episode 01 — The Original Horn Idea**, open **Paper A**, or walk through **Seminar 1**. Certificates first; marketing second.
