"""Rebuild the offline barcode viewer from the two CSV snapshots and seeded models."""
import csv
import json
from math import inf, sqrt
from pathlib import Path

import gudhi
import numpy as np

from topospine.core.cohomology import CohomologyF2
from topospine.core.filtered import filtered_spine, persistence_f2

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / f"{name}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def transit():
    rows = read("stops")
    lon, lat = np.array([(float(r["stop_lon"]), float(r["stop_lat"])) for r in rows]).T
    # Local tangent-plane approximation, east and north in metres.
    xy = np.c_[(lon + 122.445) * np.cos(np.deg2rad(37.7695)), lat - 37.7695]
    return np.deg2rad(xy) * 6371000, [r["stop_name"] for r in rows]


def models():
    rng = np.random.default_rng(17)
    a, b = np.mgrid[0:24, 0:10]
    a, b = a.ravel() * np.pi / 12, b.ravel() * np.pi / 5
    torus = np.c_[(2.2 + np.cos(b)) * np.cos(a), (2.2 + np.cos(b)) * np.sin(a), np.sin(b)]
    i = np.arange(160)
    x, phi = (2 * i + 1) / 160 - 1, i * np.pi * (3 - sqrt(5))
    rho = np.sqrt(1 - x*x)
    sphere = np.c_[x, rho * np.cos(phi), rho * np.sin(phi)]
    t = np.arange(40) * np.pi / 20
    ring = np.c_[2 + np.cos(t), np.sin(t), t * 0]
    return [p + rng.normal(0, .012, p.shape) for p in (torus, np.vstack((sphere, ring, -ring)))]


def distance(z):
    """Comoving Mpc in a flat Ωm=.3 cosmology, H0=70 km/s/Mpc."""
    nodes, weights = np.polynomial.legendre.leggauss(16)
    u = np.asarray(z)[..., None] * (nodes + 1) / 2
    return 299792.458 / 70 * z / 2 * (1 / np.sqrt(.3 * (1 + u)**3 + .7) @ weights)


def galaxies():
    rows = read("galaxies")
    ra, dec, z = np.array([[float(r[k]) for k in ("ra", "dec", "z")] for r in rows]).T
    a, d = np.deg2rad(ra - 182.5), np.deg2rad(dec)
    return distance(z)[:, None] * np.c_[np.cos(d)*np.sin(a), np.sin(d), np.cos(d)*np.cos(a)]


def interior(center, radius):
    """Require the entire death ball to lie inside our angular and radial cuts."""
    x, y, z = center
    r = np.linalg.norm(center)
    lon, lat = np.arctan2(x, z), np.arcsin(y / r)
    if radius >= r:
        return False
    pad = np.arcsin(radius / r)
    return bool(distance(.05) < r - radius and r + radius < distance(.065)
                and pad < lat < np.deg2rad(15) - pad
                and np.cos(lat) * np.sin(np.deg2rad(7.5) - abs(lon)) > radius / r)


def cup_test(grades):
    """Compute restriction of H¹ products, not merely independent Betti snapshots."""
    small, big = [CohomologyF2(s for s, t in grades.items() if t <= r*r) for r in (.6, .8)]
    if any(c.betti()[:3] != [1, 2, 1] for c in (small, big)):
        raise ValueError("Unexpected endpoint ranks")

    def restrict(degree, z):
        return sum(((z >> big.index[degree][s]) & 1) << i
                   for i, s in enumerate(small.cells[degree]))

    a, b = [restrict(1, z) for z in big.H[1]]
    if any(not small.is_cocycle(1, z) or small.is_coboundary(1, z) for z in (a, b, a ^ b)):
        raise ValueError("H¹ generators did not survive restriction")

    def product(u, v):
        p = restrict(2, big.cup(1, u, 1, v))
        if not small.is_cocycle(2, p) or p != small.cup(1, restrict(1, u), 1, restrict(1, v)):
            raise ValueError("Inconsistent restriction of the product")
        return int(not small.is_coboundary(2, p))

    return [[product(u, v) for v in big.H[1]] for u in big.H[1]]


def center_of(vertices):
    offsets = vertices[1:] - vertices[0]
    return vertices[0] + np.linalg.solve(2 * offsets, (offsets**2).sum(axis=1))


def signatures(bars):
    return sorted((b.dimension, b.birth, b.death) for b in bars)


def compute(points, end, kind):
    tree = gudhi.AlphaComplex(points=points).create_simplex_tree()
    grades = {tuple(sorted(s)): t for s, t in tree.get_filtration()}
    bars = persistence_f2(grades)
    ref = tree.persistence(homology_coeff_field=2, persistence_dim_max=True)
    if signatures(bars) != sorted((k, b, d) for k, (b, d) in ref):
        raise ValueError("Boundary reduction disagrees with GUDHI")
    # Compare restricted persistence modules; a bar outliving the movie is censored.
    window = {s: t for s, t in grades.items() if t <= end*end}
    spine, steps = filtered_spine(window)
    clipped = sorted((k, b, d if d <= end*end else inf) for k, b, d in signatures(bars)
                     if b <= end*end)
    if clipped != signatures(persistence_f2(spine)):
        raise ValueError("Filtered spine changed a barcode")

    ranked = sorted(bars, key=lambda b: sqrt(b.death) - sqrt(b.birth), reverse=True)
    selected = []
    for bar in ranked:
        if not bar.killer or bar.death > end*end:
            continue
        if kind == "model":
            if not (bar.dimension in (1, 2) and bar.birth <= .6**2 and bar.death > .8**2):
                continue
        elif bar.dimension != points.shape[1] - 1:
            continue
        feature = dict(k=bar.dimension, b=sqrt(bar.birth), d=sqrt(bar.death),
                       cycle=bar.cycle, killer=bar.killer)
        if kind != "model":
            center = center_of(points[list(bar.killer)])
            if kind == "sky" and not interior(center, feature["d"]):
                continue
            feature["center"] = center.tolist()
        selected.append(feature)
        if len(selected) == 6:
            break
    if not selected:
        raise ValueError(f"No displayable intervals for {kind}")
    if kind == "model":
        selected.sort(key=lambda f: f["k"])
    # All intervals drive the counters, including ones too short for the focus list.
    out = dict(points=points.tolist(), end=end, features=selected,
               bars=[[k, sqrt(b), sqrt(d) if d < inf else None] for k, b, d in clipped],
               count=len(window), kept=len(spine), pairs=len(steps))
    for key, size in [("edges", 2), ("triangles", 3)]:
        out[key] = [[sqrt(t), int(s in spine), *s] for s, t in window.items() if len(s) == size]
    if kind == "model":
        out["cup"] = cup_test(grades)
    return out


def build():
    xy, labels = transit()
    stops = compute(xy, 500, "stops")
    site = stops["features"][0]["center"]
    extra = compute(np.vstack((xy, site)), 500, "stops")
    stops["labels"], extra["labels"] = labels, labels + ["Proposed stop"]
    torus, rings = (compute(p, 1.25, "model") for p in models())
    sky = compute(galaxies(), 16, "sky")
    return dict(stops=stops, extra=extra, torus=torus, rings=rings, sky=sky)


if __name__ == "__main__":
    scenes = build()
    for name, scene in scenes.items():
        print(name, len(scene["points"]), scene["count"], "→", scene["kept"],
              [(f["k"], round(f["b"], 3), round(f["d"], 3), len(f["cycle"]))
               for f in scene["features"]], scene.get("cup", ""))
    payload = json.dumps(scenes, allow_nan=False, separators=(",", ":"))
    (HERE / "scenes.js").write_text("const scenes = " + payload + ";\n", encoding="utf-8")
