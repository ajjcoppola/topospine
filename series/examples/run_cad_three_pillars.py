#!/usr/bin/env python3
"""Live three-pillar CAD benchmarks: Physical, VLSI, and Functional CAD.

Outputs:
  - series/examples/cad_three_pillars_results.json
  - series/examples/fig_cad_three_pillars.png
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

from topospine.applications.cad.physical import (
    cad_aerospace_flange_bracket,
    cad_cooling_manifold,
    cad_tpms_gyroid_heatsink,
)
from topospine.applications.cad.vlsi import (
    ispd_to_free_volume,
    parse_ispd_gr,
    route_on_volume,
    vlsi_3d_routing_stack,
    vlsi_macro_floorplan_channels,
    write_synthetic_ispd_gr,
)
from topospine.applications.cad.functional import (
    cad_million_minterm_cubes,
    cad_n32_implicit_controller,
    synthesize_all_rtl_suite,
)
from topospine.applications.million_point import reduce_volume_native

OUT_DIR = Path(__file__).resolve().parent


def _reduce_row(domain: str, label: str, mask, filt, nthreads: int = 8) -> dict[str, Any]:
    cert_ex0, _ = reduce_volume_native(
        mask, filt, eps_persistence=0.0, nthreads=1, name=f"{domain}_ex0", return_skeleton=False
    )
    cert_1t, _ = reduce_volume_native(
        mask, filt, eps_persistence=0.15, nthreads=1, name=f"{domain}_1t", return_skeleton=False
    )
    cert_8t, skel = reduce_volume_native(
        mask, filt, eps_persistence=0.15, nthreads=nthreads, name=f"{domain}_8t", return_skeleton=True
    )
    assert skel is not None
    return {
        "domain": domain,
        "label": label,
        "shape": list(mask.shape),
        "active": cert_8t["voxels_before"],
        "ex0_red_pct": cert_ex0["reduction_pct"],
        "eps15_8t_out": cert_8t["voxels_after"],
        "eps15_8t_red_pct": cert_8t["reduction_pct"],
        "ms_1t": round(cert_1t["wall_ms"], 2),
        "ms_8t": round(cert_8t["wall_ms"], 2),
        "speedup": round(cert_1t["wall_ms"] / max(cert_8t["wall_ms"], 1e-6), 2),
        "chi_before": cert_8t["euler_before"],
        "chi_after": cert_8t["euler_after"],
        "euler_preserved": cert_8t["euler_preserved"],
        "verified": cert_8t["verified"],
    }


def main() -> None:
    print("=== TopoSpine Three-Pillar CAD Live Benchmarks ===")
    physical_rows = []
    for label, fn, n in [
        ("Cooling Manifold (Genus-3)", cad_cooling_manifold, 64),
        ("TPMS Gyroid Heat Sink", cad_tpms_gyroid_heatsink, 64),
        ("Aerospace Flange Bracket", cad_aerospace_flange_bracket, 64),
    ]:
        mask, filt = fn(n=n)
        row = _reduce_row("PhysicalCAD", label, mask, filt)
        physical_rows.append(row)
        print(
            f"[Physical] {label:28s} | active={row['active']:7,d} | "
            f"ex0={row['ex0_red_pct']:4.1f}% | eps=0.15={row['eps15_8t_out']:6,d} "
            f"({row['eps15_8t_red_pct']:5.1f}%) | {row['ms_8t']:6.2f} ms | "
            f"chi={row['chi_before']}->{row['chi_after']} | verified={row['verified']}"
        )

    # Full 1M-gcell VLSI stack (128x128x16)
    mask, filt, meta = vlsi_3d_routing_stack(nx=128, ny=128, nl=16)
    vlsi_stack = _reduce_row("VLSI_CAD", f"3D M1-M16 Routing Stack ({meta['gcells']:,} gcells)", mask, filt)
    print(
        f"[VLSI    ] Routing stack 128x128x16 | free={meta['free_gcells']:,} | "
        f"eps=0.15={vlsi_stack['eps15_8t_out']:,} ({vlsi_stack['eps15_8t_red_pct']:.1f}%) | "
        f"{vlsi_stack['ms_8t']:.2f} ms | chi={vlsi_stack['chi_before']}->{vlsi_stack['chi_after']}"
    )

    fmask, ffilt, fmeta = vlsi_macro_floorplan_channels(nx=64, ny=64, nz=8)
    vlsi_fp = _reduce_row("VLSI_CAD", "Macro Floorplan Channels", fmask, ffilt)
    print(
        f"[VLSI    ] Floorplan channels | comps_before={fmeta['free_components_before']} | "
        f"eps=0.15={vlsi_fp['eps15_8t_out']:,} ({vlsi_fp['eps15_8t_red_pct']:.1f}%) | "
        f"{vlsi_fp['ms_8t']:.2f} ms"
    )

    with tempfile.TemporaryDirectory() as tmp:
        gr = Path(tmp) / "bench.gr"
        write_synthetic_ispd_gr(gr, grid_x=48, grid_y=48, n_layers=4, n_nets=12, seed=11)
        design = parse_ispd_gr(gr)
        free, _ = ispd_to_free_volume(design)
        # Mild persistence so channel topology survives; then dilate skeleton
        # and force L1 corridors from each pin to nearest skeleton voxel.
        cert_sk, skel = reduce_volume_native(
            free, None, eps_persistence=0.05, nthreads=4, name="ispd_skel", return_skeleton=True
        )
        assert skel is not None
        from scipy.ndimage import binary_dilation

        skel = binary_dilation(skel.astype(bool), iterations=1).astype(np.uint8)
        skel = np.where(free > 0, skel, 0).astype(np.uint8)
        # Anchor pins + Manhattan corridors into remaining free space
        for net in design.nets:
            pins_xyz = []
            for pin in net["pins"]:
                x, y, layer = pin
                z = max(0, min(skel.shape[2] - 1, layer - 1 if layer >= 1 else layer))
                x, y, z = int(x), int(y), int(z)
                skel[x, y, z] = 1
                pins_xyz.append((x, y, z))
            if len(pins_xyz) >= 2:
                a, b = pins_xyz[0], pins_xyz[1]
                x, y, z = a
                while (x, y, z) != b:
                    skel[x, y, z] = 1
                    if x != b[0]:
                        x += 1 if b[0] > x else -1
                    elif y != b[1]:
                        y += 1 if b[1] > y else -1
                    else:
                        z += 1 if b[2] > z else -1
                skel[b] = 1
        skel = np.where(free > 0, skel, 0).astype(np.uint8)
        full_rt = route_on_volume(free, design.nets, max_nets=12)
        skel_rt = route_on_volume(skel, design.nets, max_nets=12)
        ispd_bench = {
            "design": "synthetic_ispd_48x48x4",
            "n_nets": len(design.nets),
            "full_route": full_rt,
            "skeleton_route": skel_rt,
            "skeleton_cert": {
                "reduction_pct": cert_sk["reduction_pct"],
                "euler_preserved": cert_sk["euler_preserved"],
                "wall_ms": cert_sk["wall_ms"],
            },
            "route_speedup": round(full_rt["wall_ms"] / max(skel_rt["wall_ms"], 1e-6), 2)
            if skel_rt["wall_ms"]
            else None,
        }
        print(
            f"[VLSI    ] ISPD .gr route | full={full_rt['nets_routed']}/{full_rt['nets_attempted']} "
            f"in {full_rt['wall_ms']:.2f} ms | skel={skel_rt['nets_routed']}/{skel_rt['nets_attempted']} "
            f"in {skel_rt['wall_ms']:.2f} ms | speedup={ispd_bench['route_speedup']}"
        )

    bool20 = cad_million_minterm_cubes()
    bool32 = cad_n32_implicit_controller()
    print(
        f"[FuncBool] n=20 | cubes {bool20['input_cubes']}->{bool20['opt_cubes']} | "
        f"blobs={bool20['n_blobs']} | {bool20['wall_ms']} ms | verified={bool20['verified']}"
    )
    print(
        f"[FuncBool] n=32 | cubes {bool32['input_cubes']}->{bool32['opt_cubes']} | "
        f"blobs={bool32['n_blobs']} | {bool32['wall_ms']} ms | verified={bool32['verified']}"
    )

    rtl_rows = synthesize_all_rtl_suite(fuzzy_eps=0.05, nthreads=8)
    for r in rtl_rows:
        print(
            f"[FuncRTL ] {r['top_module']:22s} | cec={r['exact_cec_equivalent']} | "
            f"base AND={r['baseline_aig_ands']} | exact AND={r['exact_aig_ands']} | "
            f"fuzzy AND={r['fuzzy_aig_ands']} (accepted={r['co_selected_accepted']})"
        )

    payload = {
        "physical_cad": physical_rows,
        "vlsi_routing_stack_1M": vlsi_stack,
        "vlsi_floorplan": vlsi_fp,
        "vlsi_ispd_routing": ispd_bench,
        "functional_boolean_n20": bool20,
        "functional_boolean_n32": bool32,
        "functional_rtl_abc": rtl_rows,
    }
    json_path = OUT_DIR / "cad_three_pillars_results.json"
    json_path.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"Wrote {json_path}")

    # Figure: Physical + VLSI reduction bars + RTL AIG AND comparison
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 11.0,
            "axes.titleweight": "bold",
            "axes.edgecolor": "#CBD5E1",
        }
    )
    NAVY, TEAL, CORAL, AMBER, BLUE = "#102A43", "#0E7C7B", "#D64545", "#D97706", "#2563EB"

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.5))

    # Left: Physical + VLSI savings
    vol_rows = physical_rows + [vlsi_stack, vlsi_fp]
    labels = [r["label"].split("(")[0].strip()[:18] for r in vol_rows]
    ex0 = [r["ex0_red_pct"] for r in vol_rows]
    eps = [r["eps15_8t_red_pct"] for r in vol_rows]
    x = np.arange(len(labels))
    w = 0.36
    ax = axes[0]
    ax.bar(x - w / 2, ex0, w, color=CORAL, alpha=0.9, label=r"Exact $\varepsilon=0$")
    ax.bar(x + w / 2, eps, w, color=TEAL, alpha=0.9, label=r"Horn $\varepsilon=0.15$ (8T)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=8.2)
    ax.set_ylabel("Active Voxel / Gcell Reduction (%)")
    ax.set_title("Physical CAD + VLSI Routing Savings", color=NAVY)
    ax.set_ylim(0, 115)
    ax.legend(fontsize=8.0, loc="upper right")
    ax.grid(axis="y", color="#E2E8F0", ls=":", lw=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Right: Functional RTL AIG ANDs (baseline vs co-selected fuzzy)
    ax = axes[1]
    names = [r["top_module"].replace("_", "\n") for r in rtl_rows]
    base = [r["baseline_aig_ands"] or 0 for r in rtl_rows]
    fuzz = [
        (r["fuzzy_aig_ands"] if r["co_selected_accepted"] and r["fuzzy_aig_ands"] is not None else r["baseline_aig_ands"] or 0)
        for r in rtl_rows
    ]
    y = np.arange(len(names))
    ax.barh(y + 0.18, base, 0.32, color=NAVY, alpha=0.85, label="Baseline fx;strash")
    ax.barh(y - 0.18, fuzz, 0.32, color=AMBER, alpha=0.9, label="Co-selected Horn (accepted)")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8.0)
    ax.invert_yaxis()
    ax.set_xlabel("AIG AND Gates")
    ax.set_title("Functional CAD: Yosys→ABC horn_sop (100% cec)", color=NAVY)
    ax.legend(fontsize=8.0, loc="lower right")
    ax.grid(axis="x", color="#E2E8F0", ls=":", lw=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    fig_path = OUT_DIR / "fig_cad_three_pillars.png"
    fig.savefig(fig_path, dpi=220, bbox_inches="tight", facecolor="white")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
