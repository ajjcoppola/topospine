# Tutorial 09 — Large 3D Geometry with Certified $\varepsilon$-Homological Horn Collapse

**Runner:** `python3 tutorials/run_tutorial_09.py` (about 1 s; requires `make -C third_party/espresso build`).

On large noisy 3D cubical complexes (medical CT/MRI volumes, LiDAR occupancy grids,
porous-media micro-CT), exact filtration-preserving collapse ($\varepsilon = 0$)
stalls almost immediately because $\pm 0.08$ sensor noise creates tiny local inversions
on boundary facets.

This tutorial shows how TopoSpine's **$\varepsilon$-homological Horn collapse**
(`third_party/espresso/build/horn_geo` and `python/topospine/cover/fuzzy_homology.py`)
breaks the noise-stall wall while staying mathematically honest:

1. **Exact vs. $\varepsilon$-persistence collapse** — compare $\varepsilon = 0.00$
   (`0.4%–2.7%` reduction) against $\varepsilon = 0.15$ (`94.2%–99.5%` reduction) on
   noisy $64^3$ `blob`, `torus`, `hollow_shell`, and `double_torus` volumes.
2. **Exact total-space topology preservation** — every removed voxel is a 3D simple
   point in the unweighted complex, so Euler characteristic $\chi$ (`1, 0, 2, -1`) and
   total-space homology $H_*(K;\mathbb{F}_2)$ are preserved *exactly*, while persistence
   shift is bounded in bottleneck distance by $\max|\Delta f| \le \varepsilon$.
3. **8-core tile-parallel Mayer–Vietoris collapse (`-j 8`)** — Pass 1 collapses
   $2\times 2\times 2$ interior tiles in parallel with locked 1-voxel seams; Pass 2
   reconciles seams sequentially (`1.6x–2.7x` speedup in `2–7 ms`).
4. **Fail-closed honesty verification** — `verify_approx_homology_cert()` accepts valid
   certificates and *rejects* any certificate that claims exact persistence isomorphism
   when $\varepsilon > 0$ or mutates $\chi$ without fuzzy removals.

## Quick CLI commands

```bash
# Exact (eps=0) stalls at 1.1% on noisy 64^3 torus
third_party/espresso/build/horn_geo --kind torus --n 64 --eps 0.00 --noise 0.08 -j 1

# Persistence-relaxed (eps=0.15) collapses 97.4% in 6ms (1T) or 95.9% in 2.8ms (8T)
third_party/espresso/build/horn_geo --kind torus --n 64 --eps 0.15 --noise 0.08 -j 1
third_party/espresso/build/horn_geo --kind torus --n 64 --eps 0.15 --noise 0.08 -j 8
```
