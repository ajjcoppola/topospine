"""Small filtered simplicial complexes: equal-grade collapses and F2 persistence.

Finite bars carry a cycle, not just the simplex that creates the class. Grades
are used verbatim; in particular there is no tolerance for a collapse pair.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations
from math import inf, isfinite

from .cohomology import Simplex

Grades = dict[Simplex, float]


def _faces(s: Simplex):
    return combinations(s, len(s) - 1) if len(s) > 1 else ()


def _validate(grades: Grades) -> None:
    for s, t in grades.items():
        if not s or tuple(sorted(set(s))) != s or not isfinite(t):
            raise ValueError(f"Invalid simplex or grade: {s}, {t}")
        if any(grades.get(f, inf) > t for f in _faces(s)):
            raise ValueError(f"Missing or late face of {s}")


def filtered_spine(grades: Grades) -> tuple[Grades, list[tuple[Simplex, Simplex]]]:
    """Simplicial counterpart of filtration_compatible_spine, with a free-face queue."""
    _validate(grades)
    remaining = grades.copy()
    above = defaultdict(set)
    for s in grades:
        for f in _faces(s):
            above[f].add(s)
    queue = deque(sorted(f for f in above if len(above[f]) == 1))
    steps = []
    while queue:
        f = queue.popleft()
        if f not in remaining or len(above[f]) != 1:
            continue
        # A unique immediate coface in a simplicial complex must be maximal.
        g, = above[f]
        if grades[g] != grades[f]:
            continue
        steps.append((f, g))
        for s in (g, f):
            del remaining[s]
            for face in _faces(s):
                above[face].remove(s)
                if len(above[face]) == 1:
                    queue.append(face)
    return remaining, steps


@dataclass(frozen=True)
class Interval:
    dimension: int
    birth: float
    death: float
    killer: Simplex | None
    cycle: tuple[Simplex, ...]


def persistence_f2(grades: Grades) -> list[Interval]:
    """Reduce boundary columns in filtration order. Omit zero-length intervals.

    The reduced column of a killing simplex is a cycle with leading term
    the paired birth simplex. This representative exists throughout [b,d).
    Unpaired births have no killing column; their cycle field is empty.
    """
    _validate(grades)
    order = sorted(grades, key=lambda s: (grades[s], len(s), s))
    index = {s: i for i, s in enumerate(order)}
    pivots: dict[int, int] = {}
    live = set()
    bars = []
    for i, s in enumerate(order):
        col = sum(1 << index[f] for f in _faces(s))
        while col and (j := col.bit_length() - 1) in pivots:
            col ^= pivots[j]
        if not col:
            live.add(i)
            continue
        j = col.bit_length() - 1
        pivots[j] = col
        live.remove(j)
        b, d = grades[order[j]], grades[s]
        if b < d:
            cycle = []
            while col:
                k = col.bit_length() - 1
                cycle.append(order[k])
                col ^= 1 << k
            bars.append(Interval(len(s) - 2, b, d, s, tuple(cycle)))
    for j in sorted(live):
        s = order[j]
        bars.append(Interval(len(s) - 1, grades[s], inf, None, ()))
    return bars
