# Tutorial 07 — Native C Horn-Espresso & Parallel Sparse-Espresso

**Runner:** `python3 tutorials/run_tutorial_07.py` (about 2 s; requires `make -C third_party/espresso build`).

This tutorial walks through TopoSpine's native C11 thread-safe Espresso extensions
(`third_party/espresso/espresso/horn.c`, `sparse.c`, `mincov.c`):

1. **Monotone exact Horn-Espresso (`-Dhorn`)** — escaping `sccc`-locked local minima
   with bit-packed H3 complement free-face duality (`cdist0`) and H1 Horn retraction
   $\Lambda_f(p) = \partial p \setminus \{f\}$ ($\dim(p) \ge 2$).
2. **Parallel H4 multi-chain portfolio (`-Dhorn -j N -K M`)** — running $K$ independent
   chains across `pthreads` using `ESP_TLS` thread-local storage (0 TSan data races).
3. **Bit-identical parallel Sparse-Espresso (`-Dmake_sparse -j N`)** — parallelizing
   independent multi-output `mv_reduce` parts with deterministic sequential merge.
4. **Certified Fuzzy-DC relaxation (`-Dhorn_fuzzy -E 0.05`)** — promoting up to 5% of
   lowest-measure cubes into a fuzzy don't-care set $D_{\text{fuzzy}}$, verifying
   against $(F_{\text{core}}, D_{\text{fuzzy}})$, and checking the emitted JSON
   certificate with `verify_approx_homology_cert()`.

## Quick CLI commands

```bash
# Build native C11 binary (and optional ThreadSanitizer binary)
make -C third_party/espresso build

# Verify 369/369 bit-identical legacy Berkeley PLA regressions
./third_party/espresso/test.sh third_party/espresso/build/espresso

# Single-threaded and 8-thread Horn-Espresso with JSON certificate
third_party/espresso/build/espresso -s -x -Dhorn -j 8 -K 8 -C /tmp/misex3.json \
  third_party/espresso/examples/tlex/misex3.pla

# Parallel bit-identical Sparse-Espresso
third_party/espresso/build/espresso -s -x -Dmake_sparse -j 8 \
  third_party/espresso/examples/tlex/pdc.pla

# Certified Fuzzy-DC (5% cube promotion budget, distortion <= 0.0005 on alu4)
third_party/espresso/build/espresso -s -x -Dhorn_fuzzy -E 0.05 -j 4 -K 4 \
  -C /tmp/alu4_fuzzy.json third_party/espresso/examples/tlex/alu4.pla
```

## Expected takeaways

- On `misex3.pla`, exact Horn-Espresso reduces cubes `690 -> 682` (1T, faster than
  classic Espresso) and `690 -> 680` (8T-$K8$); on `pdc.pla`, `145 -> 139`; on
  `ex1010.pla`, `284 -> 277`, with **zero regressions** across classic hard PLAs.
- Parallel `make_sparse` produces **bit-identical** covers while speeding up `pdc.pla`
  by `~1.8x`.
- `ApproxCoverFuzzyDC` never claims exactness: its JSON certificate explicitly records
  `contract = "ApproxCoverFuzzyDC"`, `fuzzy_cubes_promoted`, and
  `fuzzy_distortion_upper_bound`.
