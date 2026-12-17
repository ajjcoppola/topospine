# Summary: Ep 01 — The Original Horn Idea (Initial Breakthrough Blog)

- **Artifact:** `series/track1-million-point/blogs/ep01_original_horn_idea.md`
- **Role:** Initial Technical Blog Article bridging intuition to Paper A (`v0.1-horn-springboard`, Part I)
- **Contract / Claims:** `EXACT` · Claim Ledger **C45–C56**
- **Companion Media:** `wb01_horn_to_million_point.jpg`, `ep01_horn_retraction.mp4`, `ep01_script.md`

## 30-Second Summary

Explains the core geometric breakthrough behind TopoSpine: why deleting a free-face cube or doing a single-face swap breaks or stalls Boolean covering, whereas replacing the top cube by its entire **active cubical horn** $\Lambda_f(p) = \partial p \setminus \{f\}$ preserves **100% ON-set coverage** and **exact cohomology $H^*(K; \mathbb{F}_2)$** simultaneously.

## Key Takeaways

- **Active Horn Retraction ($R_f = \{f, p\}$):** Strictly dominates single-face swaps (`94.3%` vs. `92.6%` exact recovery on $n=5$ cyclic cores; minimal $5\times 4$ witness proved in Lean 4).
- **Closes Historical Covering Vacuity:** Reduces the Coppola–Weiss 2007 core (`9` Horn steps, `max_dim: 2 -> 1`, exact $\beta$ preserved) and $8^3$ solid blobs (`132` steps, 3-cubes `81 -> 27`) where single-face covering collapse stalled completely.
- **Paper A Map in One Table:** Summarizes Theorems **H1–H4** (Horn retraction, cylinder/cone-prism, H3 complement duality, controlled chains) and **E1** (escaping Espresso `sccc` stalls).
- **10-Second Live Verification:** Includes copy-pasteable `reduce_2007_horn()` command.

## Best Audience

Engineers, TDA researchers, and EDA practitioners wanting the intuition and math of Horn retraction before reading Paper A.
