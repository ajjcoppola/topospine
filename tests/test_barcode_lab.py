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


def test_cubical_grid_horn_reduction(lab):
    scenes, _ = lab
    g = scenes["grid"]
    assert g["kind"] == "cubical"
    assert (g["count"], g["kept"], g["pairs"]) == (567, 205, 181)
    assert g["count"] - g["kept"] == 2 * g["pairs"]
    assert len(g["bars"]) == 16
    assert sum(1 for k, _, _ in g["bars"] if k == 0) == 13
    assert sum(1 for k, _, _ in g["bars"] if k == 1) == 3
    assert betti(g, 1.55) == Counter({0: 1, 1: 3})
    # Check each removed cell has a valid step in 1..181 and each step removes exactly 2 cells
    steps = Counter(c[4] for c in g["cells"] if c[3] == 0)
    assert len(steps) == 181 and all(v == 2 for v in steps.values())


def test_transit_counterfactual(lab):
    scenes, _ = lab
    observed, extra = scenes["stops"], scenes["extra"]
    assert len(observed["points"]) == 513
    assert betti(observed, 350)[1] == 1
    assert betti(extra, 350)[1] == 0
    assert extra["points"][-1] == observed["features"][0]["center"]


def test_two_clouds_are_distinguished_over_the_entire_window(lab):
    scenes, _ = lab
    for name in ("torus", "rings", "klein"):
        scene = scenes[name]
        assert not any(.6 < t <= .8 for _, b, d in scene["bars"] for t in (b, d) if t is not None)
        assert betti(scene, .6) == Counter({0: 1, 1: 2, 2: 1})
    assert scenes["torus"]["cup"] == [[0, 1], [1, 0]]
    assert scenes["rings"]["cup"] == [[0, 0], [0, 0]]
    assert scenes["klein"]["cup"] == [[0, 1], [1, 1]]


def test_self_cup_projective_plane_vs_wedge(lab):
    scenes, _ = lab
    for name in ("rp2", "s2s1"):
        scene = scenes[name]
        assert not any(.48 < t <= .65 for _, b, d in scene["bars"] for t in (b, d) if t is not None)
        assert betti(scene, .48) == Counter({0: 1, 1: 1, 2: 1})
    assert scenes["rp2"]["cup"] == [[1]]
    assert scenes["s2s1"]["cup"] == [[0]]


def test_paired_chairs_and_silica_glass(lab):
    scenes, _ = lab
    open_c, bridge_c = scenes["chair_open"], scenes["chair_bridge"]
    assert open_c["features"][0]["d"] - open_c["features"][0]["b"] > 0.75
    # Bridging the backrest splits one big loop into two ~0.34-lifetime half-loops
    top2 = [f["d"] - f["b"] for f in bridge_c["features"][:2]]
    assert all(0.30 < life < 0.40 for life in top2)
    assert open_c["kept"] / open_c["count"] < 0.35
    assert bridge_c["kept"] / bridge_c["count"] < 0.35

    glass = scenes["glass"]
    assert len(glass["points"]) == 102
    assert glass["species"].count(0) == 46 and glass["species"].count(1) == 56
    assert len(glass["features"]) == 6
    assert all(f["k"] == 1 and (f["d"] - f["b"]) > 0.5 for f in glass["features"])


def test_cycles_and_survey_screen(lab):
    scenes, interior = lab
    assert len(scenes["sky"]["features"]) == 6
    for name, scene in scenes.items():
        assert scene["count"] - scene["kept"] == 2 * scene["pairs"] > 0
        if scene.get("kind") == "cubical":
            # Verify cubical 1-cycles are closed mod 2
            for f in scene["features"]:
                verts = Counter()
                for ex, ey in f["cycle"]:
                    if ex % 2 == 1:
                        verts[(ex - 1, ey)] += 1
                        verts[(ex + 1, ey)] += 1
                    else:
                        verts[(ex, ey - 1)] += 1
                        verts[(ex, ey + 1)] += 1
                assert all(n % 2 == 0 for n in verts.values())
            continue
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
