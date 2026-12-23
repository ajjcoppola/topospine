# Watch the barcode form

Open [index.html](index.html) directly in a modern browser. Keep `viewer.js`,
`style.css` and `scenes.js` beside it. Nothing is fetched at playback time.
The seven captioned 1280 × 720 MP4s also work independently.

1. [Cubical grid & Horn peeling](index.html#grid) · [clip](00-grid.mp4) · [summary](00-grid-summary.md)
2. [Transit gaps](index.html#transit) · [clip](01-transit.mp4) · [summary](01-transit-summary.md)
3. [Cup product I · Torus vs. Sphere + rings](index.html#shapes) · [clip](02-shapes.mp4) · [summary](02-shapes-summary.md)
4. [Cup product II · Klein bottle & ℝP² self-cup](index.html#selfcup) · [clip](04-selfcup.mp4) · [summary](04-selfcup-summary.md)
5. [Cosmic voids](index.html#cosmos) · [clip](03-cosmos.mp4) · [summary](03-cosmos-summary.md)
6. [Open vs. bridged chair](index.html#chairs) · [clip](05-chairs.mp4) · [summary](05-chairs-summary.md)
7. [Silica glass rings](index.html#glass) · [clip](06-glass.mp4) · [summary](06-glass-summary.md)

Each opening frame is a useful scale. Play starts a sweep from zero. Click a
barcode row to pause inside an interval; drag a 3D view to turn it. Use the
three-way Horn-reduction control (**Full complex** · **Horn moves** ·
**Horn spine**) to compare the full filtration (cyan), equal-grade removed
Horn pairs (rose) vs. surviving spine (emerald), and the reduced emerald
spine alone—while every barcode interval stays identical.

## What is computed

`build.py` constructs Euclidean alpha complexes (and the 2D cubical grid)
with GUDHI. For simplicial studies, the filtration grade is squared radius,
converted to radius only for display and ranking. `python/topospine/core/filtered.py`
orders faces before cofaces on ties and reduces the boundary matrix over F₂
using bitsets. The reduced column of a killing simplex is a cycle present by
the paired birth grade. It need not be the shortest representative.

The builder compares the full interval multiset against GUDHI, omitting
zero-length pairs. On the subcomplex through the end of each sweep it removes
one free face and its unique coface at a time, only at equal grades. This
is the filtered Horn rule. The builder reduces the resulting boundary matrix
again and requires exact equality to the windowed barcode. A `null` death in
the replay means alive at the cutoff, not necessarily infinite in the
original filtration.

`scenes.js` is generated, not hand-authored. Its `features` are the rows
chosen for legibility. `bars` includes **all** nonempty intervals through
the cutoff for the Betti counters. The `cup` matrices (`torus`, `rings`,
`klein`, `rp2`, `s2s1`) are computed directly from F₂ cochains restricted
across each test window, not inferred from bar lengths. Visual inspiration:
[Singh et al., Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC2924880/#F4).
Filtered reduction background: [Mischaikow and Nanda](https://doi.org/10.1007/s00454-013-9529-6).

## Rebuild from the repository root

```sh
python -m pip install -e 'python[dev,gudhi]'
PYTHONPATH=python python applications/homological/barcode-lab/build.py
PYTHONPATH=python python -m pytest -q tests/test_barcode_lab.py
```

Tested with GUDHI 3.13.0. To render the optional silent captioned clips
with local Google Chrome and an H.264-capable FFmpeg:

```sh
python -m pip install playwright imageio-ffmpeg
python applications/homological/barcode-lab/render.py
```

The CSVs are the reproducible inputs. `python applications/homological/barcode-lab/fetch_data.py`
is an **optional online refresh** using curl.

## Credits for the data

- `stops.csv`: U.S. Department of Transportation, Bureau of Transportation
  Statistics, [National Transit Map — Stops](https://geodata.bts.gov/datasets/959b4adc3ff94bc6a46f2c1d515d09aa),
  [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/).
  Feed date 2026-09-23. We selected NTD 90015, longitudes −122.47…−122.42,
  latitudes 37.754…37.785, retained five fields and projected them locally.
  The additional location is hypothetical and not in the source CSV.
- `galaxies.csv`: [SDSS DR18](https://sdss.org/dr18/), SkyServer `SpecObj`,
  primary galaxy spectra with `zWarning=0`. The precise query is in
  `fetch_data.py`. [Data release and acknowledgments](https://sdss.org/collaboration/citing-sdss/).

These are independent teaching experiments, not reproductions of the
papers' catalog selections or claims about transit policy or cosmology.
