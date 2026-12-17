"""VLSI CAD: 3D multi-layer routing stacks, macro floorplans, and ISPD .gr parsing.

Contract: ``APPROX-EPS`` for ``horn_geo`` free-space / channel skeletonization
(exact chi + d_B <= eps). Routing reachability audits use NetworkX shortest paths.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import networkx as nx
import numpy as np
from scipy.ndimage import label as nd_label


@dataclass
class IspdGrDesign:
    """Parsed ISPD'98 / ISPD'08-style global-routing design."""

    grid_x: int
    grid_y: int
    n_layers: int
    vert_cap: list[int]
    horiz_cap: list[int]
    nets: list[dict[str, Any]]
    blockages: list[tuple[int, int, int, int, int, int]]  # x1,y1,x2,y2,layer,delta
    raw_header: str = ""


def write_synthetic_ispd_gr(
    path: str | Path,
    *,
    grid_x: int = 32,
    grid_y: int = 32,
    n_layers: int = 4,
    n_nets: int = 8,
    seed: int = 7,
) -> Path:
    """Write a tiny synthetic ISPD-style .gr file for parser / routing tests."""
    path = Path(path)
    rng = np.random.default_rng(seed)
    lines = [
        f"grid {grid_x} {grid_y} {n_layers}",
        "vertical capacity " + " ".join(["10"] * n_layers),
        "horizontal capacity " + " ".join(["10"] * n_layers),
        "minimum width " + " ".join(["1"] * n_layers),
        "minimum spacing " + " ".join(["0"] * n_layers),
        "via spacing " + " ".join(["0"] * n_layers),
        f"0 0 0",  # lower-left origin
        "",
        f"num net {n_nets}",
    ]
    for i in range(n_nets):
        x1, y1 = int(rng.integers(1, grid_x - 1)), int(rng.integers(1, grid_y - 1))
        x2, y2 = int(rng.integers(1, grid_x - 1)), int(rng.integers(1, grid_y - 1))
        while (x2, y2) == (x1, y1):
            x2, y2 = int(rng.integers(1, grid_x - 1)), int(rng.integers(1, grid_y - 1))
        lines.append(f"net{i} {i} 2 1")
        lines.append(f"\t0 {x1} {y1} 1")
        lines.append(f"\t0 {x2} {y2} 1")
    # One blockage rectangle on layer 1
    lines.append("")
    lines.append("# blockage adjustment")
    lines.append(f"1 {grid_x // 4} {grid_y // 4} {grid_x // 2} {grid_y // 2} 1 -5")
    path.write_text("\n".join(lines) + "\n")
    return path


def parse_ispd_gr(text_or_path: str | Path) -> IspdGrDesign:
    """Parse ISPD'98/ISPD'08-style global-routing .gr text or file path."""
    p = Path(str(text_or_path))
    text = p.read_text() if p.exists() and p.is_file() else str(text_or_path)
    lines = [ln.rstrip() for ln in text.splitlines()]

    grid_x = grid_y = n_layers = 0
    vert_cap: list[int] = []
    horiz_cap: list[int] = []
    nets: list[dict[str, Any]] = []
    blockages: list[tuple[int, int, int, int, int, int]] = []
    header_bits: list[str] = []

    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        if not ln or ln.startswith("#"):
            i += 1
            continue
        toks = ln.split()
        if toks[0] == "grid" and len(toks) >= 4:
            grid_x, grid_y, n_layers = int(toks[1]), int(toks[2]), int(toks[3])
            header_bits.append(ln)
        elif toks[0] == "vertical" and toks[1] == "capacity":
            vert_cap = [int(x) for x in toks[2:]]
            header_bits.append(ln)
        elif toks[0] == "horizontal" and toks[1] == "capacity":
            horiz_cap = [int(x) for x in toks[2:]]
            header_bits.append(ln)
        elif toks[0] == "num" and toks[1] == "net":
            n_nets = int(toks[2])
            i += 1
            for _ in range(n_nets):
                while i < len(lines) and not lines[i].strip():
                    i += 1
                head = lines[i].split()
                name, nid, n_pins = head[0], int(head[1]), int(head[2])
                pins = []
                for _p in range(n_pins):
                    i += 1
                    pt = lines[i].split()
                    # formats: "layer x y" or "0 x y layer"
                    if len(pt) >= 4 and pt[0].isdigit():
                        pins.append((int(pt[1]), int(pt[2]), int(pt[3])))
                    else:
                        pins.append((int(pt[1]), int(pt[2]), int(pt[0])))
                nets.append({"name": name, "id": nid, "pins": pins})
                i += 1
            continue
        elif len(toks) >= 6 and toks[0].isdigit() and toks[1].isdigit():
            # blockage: x1 y1 x2 y2 layer delta  OR  layer x1 y1 x2 y2 delta
            try:
                a = [int(t) for t in toks[:6]]
            except ValueError:
                i += 1
                continue
            # Prefer (x1,y1,x2,y2,layer,delta) if first two look like coords
            if a[0] < grid_x and a[1] < grid_y:
                blockages.append((a[0], a[1], a[2], a[3], a[4], a[5]))
            else:
                blockages.append((a[1], a[2], a[3], a[4], a[0], a[5]))
        i += 1

    if grid_x <= 0 or grid_y <= 0 or n_layers <= 0:
        raise ValueError("ISPD .gr missing valid 'grid X Y L' header")
    return IspdGrDesign(
        grid_x=grid_x,
        grid_y=grid_y,
        n_layers=n_layers,
        vert_cap=vert_cap or [10] * n_layers,
        horiz_cap=horiz_cap or [10] * n_layers,
        nets=nets,
        blockages=blockages,
        raw_header="\n".join(header_bits),
    )


def vlsi_3d_routing_stack(
    nx: int = 128,
    ny: int = 128,
    nl: int = 16,
    *,
    noise_amp: float = 0.08,
    seed: int = 303,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Build a 3D M1..M{nl} routable free-space volume with macros & power stripes.

    Returns (mask, filt, meta) where mask=1 means *routable free space*
    (complement of hard blockages). Total gcells = nx*ny*nl (default 1,048,576).
    """
    rng = np.random.default_rng(seed)
    blocked = np.zeros((nx, ny, nl), dtype=bool)

    # Macro keepouts on lower metal layers (SRAM / MXU)
    macros = [
        (int(0.10 * nx), int(0.10 * ny), int(0.40 * nx), int(0.40 * ny), 0, min(3, nl - 1)),
        (int(0.55 * nx), int(0.55 * ny), int(0.88 * nx), int(0.88 * ny), 0, min(4, nl - 1)),
        (int(0.60 * nx), int(0.08 * ny), int(0.90 * nx), int(0.35 * ny), 0, min(2, nl - 1)),
    ]
    for x0, y0, x1, y1, z0, z1 in macros:
        blocked[x0:x1, y0:y1, z0 : z1 + 1] = True

    # Power-grid stripes (odd layers horizontal, even layers vertical)
    for z in range(nl):
        pitch = max(8, min(nx, ny) // 12)
        if z % 2 == 0:
            for x in range(pitch // 2, nx, pitch):
                blocked[x : x + 1, :, z] = True
        else:
            for y in range(pitch // 2, ny, pitch):
                blocked[:, y : y + 1, z] = True

    # Via pillar forests (dense obstacles between layers)
    for _ in range(max(20, nx * ny // 800)):
        x = int(rng.integers(2, nx - 2))
        y = int(rng.integers(2, ny - 2))
        z0 = int(rng.integers(0, max(1, nl - 2)))
        blocked[x : x + 2, y : y + 2, z0 : z0 + 2] = True

    free = ~blocked
    # Congestion density: higher near macros / edges
    xs = np.linspace(0, 1, nx, dtype=np.float32)
    ys = np.linspace(0, 1, ny, dtype=np.float32)
    zs = np.linspace(0, 1, nl, dtype=np.float32)
    XX, YY, ZZ = np.meshgrid(xs, ys, zs, indexing="ij")
    cong = 0.35 + 0.45 * (np.abs(XX - 0.5) + np.abs(YY - 0.5)) + 0.15 * ZZ
    noise = rng.uniform(-noise_amp, noise_amp, size=free.shape).astype(np.float32)
    filt = np.where(free, np.clip(cong + noise, 0.0, 1.0), 1.0).astype(np.float32)
    meta = {
        "nx": nx,
        "ny": ny,
        "nl": nl,
        "gcells": int(nx * ny * nl),
        "free_gcells": int(free.sum()),
        "blocked_gcells": int(blocked.sum()),
        "n_macros": len(macros),
    }
    return free.astype(np.uint8), filt, meta


def vlsi_macro_floorplan_channels(
    nx: int = 100,
    ny: int = 100,
    nz: int = 16,
    *,
    noise_amp: float = 0.05,
    seed: int = 404,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """2.5D macro floorplan free-space with ring corridors and trapped islands.

    Returns free-space mask/filt plus connectivity stats (components before
    Horn reduction). Placement tools use this to detect isolated whitespace.
    """
    rng = np.random.default_rng(seed)
    blocked = np.zeros((nx, ny, nz), dtype=bool)

    def _rect(fx0: float, fy0: float, fx1: float, fy1: float) -> tuple[int, int, int, int]:
        return (
            int(fx0 * nx),
            int(fy0 * ny),
            int(fx1 * nx),
            int(fy1 * ny),
        )

    # Large macros (fractional coords so small test grids still work)
    rects = [
        _rect(0.05, 0.05, 0.35, 0.40),
        _rect(0.50, 0.10, 0.90, 0.45),
        _rect(0.10, 0.55, 0.45, 0.90),
        _rect(0.55, 0.55, 0.92, 0.92),
        _rect(0.40, 0.40, 0.55, 0.55),  # center island -> ring corridor
    ]
    for x0, y0, x1, y1 in rects:
        x0, x1 = max(0, x0), min(nx, max(x0 + 1, x1))
        y0, y1 = max(0, y0), min(ny, max(y0 + 1, y1))
        blocked[x0:x1, y0:y1, :] = True

    # Isolated free-space pocket completely surrounded by blocked cells
    px0, py0 = int(0.22 * nx), int(0.42 * ny)
    px1, py1 = max(px0 + 3, int(0.30 * nx)), max(py0 + 3, int(0.50 * ny))
    px1, py1 = min(nx - 1, px1), min(ny - 1, py1)
    free = ~blocked
    # Carve wall then open interior pocket
    free[px0 - 1 : px1 + 1, py0 - 1 : py1 + 1, :] = False
    free[px0:px1, py0:py1, :] = True

    labeled, ncomp = nd_label(free)
    xs = np.linspace(0, 1, nx, dtype=np.float32)
    ys = np.linspace(0, 1, ny, dtype=np.float32)
    zs = np.linspace(0, 1, nz, dtype=np.float32)
    XX, YY, ZZ = np.meshgrid(xs, ys, zs, indexing="ij")
    depth = np.clip(0.2 + 0.6 * (XX + YY) / 2 + 0.1 * ZZ, 0.0, 1.0)
    noise = rng.uniform(-noise_amp, noise_amp, size=free.shape).astype(np.float32)
    filt = np.where(free, np.clip(depth + noise, 0.0, 1.0), 1.0).astype(np.float32)
    meta = {
        "nx": nx,
        "ny": ny,
        "nz": nz,
        "free_components_before": int(ncomp),
        "free_gcells": int(free.sum()),
        "n_macros": len(rects),
    }
    return free.astype(np.uint8), filt, meta


def ispd_to_free_volume(design: IspdGrDesign) -> tuple[np.ndarray, np.ndarray]:
    """Convert parsed ISPD design into (free_mask, congestion_filt) volume."""
    nx, ny, nl = design.grid_x, design.grid_y, design.n_layers
    blocked = np.zeros((nx, ny, nl), dtype=bool)
    for x1, y1, x2, y2, layer, delta in design.blockages:
        z = max(0, min(nl - 1, layer - 1 if layer >= 1 else layer))
        xa, xb = sorted((max(0, x1), min(nx - 1, x2)))
        ya, yb = sorted((max(0, y1), min(ny - 1, y2)))
        if delta < 0:
            blocked[xa : xb + 1, ya : yb + 1, z] = True
    free = (~blocked).astype(np.uint8)
    # Congestion from capacity inversion
    filt = np.full((nx, ny, nl), 0.4, dtype=np.float32)
    for z, (vc, hc) in enumerate(zip(design.vert_cap, design.horiz_cap)):
        dens = 1.0 / max(1, min(vc, hc))
        filt[:, :, z] = np.clip(dens * 5.0, 0.05, 0.95)
    filt = np.where(free > 0, filt, 1.0).astype(np.float32)
    return free, filt


def _volume_graph(mask: np.ndarray, pin_nodes: Iterable[tuple[int, int, int]]) -> nx.Graph:
    """Build 6-connected graph on active voxels, forcing pin nodes included."""
    G = nx.Graph()
    nx_, ny, nz = mask.shape
    pins = set(pin_nodes)
    for x, y, z in pins:
        if 0 <= x < nx_ and 0 <= y < ny and 0 <= z < nz:
            G.add_node((x, y, z))

    # Iterate only active cells for edges
    act = np.argwhere(mask > 0)
    active = {tuple(p) for p in act}
    active |= pins
    for x, y, z in list(active):
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + dx, y + dy, z + dz)
            if q in active:
                G.add_edge((x, y, z), q, weight=1.0)
    return G


def route_on_volume(
    mask: np.ndarray,
    nets: list[dict[str, Any]],
    *,
    max_nets: int = 16,
) -> dict[str, Any]:
    """Multi-net shortest-path routing on a 3D free-space / skeleton volume."""
    t0 = time.perf_counter()
    pins_all: list[tuple[int, int, int]] = []
    use_nets = nets[:max_nets]
    for net in use_nets:
        for pin in net["pins"]:
            x, y, layer = pin
            z = max(0, min(mask.shape[2] - 1, layer - 1 if layer >= 1 else layer))
            pins_all.append((int(x), int(y), int(z)))

    G = _volume_graph(mask, pins_all)
    routed = 0
    failed = 0
    total_len = 0
    manhattan = 0
    for net in use_nets:
        pins = []
        for pin in net["pins"]:
            x, y, layer = pin
            z = max(0, min(mask.shape[2] - 1, layer - 1 if layer >= 1 else layer))
            pins.append((int(x), int(y), int(z)))
        if len(pins) < 2:
            continue
        a, b = pins[0], pins[1]
        manhattan += abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
        try:
            path = nx.shortest_path(G, a, b, weight="weight")
            routed += 1
            total_len += len(path) - 1
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            failed += 1
    wall_ms = (time.perf_counter() - t0) * 1000.0
    detour = (total_len / manhattan) if manhattan > 0 and routed > 0 else None
    return {
        "nets_attempted": len(use_nets),
        "nets_routed": routed,
        "nets_failed": failed,
        "total_wirelength": total_len,
        "total_manhattan": manhattan,
        "detour_ratio": detour,
        "wall_ms": round(wall_ms, 3),
        "graph_nodes": G.number_of_nodes(),
        "graph_edges": G.number_of_edges(),
    }


__all__ = [
    "IspdGrDesign",
    "ispd_to_free_volume",
    "parse_ispd_gr",
    "route_on_volume",
    "vlsi_3d_routing_stack",
    "vlsi_macro_floorplan_channels",
    "write_synthetic_ispd_gr",
]
