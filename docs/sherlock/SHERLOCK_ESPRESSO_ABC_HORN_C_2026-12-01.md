# Sherlock — Native Espresso / Sparse-Espresso / ABC Horn C + Fuzzy Homology

**Date:** 2026-12-01  
**Plan:** `.cursor/plans/espresso_abc_horn_c_bench.plan.md`  
**Host:** macOS arm64 (11 CPU cores, Apple Clang 21, `yosys-abc` 1.01, vendored Espresso v3.0.1 w/ 183 PLAs)

## Distilled Blockers

| Rank | Finding | Evidence |
|------|---------|----------|
| 1 | Espresso global mutable state blocks naive parallelism | `globals.c:53-54` (`cube`, `cdata`), `cubestr.c:63-72` (`cube.temp[]`), `set.c:8` (`set_family_garbage`), `matrix.c:12-14` & `sparse_int.h:78-92` (`sm_*_freelist`), `reduce.c:12,100`, `irred.c:7`, `essentiality.c:22-48` |
| 2 | Three distinct "Sparse-Espresso" surfaces require targeted hooks | `sparse.c:49-113` (`mv_reduce` per-output-part, embarrassingly parallel); `mincov.c:102-248` (`sm_matrix` B&B + partitions); sparse-cube geometry ($n \ge 64$) |
| 3 | ABC embeds Espresso (`src/misc/espresso/` + `abcEspresso.c`), but only prebuilt `yosys-abc` is local | Requires cloning `berkeley-abc/abc` under `third_party/abc` to patch `espresso -H` and add `horn_sop` / `&horn_cut` |
| 4 | Large geometric complexes need explicit fuzzy homological contracts | Three clean certificate tiers: `ExactHomologyBoundedCover`, `ApproxHomologyPersistence` ($\Delta \le \varepsilon$), `ApproxCoverFuzzyDC` ($|F \triangle F'|/|F| \le \varepsilon_{\text{vol}}$) |

## Execution Outcomes & Sherlock Catches (Phases 0–5 Completed)

1. **Phase 0 (Espresso C TLS)**: Converted `cube`, `cdata`, `set_family_garbage`, `sm_*_freelist`, `Rp_current`, `toggle`/`sccc_level`, `essentiality` statics to `ESP_TLS` (`_Thread_local`). Zero TSan races (`build/espresso-tsan`). All **369/369** original Berkeley PLA regression tests pass with exact SHA-256 `53f911764ba4d1799b25b43c20b23f08abe0df036fa8c76cccaf3854b8d7dd56`.
2. **Phases 1–2 (Native C Horn + Parallel Sparse-Espresso)**:
   - Sherlock Catch (TSan): `expand1()` mutates `R->active_count`/`ACTIVE` on `R` — fixed by giving each parallel chain a thread-private `sf_save(R)`.
   - Sherlock Catch (`apex4.pla`): `espresso_horn` initially unraveled `F` before chain 0, bypassing classic `espresso()`'s `Fsave->count < F->count` fallback — fixed so chain 0 runs classic `espresso()` on `Fsave` first, guaranteeing monotone $\le$ classic Espresso across all 10 hard PLAs (`misex3` `690→682` 1T / `680` 8T; `ex1010` `284→277`; `pdc` `145→139`; `apex4` `436→436`).
   - Parallel `make_sparse_parallel` is 100% bit-identical (`1.81×` on `pdc.pla`, `1.41×` on `ex4.pla`).
3. **Phase 3 (Fuzzy / $\varepsilon$-Homological Certificates)**:
   - Native C `horn_geo` + Python `fuzzy_homology.py` + fail-closed `verify_approx_homology_cert()`.
   - On noisy $64^3$ volumes ($\pm 0.08$), $\varepsilon=0$ stalls at `0.4–2.7%` reduction, whereas $\varepsilon=0.15$ collapses `94.2–99.5%` with exact $\chi$ preserved (`1, 0, 2, -1`) and `1.61–2.65×` 8T tile-parallel speedup.
4. **Phase 4 (Native Patched Berkeley ABC)**:
   - Sherlock Catch (ABC allocator): upstream ABC already marks Espresso globals `ABC_THREAD_LOCAL`, including a per-thread `blocks` allocation list in `src/misc/espresso/main.c`. To prevent cross-thread frees, both `Espresso_HornMinimize` and `Abc_NtkHornSop` use raw-buffer / SOP-text handoff + `Espresso_ThreadCleanup()`.
   - Sherlock Catch (`bw.pla` `cec`): Horn retraction $\Lambda_f(p)$ covers 100% of minterms of $p$ iff $\dim(p) \ge 2$; retracting a $\dim=1$ edge cube dropped a vertex and was caught immediately by ABC's `cec`. Guarded with `d >= 2` + `!verify(Fcand, F, D)` defense-in-depth — all exact `horn_sop` runs now pass formal `cec` equivalence (`Networks are equivalent.`).
   - Sherlock Catch (`table5.pla` latency): retracting `dim > 8` cubes flooded `Gpool` in `irredundant` (`34s` → `47ms` after capping `2 <= d <= 8` and `Gpool <= 48`, an `800×` speedup).
   - Committed portable C sources (`third_party/abc_horn/`) + idempotent `scripts/build_abc_horn.sh` (`third_party/abc/` gitignored).
5. **Phase 5 (Benchmarks, Tests, Cleanup)**:
   - Saved `benchmarks/results/c_horn_eval_2026-12-01.json` and `benchmarks/results/c_horn_eval_tables.tex`.
   - Added `tests/test_c_espresso_horn.py`, `tests/test_fuzzy_homology.py`, `tests/test_abc_horn.py` (all 22 new tests passing).
   - Updated `docs/claim-ledger.md` (`C59`–`C61`) and `NOTICE`.
   - Zero stray debug logs or temporary files remaining.
