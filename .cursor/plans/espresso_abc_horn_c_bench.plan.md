---
name: Espresso + ABC Native Horn C/Parallel + Fuzzy Homological Certificates
overview: Sherlock-mode engineering and benchmarking plan to add native C Horn retraction methods (single-threaded and parallel) into modernized Berkeley Espresso (including make_sparse / sm_mincov / sparse-cube Horn) and Berkeley ABC, plus epsilon-homological / fuzzy Horn certificates for large geometric complexes.
todos:
  - id: phase0-espresso-thread-safety
    content: Audit & isolate Espresso C globals (cube.temp, cdata, set_family_garbage, sm_*_freelist) with _Thread_local / direct cc -O3 -pthread build target and verify SHA-256 bit-identical baseline on 183 PLAs
    status: pending
  - id: phase1-espresso-horn-serial
    content: Implement native C Horn modules in third_party/espresso (horn.c: H3 complement free-face test, H1 Horn-REDUCE / horn_gasp escape, horn_mv_reduce in sparse.c, Horn-guided sm_mincov bounding/branching)
    status: pending
  - id: phase2-espresso-horn-parallel
    content: Implement pthread parallel execution for (a) parallel multi-chain probabilistic Horn restarts (H4), (b) parallel output-part mv_reduce in sparse.c, (c) parallel component/branch portfolio in sm_mincov
    status: pending
  - id: phase3-fuzzy-homological-cert
    content: Implement epsilon-homological / fuzzy Horn mode (persistence-thresholded collapse + fuzzy DC error budget) with machine-checkable JSON ApproxHomologyCertificate for large geometric/voxel complexes (8^3 -> 32^3+)
    status: pending
  - id: phase4-abc-native-horn
    content: Clone & build berkeley-abc/abc under third_party/abc; patch src/misc/espresso + src/base/abci/abcEspresso.c (`espresso -H`) and add native `horn_sop` / `horn_cut` commands with optional fuzzy care-set budget
    status: pending
  - id: phase5-benchmarks-eval
    content: Run unified single vs parallel vs fuzzy benchmark suite across Berkeley 183 PLAs (hard_examples + tlex), ABC combinational benchmarks, and large 3D/4D geometric voxel/Rips complexes; emit LaTeX tables + Pareto plots
    status: pending
isProject: false
---

# Espresso + Sparse-Espresso + ABC Native Horn C & Fuzzy Homology Plan (Sherlock Mode)

## Sherlock Protocol (Steps 1–5)

### Step 1 — Reflect (7 potential pitfalls / failure modes)

1. **Hidden global mutable state breaks parallel Espresso (`SIGSEGV` or silent wrong covers)**: Classic Berkeley Espresso relies heavily on global scratch buffers (`cube.temp[]`, `cdata`, `set_family_garbage`, `sm_*_freelist`, `static` flags). Dropping `#pragma omp parallel for` or `pthread_create` onto `reduce()`, `mv_reduce()`, or `sm_mincov()` will race silently.
2. **Ambiguity of "Sparse-Espresso"**: "Sparse" in Espresso means *three* different things — (a) `sparse.c` (`make_sparse` / `mv_reduce` literal sparsification on multi-output PLAs), (b) `sm_matrix` sparse covering matrices in `mincov.c` (`exact` / `signature_exact`), and (c) sparse cube-array geometry (large $n \ge 64$ with mostly `-` literals where dense `unate_compl` / `sccc` explodes). Optimizing only one misses the others.
3. **SCCC vs Horn cost/runtime tradeoff**: Calling Horn retraction on *every* cube inside `reduce()` can bloat cube count (`1 -> 2d-1` faces) and slow `expand()`/`irredundant()` if not gated on `sccc`-stalled cubes or paired with immediate Horn-guided expansion (`horn_gasp`).
4. **Parallel `REDUCE` cover invalidity (classical DAC-87 hazard)**: Reducing two overlapping cubes concurrently without synchronization can drop their shared minterms from both cubes, invalidating the cover.
5. **Toolchain & ABC source availability**: `cmake` is not on `PATH` (only Apple Clang 21 `cc` and `make`), and `yosys-abc` is a prebuilt Homebrew binary without source on disk; modifying ABC requires cloning `berkeley-abc/abc` cleanly under `third_party/abc` without polluting `TopoSpine`'s MIT license boundary.
6. **Fuzzy / approximate homological certificates risk claim-ledger honesty**: Allowing $\varepsilon$-approximate collapses on large geometric complexes without an explicit machine-checked error bound would violate TopoSpine's certificate-first discipline and blur exact $H^*$ vs approximate $H^*$.
7. **Benchmark bias / apple-to-orange timing**: Comparing Python `espresso_horn` against native C `espresso` measures interpreter overhead, not algorithmic merit; evaluating only tiny $n \le 6$ cyclic cores hides real scaling behavior on `hard_examples` (`pdc`, `ex4`, `xparc`, `seq`, `apex5`) and $16^3$–$32^3$ geometric grids.

---

### Step 2 — Distill (Top 3 root engineering bottlenecks, ranked)

| Rank | Bottleneck | Probability / Impact | Testability |
|------|-----------|----------------------|-------------|
| **1** | **Espresso global scratch & freelist races** (`cube.temp`, `cdata`, `set_family_garbage`, `sm_*_freelist`) block *any* safe multithreading | **Certain / Critical** — without isolation, parallel runs crash or fail `PLAverify` | Immediately testable via `-fsanitize=thread` (TSan) + `espresso -Dverify` on all 183 PLAs |
| **2** | **Where Horn actually wins in C Espresso / Sparse-Espresso / ABC** (stall-escape `horn_gasp` + parallel `mv_reduce` + `sm_mincov` LB/portfolio vs naive always-on Horn) | **High / High** — wrong hook slows Espresso down with zero cube reduction | Directly measurable via per-phase `total_time[]` counters & cube/literal counts on `hard_examples` + `tlex` |
| **3** | **Exact vs $\varepsilon$-fuzzy homological contract on large geometry** ($16^3$–$32^3$ voxels / high-$n$ Rips) | **High / High** — exact B&B times out; principled $\varepsilon$-persistence / fuzzy-DC bounds preserve topological fidelity while unlocking linear-time collapse | Testable via bottleneck distance $d_B$ / Betti-above-$\varepsilon$ + Hamming ON-set distortion on $8^3, 16^3, 32^3$ shapes |

---

### Step 3 — Investigate (Verified Code Paths & Evidence)

#### A. Modernized Espresso C codebase (`third_party/espresso/`)
Already vendored, ANSI C99 clean, builds with Apple Clang 21 on 11-core arm64, ships **183 PLA benchmarks** (`examples/`, `hard_examples/` up to `i=128, o=109, cubes=2810`, and 41 `tlex/*.pla`).

| Component | File:Line Evidence | Key Finding for Horn + Parallelism |
|-----------|-------------------|------------------------------------|
| Main loop | `third_party/espresso/espresso/espresso.c:80-99,111-113` | Loops `reduce → expand → irredundant` until cube count stalls, then calls `last_gasp`/`super_gasp`, then `make_sparse`. **Hook 1 (`horn_gasp`)** fits directly alongside `last_gasp` when `reduce` stalls (`sccc` fixed point). |
| `REDUCE` / `sccc` | `third_party/espresso/espresso/reduce.c:12,46-92,100,147,165,188` | Uses `static bool toggle`, `static int sccc_level`, `cube.temp[0..1]`, and global `cdata`. When `setp_equal(cunder, p)` (`:62`), the cube is **`sccc`-locked** — exact trigger for H3 free-face check + H1 Horn split! |
| `make_sparse` / `mv_reduce` ("Sparse-Espresso" #1) | `third_party/espresso/espresso/sparse.c:14-33,49-113` | Loops over each sparse output part `i`, builds independent `F1, D1`, runs `mark_irredundant(F1, D1)`, removes redundant output bits. **Embarrassingly parallel across output parts `i`** once `cube.temp`/`cdata`/`set_family_garbage` are thread-local! |
| `sm_mincov` ("Sparse-Espresso" #2) | `third_party/espresso/espresso/mincov.c:22-90,102-248` | Pure sparse-matrix `sm_matrix` B&B used by `exact.c:59`, `signature.c:61`, and `irred.c`. Does **not** touch `cube`/`cdata`, **but** `matrix.c:11-15,48-58` and `sparse_int.h:78-92` use global `sm_*_freelist` when `FAST_AND_LOOSE` is defined. Disabling `FAST_AND_LOOSE` or making freelists `_Thread_local` makes `sm_mincov` thread-safe for parallel block partitions (`:173-206`) and parallel Horn-guided branch portfolios! |
| Global state audit | `globals.c:53-54`, `cubestr.c:63-72`, `set.c:8`, `essentiality.c:22-48`, `irred.c:7` | Complete list of thread-local targets: `cube.temp`, `cdata`, `set_family_garbage`, `sm_{element,row,col}_freelist`, `Rp_current` (`irred.c:7`), `toggle`/`sccc_level` (`reduce.c`), `essentiality.c` statics. |
| CLI dispatch | `third_party/espresso/espresso/main.h:47-112` | Clean `option_table[]` for new modes: `-Dhorn`, `-Dhorn_sparse`, `-Dhorn_exact`, `-Dhorn_fuzzy`, plus `-j <threads>`, `-e <eps>`, `-K <chains>`, `--cert <path.json>`. |
| Build system | `third_party/espresso/Makefile:1-20`, `CMakeLists.txt:1-58` | `cmake` is not on `PATH` locally; add a direct `cc -O3 -std=c11 -pthread` Makefile fallback target alongside `CMakeLists.txt` so builds are zero-dependency on macOS arm64 and Linux CI. |

#### B. Berkeley ABC (`yosys-abc` / `berkeley-abc/abc`)
- Local binary `/opt/homebrew/bin/yosys-abc` is ABC 1.01 (compiled Nov 12 2026) and includes `espresso`, `sop`, `collapse`, `fx`, `mfs2`, `&resyn3`, `&esop`, `&satfx`.
- Upstream `github.com/berkeley-abc/abc` already embeds Espresso in `src/misc/espresso/` and invokes it per-node in `src/base/abci/abcEspresso.c` (`Abc_NtkEspresso` → `Abc_NodeEspresso` → `Abc_EspressoMinimize`).
- Cloning `berkeley-abc/abc` into `third_party/abc` (gitignored or submodule/shallow vendor with its MIT-like Berkeley license in `NOTICE`) lets us:
  1. Port our C Horn extensions directly into ABC's `src/misc/espresso/` and expose `espresso -H [-j N] [-e eps]` in `src/base/abci/abcEspresso.c`.
  2. Add a native ABC command `horn_sop` (and GIA cut-level `&horn_cut`) that runs Horn retraction + parallel `mv_reduce` on multi-input SOP cones (with optional external/observability don't-cares `mfs2`/`exdc` and optional $\varepsilon$-fuzzy care-set budget), then feeds directly into ABC's `fx` / `strash` / `resyn2` and verifies exact equivalence via `cec` (or bounded simulation error in fuzzy mode).

---

### Step 4 — Analysis & Architecture Design

#### 1. Comparison of Targets & Parallelism Strategies

| Target | Algorithm / Hook | Single-Threaded Gain Mechanism | Parallelism Mechanism (11-core arm64) | Exactness / Certificate |
|--------|------------------|--------------------------------|----------------------------------------|-------------------------|
| **Espresso-Horn** (`horn.c` + `espresso.c` + `gasp.c`) | `horn_gasp()` triggered on `sccc`-locked cubes; H3 complement free-face test (`<= n - dim(p)` queries against `R`); H1 Horn replacement + immediate `expand` + `irredundant` | Escapes `sccc` local minima that `last_gasp` misses without full prime enumeration | **Parallel H4 probabilistic chains** (`K` workers with distinct seeds / cube orderings, lock-free best-cover atomic update) + **parallel `expand1_horn`** across stalled cubes | 100% exact (`verify(F_new, F_orig, D)` passes); emits JSON witness (`sccc_locked`, `horn_splits`, `L_MIS`, `U`) |
| **Sparse-Espresso** (`sparse.c` + `mincov.c` + `sparse_horn.c`) | (a) Horn-aware `mv_reduce` on multi-output sparse vars; (b) `sm_mincov` Horn-MIS lower bound + Gimpel/Horn reduction; (c) **Sparse-Cube Horn** (sorted literal-index lists instead of wide bitsets for $n \ge 64$) | Cuts literal count & avoids dense bitset blowup on wide sparse PLAs (`ex4` $n=128$, `apex5` $n=117$) and voxel complexes | **Parallel `mv_reduce`** across output parts `i = 0..no-1` (`pthreads` pool); **parallel `sm_block_partition`** independent submatrices + root-level B&B work-stealing in `sm_mincov` | 100% exact on `mv_reduce` & `sm_mincov`; certified optimality window `[L, U]` |
| **ABC Native Horn** (`third_party/abc`: `abcEspresso.c` + `abcHorn.c`) | `espresso -H` (node SOPs) + `horn_sop` (collapsed cones with DC/EXDC) + `&horn_cut` (local $k$-LUT/cone SOP Horn rewrite before `fx`/`strash`) | Reduces SOP cubes/literals before algebraic factoring (`fx`), shrinking AIG AND count and depth | **Node-level / cone-level parallel dispatch** (`Abc_NtkForEachNode` partitioned across worker threads with per-thread Espresso TLS state) | `cec` exact equivalence check (exact mode); certified error rate $\le \varepsilon$ (fuzzy mode) |
| **Fuzzy Homological Horn** (`horn_fuzzy.c` + Python verifier) | **Two coupled relaxations for large geometry:** (1) *$\varepsilon$-Persistence Horn Collapse*: collapse near-free / short-lived pairs with persistence $\Delta \le \varepsilon$; (2) *Fuzzy-DC Horn*: promote up to $\varepsilon_{\text{err}}$ low-salience boundary cells into temporary don't-care set `D_fuzzy` so rigid cores collapse | Turns intractable cyclic cores ($16^3$–$32^3$ voxels, dense Rips skeletons) from timeout/exponential B&B into near-linear single-pass collapse | **Spatial tile / component parallel fuzzy collapse** (partition complex into tiles, collapse interior cells in parallel, reconcile tile boundaries in a second pass — preserving homology across Mayer–Vietoris seams!) | **`ApproxHomologyCertificate`** (never pretends exact!): reports `(eps_pers, bottleneck_bound, hamming_err, betti_exact_above_eps, cells_before/after, L, U, wall_ms)` |

#### 2. Mathematical Contract for Fuzzy Homological Certificates (Keeping Ledger Honesty)

For large geometric complexes $K$ (e.g., 3D/4D medical voxel volumes, Rips complexes, high-$n$ cubical arrays) where exact covering or exact persistence exceeds time/memory budgets:

1. **Exact Homology / Bounded Cover Gap** (`contract: "ExactHomologyBoundedCover"`):
   - Only elementary / Horn collapses (`H1`, exact $H^*(K'; \mathbb{F}_2) \cong H^*(K; \mathbb{F}_2)$).
   - Terminates `sm_mincov` / Horn chains once $(U - L)/L \le \alpha$ (e.g. $\alpha = 0.05$).
   - **Certificate**: exact $\beta^*(K') = \beta^*(K)$ + guaranteed approximation ratio $\le 1 + \alpha$.
2. **$\varepsilon$-Persistence Fuzzy Homology** (`contract: "ApproxHomologyPersistence"`):
   - Given filtration $f: K \to \mathbb{R}$ and tolerance $\varepsilon > 0$, allow a filtration-relaxed Horn collapse of pair $(f, f_{\mathrm{top}})$ whenever $0 \le \mathrm{birth}(f_{\mathrm{top}}) - \mathrm{birth}(f) \le \varepsilon$ (ordinary filtration-compatible collapse requires $= 0$).
   - By persistent homology stability, each such collapse perturbs persistence diagrams by at most $\varepsilon$ (only short-lived noise bars of length $\le \varepsilon$ can merge/disappear); all features with persistence $> 2\varepsilon$ survive with certified interleaving distance $\le \varepsilon$.
   - **Certificate**: records every relaxed pair $(f, f_{\mathrm{top}}, \Delta_i \le \varepsilon)$, max $\Delta = \max_i \Delta_i$, and certified persistence-stability bound.
3. **$\varepsilon$-Fuzzy Coverage / Logic Distortion** (`contract: "ApproxCoverFuzzyDC"`):
   - Promotes boundary cubes/voxels of total measure $\le \varepsilon_{\text{vol}} |F|$ into `D_fuzzy` so rigid cyclic shells become Horn-collapsible.
   - **Certificate**: exact upper bound on symmetric difference $|F \triangle F'| / |F| \le \varepsilon_{\text{vol}}$, exact cube/cell compression ratio, and topological delta $|\beta_k(K') - \beta_k(K)|$ measured on surviving persistent features.

#### 3. Architecture Flow

```mermaid
flowchart LR
  subgraph inputs [Workloads]
    PLA[Berkeley_183_PLAs_hard_tlex]
    CIR[ABC_BLIF_AIG_circuits]
    GEO[Large_Geometry_8to32_cubed_voxels_Rips]
  end

  subgraph esp [third_party_espresso_C11_pthread]
    TLS[TLS_Context_cube_cdata_freelists]
    H1[horn.c_H3_freeface_H1_horn_gasp]
    SP[sparse.c_parallel_mv_reduce]
    MC[mincov.c_Horn_LB_parallel_BB]
    FZ[horn_fuzzy.c_eps_persistence_fuzzyDC]
  end

  subgraph abc [third_party_abc_C]
    AE[abcEspresso_H_parallel_nodes]
    HS[abcHorn_horn_sop_and_cut]
  end

  subgraph eval [Benchmark_and_Cert_Verifier]
    VER[PLAverify_ABC_cec_TopoSpine_CertCheck]
    PAR[Pareto_Tables_Time_Size_Gap_Eps]
  end

  PLA --> TLS
  GEO --> TLS
  TLS --> H1
  TLS --> SP
  TLS --> MC
  TLS --> FZ
  CIR --> AE
  CIR --> HS
  H1 --> VER
  SP --> VER
  MC --> VER
  FZ --> VER
  AE --> VER
  HS --> VER
  VER --> PAR
```

---

### Step 5 — Implementation Phases, Diagnostics & Evaluation Matrix

#### Phase 0 — Espresso C Thread-Safety & Baseline Harness
- Add `Makefile` native Clang target (`cc -O3 -std=c11 -pthread -Wall`) so builds work without `cmake`.
- Convert mutable globals (`cube.temp`, `cdata`, `set_family_garbage`, `sm_{element,row,col}_freelist`, `Rp_current`, `reduce.c` statics, `essentiality.c` statics) to `_Thread_local` (or per-worker `esp_tls_t` init/teardown).
- **Diagnostic gate**: Compile with `-fsanitize=thread` and `-fsanitize=address`; run all 183 PLAs in `third_party/espresso/test.sh` and assert **100% SHA-256 bit-identical output** vs upstream baseline when `-j 1` and default mode.

#### Phase 1 — Native C Horn in Espresso & Sparse-Espresso (Single-Threaded)
- Add `espresso/horn.c` + `espresso/horn.h`:
  - `horn_is_free_face(pcube p, int var, int val, pcover R)` — H3 complement duality directly against `R` in bit-packed Espresso cube representation ($O(|R| \cdot \text{words})$ with early exit, zero prime enumeration).
  - `horn_faces_of(pcube p, int free_var, int free_val)` — emits $\Lambda_f(p) = \partial p \setminus \{f\}$.
  - `horn_gasp(pcover F, pcover D, pcover R, cost_t *cost)` — runs only on `sccc`-locked cubes where `setp_equal(reduce_cube(FD, p), p)`, splits top-ranked locked cube into its horn, runs `expand` + `irredundant`, keeps strictly improved cover.
  - `horn_mv_reduce(pcover F, pcover D)` in `sparse.c` — output-part Horn escape when `mark_irredundant` stalls.
  - `sm_mincov_horn_bound()` in `mincov.c` — optional Horn-free-face prioritization in `select_column` + configurable relative gap stop `--gap <alpha>`.
- Add CLI flags in `main.c`/`main.h`: `-Dhorn`, `-Dhorn_sparse`, `-Dhorn_exact`, `--gap <alpha>`, `--cert <file.json>`.
- **Diagnostic logging**: Add `HORN_TIME`, `horn_sccc_locked`, `horn_free_faces_found`, `horn_escapes_accepted`, `horn_cube_delta`, `horn_lit_delta` to Espresso's `-s` summary and JSON cert output.

#### Phase 2 — Parallel Espresso-Horn & Parallel Sparse-Espresso (`pthreads`)
- **Parallelism 1 (Embarrassingly parallel, highest speedup)**: `mv_reduce_parallel(F, D, nthreads)` in `sparse.c` — thread pool over sparse output parts `i` (`pdc` has 40 outputs, `cps` has 109, `apex5` has 88, `xparc` has 73!). Deterministic reduction merge back into `F` preserves exact cover semantics.
- **Parallelism 2 (Portfolio H4 probabilistic Horn chains)**: `horn_chain_parallel(F, D, R, K, nthreads)` — runs `K` independent randomized Horn-escape chains in parallel threads (no shared-cover race!), picks minimum `(cubes, literals)` cover, verifies via `verify()`.
- **Parallelism 3 (Parallel `sm_mincov`)**: Parallelize independent `sm_block_partition` components (`mincov.c:173`) + bounded-depth root branch splitting (`depth <= 2`) with shared atomic `global_bound` pruning.
- **Diagnostic checks**: Scaling sweep `j ∈ {1, 2, 4, 8, 11}` measuring wall time, speedup $S(p)$, parallel efficiency $E(p) = S(p)/p$, RSS memory, and TSan-clean pass on `hard_examples`.

#### Phase 3 — Fuzzy / $\varepsilon$-Homological Horn Mode for Large Geometric Complexes
- Implement `espresso/horn_fuzzy.c` + Python bridge in `python/topospine/cover/fuzzy_homology.py`:
  - **Persistence-relaxed Horn**: accepts filtration grades per cell/cube; collapses pairs with $0 \le \Delta \le \varepsilon$; emits `ApproxHomologyPersistence` JSON witness.
  - **Fuzzy-DC Horn**: marks up to $\varepsilon_{\text{vol}}$ low-degree boundary cubes as `D_fuzzy`, runs parallel Horn-Espresso, measures exact Hamming error $|F \triangle F'|/|F|$ and surviving persistent Betti numbers.
  - **Spatial Tile-Parallel Geometric Horn**: partitions $16^3$ / $32^3$ / $64^3$ voxel grids into overlapping tiles, collapses interiors in parallel, stitches boundary seams with Mayer–Vietoris check.
- **Independent Python verifier**: `topospine.checkers.approx_homology.verify_approx_cert()` verifies all claimed bounds (`max_delta <= eps`, `hamming_err <= eps_vol`, `L <= U`, surviving Betti match on small/medium validation instances).

#### Phase 4 — Native Berkeley ABC Integration (`third_party/abc/`)
- Clone `github.com/berkeley-abc/abc` into `third_party/abc` (shallow clone pinned to commit hash, documented in `NOTICE`).
- Build native `abc` with Apple Clang + `pthreads`.
- **Change 1 (`src/misc/espresso/` + `src/base/abci/abcEspresso.c`)**: port `horn.c` + TLS `mv_reduce` into ABC's internal Espresso; add `espresso -H [-j N] [-e eps]` option.
- **Change 2 (`src/base/abci/abcHorn.c`, registered in `abc.c`)**:
  - `horn_sop [-j N] [-e eps]`: iterates logic network nodes (in parallel when `-j > 1`), applies Horn SOP minimization using local/external don't-cares, writes back only if cubes or literals strictly drop.
  - `&horn_cut [-K 8] [-e eps]`: extracts $K$-feasible GIA cuts, converts to SOP, runs Horn-escape, factors back into AIG if AND-count drops; verifies with `cec` (exact) or random/SAT simulation error bound (fuzzy).

#### Phase 5 — Unified Benchmark & Evaluation Suite (`benchmarks/run_c_horn_eval.py`)

| Suite | Instances | Methods Compared | Metrics Reported |
|-------|-----------|------------------|------------------|
| **S1: Berkeley PLA Standard & Hard** | All 183 PLAs (`examples/`, 19 `hard_examples/`, 41 `tlex/` — spotlighting `pdc`, `spla`, `ex4`, `x7dn`, `xparc`, `seq`, `cps`, `apex5`, `cordic`, `ex1010`) | Classic `espresso`, `espresso -Dstrong`, `espresso -Dsignature`, **`espresso -Dhorn` (1T / 4T / 8T)**, **`espresso -Dhorn_sparse` (1T / 4T / 8T)**, **`espresso -Dhorn_exact --gap 0.05`** | Cubes, literals, wall ms, speedup vs 1T, `sccc` escapes, `PLAverify` pass, `[L, U]` gap |
| **S2: ABC Multi-Level Circuits** | IWLS/MCNC + synthetic bio cascades + PLA-to-AIG (`tlex` read into ABC) | Stock ABC (`collapse; sop; fx; strash; resyn2`), Stock `espresso; fx; strash`, **Patched ABC `espresso -H; fx; strash` (1T / 8T)**, **`horn_sop` + `&horn_cut`** | AND gates, AIG levels, SOP cubes/lits, wall ms, `cec` equivalence |
| **S3: Large Geometric / TDA Complexes** | Synthetic 3D/4D blobs, tori, Swiss-roll Rips, $8^3 \to 16^3 \to 32^3 \to 64^3$ voxel masks | Exact homotopy, Exact Horn (1T / 8T), **Fuzzy Persistence Horn ($\varepsilon \in \{0, 0.02, 0.05, 0.1\}$)**, **Fuzzy-DC Horn ($\varepsilon_{\text{vol}} \in \{0.005, 0.01, 0.05\}$)**, Tile-parallel Horn | Cells before/after, max-dim, wall ms, peak RSS, exact vs surviving Betti, certified bottleneck/Hamming bound, Pareto frontier plot |

#### Step 6 — Cleanup & Verification Discipline (Post-Implementation)
- Remove any temporary debug printf instrumentation after benchmarks stabilize (keep structured `-s` / `--cert` telemetry behind flags).
- Record any new claims in `docs/claim-ledger.md` (`C59+`) with explicit `EMPIRICAL` vs `PROVED` and `EXACT` vs `APPROX-EPS` tags; never conflate fuzzy certificates with exact isomorphism.
- Add regression tests under `tests/test_c_espresso_horn.py` and `tests/test_abc_horn.py`.
