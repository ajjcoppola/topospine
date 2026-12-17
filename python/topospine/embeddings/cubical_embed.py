"""Off-grid cubical embeddings: Phi_bool, Phi_box, and Phi_rule.

Provides three concrete, deterministic cubical embedding maps from external data
modalities into TopoSpine's ``CubicalComplex``:

1. ``embed_bool`` (Phi_bool):
   Binary / ternary Boolean cube specifications (bitstrings with '0', '1', '*', '-')
   mapped to ``BooleanCube`` cells in {0, 1}^d.
2. ``embed_box_cover`` (Phi_box):
   Off-grid Euclidean point clouds X in R^d quantized onto aligned grid d-cubes
   of mesh size ``h > 0``, with optional 1-ring Chebyshev neighbor padding.
3. ``embed_rule_boxes`` (Phi_rule):
   Axis-aligned threshold / decision-tree rule regions prod_i [a_i, b_i] refined
   onto a common rectilinear grid and represented as face-aligned ``GridCube``
   top cells.

Also provides ``skeletonize_point_cloud``: an end-to-end off-grid TDA pipeline
combining Phi_box -> iterative free-face pair collapse -> sparse Hodge Betti
numbers and compression metrics.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass
from typing import Sequence

from topospine.core.cubes import BooleanCube, GridCube
from topospine.core.cubical import CubicalComplex
from topospine.core.laplacian import pair_collapse_cubical
from topospine.core.sparse_hodge import cubical_sparse_spectrum


def embed_bool(
    cubes: Sequence[str | Sequence[int | None]],
    name: str = "phi_bool",
) -> CubicalComplex:
    """Phi_bool: embed binary/ternary cube tuples or strings into {0, 1}^d."""
    parsed: list[BooleanCube] = []
    seen: set[str] = set()
    width: int | None = None
    for item in cubes:
        if isinstance(item, str):
            bits = tuple(None if ch in ("*", "-") else int(ch) for ch in item.strip())
        else:
            bits = tuple(None if v is None else int(v) for v in item)
        if width is None:
            width = len(bits)
        elif len(bits) != width:
            raise ValueError(f"inconsistent cube dimension: {len(bits)} != {width}")
        for b in bits:
            if b not in (None, 0, 1):
                raise ValueError(f"invalid Boolean coordinate: {b!r}")
        bc = BooleanCube(bits)
        key = str(bc)
        if key not in seen:
            seen.add(key)
            parsed.append(bc)
    return CubicalComplex(top_cells=parsed, name=name)


def embed_box_cover(
    points: Sequence[Sequence[float]],
    h: float = 1.0,
    origin: Sequence[float] | None = None,
    pad_neighbors: bool = False,
    name: str = "phi_box",
) -> CubicalComplex:
    """Phi_box: embed an off-grid point cloud X in R^d into unit-indexed GridCubes.

    Each point x maps to integer grid cell k_i = floor((x_i - origin_i) / h),
    represented as the d-dimensional ``GridCube`` prod_i [k_i, k_i + 1].
    When ``pad_neighbors=True``, each occupied cell is dilated by its 3^d - 1
    Chebyshev neighbors (useful for coarse scale closing).
    """
    if h <= 0.0:
        raise ValueError("grid step h must be strictly positive")
    if not points:
        return CubicalComplex(top_cells=[], name=name)
    d = len(points[0])
    orig = tuple(0.0 for _ in range(d)) if origin is None else tuple(float(v) for v in origin)
    if len(orig) != d:
        raise ValueError(f"origin dimension {len(orig)} != point dimension {d}")

    occupied: set[tuple[int, ...]] = set()
    for pt in points:
        if len(pt) != d:
            raise ValueError(f"inconsistent point dimension: {len(pt)} != {d}")
        cell = tuple(math.floor((float(pt[i]) - orig[i]) / h) for i in range(d))
        occupied.add(cell)

    if pad_neighbors:
        offsets = list(itertools.product((-1, 0, 1), repeat=d))
        expanded: set[tuple[int, ...]] = set()
        for cell in occupied:
            for off in offsets:
                expanded.add(tuple(cell[i] + off[i] for i in range(d)))
        occupied = expanded

    top_cells = [
        GridCube(tuple((k, k + 1) for k in cell))
        for cell in sorted(occupied)
    ]
    return CubicalComplex(top_cells=top_cells, name=name)


def embed_rule_boxes(
    rules: Sequence[Sequence[tuple[float, float]]],
    name: str = "phi_rule",
) -> tuple[CubicalComplex, tuple[tuple[float, ...], ...]]:
    """Phi_rule: embed axis-aligned threshold rules prod_i [a_i, b_i] as GridCubes.

    Collects all unique sorted threshold breakpoints along every axis to form a
    common rectilinear subdivision so overlapping or adjacent rule boxes meet
    strictly along shared faces (valid cubical complex). Returns both the
    resulting ``CubicalComplex`` and the per-axis breakpoint tables.
    """
    if not rules:
        return CubicalComplex(top_cells=[], name=name), ()
    d = len(rules[0])
    axis_pts: list[set[float]] = [set() for _ in range(d)]
    for box in rules:
        if len(box) != d:
            raise ValueError(f"inconsistent rule box dimension: {len(box)} != {d}")
        for i, (lo, hi) in enumerate(box):
            lo_f, hi_f = float(lo), float(hi)
            if lo_f > hi_f:
                raise ValueError(f"invalid interval [{lo_f}, {hi_f}] on axis {i}")
            axis_pts[i].add(lo_f)
            axis_pts[i].add(hi_f)

    breakpoints = tuple(tuple(sorted(s)) for s in axis_pts)
    index_maps = [{v: idx for idx, v in enumerate(bp)} for bp in breakpoints]

    # Subdivide each rule box into elementary grid cells in breakpoint-index coords
    cells: set[tuple[int | tuple[int, int], ...]] = set()
    for box in rules:
        ranges: list[list[int | tuple[int, int]]] = []
        for i, (lo, hi) in enumerate(box):
            i0 = index_maps[i][float(lo)]
            i1 = index_maps[i][float(hi)]
            if i0 == i1:
                ranges.append([i0])
            else:
                ranges.append([(j, j + 1) for j in range(i0, i1)])
        for combo in itertools.product(*ranges):
            cells.add(combo)

    # Keep maximal cells (drop proper faces already contained in higher-dim cells)
    grid_cells = [GridCube(c) for c in sorted(cells, key=str)]
    maximal: list[GridCube] = []
    for c in grid_cells:
        if any(c != o and c.is_face_of(o) for o in grid_cells):
            continue
        maximal.append(c)
    return CubicalComplex(top_cells=maximal, name=name), breakpoints


@dataclass(frozen=True)
class SkeletonizationResult:
    """Result of off-grid box embedding + free-face spine reduction + sparse Hodge check."""

    initial_complex: CubicalComplex
    reduced_complex: CubicalComplex
    collapse_steps: int
    initial_cells: int
    reduced_cells: int
    initial_betti: list[int]
    reduced_betti: list[int]
    betti_preserved: bool


def skeletonize_point_cloud(
    points: Sequence[Sequence[float]],
    h: float = 1.0,
    origin: Sequence[float] | None = None,
    pad_neighbors: bool = False,
    use_volume_weights: bool = False,
    max_steps: int = 10_000,
) -> SkeletonizationResult:
    """Embed points via Phi_box, reduce by elementary free-face collapses, and
    verify Betti preservation with the sparse (optionally weighted) Hodge Laplacian.
    """
    initial = embed_box_cover(points, h=h, origin=origin, pad_neighbors=pad_neighbors)
    init_spec = cubical_sparse_spectrum(initial, use_volume_weights=use_volume_weights)

    cur = initial
    steps = 0
    while steps < max_steps:
        nxt = pair_collapse_cubical(cur)
        if nxt is None:
            break
        cur = nxt
        steps += 1

    red_spec = cubical_sparse_spectrum(cur, use_volume_weights=use_volume_weights)
    # Compare Betti vectors padded with trailing zeros to same length
    b0 = init_spec["betti_real"]
    b1 = red_spec["betti_real"]
    m = max(len(b0), len(b1))
    preserved = (b0 + [0] * (m - len(b0))) == (b1 + [0] * (m - len(b1)))

    return SkeletonizationResult(
        initial_complex=initial,
        reduced_complex=cur,
        collapse_steps=steps,
        initial_cells=int(init_spec["n_cells"]),
        reduced_cells=int(red_spec["n_cells"]),
        initial_betti=b0,
        reduced_betti=b1,
        betti_preserved=preserved,
    )


def offgrid_ring_7pt_pinch() -> list[tuple[float, float]]:
    """7-point off-grid ring + outlier whisker (pinch-vertex contact at (2,1) and (2,2)).

    Unit-grid box cover occupies 7 squares with beta = [1, 1, 0].
    """
    return [
        (0.2, 0.2),
        (1.8, 0.3),
        (2.2, 1.2),
        (1.7, 2.1),
        (0.3, 2.2),
        (0.1, 1.1),
        (-0.7, 1.1),
    ]


def offgrid_ring_9pt_collar() -> list[tuple[float, float]]:
    """9-point off-grid edge-connected 3x3 hollow collar + outlier whisker.

    Unit-grid box cover occupies all 8 outer squares of [0,3]^2 \\ [1,2]^2 plus
    the outlier square [-1,0] x [1,2], yielding a clean manifold-with-boundary
    annulus + whisker with beta = [1, 1, 0].
    """
    return offgrid_ring_7pt_pinch() + [(2.4, 0.4), (2.3, 2.4)]


def sample_rule_regions_2d() -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Four overlapping axis-aligned 2D decision-rule boxes enclosing a central hole."""
    return [
        ((0.0, 3.0), (0.0, 1.0)),  # bottom bar
        ((0.0, 3.0), (2.0, 3.0)),  # top bar
        ((0.0, 1.0), (0.0, 3.0)),  # left bar
        ((2.0, 3.0), (0.0, 3.0)),  # right bar
    ]
