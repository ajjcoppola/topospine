# Sherlock Session: Three-Pillar CAD Applications Expansion

**Date:** 2026-12-15  
**Protocol:** Sherlock Mode (Steps 1–6)  
**Outcome:** Physical / VLSI / Functional CAD cleanly separated under `python/topospine/applications/cad/`; Claim **C67** established; `11/11` `tests/test_cad_three_pillars.py` passing; live runner `series/examples/run_cad_three_pillars.py` verified.

---

## Step 1 (Reflect — 6 Potential Gaps Identified)

1. **Conflated CAD bucket:** `applications/industrial_volumes.py` mixed a genus-3 3-manifold heat exchanger, an $n=20$ Boolean cube controller, and Berkeley ABC PLAs under one “CAD” label — no Physical / VLSI / Functional separation.
2. **Missing realistic Physical CAD geometries:** Only cooling-manifold voxels; no TPMS gyroid heat sink, aerospace flange, or pure-Python STL → voxel path into `reduce_volume_native()`.
3. **No VLSI placement/routing volume:** No M1–M16 gcell stack, macro floorplan channel extractor, or ISPD `.gr` parse + skeleton-vs-full routing benchmark.
4. **No real RTL Functional CAD path:** ABC demos used PLA files only; no synthesizable Verilog → Yosys → BLIF → patched ABC `horn_sop` with mandatory SAT `cec`.
5. **Non-monotone ABC factoring risk (C60):** Raw SOP cube reduction can *increase* post-`fx; strash` AIG AND count (`misex3`, `5xp1`) — needed co-selected gating that accepts only non-regressing AIG proposals.
6. **Docs/media lag:** Claim ledger, Track-1 Ep03/Ep05 blogs, Seminar 2/3 slides, and HTML portal still described the conflated single CAD story.

## Step 2 (Distill — Top 3 Bottlenecks Resolved)

1. **Package split + backward compatibility:** New `applications/cad/{physical,vlsi,functional}.py` (+ `rtl/*.v`) with re-exports so existing `industrial_volumes` imports remain intact.
2. **End-to-end Functional CAD proof path:** Combinational next-state Verilog → Yosys (`memory;` for BLIF) → ABC baseline/`horn_sop`/`cec` with co-selected fuzzy-DC AIG gating; all 4 RTL designs `exact_cec_equivalent = True`.
3. **VLSI skeleton connectivity:** Mild $\varepsilon$, skeleton dilation, and L1 pin corridors restored pin reachability so ISPD synthetic routing hits **`12/12`** on both full grid and Horn skeleton with **`56.2×`** graph-search speedup.

## Step 3 & Step 4 (Verified Evidence Table)

| Artifact / Benchmark | File Reference | Live Verified Result |
|---|---|---|
| Physical: Cooling Manifold ($64^3$) | `cad/physical.py` | `61,568 → 531` (**99.14%**), `5.5 ms`, $\chi=-2\to-2$ |
| Physical: TPMS Gyroid ($64^3$) | `cad/physical.py` | `33,518 → 18,110` (**45.97%**), `5.79 ms`, $\chi=-15\to-15$ |
| Physical: Aerospace Flange ($64^3$) | `cad/physical.py` | `37,792 → 400` (**98.94%**), `3.56 ms`, $\chi=-4\to-4$ |
| Physical: STL voxelizer | `cad/physical.py` | Pure-Python ASCII/binary STL → occupancy (no `trimesh`) |
| VLSI: M1–M16 stack ($128\times128\times16$) | `cad/vlsi.py` | `218,285 → 16,706` (**92.35%**), `21.52 ms`, $\chi$ preserved |
| VLSI: Macro floorplan channels | `cad/vlsi.py` | `15,984 → 324` (**97.97%**), $\chi=-1\to-1` |
| VLSI: ISPD `.gr` routing | `cad/vlsi.py` | **`12/12`** full & skeleton; WL=419; **`56.2×`** speedup |
| Functional: Layer-0 $n=20$ / $n=32$ | `cad/functional.py` | `18 → 9` cubes, 3 blobs, `verified=True` |
| Functional: RTL → Yosys → ABC | `cad/rtl/*.v` + `functional.py` | CPU/GPU/TPU/compiler FSM: **100% SAT `cec`** |
| Unified runner + figure | `series/examples/run_cad_three_pillars.py` | JSON + `fig_cad_three_pillars.png` |
| Tests | `tests/test_cad_three_pillars.py` | **11/11 passing** |
| Claim Ledger | `docs/claim-ledger.md` | **C67 established** |

## Step 5 (Additional Logs / Monitoring)

* Re-run after RTL/ISPD fixes: `python series/examples/run_cad_three_pillars.py` → refresh `cad_three_pillars_results.json`.
* CI regression: `pytest tests/test_cad_three_pillars.py -q`.
* Portal rebuild after blog/seminar edits: `python series/build_portal.py`.

## Step 6 (Cleanup)

* Temporary ISPD debug prints and over-aggressive corridor experiments removed; production path uses mild $\varepsilon=0.05$, binary dilation of the Horn skeleton, and L1 pin corridors.
* Contract tags remain strict: volumes `APPROX-EPS` (exact $\chi$, $d_B\le\varepsilon$); Layer-0 + ABC `cec` = `EXACT`.

---

## Media / Docs Sync Completed This Session

* Track-1 blogs Ep03 / Ep05 updated with three-pillar narrative and live C67 metrics.
* Seminar 2 / Seminar 3 Beamer sources + speaker guide updated.
* `series/INDEX.md` + HTML portal rebuilt to surface the CAD runner and C67.
* This Sherlock report filed at `docs/sherlock/SHERLOCK_THREE_PILLAR_CAD_2026-12-15.md`.
