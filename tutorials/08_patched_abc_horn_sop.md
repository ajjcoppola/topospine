# Tutorial 08 — Patched Native Berkeley ABC (`horn_sop` + `espresso -Dhorn` + `cec`)

**Runner:** `python3 tutorials/run_tutorial_08.py` (about 2 s; requires `./scripts/build_abc_horn.sh`).

This tutorial demonstrates TopoSpine's native C patch for UC Berkeley ABC~1.01
(`third_party/abc_horn/{horn.h,horn.c,abcHorn.c}` + `scripts/build_abc_horn.sh`):

1. **Node-parallel `horn_sop`** — minimizes all multi-cube SOP nodes in an ABC logic
   network across `pthreads` using ABC's `ABC_THREAD_LOCAL` Espresso arenas with
   raw-buffer / SOP-text isolation (zero cross-thread frees).
2. **Formal SAT Equivalence (`cec`)** — verifies that `read_pla; horn_sop -j 8 -K 4; fx; strash; cec`
   proves `Networks are equivalent.` on every exact benchmark (including `bw.pla`,
   where ABC's `cec` caught and guided our Theorem~1 $\dim(p) \ge 2$ exactness guard).
3. **Joint Multi-Output `espresso -Dhorn`** — runs parallel H4 Horn-Espresso directly
   from ABC's built-in `espresso` command (`misex3.pla`: `1848 -> 681` cubes in `~170ms`).
4. **Approximate Hardware Synthesis (`horn_sop -E 0.05`)** — trims post-`fx; strash`
   AIG AND gates (`-12` to `-15` AND gates on `alu4`, `ex1010`, `table3`, `table5`)
   with explicit per-node distortion upper bounds.

## Quick ABC interactive / CLI commands

```bash
# One-time build of patched Berkeley ABC under third_party/abc/abc
./scripts/build_abc_horn.sh

# Compare classic SOP Espresso vs 8-thread Horn-SOP + formal cec
third_party/abc/abc -c "read_pla third_party/espresso/examples/tlex/misex3.pla; horn_sop -C -j 1; fx; strash; print_stats; cec third_party/espresso/examples/tlex/misex3.pla"
third_party/abc/abc -c "read_pla third_party/espresso/examples/tlex/misex3.pla; horn_sop -j 8 -K 4; fx; strash; print_stats; cec third_party/espresso/examples/tlex/misex3.pla"

# Fuzzy-DC approximate synthesis (-E 0.05) on table5.pla (cuts 15 AIG AND gates at dist <= 0.0006)
third_party/abc/abc -c "read_pla third_party/espresso/examples/tlex/table5.pla; horn_sop -j 8 -E 0.05; fx; strash; print_stats"

# Multi-output Horn-Espresso directly inside ABC
third_party/abc/abc -c "espresso -s -x -Dhorn -j 8 -K 8 third_party/espresso/examples/tlex/misex3.pla"
```
