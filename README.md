# TopoSpine

How small can we make a geometric representation while keeping the features
we want to study? TopoSpine reduces geometric data while preserving specified
homology or cohomology information. Depending on the study, that can mean
keeping track of components, loops and cavities, or checking how cohomology
classes multiply. [Try the live studies at MathNgn](https://mathngn.pplx.app/topospine/START-HERE.html).

This is also a way to approach **approximate optimization of representations**.
Search for a smaller complex, then check the chosen invariants. The search
need not find the smallest possible representation. Preserving a selected
invariant does not mean preserving every geometric or metric property.

**Where it started.** TopoSpine began as an effort to improve logic
minimization. That line of work led to [Paper A](papers/A-cyclic-core/).
The main application today is reducing geometric data. The two problems
have different checks. In Boolean covering, every ON-set point must be covered,
every OFF-set point excluded, and don't-care points may be covered or left
out. Horn reduction does not delete required points. No performance advantage
over ABC's shuffled restarts is claimed.

**Reading the earlier papers:** For current qualifications see
[claims C49, C53 and C54](docs/claim-ledger.md). In particular, the E1
example compares finite covers. It does not establish escape from a local
minimum. The earlier paper and release files are retained as historical records.

The v0.2 starter pack is the existing release. These source changes do not
replace that release.

**New to TopoSpine?** Download the [v0.2 homological applications starter pack](https://github.com/ajjcoppola/topospine/releases/tag/v0.2-homological-applications),
extract it, and open `START-HERE.html`. Watch a gap in San Francisco transit
coverage, compare a torus with a sphere and two rings, and rotate a shell of
galaxies. No Python installation is needed. See [all applications](applications/)
or [the field studies and their data sources](applications/homological/).

**How did logic minimization lead to TopoSpine?** The [historical archive](archive/README.md)
traces the question from Cover Homology at IWLS in 1998 through the Coppola–Weiss
cyclic-core drafts and the 2022 PNW SIAM talk. It also preserves the related PDCRC benchmark work.

**Previous milestone:** **Springboard Release `v0.1-horn-springboard`** at
[`releases/v0.1-horn-springboard/index.html`](releases/v0.1-horn-springboard/index.html)
(Announcement blog + whiteboards, Horn theory **Paper A** + Wave-1 companion **Paper E**,
**Seminar 1** + Paper A talk, and **Episode 01** Horn blog). Claim ledger through **C67**
(three-pillar CAD). Papers **A**/**E** are Wave~1; **H** covers million-point ABC Horn;
**G** (weighted Hodge) is Track-2 deferred. Full media portal:
[`series/track1-million-point/index.html`](series/track1-million-point/index.html).
See [`docs/claim-ledger.md`](docs/claim-ledger.md).

## Papers

| Paper | Topic | Ledger |
|-------|--------|--------|
| [A](papers/A-cyclic-core/) | Layer-0 cyclic cores, H1–H4, Espresso-Horn | C45–C55 |
| [B](papers/B-certified-synthesis/) | Certificate-carrying pass manager | C11–C17, C21→C56 |
| [C](papers/C-abc-bio-molecular/) | Don't-care spines, ABC bio | C18–C20 |
| [D](papers/D-embeddings-operators/) | Embeddings / real Laplacians | C29–C31 |
| [E](papers/E-tda-horn-programs/) | Horn for TDA programs, Espresso CLI | C56–C58 |

Companion intuition (grids only): [`papers/A-cyclic-core/intuition_examples.tex`](papers/A-cyclic-core/intuition_examples.tex).

## Quick start

```bash
cd python && pip install -e ".[dev]"
pytest ../tests -q
python ../tutorials/run_tutorial_01.py   # ... through run_tutorial_06.py
cd ../lean && lake build
# Optional release gate:
# bash ../scripts/release_gate.sh
```

SciPy and NetworkX are installed by default. Add `pip install -e ".[gudhi]"`
for the optional GUDHI baselines.
Classic Espresso: build under `third_party/espresso` (see `NOTICE`) or put `espresso` on `PATH`.

## Layout

```
TopoSpine/
  archive/           # historical papers, benchmark work and slides, 1998–2022
  docs/              # Claim ledger, camera-ready, Sherlock, arXiv freeze
  python/topospine/  # Certificate-first Python package
  lean/TopoSpine/    # Lean 4 formalization
  certificates/      # JSON schemas + golden traces
  tutorials/         # Runnable tutorials 01–06
  papers/            # A–E (+ A intuition companion)
  applications/      # Homological field studies, medical and molecular pipelines
  third_party/       # Berkeley Espresso sources (NOTICE)
  scripts/           # release_gate.sh
```

## Tracks

| Track | Question | Output |
|-------|----------|--------|
| TopoSpine-Min | When does geometry reduce covering search while preserving optimality? | Cover solver + certificates |
| TopoSpine-TDA | How can complexes be rewritten without losing specified topology? | Cubical/flag synthesis + Horn covering |
| TopoSpine-Lean | Which transformations can be independently verified? | Formal defs + finite soundness theorems |

## Citation

See [`CITATION.cff`](CITATION.cff). Prefer citing the arXiv Wave~1 papers (A+E) once IDs are assigned.

## License

MIT — see [`LICENSE`](LICENSE). Third-party Espresso retains its Berkeley license — see [`NOTICE`](NOTICE).
