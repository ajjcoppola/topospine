# YouTube Episode 02 — Full Teleprompter Script
**Title:** This 4-Variable Circuit Broke My Intuition (Zero-Axiom Lean 4 Proof)  
**Target Length:** ~10 minutes  
**Thumbnail:** `../whiteboards/wb02_cover_noninvariance_q4.jpg` (badge: "0 AXIOMS · LEAN 4")  
**Manim Video:** `../manim/rendered/ep02_cover_noninvariance_q4.mp4`  
**Companion Blog:** `../blogs/ep02_cover_noninvariance_lean4.md`

---

## [0:00–1:10] COLD OPEN / HOOK
**[SHOW WHITEBOARD: `wb02_cover_noninvariance_q4.jpg`]**

> "Suppose I hand you two Boolean circuits—two sets of prime-implicant cubes in just **four variables**, $\{0,1\}^4$. Both covers produce the **exact same 10-minterm truth table**. Both use **only prime implicants**. Both achieve the **global minimum possible size of 4 cubes**.
>
> Quick intuition check: must their cubical complexes have the same number of connected components?
>
> Almost everyone says yes—until Lean 4 tells you **NO**."

---

## [1:10–5:15] THE TWO COUNTEREXAMPLES IN $\{0,1\}^4$
**[ROLL MANIM CLIP: `../manim/rendered/ep02_cover_noninvariance_q4.mp4`]**

> "Watch what happens in Theorem 1 right here in our Manim animation.
>
> Both $\mathcal{M}_A$ and $\mathcal{M}_B$ cover the exact same 10 vertices of the 4-cube $Q_4$. In $\mathcal{M}_A$, the four prime cubes glue together into **one connected piece**: 10 vertices, 12 edges, 3 squares, Euler characteristic $\chi = 1$, and $\beta_0 = 1$.
>
> Now swap just **one** optimal prime implicant—replace `00**` with `*01*`. Every single truth-table bit is still 100% identical! It's still size 4—the global optimum! Yet the complex loses one bridging edge: 10 vertices, 11 edges, 3 squares, $\chi = 2$, and **$\beta_0 = 2$**—the object literally splits into two disconnected pieces! And we checked all 256 Boolean functions in $Q_3$ exhaustively: $n = 4$ is the **exact minimal dimension** where this happens.
>
> And look at Theorem 2 on the right: on a 12-minterm ON-set in $Q_4$, two strictly vertex-irredundant covers disagree on **1-dimensional homology $\beta_1$**. $\mathcal{C}_{\mathrm{ring}}$ forms a genuine 1-cycle ($\chi = 0, \beta_1 = 1$), while $\mathcal{C}_{\mathrm{tree}}$ covers the exact same 12 vertices as a contractible tree ($\chi = 1, \beta_1 = 0$)—completely destroying the hole!"

---

## [5:15–8:00] LIVE LEAN 4 KERNEL AUDIT
**[IDE B-ROLL: open `lean/TopoSpine/CoverNonInvariance.lean` & run `lake build TopoSpine.CoverNonInvariance`]**

> "Notice this isn't a hand-wavy claim or a numerical floating-point quirk. Open `lean/TopoSpine/CoverNonInvariance.lean`. Every single property—the ternary cube partial order, exact ON-set equality, primality of every cube, non-existence of any 3-cube cover, and the exact face counts $(V, E, F)$—is checked directly by Lean 4's kernel with **zero custom axioms and zero `sorry`**. You can verify `#print axioms` yourself in three seconds."

---

## [8:00–10:00] THE ENGINEERING LESSON & CLIFFHANGER
**[SHOW WHITEBOARD: `wb02_cover_noninvariance_q4.jpg` bottom banner]**

> "Here is the golden rule that shapes everything in TopoSpine:
>
> **Truth-table equivalence is NOT topological equivalence.** If you run Quine–McCluskey, classic Espresso, or greedy set cover on point clouds, threshold rules, or CAD geometry, you can silently fabricate components or erase holes. That's why we explicitly separate our **Boolean equivalence contract (SAT `cec`)** from our **topological contract (Horn retraction / `ApproxHomologyCertificate`)**.
>
> Now for the engineering twist: in Episode 3, we take Horn retraction and put it straight inside **1988 C11 Berkeley Espresso** and **patched Berkeley ABC**—and beat classic Espresso with zero regressions. See you there!"

---

## YouTube Description & Chapters
```text
00:00 The intuition trap in 4 Boolean variables
01:10 Manim animation: Breaking beta_0 and beta_1 in Q_4
05:15 Zero-axiom Lean 4 kernel verification (CoverNonInvariance.lean)
08:00 Separating Boolean (SAT cec) vs. Topological contracts
```
