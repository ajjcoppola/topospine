"""Persistence checks for the offline visual series (no network or video dependencies)."""
import runpy
from collections import Counter
from itertools import combinations
from math import inf
from pathlib import Path

import numpy as np
import pytest

from topospine.core.filtered import filtered_spine, persistence_f2


def test_triangle_with_distinct_and_equal_grades():
    k = {(i,): 0 for i in range(3)}
    k.update({s: 1 for s in combinations(range(3), 2)})
    k[0, 1, 2] = 2
    bars = persistence_f2(k)
    assert sorted((b.dimension, b.birth, b.death) for b in bars) == [
        (0, 0, 1), (0, 0, 1), (0, 0, inf), (1, 1, 2)]
    assert set(next(b.cycle for b in bars if b.dimension)) == {(0, 1), (0, 2), (1, 2)}
    assert not filtered_spine(k)[1]  # A collapse would destroy the loop too early.
    k[0, 1, 2] = 1
    reduced, steps = filtered_spine(k)
    assert len(steps) == 1
    # The merge edges can change under a collapse, but not the intervals.
    for complex_ in (k, reduced):
        assert sorted((b.dimension, b.birth, b.death) for b in persistence_f2(complex_)) == [
            (0, 0, 1), (0, 0, 1), (0, 0, inf)]


@pytest.mark.parametrize("bad", [{(0, 1): 1}, {(0,): 2, (1,): 0, (0, 1): 1}, {(0,): np.nan}])
def test_invalid_filtrations(bad):
    for fn in (persistence_f2, filtered_spine):
        with pytest.raises(ValueError):
            fn(bad)


@pytest.fixture(scope="module")
def lab():
    pytest.importorskip("gudhi")
    ns = runpy.run_path(str(Path(__file__).parents[1] / "applications/homological/barcode-lab/build.py"))
    return ns["build"](), ns["interior"]


def betti(scene, r):
    return Counter(k for k, b, d in scene["bars"] if b <= r and (d is None or r < d))


def test_transit_counterfactual(lab):
    scenes, _ = lab
    observed, extra = scenes["stops"], scenes["extra"]
    assert len(observed["points"]) == 513
    assert betti(observed, 350)[1] == 1
    assert betti(extra, 350)[1] == 0
    assert extra["points"][-1] == observed["features"][0]["center"]


def test_two_clouds_are_distinguished_over_the_entire_window(lab):
    scenes, _ = lab
    for name in ("torus", "rings"):
        scene = scenes[name]
        assert not any(.6 < t <= .8 for _, b, d in scene["bars"] for t in (b, d) if t is not None)
        assert betti(scene, .6) == Counter({0: 1, 1: 2, 2: 1})
    assert scenes["torus"]["cup"] == [[0, 1], [1, 0]]
    assert scenes["rings"]["cup"] == [[0, 0], [0, 0]]


def test_cycles_and_survey_screen(lab):
    scenes, interior = lab
    assert len(scenes["sky"]["features"]) == 6
    for name, scene in scenes.items():
        assert scene["count"] - scene["kept"] == 2 * scene["pairs"] > 0
        times = {tuple(ids): t for key in ("edges", "triangles") for t, _, *ids in scene[key]}
        for f in scene["features"]:
            assert max(times[s] for s in f["cycle"]) == f["b"] < f["d"]
            boundary = Counter(face for s in f["cycle"] for face in combinations(s, f["k"]))
            assert all(n % 2 == 0 for n in boundary.values())
            if "center" in f:
                distances = np.linalg.norm(np.array(scene["points"]) - f["center"], axis=1)
                assert distances.min() == pytest.approx(f["d"])
            if name == "sky":
                assert f["k"] == 2 and interior(f["center"], f["d"])
