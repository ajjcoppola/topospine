---
name: Horn-Roth Espresso Paper & Suite
overview: Separate 2D grid intuition out of Paper A and its seminar talk into a standalone companion note; elevate Horn Retraction (H1–H4) as the main exact/bounded-approx/probabilistic extension of Quine-McCluskey and Roth (1958); implement and benchmark modern Espresso variants (Espresso-II, Espresso-Signature, BOOM CD-Search, ABC Minato-Morreale ISOP, HiGHS LP/ILP, and new Espresso-Horn); add a non-vacuous HornRetractionCollapsePass to TopoSpine; and certify the new Roth/Espresso-Horn theorems in Lean 4.
todos:
  - id: esp-variants-code
    content: Implement espresso_variants.py (Espresso-II, Espresso-Signature, BOOM CD-Search, ABC ISOP, HiGHS LP/ILP, and Espresso-Horn)
    status: in_progress
  - id: topospine-horn-pass
    content: Add non-vacuous HornRetractionCollapsePass to TopoSpine synth/passes.py and checkers/pass_trace.py
    status: pending
  - id: roth-horn-lean
    content: Formalize RothEspressoHorn.lean (extremal hierarchy, sccc-stall escape witness, tightened LP/MIS window) with 0 sorry
    status: pending
  - id: paper-talk-sep
    content: Separate grid intuition into intuition_examples.tex and rewrite Paper A main.tex + talk/main.tex around H1-H4 and Espresso-Horn
    status: pending
  - id: esp-horn-gates
    content: Run espresso_horn benchmark, test_espresso_variants.py, ledger C53-C55, Sherlock log, and full pytest/lake/tutorials/tectonic gates
    status: pending
isProject: false
---

# Horn Retraction, Roth Extremals, and Espresso Variants for Paper A and TopoSpine

## Sherlock Verdict: Why Free Faces Are ArXiv- and TopoSpine-Worthy

- **Extending Quine-McCluskey (1956) and Roth (1958):** Roth formulated two-level minimization on the cubical complex `K(f)` using elementary cocycles (primes `Z`) and `0`-dimensional `L`-extremals (essential primes `E`). Classical exact solvers (Espresso-EXACT, Scherzo) stop topological reduction at the cyclic core (`E = empty`) and immediately branch two-way. Yet `(d-1)`-dimensional extremals — **free faces** `f < f_top` with a unique prime coface — survive in over 95% of nontrivial `n=5` cyclic cores.
- **Why Horn Retraction (`H1`) fixes 2007 swap and Paper B vacuity:** Replacing `f_top` by `f` alone lost far-side coverage and made Paper B's `CoveringAwareCollapsePass` vacuous on both the 2007 core and solid `8^3` voxel blobs. Whitehead's elementary collapse removes `R_f = {f, f_top}` and replaces `f_top` by its **horn** `Lambda_f(f_top) = boundary(f_top) \ {f}`, preserving 100% of residual care minterms, preserving exact cohomology `H*(K; F2)` and filtration-compatible persistent cohomology, and strictly dominating single-face swap.
- **Bridging Espresso-II (`REDUCE`), Espresso-Signature, and LP/TU Bounds (`E1`):** Classical Espresso-II `REDUCE` shrinks `p` to `sccc(p \ others)`, which stalls whenever `p` has antipodal private points (`sccc = p`) and destroys nerve topology without any optimality gap bound. Splitting `sccc`-locked cubes along a free-face horn escapes those local minima while preserving nerve homotopy type, and pairing randomized collapsible horn chains (`H4`) with `L = max(L_MIS, ceil(z_LP))` yields certified exact, bounded-approximate, and probabilistic guarantees.

```mermaid
flowchart TB
  subgraph inputs [Layer0_Input_and_Complement]
    arr["Cube Array C (implicit ON-set F)"]
    comp["Complement Boundary Duality (H3: no prime enum)"]
    arr --> comp
  end
  subgraph roth_ext [Higher_Dim_Roth_and_Espresso]
    ess["0-Extremals (Roth E) + Signatures (McGeer 1993)"]
    zpush["Zero-Loss Codim-1 Roth Push-Down (L0-A: F_p = empty)"]
    horn["Horn Retraction (H1: boundary(f_top) minus f)"]
    comp --> ess --> zpush --> horn
  end
  subgraph solver_modes [Controlled_Horn_Chains_H4_and_TopoSpine]
    exactM["Exact Mode: Blobs + LP/MIS Bound + Pruned B&B"]
    approxM["Bounded-Approx Mode: Spine + Window L <= opt <= U"]
    probM["Probabilistic Mode: K Chains + Zero-B&B Cert when U = L"]
    spineM["TopoSpine Pass: Non-Vacuous Cohomology-Safe Cover Collapse"]
    horn --> exactM
    horn --> approxM
    horn --> probM
    horn --> spineM
  end
```

## Implementation Plan

### 1. Espresso Variants & Horn-Augmented Minimizer
Create `[python/topospine/cover/espresso_variants.py](python/topospine/cover/espresso_variants.py)` (and export in `[python/topospine/cover/__init__.py](python/topospine/cover/__init__.py)`) implementing six clean, comparable two-level minimizers on cube arrays and `.pla` specs:
- `espresso_ii_minimize`: classical Brayton et al. (1984) `ESSENTIALS -> EXPAND -> IRREDUNDANT -> REDUCE (sccc) -> LAST_GASP` operating in cube space against `complement_cubes`.
- `espresso_signature_minimize`: McGeer et al. (1993) canonical signature cubes `sigma(x)` avoiding full prime enumeration before cyclic-core reduction.
- `boom_cd_minimize`: Fiser-Hlavicka (2003) top-down Coverage-Directed Search from `Q_n` against `F^c` followed by `EXPAND + IRREDUNDANT`, suited for high-`n` sparse care sets.
- `abc_isop_minimize`: external Berkeley ABC adapter (`yosys-abc` `read_pla; collapse; sop; write_pla`) running Minato-Morreale ZDD ISOP.
- `highs_lp_ilp_bound`: `scipy.optimize.milp` LP relaxation lower bound `ceil(z_LP)` (detecting zero-integrality-gap / TU cores) and optional exact MILP comparator.
- `espresso_horn_minimize`: our new algorithm combining Complement Free-Face Duality (`H3`), Zero-Loss Roth Push-Down (`L0-A`), **Horn-Guided `REDUCE`** (splitting `sccc`-locked cubes into `Lambda_f(p)` when standard `REDUCE` stalls), and Controlled Collapsible Horn Chains (`H4`) with tighter certified window `L = max(L_MIS, ceil(z_LP)) <= opt <= U`.

### 2. Non-Vacuous TopoSpine Covering Pass
Update `[python/topospine/synth/passes.py](python/topospine/synth/passes.py)` and `[python/topospine/checkers/pass_trace.py](python/topospine/checkers/pass_trace.py)`:
- Add `HornRetractionCollapsePass` for `mode="covering"`: replaces a collapsible top cube `f_top` (`dim >= 2` or cyclic-core non-essential `dim = 1`) by its active horn faces `boundary(f_top) \ {f}`, recording the multi-face `horn -> parent` decode map, exact `H*(K; F2)` preservation, and `(L, U)` cost-window certificate.
- Demonstrate non-vacuous dimension reduction on both the Coppola-Weiss 2007 cyclic core and synthetic 3D voxel complexes where `CoveringAwareCollapsePass` previously stalled at zero steps.

### 3. Lean 4 Formalization of the Roth-Espresso-Horn Extension
Create `[lean/TopoSpine/RothEspressoHorn.lean](lean/TopoSpine/RothEspressoHorn.lean)` and import it in `[lean/TopoSpine.lean](lean/TopoSpine.lean)` (zero `sorry`):
- `roth_extremal_hierarchy`: unifies `0`-dimensional Roth extremals (`p` forced into every cover, offset `1 + opt(K/p)`) with codimension-1 zero-loss free-face extremals (`F_p(f) = empty`, offset `0`, dimension `-1`).
- `sccc_stall_escaped_by_horn`: concrete `decide` / `native_decide` witness of an irredundant prime cover where classical Espresso `REDUCE` stalls (`sccc(p \ others) = p` on every cube, stuck at suboptimal cost) while a single free-face Horn split + `IRREDUNDANT`/`EXPAND` strictly drops cover cardinality to `opt`.
- `tightened_lp_mis_window`: proves `max L_MIS ceilLP <= opt <= U_chain` and immediate optimality certification whenever `U_chain = max L_MIS ceilLP`.

### 4. Separate Intuition Gathering from Paper A and Seminar Talk
- **Standalone intuition companion:** Move all 2D `F/H/.` grid surrogates (`2x3` ring, `3x3` face-row vs vertex-row dichotomy, Link(`opp`) grid tables, and non-core `P_4`/`P_6` path sketches) out of `[papers/A-cyclic-core/main.tex](papers/A-cyclic-core/main.tex)` into `[papers/A-cyclic-core/intuition_examples.tex](papers/A-cyclic-core/intuition_examples.tex)` (compiled to `intuition_examples.pdf`).
- **Rewrite `[papers/A-cyclic-core/main.tex](papers/A-cyclic-core/main.tex)` for arXiv:** Structure entirely on Layer-0 cube arrays using the Sherlock Protocol Summary and Constructive Theorems terminology:
  - §1 Introduction: Quine-McCluskey (1956), Roth cubical extremals (1958), Espresso-II / Espresso-Signature / Scherzo / BOOM, and 2026 TDA cover/Morse persistence (Forman, Leitao).
  - §2 Layer-0 Definitions: Cube arrays, implicit ON-sets, legal expansions, signature cubes, cyclic cores, higher-dimensional Roth extremals (free faces).
  - §3 Constructive Theorems H1-H4 & Theorem E1 (Horn Retraction, Cylinder/Cone-Prism, Complement Boundary Duality, Controlled Collapsible Horn Chains in Exact / Bounded-Approx / Probabilistic modes, and Horn escape from Espresso `REDUCE` stalls + LP/TU tightening).
  - §4 Counterexample Sharpness on Layer-0 Cores (`9x9` swap-cex, `12x13` bridged double-6-cycle include-cex, shotgun batch failure; single sentence citing `intuition_examples.pdf` for visual 2D intuition).
  - §5 Experiments & Benchmarks: Head-to-head comparison against `espresso_ii`, `espresso_signature`, `boom_cd`, `abc_isop` (`yosys-abc`), plain B&B, and `espresso_horn` across random `n=5,6` cores, `sccc`-locked traps, sparse high-`n` cube arrays, `.pla` benchmarks, and non-vacuous TopoSpine covering collapses.
- **Rewrite `[papers/A-cyclic-core/talk/main.tex](papers/A-cyclic-core/talk/main.tex)`:** Rebuild slides around the Layer-0 Roth -> Espresso -> Horn-Chain story (`H1`-`H4`, `E1`, exact/approx/probabilistic modes, and benchmark outcomes), moving grid visuals to a single clearly labeled appendix intuition slide at the back.

### 5. Audits, Tests, Ledger, and Sherlock Gate
- Add `[benchmarks/run_espresso_horn_bench.py](benchmarks/run_espresso_horn_bench.py)` writing `benchmarks/results/espresso_horn_bench.json` and `benchmarks/results/espresso_horn_bench_table.tex`.
- Add `[tests/test_espresso_variants.py](tests/test_espresso_variants.py)` verifying equivalence (`verify_logic_trace` / cube-space containment), `sccc`-stall escape by `espresso_horn`, `abc_isop` parity, LP/MIS window soundness, and non-vacuous `HornRetractionCollapsePass`.
- Record claims `C53`-`C55` in `[docs/claim-ledger.md](docs/claim-ledger.md)` and `[docs/camera-ready-checklist.md](docs/camera-ready-checklist.md)`, write `[docs/sherlock/SHERLOCK_ROTH_ESPRESSO_HORN_2026-11-23.md](docs/sherlock/SHERLOCK_ROTH_ESPRESSO_HORN_2026-11-23.md)` + session mirror + plan panel copies, and pass `pytest`, `lake build`, tutorials `01`-`06`, and `tectonic` on `main.tex`, `intuition_examples.tex`, and `talk/main.tex`.
