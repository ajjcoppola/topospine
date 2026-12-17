# YouTube Episode 03 — Full Teleprompter Script
**Title:** Teaching 1988 Berkeley Espresso & ABC a New Topological Trick (CAD Synthesis)  
**Target Length:** ~12–13 minutes  
**Thumbnail:** `../whiteboards/wb03_cad_abc_h3_duality.jpg` ("-10 CUBES · 100% SAT cec")  
**Companion Blog:** `../blogs/ep03_cad_abc_h3_duality.md`  
**Companion Seminar:** `../seminars/seminar2_cad_espresso_abc.pdf`

---

## [0:00–1:20] COLD OPEN / HOOK
**[B-ROLL: `docs/talks/figures/fig5_espresso_abc_benchmarks.png`]**

> "Berkeley Espresso has been the gold standard of two-level logic synthesis since 1984, and Berkeley ABC powers modern industrial chip synthesis worldwide.
>
> Today I'll show you how a topological free-face theorem lets us **break Espresso's classic `sccc`-lock plateau**—beating classic Berkeley Espresso on hard benchmark circuits like `misex3` (`690 → 680`), `ex1010` (`284 → 277`), and `pdc` (`145 → 139`) with **zero regressions across 369 bit-identical PLAs**—and then run natively inside **patched Berkeley ABC** with 100% formal SAT `cec` certification!"

---

## [1:20–5:15] H3 COMPLEMENT-BOUNDARY DUALITY (ZERO PRIME ENUMERATION!)
**[SHOW WHITEBOARD: `wb03_cad_abc_h3_duality.jpg` — Left Panel]**

> "Why didn't anyone put topological free-face collapse inside Espresso 30 years ago? Because testing whether a face $f < p$ is free seems to require enumerating **all prime implicants** $P(F)$—which explodes exponentially at 20 or 32 variables!
>
> Look at the left side of our whiteboard: **H3 Complement-Boundary Free-Face Duality** (proved in Lean 4 as `extension_blocked_iff_meets_complement` and checked on 14,682 $n=5$ cases with **0 mismatches**).
>
> A codimension-1 face $f < p$ is free in the full prime complex **if and only if** every external normal reflection of $f$ across each bound coordinate of $p$ intersects the **OFF-set $F^c$**!
>
> And guess what Espresso and ABC *already* store in memory? The OFF-set cover $R$! That means deciding free faces takes at most **$n - \dim(p)$ cube queries**—with **zero prime enumeration**! Using this + Layer-0 blob partitioning, we just solved a 20-variable CAD controller (**1,048,576-minterm universe**) from 18 cubes down to the exact optimal 9 without ever enumerating a single minterm!"

---

## [5:15–9:00] THREAD-SAFE C11 ESPRESSO (`ESP_TLS`) & PATCHED BERKELEY ABC 1.01
**[SHOW WHITEBOARD: `wb03_cad_abc_h3_duality.jpg` — Center & Right Panels]**

> "Making 1988 C code multi-threaded wasn't trivial. Classic Espresso relied on dozens of global mutable structs—`cube`, `cdata`, sparse freelists. We refactored the entire C codebase into C11 `_Thread_local` (`ESP_TLS`), verified **zero data races under ThreadSanitizer**, and verified **369 out of 369 Berkeley PLAs match the exact upstream SHA-256 hash**. That same ABC path now drives **Functional CAD** in our three-pillar package—real Verilog through Yosys with mandatory SAT `cec` (**[TEASE `wb05_three_pillar_cad.jpg`]**).
>
> Then we integrated our Horn engine natively into **Berkeley ABC 1.01** (`horn_sop` + internal `espresso -Dhorn`), carefully respecting ABC's `ABC_THREAD_LOCAL` memory pools with an explicit raw-buffer handoff across 8 threads.
>
> Every single exact 1-thread and 8-thread run passes ABC's formal SAT combinational equivalence checker **`cec`** at **100%**, delivering **`3.0–4.5×` parallel chain throughput**!"

---

## [9:00–11:30] FUZZY-DC AIG SAVINGS — AND COMPLETE HONESTY ON TRADEOFFS
**[TERMINAL B-ROLL: live `abc -c "read_pla alu4.pla; horn_sop -j 8 -E 0.05; fx; strash; print_stats"`]**

> "Now what happens when we allow a bounded **5% fuzzy-DC tolerance** (`APPROX-EPS` contract)? On `table5`, AIG AND gates drop by **-15** (`698 → 683`); on `table3`, **-14**; on `ex1010`, **-13** (`-26` vs raw); and on `alu4`, **-12** (`-131` vs raw `1052 → 921`)!
>
> And let's be 100% honest about what *didn't* win: on `misex3` (`+29` ANDs) and `5xp1` (`+7`), fewer SOP cubes actually produced *more* AIG AND gates after `fx; strash` because algebraic factoring is non-monotone. That exact finding gave us Step 1 of our Episode 6 roadmap: **co-selected factoring** that gates every candidate on post-`fx` AIG cost!"

---

## [11:30–12:30] OUTRO & CLIFFHANGER
> "We just broke `sccc`-lock in CAD logic synthesis. In Episode 4, we jump to **one million and two million noisy 3D geometric points**—and show how Mayer–Vietoris tile parallelism crushes them in under 19 milliseconds!"

---

## YouTube Description & Chapters
```text
00:00 Beating 38 years of Berkeley Espresso with zero regressions
01:20 H3 Complement-Boundary Duality (zero prime enumeration!)
05:15 Thread-safe C11 Espresso (ESP_TLS) & Patched Berkeley ABC 1.01
09:00 Fuzzy-DC AIG AND savings & honest non-monotone factoring tradeoffs
11:30 Teaser: Breaking 1,000,000 & 2,100,000 noisy 3D points
```
