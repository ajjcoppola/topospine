# YouTube Episode 04 — Full Teleprompter Script
**Title:** Breaking the Million-Point Barrier in 18 Milliseconds (Mayer–Vietoris Tile Parallelism)  
**Target Length:** ~11–12 minutes  
**Thumbnail:** `../../../papers/H-million-point-abc-horn/fig_million_point_scaling.png` ("2.1 MILLION POINTS · 33 ms")  
**Manim Video:** `../manim/rendered/ep04_million_point_mayer_vietoris.mp4`  
**Companion Blog:** `../blogs/ep04_million_point_mayer_vietoris.md`

---

## [0:00–1:30] COLD OPEN / LIVE SIDE-BY-SIDE SHOCK
**[TERMINAL B-ROLL: run `horn_geo --kind hollow_shell --n 128 --eps 0.0` vs `--eps 0.15 -j 8`]**

> "Watch these two commands run on the exact same **2.1-million-point** noisy 3D hollow shell ($128^3$ grid, 450,096 active voxels).
>
> Command 1 uses exact persistence-preserving collapses ($\varepsilon = 0$). Result? **0.7% reduced.** It basically freezes solid!
>
> Command 2 turns on our persistence-relaxed 8-thread Mayer–Vietoris Horn engine ($\varepsilon = 0.15$). Result? **450,096 voxels drop to 13,326—97.0% gone in 33.5 milliseconds!** And look at the Euler characteristic: $\chi = 2 \to 2$, preserved **exactly**!
>
> Today I'll show you why naive exact collapses die on real-world sensor noise, and how **two-pass Mayer–Vietoris tile parallelism** breaks past one million and two million points on a single laptop."

---

## [1:30–5:45] THE NOISE WALL & 2-PASS MAYER–VIETORIS TILING
**[ROLL MANIM CLIP: `../manim/rendered/ep04_million_point_mayer_vietoris.mp4`]**

> "Why did exact $\varepsilon = 0$ stall at 0.7%? Because in real data—CT scans, cryo-EM maps, CAD scans—tiny $\pm 0.08$ sensor ripples make adjacent filtration values $g(f)$ and $g(p)$ slightly unequal almost everywhere!
>
> So we relax the pairing threshold to $|g(p) - g(f)| \le \varepsilon$ while **still enforcing a genuine 3D simple-point Horn collapse at every step**. That means total-space homology $H^*(K; \mathbb{F}_2)$ and Euler characteristic $\chi$ remain **100% exact**, while persistence diagram perturbation is strictly bounded by $d_B \le \Delta_{\max} \le \varepsilon$!
>
> Now watch our Manim animation of **2-Pass Mayer–Vietoris Tile Parallelism**:
> - **Pass 1:** We slice the $100^3$ or $128^3$ volume into $2\times 2\times 2 = 8$ tiles and freeze a thin 1-voxel halo (`seam_lock`) along internal boundaries. All 8 CPU threads collapse their tile interiors completely lock-free—no mutexes, no atomics!
> - **Pass 2:** We unlock those thin seam planes and run a single blazingly fast reconciliation sweep over the residual 3–5% skeleton!"

---

## [5:45–9:30] FAIL-CLOSED CERTIFICATES & SCALING PAST 2.1 MILLION POINTS
**[SHOW FIGURE: `../../../papers/H-million-point-abc-horn/fig_million_point_scaling.png`]**

> "Look at this live scaling chart across $64^3$ (0.26M), $100^3$ (1.00M), and $128^3$ (2.10M) points:
> - On `100^3`, every single topology (`blob`, `torus`, `hollow_shell`, `double_torus`) finishes in **4.8 to 18.4 milliseconds** with **95.9–99.7% reduction**.
> - On `128^3` (2.1M points), `blob` compresses **99.8%** (`399,904 → 938`) in **30.9 ms**, and `hollow_shell` hits **3.79×** 8-core speedup in **33.5 ms**!
> - Even better: speedup **improves** as the grid gets bigger, because volume grows as $N^3$ while seam planes only grow as $N^2$!
> - And every single run emits a JSON `ApproxHomologyCertificate` audited by our fail-closed checker (`verify_approx_homology_cert`)—if anyone tries to claim `exact_persistence_isomorphism=true` when $\varepsilon > 0$ or breaks $\chi$, the verifier rejects it immediately."

---

## [9:30–11:00] OUTRO & CLIFFHANGER
> "Now let's stop benchmarking spheres and tori—and plug **real industrial problems** into this engine! In Episode 5, we run one million points live across **CAD cooling manifolds**, **Cryo-EM protein channels & vascular trees**, and **Quantum surface-code spacetime lattices**!"

---

## YouTube Description & Chapters
```text
00:00 Live shock: 0.7% stall vs. 97.0% savings in 33.5 ms on 2.1M points
01:30 Manim: Why sensor noise freezes exact collapses & 2-pass Mayer-Vietoris tiling
05:45 Scaling past 1M and 2.1M points + fail-closed certificates
09:30 Next: Real CAD, CompBio & Quantum million-point workflows
```
