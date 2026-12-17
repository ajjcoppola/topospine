---
name: Three-Pillar CAD Applications Expansion
overview: Expand TopoSpine CAD into three cleanly separated, verified industrial subpackages under python/topospine/applications/cad/ — Physical CAD (3-manifolds + STL voxelizer), VLSI CAD (1M-gcell M1-M10 routing & floorplan homotopy + ISPD .gr parser), and Functional CAD (real Verilog RTL -> Yosys -> BLIF -> patched ABC horn_sop with 100% SAT cec + co-selected fx gating for CPU/GPU/TPU, compilers/FSMs, and Boolean blocks) — integrated into tests, claim ledger, and Track-1 media series.
todos:
  - id: cad-physical-3manifold
    content: Build Physical CAD module (python/topospine/applications/cad/physical.py) with gyroid heat sink, aerospace flange bracket, and pure-Python STL voxelizer
    status: in_progress
  - id: cad-vlsi-placement-routing
    content: Build VLSI CAD module (python/topospine/applications/cad/vlsi.py) with 1M-gcell M1-M16 routing stack, macro floorplan channels, ISPD .gr parser, and skeleton vs full-grid routing benchmark
    status: pending
  - id: cad-functional-verilog-yosys-abc
    content: Create real Verilog RTL designs (CPU RV32I decoder, GPU warp arbiter, TPU systolic MXU controller, compiler/hazard FSM) and Yosys->BLIF->ABC horn_sop + co-selected fx runner (python/topospine/applications/cad/functional.py)
    status: pending
  - id: cad-benchmarks-and-tests
    content: Add unified live benchmark runner (series/examples/run_cad_three_pillars.py), summary figure, and full test suite (tests/test_cad_three_pillars.py)
    status: pending
  - id: cad-docs-series-sync
    content: Update Claim Ledger (C67), Track-1 blogs/seminars/HTML portal, and Sherlock session report
    status: pending
isProject: false
---

# Three-Pillar CAD Applications Expansion (Physical, VLSI, and Functional CAD)

## Architecture Overview

Split TopoSpine's current single CAD example in [python/topospine/applications/industrial_volumes.py](python/topospine/applications/industrial_volumes.py) into a dedicated three-pillar subpackage `python/topospine/applications/cad/` while keeping existing imports 100% backward-compatible. Each pillar reuses TopoSpine's verified native engines and enforces strict contract separation (`EXACT` vs. `APPROX-EPS`).

```mermaid
flowchart LR
  subgraph PhysicalCAD [1. Physical CAD: 3-Manifolds]
    Manifold[CoolingManifold_Genus3]
    Gyroid[TPMS_Gyroid_HeatSink]
    Bracket[AerospaceBracket_Flange]
    STL[PurePython_STL_Voxelizer]
  end

  subgraph VlsiCAD [2. VLSI CAD: Placement & Routing]
    MStack[3D_M1_M10_RoutingStack_1M]
    Floorplan[MacroFloorplan_Channels]
    ISPD[ISPD_gr_GlobalRouting_Parser]
  end

  subgraph FunctionalCAD [3. Functional CAD: RTL & Logic]
    BoolCube[Boolean_n20_n32_Layer0]
    FSM[Compiler_Hazard_FSM_Verilog]
    CPU[CPU_RV32I_Decoder_Verilog]
    GPU[GPU_WarpArbiter_Verilog]
    TPU[TPU_SystolicMXU_Verilog]
  end

  PhysicalCAD -->|"u8 + f32 binary"| HornGeo["Native C11 horn_geo (8T Mayer-Vietoris)"]
  VlsiCAD -->|"u8 + f32 binary"| HornGeo
  HornGeo --> ApproxCert["Fail-Closed ApproxHomologyCertificate (Exact chi, d_B <= eps)"]

  FSM --> Yosys["Yosys (/opt/homebrew/bin/yosys) -> BLIF"]
  CPU --> Yosys
  GPU --> Yosys
  TPU --> Yosys
  Yosys --> AbcHorn["Patched ABC 1.01 horn_sop + Co-Selected fx Gating"]
  BoolCube --> EspressoHorn["Layer-0 CubeArray + Native C11 Espresso-Horn"]
  AbcHorn --> ExactCert["100% Formal SAT cec = EQ (+ Bounded Fuzzy-DC)"]
  EspressoHorn --> ExactCert
```

---

## Sherlock Design Findings Driving This Plan

- **Conflated CAD bucket:** [python/topospine/applications/industrial_volumes.py](python/topospine/applications/industrial_volumes.py) currently mixes a 3-manifold heat exchanger (`cad_cooling_manifold`), an $n=20$ Boolean cube array (`cad_million_minterm_cubes`), and Berkeley ABC PLAs under a single label.
- **Native engines already verified:** [third_party/espresso/tools/horn_geo.c](third_party/espresso/tools/horn_geo.c) supports zero-copy external `--in-mask/--in-filt/--out-mask` binary I/O wrapped by [python/topospine/applications/million_point.py](python/topospine/applications/million_point.py); [third_party/abc_horn/abcHorn.c](third_party/abc_horn/abcHorn.c) + `/opt/homebrew/bin/yosys` + [third_party/espresso/build/espresso](third_party/espresso/build/espresso) are all built and locally runnable.
- **Non-monotone ABC factoring fix:** In Turn 2 / Claim C60, raw SOP cube reduction occasionally increased post-`fx; strash` AIG AND count on `misex3` and `5xp1`. Functional CAD will include a clean Python/ABC co-selected factoring wrapper that compares baseline `fx; strash` vs. `horn_sop; fx; strash` and accepts only verified non-regressing AIG proposals.

---

## Pillar 1: Physical CAD (3-Manifolds & Mesh Voxelization)

Create `python/topospine/applications/cad/physical.py`:

- **Re-export existing genus-3 benchmark:** Keep `cad_cooling_manifold(n=100)` unchanged and re-export from `industrial_volumes.py` for zero breakage.
- **Add two new realistic 3-manifold geometries ($100^3 = 10^6$ voxels):**
  - `cad_tpms_gyroid_heatsink(n=100)`: Triply periodic minimal surface (gyroid) additive-manufacturing heat sink with interconnected dual fluid channels and fabrication surface noise ($\pm 0.08$).
  - `cad_aerospace_flange_bracket(n=100)`: L-bracket structural rib pierced by 4 bolt holes + weight-relief pocket (non-trivial genus) verifying hole preservation ($\chi$) under `reduce_volume_native()`.
- **Pure-Python ASCII/binary `.stl` voxelizer:** `voxelize_stl(stl_path, shape=(100, 100, 100))` using NumPy/SciPy ray-casting or triangle-SDF (zero `trimesh` dependency) so real CAD `.stl` exports feed straight into `reduce_volume_native()`.

---

## Pillar 2: VLSI CAD (Placement, Routing & ISPD `.gr` Global Routing)

Create `python/topospine/applications/cad/vlsi.py`:

- **3D Multi-Layer Routing Congestion & Free-Space Homotopy ($10^6$ gcells):**
  - `vlsi_3d_routing_stack(nx=128, ny=128, nl=16)` (and `100x100x100` / `256x256x16 = 1,048,576` gcells): Models metal layers `M1..M16` with macro blockages (SRAM/MXU keepouts), power-grid stripes, via pillars, and scalar routing congestion density $g(x,y,z) \in [0,1]$.
  - Runs `reduce_volume_native()` on the **routable free-space** to strip contractible dead-end pockets and extract the **certified topological routing channel skeleton** (`exact chi` preserved, $d_B \le \varepsilon$).
- **VLSI Placement Macro Floorplan Channel Extractor:**
  - `vlsi_macro_floorplan_channels(nx=100, ny=100, nz=16)`: Extracts connected inter-macro routing corridors vs. trapped whitespace islands (`scipy.ndimage.label` + `horn_geo` skeleton) so placement tools immediately detect isolated pockets and ring corridors around macros.
- **ISPD Global-Routing `.gr` Parser & Baseline Channel-Routing Benchmark:**
  - `parse_ispd_gr(text_or_path)` + `write_synthetic_ispd_gr(...)`: Parses standard ISPD'98/ISPD'08 `.gr` headers (`grid X Y L`, `vertical capacity`, `horizontal capacity`, `num net`, blockage adjustments) into a `(X, Y, L)` occupancy/congestion volume.
  - Compares shortest-path (`networkx` / Dijkstra) multi-net global routing runtime and detour ratio on the **full 3D routing grid** vs. the **Horn-reduced channel skeleton** (with terminal pins anchored), logging wall-time speedup, exact pin-reachability, and `ApproxHomologyCertificate` verification.

---

## Pillar 3: Functional CAD (Boolean, Compilers/FSM, CPU / GPU / TPU via Verilog → Yosys → ABC)

Create `python/topospine/applications/cad/functional.py` and Verilog RTL sources under `python/topospine/applications/cad/rtl/`:

- **Real Synthesizable Verilog RTL Benchmarks (`rtl/*.v`):**
  - `cpu_rv32i_decoder.v`: RISC-V RV32I opcode + `funct3`/`funct7` instruction decoder & ALU/branch/load-store control unit.
  - `gpu_warp_arbiter.v`: 8-warp SIMT GPU scheduler, predication mask combiner, and shared-memory bank-conflict arbiter.
  - `tpu_systolic_ctrl.v`: TPU systolic-array MXU weight-stationary tile dataflow FSM, accumulator saturation/INT8 quantization clamp logic, and SRAM double-buffer controller.
  - `compiler_fsm_hazard.v`: 5-stage pipeline hazard/forwarding FSM + compiler peephole instruction-fusion rule table.
- **End-to-End Verilog → Yosys → BLIF → Patched Berkeley ABC Flow:**
  - `synthesize_verilog_with_abc_horn(verilog_path, top_module, fuzzy_eps=0.05, nthreads=8)`:
    1. Runs `/opt/homebrew/bin/yosys -q -p "read_verilog <v>; hierarchy -check -top <top>; proc; opt; fsm; opt; techmap; opt; write_blif <out.blif>"` (flattening combinational/next-state logic cleanly for ABC).
    2. Runs baseline ABC (`read_blif; fx; strash; print_stats`), exact `horn_sop -j 8 -K 4` with **mandatory formal SAT `cec`** (`cec` must print `Networks are equivalent`), and co-selected gated fuzzy-DC (`horn_sop -j 8 -E 0.05; fx; strash`) that only accepts post-`fx` AIG improvements.
    3. Emits structured JSON metrics: input/output SOP cubes, baseline vs. Horn AIG ANDs & logic levels, wall-time, `cec` proof status, and exact/approx contract tag.
- **Boolean Layer-0 & PLA Benchmarks:**
  - Re-export `cad_million_minterm_cubes()` ($n=20$, $2^{20}=1{,}048{,}576$ universe) and add an $n=32$ ($4.29\times 10^9$ minterm universe) multi-blob implicit controller benchmark + native C11 Espresso-Horn PLA runner from [python/topospine/cover/native_horn.py](python/topospine/cover/native_horn.py).

---

## Benchmarks, Verification, Claim Ledger & Track-1 Integration

- **Unified Runner & Plots:** Create `series/examples/run_cad_three_pillars.py` executing all three pillars live, writing `series/examples/cad_three_pillars_results.json`, and plotting `series/examples/fig_cad_three_pillars.png`.
- **Unit & Integration Tests:** Add `tests/test_cad_three_pillars.py` covering:
  - Physical CAD (`cad_tpms_gyroid_heatsink`, `cad_aerospace_flange_bracket`, synthetic cube `.stl` voxelizer round-trip, fail-closed `ApproxHomologyCertificate`).
  - VLSI CAD (`vlsi_3d_routing_stack`, `vlsi_macro_floorplan_channels`, `parse_ispd_gr` round-trip, skeleton vs. full-grid route reachability).
  - Functional CAD (Yosys → BLIF → ABC `horn_sop` on `cpu_rv32i_decoder.v`, `gpu_warp_arbiter.v`, `tpu_systolic_ctrl.v`, `compiler_fsm_hazard.v`, asserting **100% SAT `cec = True`** on every exact run and monotone co-selected AIG gating).
- **Documentation & Series Sync:**
  - Add Claim **C67** to [docs/claim-ledger.md](docs/claim-ledger.md) with live verified metrics from all three CAD pillars.
  - Update Track-1 Episode 03/05 blog posts (`series/track1-million-point/blogs/`), Seminar 2/3 slides, and rebuild the HTML portal via [series/build_portal.py](series/build_portal.py).
  - Log the Sherlock session at `docs/sherlock/SHERLOCK_THREE_PILLAR_CAD_2026-12-15.md`.
