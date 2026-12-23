"""Rebuild the offline barcode viewer from the two CSV snapshots and seeded models."""
import csv
import json
from collections import defaultdict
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
    rho = np.sqrt(1 - x * x)
    sphere = np.c_[x, rho * np.cos(phi), rho * np.sin(phi)]
    t = np.arange(40) * np.pi / 20
    ring = np.c_[2 + np.cos(t), np.sin(t), t * 0]
    return [p + rng.normal(0, .012, p.shape) for p in (torus, np.vstack((sphere, ring, -ring)))]


def nonorientable_models():
    """Embeddings in R^4 for Klein bottle and RP^2, plus R^3 wedge S^2 v S^1."""
    rng = np.random.default_rng(17)
    a, b = np.mgrid[0:24, 0:10]
    a, b = a.ravel() * np.pi / 12, b.ravel() * np.pi / 5
    klein = np.c_[
        (2.2 + np.cos(b)) * np.cos(a),
        (2.2 + np.cos(b)) * np.sin(a),
        np.sin(b) * np.cos(a / 2),
        np.sin(b) * np.sin(a / 2),
    ] + rng.normal(0, .012, (240, 4))

    rng2 = np.random.default_rng(19)
    idx = np.arange(180)
    zh = (idx + 0.5) / 180
    ang = idx * np.pi * (3 - sqrt(5))
    rh = np.sqrt(1 - zh * zh)
    sx, sy, sz = rh * np.cos(ang), rh * np.sin(ang), zh
    rp2 = np.c_[sx * sy, sx * sz, sy * sz, 0.5 * (sx * sx - sy * sy)] * 3.0
    rp2 = rp2 + rng2.normal(0, .01, rp2.shape)

    j = np.arange(140)
    x, phi = (2 * j + 1) / 140 - 1, j * np.pi * (3 - sqrt(5))
    rho = np.sqrt(1 - x * x)
    sph = np.c_[x, rho * np.cos(phi), rho * np.sin(phi)] * 0.85
    t = np.arange(40) * np.pi / 20
    ring1 = np.c_[0.85 + 0.75 + 0.75 * np.cos(t), 0.75 * np.sin(t), t * 0]
    s2s1 = np.vstack((sph, ring1)) + rng2.normal(0, .01, (180, 3))
    return klein, rp2, s2s1


def project_4d(points, eye):
    """Smooth 4D -> 3D perspective projection for visualization only."""
    scale = eye / (eye - points[:, 3:4])
    return points[:, :3] * scale


def sample_segment(p0, p1, n):
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    return p0 + t * (p1 - p0)


def chairs():
    """Paired 3D chair clouds: open backrest frame vs. center-slat bridged frame."""
    out = []
    for bridged in (False, True):
        rng = np.random.default_rng(42)
        parts = []
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                parts.append(sample_segment(np.array([sx, sy, 0.0]), np.array([sx, sy, 1.6]), 9))
        gx, gy = np.meshgrid(np.linspace(-1.0, 1.0, 7), np.linspace(-1.0, 1.0, 7))
        parts.append(np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, 1.6)])
        parts.append(sample_segment(np.array([-1.0, -1.0, 1.6]), np.array([-1.0, -1.0, 3.6]), 11))
        parts.append(sample_segment(np.array([1.0, -1.0, 1.6]), np.array([1.0, -1.0, 3.6]), 11))
        parts.append(sample_segment(np.array([-1.0, -1.0, 3.6]), np.array([1.0, -1.0, 3.6]), 12))
        if bridged:
            parts.append(sample_segment(np.array([0.0, -1.0, 1.6]), np.array([0.0, -1.0, 3.6]), 11))
        pts = np.vstack(parts)
        pts = pts + rng.normal(0, 0.018, pts.shape)
        out.append(pts)
    return out


def silica_glass():
    """Disordered tetrahedral Si-O ring network (diamond/cristobalite topology + thermal jitter)."""
    rng = np.random.default_rng(31)
    basis = np.array([
        [0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5],
        [0.25, 0.25, 0.25], [0.75, 0.75, 0.25], [0.75, 0.25, 0.75], [0.25, 0.75, 0.75],
    ])
    si = np.array([
        (b + [ix, iy, iz]) * 3.0
        for ix in range(2) for iy in range(2) for iz in range(2) for b in basis
        if np.all((b + [ix, iy, iz]) * 3.0 <= 4.6)
    ])
    ox = np.array([
        0.5 * (si[i] + si[j])
        for i in range(len(si)) for j in range(i + 1, len(si))
        if np.linalg.norm(si[i] - si[j]) < 1.5
    ])
    pts = np.vstack((si, ox))
    pts = pts - pts.mean(axis=0) + rng.normal(0, 0.14, pts.shape)
    species = [0] * len(si) + [1] * len(ox)  # 0 = Si, 1 = O
    return pts, species


def distance(z):
    """Comoving Mpc in a flat Ωm=.3 cosmology, H0=70 km/s/Mpc."""
    nodes, weights = np.polynomial.legendre.leggauss(16)
    u = np.asarray(z)[..., None] * (nodes + 1) / 2
    return 299792.458 / 70 * z / 2 * (1 / np.sqrt(.3 * (1 + u) ** 3 + .7) @ weights)


def galaxies():
    rows = read("galaxies")
    ra, dec, z = np.array([[float(r[k]) for k in ("ra", "dec", "z")] for r in rows]).T
    a, d = np.deg2rad(ra - 182.5), np.deg2rad(dec)
    return distance(z)[:, None] * np.c_[np.cos(d) * np.sin(a), np.sin(d), np.cos(d) * np.cos(a)]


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


def cup_test(grades, r_lo=.6, r_hi=.8, expected_betti=(1, 2, 1)):
    """Compute restriction of H¹ products across [r_lo, r_hi], not merely independent Betti snapshots."""
    small, big = [CohomologyF2(s for s, t in grades.items() if t <= r * r) for r in (r_lo, r_hi)]
    if any(c.betti()[:3] != list(expected_betti) for c in (small, big)):
        raise ValueError(f"Unexpected endpoint ranks: {small.betti()[:3]} vs {big.betti()[:3]}")

    def restrict(degree, z):
        return sum(((z >> big.index[degree][s]) & 1) << i
                   for i, s in enumerate(small.cells[degree]))

    gens = [restrict(1, z) for z in big.H[1]]
    # Every non-empty subset XOR of restricted H^1 generators must remain a non-trivial cocycle.
    for mask in range(1, 1 << len(gens)):
        combo = 0
        for bit, g in enumerate(gens):
            if mask & (1 << bit):
                combo ^= g
        if not small.is_cocycle(1, combo) or small.is_coboundary(1, combo):
            raise ValueError("H¹ generators did not survive restriction")

    def product(u, v):
        p = restrict(2, big.cup(1, u, 1, v))
        if not small.is_cocycle(2, p) or p != small.cup(1, restrict(1, u), 1, restrict(1, v)):
            raise ValueError("Inconsistent restriction of the product")
        return int(not small.is_coboundary(2, p))

    return [[product(u, v) for v in big.H[1]] for u in big.H[1]]


def center_of(vertices):
    offsets = vertices[1:] - vertices[0]
    return vertices[0] + np.linalg.solve(2 * offsets, (offsets ** 2).sum(axis=1))


def signatures(bars):
    return sorted((b.dimension, b.birth, b.death) for b in bars)


def build_cubical_grid():
    """2D cubical grid filtration (15 sites on 13x10 grid), GUDHI-verified before and after 181 Horn moves."""
    sites_tenths = [
        [5, 19], [33, 10], [63, 15], [63, 40], [61, 57], [62, 75], [26, 78],
        [13, 66], [12, 44], [89, 9], [111, 15], [106, 48], [105, 79], [88, 76], [78, 49],
    ]
    nx, ny = 13, 10
    grid = [
        [min((10 * x - px) ** 2 + (10 * y - py) ** 2 for px, py in sites_tenths) for x in range(nx)]
        for y in range(ny)
    ]

    cc = gudhi.CubicalComplex(top_dimensional_cells=grid)
    ref = sorted((k, float(b), float(d)) for k, (b, d) in cc.persistence(homology_coeff_field=2) if d != b)

    def adj(a, n):
        return [k for k in ((a - 1) // 2, a // 2) if 0 <= k < n]

    cells = {
        (x, y): min(grid[b][a] for a in adj(x, nx) for b in adj(y, ny))
        for y in range(2 * ny + 1) for x in range(2 * nx + 1)
    }

    def faces(c):
        x, y = c
        out = []
        if x % 2 == 1:
            out.extend([(x - 1, y), (x + 1, y)])
        if y % 2 == 1:
            out.extend([(x, y - 1), (x, y + 1)])
        return out

    def cdim(c):
        return (c[0] % 2) + (c[1] % 2)

    def cubical_reduce(cell_grades):
        ordered = sorted(cell_grades, key=lambda c: (cell_grades[c], cdim(c), c))
        idx = {c: i for i, c in enumerate(ordered)}
        low, cols, paired = {}, {}, set()
        bars, cycles = [], []
        for j, c in enumerate(ordered):
            col = 0
            for f in faces(c):
                col ^= 1 << idx[f]
            while col:
                p = col.bit_length() - 1
                if p not in low:
                    break
                col ^= cols[low[p]]
            if col:
                p = col.bit_length() - 1
                low[p], cols[j] = j, col
                paired.add(p)
                paired.add(j)
                b_cell = ordered[p]
                b, d = float(cell_grades[b_cell]), float(cell_grades[c])
                if d > b:
                    dim = cdim(b_cell)
                    bars.append((dim, b, d))
                    if dim == 1:
                        cyc = [list(ordered[bit]) for bit in range(col.bit_length()) if (col >> bit) & 1]
                        cycles.append(dict(k=1, b=sqrt(b) / 10, d=sqrt(d) / 10,
                                           cycle=cyc, killer=list(c)))
        for i, c in enumerate(ordered):
            if i not in paired:
                bars.append((cdim(c), float(cell_grades[c]), inf))
        return sorted(bars), sorted(cycles, key=lambda f: f["b"])

    bars_full, features = cubical_reduce(cells)
    if bars_full != ref:
        raise ValueError("Cubical reduction disagrees with GUDHI")

    # Equal-grade cubical Horn moves (free face / unique coface of identical grade)
    rem = dict(cells)
    cofaces = defaultdict(set)
    for c in rem:
        for f in faces(c):
            cofaces[f].add(c)
    step_of = {}
    step_num = 0
    changed = True
    while changed:
        changed = False
        for f in sorted(list(rem), key=lambda c: (-cdim(c), rem[c], c)):
            if f not in rem:
                continue
            cs = cofaces[f]
            if len(cs) == 1:
                c = next(iter(cs))
                if rem[c] == rem[f]:
                    step_num += 1
                    step_of[f] = step_num
                    step_of[c] = step_num
                    for u in (f, c):
                        del rem[u]
                        for face in faces(u):
                            cofaces[face].discard(u)
                    changed = True

    bars_spine, _ = cubical_reduce(rem)
    if bars_spine != ref:
        raise ValueError("Cubical Horn spine changed a barcode")

    # Gap label centers (in grid units) matching the three H1 intervals A, B, C
    gap_centers = [[9, 6], [4, 4], [9, 3]]
    for feat, gc in zip(features, gap_centers):
        feat["center"] = gc

    end = 2.8
    # Cell list: [x, y, radius, keep(0/1), step(0 if kept else 1..181)]
    cell_rows = [
        [x, y, round(sqrt(g) / 10, 4), int((x, y) in rem), step_of.get((x, y), 0)]
        for (x, y), g in sorted(cells.items(), key=lambda kv: (-cdim(kv[0]), kv[1], kv[0]))
    ]
    bars_out = [[k, sqrt(b) / 10, sqrt(d) / 10 if d < inf else None] for k, b, d in bars_full]
    return dict(
        kind="cubical",
        nx=nx, ny=ny, end=end,
        points=[[px / 10, py / 10] for px, py in sites_tenths],
        cells=cell_rows,
        features=features,
        bars=bars_out,
        count=len(cells),
        kept=len(rem),
        pairs=step_num,
    )


def compute(points, end, kind, display_points=None, cup_window=None, expected_betti=(1, 2, 1), species=None):
    tree = gudhi.AlphaComplex(points=points).create_simplex_tree()
    grades = {tuple(sorted(s)): t for s, t in tree.get_filtration()}
    bars = persistence_f2(grades)
    ref = tree.persistence(homology_coeff_field=2, persistence_dim_max=True)
    if signatures(bars) != sorted((k, b, d) for k, (b, d) in ref):
        raise ValueError(f"Boundary reduction disagrees with GUDHI ({kind})")
    # Compare restricted persistence modules; a bar outliving the movie is censored.
    window = {s: t for s, t in grades.items() if t <= end * end}
    spine, steps = filtered_spine(window)
    clipped = sorted((k, b, d if d <= end * end else inf) for k, b, d in signatures(bars)
                     if b <= end * end)
    if clipped != signatures(persistence_f2(spine)):
        raise ValueError(f"Filtered spine changed a barcode ({kind})")

    ranked = sorted(bars, key=lambda b: sqrt(b.death) - sqrt(b.birth), reverse=True)
    selected = []
    limit = 4 if kind == "chair" else 6
    r_lo, r_hi = cup_window or (.6, .8)
    for bar in ranked:
        if not bar.killer or bar.death > end * end:
            continue
        if kind == "model":
            if not (bar.dimension in (1, 2) and bar.birth <= r_lo ** 2 and bar.death > r_hi ** 2):
                continue
        elif kind in ("chair", "glass"):
            if bar.dimension != 1:
                continue
        elif bar.dimension != points.shape[1] - 1:
            continue
        feature = dict(k=bar.dimension, b=sqrt(bar.birth), d=sqrt(bar.death),
                       cycle=bar.cycle, killer=bar.killer)
        if kind in ("stops", "sky"):
            center = center_of(points[list(bar.killer)])
            if kind == "sky" and not interior(center, feature["d"]):
                continue
            feature["center"] = center.tolist()
        selected.append(feature)
        if len(selected) == limit:
            break
    if not selected:
        raise ValueError(f"No displayable intervals for {kind}")
    if kind == "model":
        selected.sort(key=lambda f: f["k"])

    pts_out = points if display_points is None else display_points
    out = dict(
        points=pts_out.tolist(),
        end=end,
        features=selected,
        bars=[[k, sqrt(b), sqrt(d) if d < inf else None] for k, b, d in clipped],
        count=len(window),
        kept=len(spine),
        pairs=len(steps),
    )
    if points.shape[1] != pts_out.shape[1]:
        out["ambient_dim"] = int(points.shape[1])
    if species is not None:
        out["species"] = species
    for key, size in [("edges", 2), ("triangles", 3)]:
        out[key] = [[sqrt(t), int(s in spine), *s] for s, t in window.items() if len(s) == size]
    if kind == "model":
        out["cup"] = cup_test(grades, r_lo, r_hi, expected_betti)
        out["cup_window"] = [r_lo, r_hi]
    return out


def build():
    grid = build_cubical_grid()
    xy, labels = transit()
    stops = compute(xy, 500, "stops")
    site = stops["features"][0]["center"]
    extra = compute(np.vstack((xy, site)), 500, "stops")
    stops["labels"], extra["labels"] = labels, labels + ["Proposed stop"]
    torus, rings = (compute(p, 1.25, "model", cup_window=(.6, .8), expected_betti=(1, 2, 1)) for p in models())
    klein_4d, rp2_4d, s2s1_3d = nonorientable_models()
    klein = compute(klein_4d, 1.25, "model", display_points=project_4d(klein_4d, 3.6),
                    cup_window=(.6, .8), expected_betti=(1, 2, 1))
    rp2 = compute(rp2_4d, 0.90, "model", display_points=project_4d(rp2_4d, 3.5),
                  cup_window=(.48, .65), expected_betti=(1, 1, 1))
    s2s1 = compute(s2s1_3d, 0.90, "model", cup_window=(.48, .65), expected_betti=(1, 1, 1))
    sky = compute(galaxies(), 16, "sky")
    chair_open, chair_bridge = (compute(p, 1.25, "chair") for p in chairs())
    glass_pts, glass_species = silica_glass()
    glass = compute(glass_pts, 2.2, "glass", species=glass_species)
    return dict(
        grid=grid,
        stops=stops, extra=extra,
        torus=torus, rings=rings,
        klein=klein, rp2=rp2, s2s1=s2s1,
        sky=sky,
        chair_open=chair_open, chair_bridge=chair_bridge,
        glass=glass,
    )


if __name__ == "__main__":
    scenes = build()
    for name, scene in scenes.items():
        print(f"{name:13s}", len(scene["points"]), f"{scene['count']} → {scene['kept']} ({scene['pairs']} pairs)",
              [(f["k"], round(f["b"], 3), round(f["d"], 3), len(f["cycle"]))
               for f in scene["features"]], scene.get("cup", ""))
    payload = json.dumps(scenes, allow_nan=False, separators=(",", ":"))
    out_path = HERE / "scenes.js"
    out_path.write_text("const scenes = " + payload + ";\n", encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")
