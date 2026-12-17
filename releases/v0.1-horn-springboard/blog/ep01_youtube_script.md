# YouTube Episode 01 — Full Teleprompter Script
**Title:** Squeezing a Cube Without Breaking Its Holes (The Original Horn Retraction Idea)  
**Target Length:** ~10–11 minutes  
**Thumbnail:** `../whiteboards/wb01_horn_to_million_point.jpg` (left crop + "99% GONE, 0 HOLES BROKEN")  
**Manim Video:** `../manim/rendered/ep01_horn_retraction.mp4`  
**Companion Blog:** `../blogs/ep01_original_horn_idea.md`

---

## [0:00–1:15] COLD OPEN / HOOK
**[B-ROLL: `series/examples/fig_industrial_million_point.png` — highlight CAD Manifold 99.6% in 17.3 ms]**

> "Imagine I hand you a 3D scan of a jet-engine cooling manifold made of one million voxels—252,000 solid metal cubes pierced by three cooling tunnels. Now imagine I delete **99.6% of those cubes** in **17 milliseconds**, leaving behind just 974 voxels—and I hand you a mathematical proof that I didn't close a single cooling tunnel, poke a single new hole, or disconnect a single piece.
>
> How on Earth do you throw away 99.6% of a geometric object—or a Boolean circuit—without breaking its topology?
>
> Today is Episode 1 of our six-part series taking one dead-simple geometric move—**cubical Horn retraction**—all the way from a single square on a whiteboard to breaking the million-point barrier in CAD, computational biology, and quantum error correction."

---

## [1:15–4:30] THE WHITEBOARD IDEA: FREE FACES & HORNS
**[SHOW WHITEBOARD: `wb01_horn_to_million_point.jpg` — Left Column]**

> "Let's zoom all the way down to a single 3D cube $p$—or even simpler, a 2D square. Suppose one of its boundary faces $f$ is completely exposed to the outside world. No other cube in our entire complex touches $f$. Topologists call $(f, p)$ a **free-face pair**.
>
> Look at what happens if you poke your thumb through that exposed red face $f$ and push the interior of the cube back onto the remaining boundary faces—the other three edges of a square, or the other five faces of a 3D cube.
>
> That remaining boundary—$\Lambda_f(p) = \partial p \setminus \{f\}$—is called a **cubical horn**. Because you can smoothly deform the solid cube straight onto its horn via a radial $\ell_\infty$ retraction without tearing or gluing anything, Whitehead proved back in 1939 that deleting $(f, p)$ preserves **every single topological invariant**: connected components $\beta_0$, loops $\beta_1$, cavities $\beta_2$, cohomology $H^*(K; \mathbb{F}_2)$, and the Euler characteristic $\chi$."

---

## [4:30–8:00] THE 2007 TWIST: HOMOTOPY MODE VS. COVERING MODE
**[ROLL MANIM CLIP: `../manim/rendered/ep01_horn_retraction.mp4`]**

> "Now here is where our story gets interesting—and where pure topology collides with circuit design and logic synthesis.
>
> Back in Coppola–Weiss (2007), we asked: *can we use free-face collapses to minimize Boolean logic covers?*
>
> In pure TDA—what we call **homotopy mode**—you just delete the top cube $p$ and its free face $f$, and you're done.
>
> But in **covering mode**—like minimizing a Boolean truth table in CAD—you CANNOT just delete $p$, because its vertices are ON-minterms that STILL must be covered! And if you naively try to swap $p$ for just *one* opposite face, you either leave vertices uncovered or get trapped in a suboptimal cover!
>
> Look at the Manim animation right here. Instead of swapping $p$ for a single face, **active Horn retraction** replaces $p$ by its entire active horn $\Lambda_f(p) = \partial p \setminus \{f\}$:
> - Every single vertex of $p$ remains **100% covered**!
> - Exact cohomology $H^*(K; \mathbb{F}_2)$ remains **100% preserved**!
> - And on exhaustive $n=5$ Boolean cyclic cores, active Horn retraction strictly beats single-face swaps—**94.3% vs 92.6%** exact optimality, with a minimal $5\times 4$ counterexample proved in Lean 4 where single-face swap stalls at cost 3 while Horn retraction hits the exact optimum 2!"

---

## [8:00–10:15] LIVE TERMINAL DEMO
**[TERMINAL B-ROLL: run `reduce_2007_horn()` live]**

> "Let's run it live on the classic Coppola–Weiss 2007 cyclic core right now. Watch the output: nine Horn retraction steps drop the maximum dimension from 2 down to 1, while the exact $\mathbb{F}_2$ Betti numbers stay completely untouched—and on a solid $8^3$ 3D voxel blob in covering mode, where naive covering-aware collapse makes zero moves, Horn covering executes 132 steps and slashes top 3-cubes from 81 down to 27!"

---

## [10:15–11:00] OUTRO & CLIFFHANGER
**[SHOW WHITEBOARD: teaser flash of `wb02_cover_noninvariance_q4.jpg`]**

> "Now, if you're a sharp skeptic, you might be yelling at your screen right now: *'Alan, why work so hard to preserve topology during logic minimization? Doesn't ANY minimum prime-implicant cover of the same truth table automatically have the same Betti numbers?'*
>
> That feels so obviously true—and it is **provably FALSE**. In Episode 2, I'll show you a tiny 4-variable Boolean function—machine-checked in Lean 4 with **zero custom axioms**—where two *global minimum* prime covers of the exact same truth table split a connected shape into two pieces and destroy holes. See you in Episode 2!"

---

## YouTube Description & Chapters
```text
00:00 Deleting 99.6% of a million-voxel manifold in 17 ms
01:15 Free faces and cubical horns on the whiteboard
04:30 Homotopy mode vs. Covering mode (Manim animation)
08:00 Live terminal demo on the Coppola–Weiss 2007 core
10:15 Cliffhanger: Do minimum prime covers preserve topology?
```
