---
name: Cube-array defs reset
overview: "Sherlock diagnosis: we crossed Alan’s cube-array absolute-minimization language with geometric grid/vertex-row surrogates. Lock a Layer-0 glossary (array of cubes → cover minterms → cyclic core), demote grids to an explicitly labeled sandbox, then only after that restate the one-recursion question and build core-correct counterexamples."
todos:
  - id: sherlock-defs-log
    content: Write SHERLOCK_DEFS_RESET log + session mirror of the wire-crossing diagnosis
    status: in_progress
  - id: glossary-doc
    content: Add docs/definitions-cube-array.md locking Layer-0 vs Layer-1 terms
    status: pending
  - id: code-paper-hygiene
    content: "Retitle grid2d/Paper A language: sandbox vs cube-array cyclic core; §defs lead with Layer 0"
    status: pending
  - id: defer-cex
    content: Hold one-recursion cex/proof until glossary signed; then Boolean-core scan only
    status: pending
isProject: false
---

# Cube-array definitions reset

## Sherlock verdict

**Problem.** Recent “counterexamples” and “cyclic cores” mixed three different objects under one name.

| Wire | Alan (home problem) | What the code/paper often did |
|------|---------------------|-------------------------------|
| Input | **Array of cubes** covering an ON-set of **minterms** (minterms implicit, not all listed) | Filled/hollow/absent **grid**; rows = **vertices** of the complex |
| Goal | Absolute min: smallest subarray of those cubes that covers every minterm | `exact_min_cost` on whatever row universe the table has |
| Legal ops | Essentials / dominance / partition on the **minterm–cube** covering table | Same algorithm in [`reduce_to_cyclic_core`](python/topospine/core/covering.py), but often applied to vertex-row grids |
| Cyclic core | Residual **after** those legal ops on that table (no unique-row essentials left) | Sometimes unreduced grids; sometimes grid cores whose “essentials” are vertex-essentials, not minterm-essentials |
| Free face | Free face in the **prime / cube complex** of that cover problem | Geometric free edge of a filled square among top cells |

So: algorithm boxes match; **row semantics** and **input object** do not. Hollow-padding grids is a geometric patch for vertex-essentials; it is not the same as “start from a cube array and reduce.” Face-row Theorem A is a different covering problem again (rows = faces), not absolute cube-array min.

```mermaid
flowchart LR
  subgraph layer0 [Layer0_home]
    cubes[ArrayOfCubes]
    on[ON_minterms_implicit]
    table[CoveringTable_minterm_x_cube]
    legal[Essentials_Dominance_Partition]
    core[CyclicCore]
    cubes --> table
    on --> table
    table --> legal --> core
  end
  subgraph layer1 [Layer1_sandbox]
    grid[FH_dot_grid]
    vrows[VertexRow_table]
    gcore[GridResidual]
    grid --> vrows --> gcore
  end
  layer1 -.->|"surrogate only; rename"| layer0
```

## Locked glossary (to write first)

Put this in a short canonical note (e.g. [`docs/definitions-cube-array.md`](docs/definitions-cube-array.md)) and mirror the Layer-0 defs at the top of Paper A §defs.

1. **Array of cubes** \(P=\{p_1,\ldots,p_m\}\): candidate cover columns (primes or given cubes).
2. **ON-set / minterms** \(F\): cover domain; may be implicit (too large to list); incidence is \(t\le p\) (containment).
3. **Covering table**: rows ⊆ faces of \(F\) (classically minterms); columns = \(P\); unit or given weights.
4. **Absolute minimum**: \(\mathrm{opt}(P,F)=\min\{|S|:S\subseteq P,\ S\ \mathrm{covers}\ F\}\).
5. **Legal reductions**: unique-row essentials, row/column dominance, partition — as in [`reduce_to_cyclic_core`](python/topospine/core/covering.py).
6. **Cyclic core**: fixed point of legal reductions on that table; by definition **no unique-row essential columns**.
7. **Collapsible / free face**: only discussed **on a cyclic core** (or with essentials already forced and recorded in the cost).
8. **Layer 1 (sandbox)**: [`grid2d`](python/topospine/cover/grid2d.py) F/H/. complexes with vertex-row or face-row tables — **geometric covering surrogates**. Never call a grid residual a “cyclic core” in Alan’s sense unless the note explicitly says *grid-surrogate core*.

## What we stop doing until glossary lands

- Quoting grid `F F H / …` drawings as cyclic-core counterexamples without saying “surrogate” and without minterm semantics.
- Treating face-row essential collapse as a theorem about absolute cube-array minimization.
- Debating one-recursion **before** the theorem statement is rewritten in Layer-0 words.

## Restated theorem question (after glossary)

> On a **cyclic core** of a minterm×cube covering table coming from an array of cubes, does there exist a **single** local recursion (one force/swap/star branch, not \(\min(C_{\mathrm{in}},C_{\mathrm{out}})\)) that always returns an absolute minimum cover?

Only then: either a Layer-0 proof + Lean certificate, or a Layer-0 counterexample (Boolean/unate cube array, reduced to a true cyclic core, free cube named, one-branch recipe named, costs shown).

## Implementation steps

1. **Sherlock log** — write [`docs/sherlock/SHERLOCK_DEFS_RESET_2026-11-22.md`](docs/sherlock/SHERLOCK_DEFS_RESET_2026-11-22.md) + session mirror (this diagnosis).
2. **Glossary doc** — [`docs/definitions-cube-array.md`](docs/definitions-cube-array.md) with the eight locked terms; link from Tutorial 01 / claim ledger pointer.
3. **Code naming hygiene** — in [`grid2d.py`](python/topospine/cover/grid2d.py) docstring and any “cyclic core” comments: say `grid_surrogate_core` / “vertex-row residual after `reduce_to_cyclic_core` on the **vertex** table.” Do not rename every API in this pass; fix language that causes wire-crossing.
4. **Paper A §defs** — lead with Layer 0 (array of cubes, minterms, absolute min, cyclic core); move F/H/. grids under an explicit “Geometric sandbox” subsection; keep far-side / Link results labeled as sandbox theorems until re-proved on Layer 0.
5. **Only after Alan signs the glossary** — reopen one-recursion: scan Boolean cyclic cores (`list_collapsible_primes` + `reduce_to_cyclic_core` on ON-set tables) for include-only / swap-only failures; present counterexamples only as reduced cores.

## Done when

- Glossary file exists and Paper A §defs lead with Layer 0.
- Grid path is explicitly sandbox in code docs + paper.
- Next math question is stated only in Layer-0 cyclic-core language (no new grid-as-core cex until then).
