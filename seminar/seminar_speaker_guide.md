# TopoSpine Seminar Series Pack — Track 1: The Million-Point & Million-Cube Trace

**Format:** Three modular 45-minute talks (Academic Colloquium, EDA/CAD Engineering Seminar, or Industrial Applied-TDA Workshop)  
**Companion Slides:** `docs/talks/siam_topospine_tda.pdf` & `docs/talks/siam_topospine_tda.html`  
**Companion Paper:** `papers/H-million-point-abc-horn/main.pdf`  
**Whiteboard Gallery:** `series/track1-million-point/whiteboards/wb00..wb05`  
**Launch Blog:** `series/track1-million-point/blogs/ep00_announcing_topospine.md` (what TopoSpine is + 1-year push)

---

## Optional 10-min Opener (any venue): Announcing TopoSpine
| Time | Segment | Visual | Key Point |
|---:|---|---|---|
| 0:00–0:03 | What it is | `wb00_announcing_topospine.jpg` | Horn + claim-ledger certificates (`EXACT` / `APPROX-EPS`). |
| 0:03–0:07 | What ships | `wb05_three_pillar_cad.jpg` | Physical / VLSI / Functional CAD (C67) + million-point industries. |
| 0:07–0:10 | 1-year push | `wb00` Q1–Q4 column | Publish → engines → field proofs → Track-2 + million-gate. |

---

## Lecture 1 (45 min): From Horn Retraction to Zero-Axiom Lean 4 Cover Non-Invariance
**Target Audience:** Applied Topology (SIAM/AATRN), Formal Methods, Combinatorics.

| Time | Segment | Visual / Live Asset | Key Proof or Metric |
|---:|---|---|---|
| 0:00–0:08 | Hook: Why compressing cubes breaks topology if you're careless | `wb01_horn_to_million_point.jpg` | Free-face pair $(f, p) \to$ horn $\Lambda_f(p) = \partial p \setminus \{f\}$. |
| 0:08–0:18 | From Coppola–Weiss (2007) to active Horn Retraction $R_f=\{f, f_{\mathrm{top}}\}$ | `ep01_horn_retraction.mp4` | Preserves 100% ON-set + $H^*$; strictly beats single-face swaps (`94.3% vs 92.6%`, $5\times 4$ Lean proof). |
| 0:18–0:32 | **Main Negative Result:** Cover Non-Invariance in $\{0,1\}^4$ | `wb02_cover_noninvariance_q4.jpg`, `ep02_cover_noninvariance_q4.mp4` | Lean 4 (0 custom axioms, 0 `sorry`): two global-min prime covers differ in $\beta_0$ (`1 vs 2`); vertex-irredundant covers differ in $\beta_1$ (`1 vs 0`). |
| 0:32–0:40 | Live Terminal Demo: `lake build TopoSpine.CoverNonInvariance` + `reduce_2007_horn()` | Live IDE / terminal | Reproducible machine-checked proof + 2007 core reduction. |
| 0:40–0:45 | Q&A: Contract separation (`EXACT` vs `APPROX-EPS`) | Claim Ledger C45–C67 | Why every downstream pipeline needs an explicit certificate. |

---

## Lecture 2 (45 min): Native C11 Espresso-Horn & Patched Berkeley ABC
**Target Audience:** EDA / CAD Logic Synthesis (DAC / ICCAD / IWLS / Berkeley ABC group).

| Time | Segment | Visual / Live Asset | Key Proof or Metric |
|---:|---|---|---|
| 0:00–0:08 | The two CAD walls: prime explosion ($n=20..32$) & `sccc`-lock | `wb03_cad_abc_h3_duality.jpg` | `sccc`-stall escape (`5×4` witness: stuck cost `3` $\to$ Horn cost `2`). |
| 0:08–0:18 | H3 Complement-Boundary Free-Face Duality | Slide 5 (`siam_topospine_tda.pdf`) | Free-face decision in $\le n - \dim(p)$ OFF-set queries; 0/14,682 mismatches; zero prime enumeration. |
| 0:18–0:30 | Thread-Safe `ESP_TLS` C11 Espresso + Patched ABC 1.01 `horn_sop` | `fig5_espresso_abc_benchmarks.png` | 0 TSan races, 369/369 SHA-256 bit-identical PLAs; `misex3 -10`, `ex1010 -7`, `pdc -6`; ABC `3.0–4.5×` throughput + 100% SAT `cec`. |
| 0:30–0:36 | Honest Fuzzy-DC Results + Co-Selected Factoring + Conjecture E1 | Live `abc -c "horn_sop ..."` | `-12` to `-131` AIG ANDs (`alu4`, `ex1010`, `table5`); non-monotone `misex3`/`5xp1` motivation for `&horn_cut`. |
| 0:36–0:42 | Three-Pillar CAD (C67): Physical / VLSI / Functional | `run_cad_three_pillars.py`, `fig_cad_three_pillars.png` | Verilog→Yosys→ABC **100% `cec`**; ISPD skeleton **12/12**, **56×**; Layer-0 $n=20$/$n=32$ `18→9`. |
| 0:42–0:45 | Q&A: Integrating `&horn_cut` on `Gia_Man_t` 64-bit truth tables | Paper H §5 Table 4 | Open collaboration pitch (see `docs/outreach/mishchenko-abc-horn-pitch.md`). |

---

## Lecture 3 (45 min): Breaking the Million-Point Barrier Across CAD, CompBio & Quantum
**Target Audience:** Computational Biology, Scientific Computing, Quantum Error Correction, Industry R&D.

| Time | Segment | Visual / Live Asset | Key Proof or Metric |
|---:|---|---|---|
| 0:00–0:08 | Why exact $\varepsilon=0$ collapses stall at `0.4–3.3%` on real sensor noise | `fig_million_point_scaling.png` | Real data ripples break strict equality $g(f)=g(p)$ everywhere. |
| 0:08–0:18 | $\varepsilon$-Persistence + 2-Pass Mayer–Vietoris Halo-Locked Tile Parallelism | `ep04_million_point_mayer_vietoris.mp4`, `wb04_industrial_1M_workflow.jpg` | Exact $\chi$ + fail-closed `ApproxHomologyCertificate` ($d_B \le \varepsilon$); $128^3$ (`2.1M` pts) in `8.5–33.5 ms` (`3.79×`). |
| 0:18–0:30 | Live Demo: `python series/examples/run_industrial_million_point.py` | `fig_industrial_million_point.png` | **CAD Manifold** `99.6%` (`17.3 ms`, $\chi=-2$); **Cryo-EM Capsid** `97.5%` (`16.6 ms`); **Vascular** `89.0%` (`3.0 ms`); **Quantum Surface Code** `96.6%` (`4.2 ms`, $\chi=-1$). |
| 0:30–0:38 | Three-Pillar CAD live (C67): `run_cad_three_pillars.py` | `fig_cad_three_pillars.png`, `applications/cad/` | Physical $46$–$99.1\%$; VLSI 1M gcells $92.3\%$ + ISPD **12/12**/**56×**; Functional RTL **100% `cec`**. |
| 0:38–0:42 | Drop-in Python API: `reduce_volume_native(mask, filt, eps=0.15, nthreads=8)` | `python/topospine/applications/million_point.py` | Zero-copy binary I/O for any 3D NumPy array. |
| 0:42–0:45 | Q&A + Teaser for Deferred Track 2 (Weighted Hodge Laplacians) | `papers/G-weighted-hodge-laplacians/main.pdf` | How $L_k^{(W)}$ guides seam & cut partitioning next. |

---

## Anticipated Tough Audience Questions (and Exact Honest Answers)
1. **"Does $\varepsilon > 0$ break persistence diagrams?"**  
   *Answer:* Yes, by at most the declared upper bound $d_B \le \Delta_{\max} \le \varepsilon$—and our fail-closed checker (`verify_approx_homology_cert`) **refuses** any certificate claiming `exact_persistence_isomorphism=true` when $\varepsilon > 0$. Meanwhile, every single step is still a genuine topological simple-point collapse, so **total-space homology $H^*$ and Euler characteristic $\chi$ remain strictly exact**.
2. **"Why didn't ABC fuzzy-DC improve `misex3` AIG ANDs even though SOP cubes dropped?"**  
   *Answer:* Because ABC's algebraic factoring (`fx; strash`) is non-monotone in SOP cube count. That's why we publish `misex3 (+29)` and `5xp1 (+7)` right alongside `table5 (-15)` and `alu4 (-131 vs raw)`, and why gating proposals on post-`fx` AIG cost is Step 1 of our roadmap.
3. **"Can I run `horn_geo` on my own 3D MRI / cryo-EM / CAD numpy array today?"**  
   *Answer:* Yes! Call `topospine.applications.million_point.reduce_volume_native(mask, filt)` — it streams raw `uint8`/`float32` buffers directly to `third_party/espresso/build/horn_geo` and returns both the verified JSON certificate and the reduced 3D skeleton mask.
