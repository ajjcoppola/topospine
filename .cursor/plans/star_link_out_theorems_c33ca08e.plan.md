---
name: Star link Out theorems
overview: "Option 3: face-row star collapse as the absolute theorem; vertex-row Out_complex := Link(opposite(free face)) with exact stitch when it matches opt and otherwise explicit lower/upper bounds for cohomology-safe approx-min."
todos:
  - id: star-geom
    content: Implement st(f), link_vertices(opp), link_out_complex, face-row star collapse, (L,U) stitch helpers in grid2d/out_complex
    status: in_progress
  - id: star-audit-tests
    content: Audit Theorem A / B hit rate / gap histogram; tests for L≤opt≤U and 2x3 ring
    status: pending
  - id: star-lean
    content: "Lean StarLink.lean: face-row absolute offset + abstract L/U bound lemmas"
    status: pending
  - id: star-paper-ledger
    content: Rewrite Paper A §3 + talk for dual absolute + approx window; ledger C42–C44; Sherlock + gates
    status: pending
isProject: false
---

# Face-row star absolute + Link(opp) approx theorems

## Sherlock verdict (already run)

- Vertex-row **one-branch** star delete + always add `p` is **not** unconditionally exact (~10% fails on 3×3).
- `min(Outside_⋆∪{p}, C_out)` is exact but **identical** to classical `min(C_in,C_out)` — not a new absolute theorem.
- Face-row: free square ⇒ `p` essential (1458/1458 on 2×3 unreduced). Absolute theorem lives here.
- Probe of Link/opp Out variants ([`docs/sherlock/SHERLOCK_STAR_TRANSFORM_2026-11-22.md`](docs/sherlock/SHERLOCK_STAR_TRANSFORM_2026-11-22.md) + link-out probe): `MinCov(Outside)` is always a lower bound ingredient; closed-link Out alone is a weaker exact stitch (~36% `Reduced(M∪{p})=opt`) but still usable for bounds.

```mermaid
flowchart TB
  subgraph absolute [Absolute_face_rows]
    ff[free_face_f_of_p] --> ess[p_essential]
    ess --> st["opt K = 1 + opt K minus st f"]
  end
  subgraph approx [Approx_vertex_rows]
    ff2[free_face_f] --> opp[opp = opposite f on p]
    opp --> out["Out = Link opp as covering instance"]
    out --> M[MinCov Out]
    M --> stitch[stitch with p / Reduced]
    stitch --> bounds["L <= opt <= U"]
  end
```

## Locked definitions

**Star (face-row absolute).** For free face `f` of top cell `p`, `st(f) = {τ | f ≤ τ}` (in a 2D grid: `{f,p}` plus faces of `f`). Residual face-row instance after elementary collapse: delete those cells as rows/columns appropriately.

**Opposite.** `opp(f)` = opposite edge of `f` on square `p` (already in [`grid2d.opposite_edge`](python/topospine/cover/grid2d.py)).

**Link Out-complex (vertex-row approx).** Canonical choice for the paper/code:

- Rows: `V(lk(opp)) ∩ R`, where `lk(opp)` = residual vertices `v ∉ V(opp)` such that some residual top cell contains both `v` and at least one vertex of `opp` (combinatorial closed link in the residual 1-skeleton / top-cell incidence).
- Include `V(opp) ∩ R` in the Out rows as the **intersection collar** (so Out sees the far side of `p`).
- Columns: residual top cells meeting those rows, **excluding `p`**.

Call this `Out_link(p,f)`. (Implementation name: `link_out_complex` next to [`out_complex.py`](python/topospine/cover/out_complex.py).)

**Stitch.** `S = Reduced(M ∪ {p})` with `M = MinCov(Out_link)`. Optional competing stitch: `C_out = MinCov(R, P\{p})` only inside the *exact* characterization corollary, not inside the approx UB used for cohomology (approx must stay local).

## Theorems to prove / audit

### Absolute (face rows)

**Theorem A.** On a face-row covering table, if `f` is free for `p`, then every minimum cover contains `p`, and
`opt(K) = w(p) + opt(K \ st(f))` (unit weights: `1 + opt(K\st(f))`).

Proof sketch: freeness ⇒ some residual face-row is covered only by `p` ⇒ essential; elementary collapse removes `st(f)` without changing the residual optimum offset by `w(p)`.

Audit: exhaustive grids 2×3 / 3×3 face-row; Lean abstract essential+collapse offset; extend dichotomy tests.

### Exact stitch corollary (vertex rows)

**Theorem B (iff, local).** `cost(Reduced(M ∪ {p})) = opt` with `M = MinCov(Out_link)` iff some minimum cover includes `p` **and** the outside/far residual of that cover is optimal for `Out_link` (equivalently: far-side condition + no beneficial crossing column outside the link). Audited exhaustively; not claimed unconditional.

Keep the existing far-side theorem as the clean vertex-row absolute characterization ([`LocalTransform.lean`](lean/TopoSpine/LocalTransform.lean) / Paper A redo).

### Approx (vertex rows) — what downstream needs

**Theorem C (bounds).** For unit-weight vertex-row residuals and free `(p,f)`:

- **Lower:** `L = MinCov(Out_link)` satisfies `L ≤ opt`.
  (Any cover of `K` induces a cover of the link/collar rows after deleting `p`; proof by restriction.)
- **Upper:** `U = cost(Reduced(M ∪ {p}))` is feasible ⇒ `opt ≤ U`.
- **Gap:** `0 ≤ U − opt ≤ U − L`. Report empirical gap distribution on 3×3 / 3×4.

**Theorem D (approx-min for cohomology pipelines).** If a downstream cubical reduction only needs a cover whose nerve/Stanley–Reisner (or chosen persistence) matches that of a true min cover up to a stated equivalence, then any cover with cost `≤ U` that is built by the stitch is an **admissible approx-min certificate** whenever an independent cohomology checker accepts it; the pair `(L,U)` is the **cost window**. Paper states this as a certificate interface, not a free cohomology theorem.

Default downstream hook: existing covering-mode / spine certificates already refuse false optimality claims — extend with `(L,U,stitch_cover)` fields.

## Implementation plan

1. **Code — geometry** in [`python/topospine/cover/grid2d.py`](python/topospine/cover/grid2d.py): `opposite_edge` (done), `link_vertices(opp)`, `link_out_complex(core,p,f)`, `star_collapse_face_rows(...)`, stitch + `(L,U)` helpers.
2. **Code — Out API** in [`python/topospine/cover/out_complex.py`](python/topospine/cover/out_complex.py): variant `link_opposite` alongside keep_intersection; docstring that path/`P6` stays non-core.
3. **Audits:** `benchmarks/run_star_link_audit.py` → face-row Theorem A counts; vertex-row Theorem B hit rate; gap histogram for `(L,U)`; 2×3 ring shows `U=opt` via include stitch while old free-face swap failed.
4. **Tests:** `tests/test_star_link.py` — A on small grids; `L≤opt≤U` on all 3×3 vertex pairs; 2×3 cex bound sanity.
5. **Lean:** `lean/TopoSpine/StarLink.lean` — abstract essential⇒offset (A); abstract restriction LB + feasible UB (C); optional small `decide` face-row square. Keep `LocalTransform` far-side as vertex absolute.
6. **Papers/talk:** Paper A §3 dual arc — (1) face-row star absolute, (2) vertex-row far-side absolute, (3) Link(opp) Out approx window for cohomology-preserving pipelines. Talk: one slide star/link picture; one slide `(L,U)`.
7. **Ledger/Sherlock:** C42 Theorem A; C43 Link-Out bounds; C44 approx certificate window; update checklist, Tutorial 05, Sherlock log + session mirror; plan copies under `.cursor/plans/` and `~/.cursor/plans/`.

## Done when

- Theorem A holds on exhaustive 3×3 face-row free pairs; Lean builds with no `sorry`.
- On all 3×3 vertex-row free pairs: `L ≤ opt ≤ U` with zero violations; gap stats written.
- 2×3 ring: stitch `U = opt` (star/link include path), documented vs old transform failure.
- Paper A + talk compile; pytest + `lake build` + tutorials 01–06 pass.
