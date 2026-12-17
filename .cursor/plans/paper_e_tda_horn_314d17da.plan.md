---
name: Paper E TDA Horn
overview: New Paper E makes TopoSpine’s H1–H4 + Espresso-Horn theorems into measurable TDA/program wins (fix Paper B covering vacuity on voxels/2007; compress spines/towers with certified windows) and adds a large-.pla Espresso baseline plus an ABC/Horn simple-homotopy conjecture with a working adapter where possible.
todos:
  - id: e-medical-horn
    content: Wire Horn covering into medical bench; replace Paper B vacuity with non-vacuous 8^3/2007 numbers + H* certificates
    status: in_progress
  - id: e-filt-spine
    content: Add FiltrationCompatibleHornPass and SpineTower/SpineMin (L,U) windows; GUDHI/persistence compression benches
    status: pending
  - id: e-classic-espresso
    content: Wrap classic espresso CLI (hadipourh/espresso) + large-.pla head-to-head vs Horn/ABC/HiGHS
    status: pending
  - id: e-abc-horn
    content: Implement AbcHornSopRefinePass; document AIG simple-homotopy Conjecture E1 with SOP witness
    status: pending
  - id: e-paper-gates
    content: Draft papers/E-tda-horn-programs/main.tex + talk; C56–C58; Sherlock; pytest/lake/tectonic gates
    status: pending
isProject: false
---

# Paper E: Horn Chains for TDA Programs and Large-Scale Espresso/ABC	ableofcontentsn
## Thesis

Paper A proved H1–H4 and Espresso-Horn (Roth hierarchy, E1 `sccc` escape, LP/MIS window). Paper B still reports covering mode as **vacuous** on the synthetic \(8^3\) blob and the 2007 core. Paper E’s job is to show those theorems are **good for TDA here and now**: non-vacuous covering reduction, persistence-safe compression, and certified cost windows inside real TopoSpine pipelines—plus a path to **large** two-level instances via classic Espresso and an ABC+Horn/simple-homotopy extension (implemented where cheap; conjectured where not).

Theorem package (your 1–4): **full H1–H4 + Espresso-Horn/E1/Roth/LP–MIS**.

```mermaid
flowchart LR
  subgraph thms [PaperA_Theorems]
    H1[H1_Horn]
    H2[H2_Cylinder_Cone]
    H3[H3_ComplementDuality]
    H4[H4_ControlledChains]
    E1[E1_sccc_Escape_LP_MIS]
  end
  subgraph tda [TopoSpine_TDA_Now]
    cov[HornRetraction_in_covering]
    filt[FiltrationCompatible_Horn]
    spine[SpineTower_HornWindows]
    med[Medical_8cubed_nonvacuous]
  end
  subgraph logic [Large_Espresso_ABC]
    esp[Classic_espresso_CLI]
    hornABC[ABC_Horn_SOP_adapter]
    conj[Conjecture_AIG_simple_homotopy]
  end
  H1 --> cov
  H1 --> filt
  H3 --> cov
  H4 --> spine
  E1 --> hornABC
  H4 --> conj
  cov --> med
  filt --> spine
  esp --> hornABC
```

## Paper slot and framing

- New draft: [`papers/E-tda-horn-programs/main.tex`](papers/E-tda-horn-programs/main.tex) (+ short talk under `talk/`).
- Title direction: *Horn Retraction and Controlled Chains for Certified TDA Spines, with Espresso/ABC Extensions*.
- Cite A for theorems; B for prior vacuity; C for ABC baseline; D only if embedding spines reuse the same windows.
- Claims C56–C58 (ledger + camera-ready + Sherlock log).

## Part I — TDA / TopoSpine program improvements (primary)

### 1. Close Paper B’s covering vacuity

Paper B Table medical: covering mode \(81\to 81\), dim sum unchanged. Wire Horn into the live covering manager path used by medical/spine benches:

- Ensure [`PassManager.covering()`](python/topospine/synth/manager.py) prefers [`HornRetractionCollapsePass`](python/topospine/synth/passes.py) before single-face covering collapse (already started; verify medical entrypoints).
- Update [`benchmarks/run_medical_bench.py`](benchmarks/run_medical_bench.py) to report **horn covering**: cells, max/sum dim, \(H^*(\mathbb{F}_2)\) before/after, \((L,U)\), steps.
- Target: non-vacuous dim reduction on \(8^3\) blob and 2007 core with cohomology preserved (C55 → Paper E headline).

### 2. Filtration-compatible Horn for persistence

H4 already has `filtration_compatible_spine` in [`horn_chains.py`](python/topospine/cover/horn_chains.py). Expose as a synth pass:

- `FiltrationCompatibleHornPass`: only retract when `birth(f)==birth(f_top)`; certificate = persistent Betti curves equal + cell compression %.
- Benchmark vs plain elementary / GUDHI edge-collapse adapter on voxel filtrations and Rips flag graphs ([`spines/gudhi_baseline.py`](python/topospine/spines/gudhi_baseline.py)).

### 3. SpineTower / SpineMin certified windows

Today towers optimize cover cardinality under coverage ([`spines/tower.py`](python/topospine/spines/tower.py), [`spine_min.py`](python/topospine/spines/spine_min.py)) without Horn/LP windows.

- After landmark/cover construction, run H4 `approx` / `probabilistic` / `exact` on the covering table; attach `L=max(L_MIS,ceil z_LP)`, `U`, `certified_optimal` to each `CoverLevel`.
- Paper metric: same nerve Betti / ApproximatePersistence contract with **smaller selected spines** or **faster exact close** when `U=L` (0 B&B)—the “good for TDA now” quantitative story.

### 4. H2/H3 as engineering, not only theory

- H3: free-face discovery via complement for large sparse cubes (avoid full prime enum in covering IR).
- H2: optional cylinder product stress tests that persistence barcodes lift; keep short in Paper E (support claim, not main table).

## Part II — Large Espresso + ABC/Horn (secondary, equal section)

### 5. Wrap a real Espresso that scales past our Python prototype

Our [`espresso_variants.py`](python/topospine/cover/espresso_variants.py) is a pedagogical cube-space family. For large `.pla`:

- Add `classic_espresso_minimize`: subprocess adapter to a modern Berkeley Espresso build ([hadipourh/espresso](https://github.com/hadipourh/espresso) preferred: CMake, macOS, PLA CLI). Fallback: record “not on PATH” like ABC.
- Keep BOOM/ABC ISOP/HiGHS/Espresso-Horn as peer columns.
- Bench suite: Espresso example PLAs + synthetic sparse high-\(n\) + any ISCAS/EPFL small SOP extracts already readable via [`formats/logic_io.py`](python/topospine/formats/logic_io.py). Report cubes, time, coverage check; mark timeouts.
- Literature stance in paper: classic Espresso still strong to ~thousands of cubes / \(n>20\); beyond ~50k use ABC pre-collapse or divide-and-conquer (cite ICCAD’21 million-scale heuristics)—Horn is a **cyclic-core local escape**, not a million-minterm solver by itself.

### 6. ABC + Horn / simple-homotopy: implement the SOP cut, conjecture the AIG cut

**Implemented (difference we can measure):**

- After ABC `collapse; sop` (existing ISOP path), parse PLA → cube array → Espresso-Horn / H4 exact or approx on the residual cyclic core → write back PLA / re-enter ABC.
- New pass sketch: `AbcHornSopRefinePass` in [`logic_passes.py`](python/topospine/synth/logic_passes.py): compare cube count and (when AIG rebuilt) AND count vs plain ABC ISOP / DontCareSpine.

**Conjectured (Paper E §conjecture):**

- Forman / simple-homotopy collapses on the **cubical nerve of an SOP cover** (or on a cubical complex lifted from AIG cones) preserve the Boolean function on care sets while reducing product terms / cone size; full AIG rewriting via elementary collapses needs a discrete Morse pairing compatible with ABC’s AIG hash—state as Conjecture E1 with a small witness (Horn SOP refine beats ABC ISOP on a cyclic-core PLA) and an explicit non-claim on general multi-level AIGs until Morse pairings exist.

## Part III — Paper, benches, gates

### 7. Paper E structure (arXiv-ready draft)

1. Intro: TDA needs certified collapses now; Paper B vacuity; Horn fixes covering IR.
2. Recap H1–H4 + E1 (pointer to A; no grid intuition).
3. Program architecture: covering Horn, filtration Horn, spine windows.
4. Experiments: medical \(8^3\)/2007; spine/tower; GUDHI baseline; Espresso CLI large PLA; ABC-Horn SOP refine.
5. Conjecture: ABC AIG simple-homotopy.
6. Related work: Forman, Espresso/BOOM/ABC, persistence collapses.

### 8. Audits and claims

| ID | Claim |
|----|--------|
| C56 | Horn covering non-vacuous on \(8^3\) + 2007; \(H^*\) preserved; beats Paper B vacuity table |
| C57 | SpineTower/SpineMin expose \((L,U)\); `U=L` certifies without B&B on a stated fraction of levels |
| C58 | Classic Espresso adapter + ABC-Horn SOP refine: cube/AND deltas vs ABC ISOP on audited PLAs; AIG Morse left conjectural |

Gates: pytest (new medical/spine/espresso-classic/abc-horn tests), `lake build` (reuse RothEspressoHorn; no new Lean required unless a tiny window lemma), tutorials smoke, tectonic Paper E (+ talk), Sherlock `SHERLOCK_PAPER_E_TDA_HORN_*.md`, plan panel copies.

## Out of scope

- Re-proving H1–H4 in Lean (already in A).
- Million-minterm divide-and-conquer solver (cite only).
- Claiming general ABC AIG optimality from Horn without Morse pairing.
