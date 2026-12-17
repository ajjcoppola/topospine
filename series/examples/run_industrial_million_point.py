#!/usr/bin/env python3
"""Run live 10^6-point & 10^6-cube practical industrial benchmarks across CAD, CompBio & Quantum.

Outputs:
  - series/examples/industrial_million_point_results.json
  - series/examples/fig_industrial_million_point.png
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

from topospine.applications.industrial_volumes import (
    cad_cooling_manifold,
    cad_million_minterm_cubes,
    compbio_cryoem_binding_channel,
    compbio_vascular_anastomosis,
    quantum_spacetime_syndrome_lattice,
    quantum_toric_css_check,
)
from topospine.applications.million_point import reduce_volume_native

OUT_DIR = Path(__file__).resolve().parent
ABC_BIN = ROOT / "third_party" / "abc" / "abc"
PLA_DIR = ROOT / "third_party" / "espresso" / "examples" / "tlex"


def run_abc_cad_demo() -> list[dict[str, Any]]:
    """Run patched Berkeley ABC horn_sop live on classic CAD PLAs (exact + 5% fuzzy-DC)."""
    if not ABC_BIN.exists():
        return []
    rows: list[dict[str, Any]] = []
    for pla in ["table5.pla", "ex1010.pla", "alu4.pla"]:
        p = PLA_DIR / pla
        if not p.exists():
            continue
        cmd_str = (
            f"read_pla {p}; fx; strash; print_stats; "
            f"read_pla {p}; horn_sop -j 8 -K 4; cec {p}; "
            f"read_pla {p}; horn_sop -j 8 -E 0.05; fx; strash; print_stats"
        )
        proc = subprocess.run([str(ABC_BIN), "-c", cmd_str], capture_output=True, text=True, check=False)
        out = proc.stdout + "\n" + proc.stderr
        ands = [int(m) for m in re.findall(r"and\s*=\s*(\d+)", out)]
        cec_ok = ("Networks are equivalent" in out)
        rows.append({
            "pla": pla,
            "classic_aig_ands": ands[0] if len(ands) >= 1 else None,
            "fuzzy5_aig_ands": ands[-1] if len(ands) >= 2 else None,
            "delta_ands": (ands[-1] - ands[0]) if len(ands) >= 2 else None,
            "exact_horn_cec_verified": cec_ok,
        })
    return rows


def main() -> None:
    print("=== TopoSpine Live 10^6 Industrial Benchmarks (CAD / CompBio / Quantum) ===")
    vol_specs = [
        ("CAD", "Cooling Manifold (Genus-3)", cad_cooling_manifold, 100),
        ("CompBio", "Cryo-EM Protein Capsid + Pore", compbio_cryoem_binding_channel, 100),
        ("CompBio", "Vascular Anastomosis Tree", compbio_vascular_anastomosis, 100),
        ("Quantum", "Surface-Code Spacetime Lattice", quantum_spacetime_syndrome_lattice, 100),
    ]

    volume_results: list[dict[str, Any]] = []
    for domain, label, fn, n in vol_specs:
        mask, filt = fn(n=n)
        cert_ex0, _ = reduce_volume_native(
            mask, filt, eps_persistence=0.0, nthreads=1, name=f"{domain}_{n}_ex0", return_skeleton=False
        )
        cert_1t, _ = reduce_volume_native(
            mask, filt, eps_persistence=0.15, nthreads=1, name=f"{domain}_{n}_1t", return_skeleton=False
        )
        cert_8t, skel = reduce_volume_native(
            mask, filt, eps_persistence=0.15, nthreads=8, name=f"{domain}_{n}_8t", return_skeleton=True
        )
        assert skel is not None and int(skel.sum()) == cert_8t["voxels_after"]
        speedup = cert_1t["wall_ms"] / max(cert_8t["wall_ms"], 1e-6)
        row = {
            "domain": domain,
            "label": label,
            "grid": f"{n}^3 ({n**3:,} pts)",
            "active_voxels": cert_8t["voxels_before"],
            "ex0_reduction_pct": cert_ex0["reduction_pct"],
            "eps15_1t_voxels": cert_1t["voxels_after"],
            "eps15_1t_red_pct": cert_1t["reduction_pct"],
            "eps15_8t_voxels": cert_8t["voxels_after"],
            "eps15_8t_red_pct": cert_8t["reduction_pct"],
            "ms_1t": round(cert_1t["wall_ms"], 2),
            "ms_8t": round(cert_8t["wall_ms"], 2),
            "speedup_8t": round(speedup, 2),
            "chi_before": cert_8t["euler_before"],
            "chi_after": cert_8t["euler_after"],
            "euler_preserved": cert_8t["euler_preserved"],
            "bottleneck_bound": cert_8t["bottleneck_bound_upper"],
            "verified": cert_8t["verified"],
        }
        volume_results.append(row)
        print(
            f"[{domain:7s}] {label:32s} | active={row['active_voxels']:7,d} | "
            f"ex0={row['ex0_reduction_pct']:4.1f}% | eps=0.15(8T)={row['eps15_8t_voxels']:6,d} "
            f"({row['eps15_8t_red_pct']:5.1f}%) | {row['ms_8t']:6.2f} ms ({row['speedup_8t']:.2f}x) | "
            f"chi={row['chi_before']}->{row['chi_after']} | verified={row['verified']}"
        )

    cad_cubes = cad_million_minterm_cubes()
    print(
        f"[CAD-L0 ] n={cad_cubes['n_vars']} ({cad_cubes['ambient_minterm_space']:,} minterm space, "
        f"{cad_cubes['on_set_minterms']:,} ON) | cubes {cad_cubes['input_cubes']}->{cad_cubes['opt_cubes']} "
        f"| blobs={cad_cubes['n_blobs']} | {cad_cubes['wall_ms']} ms | verified={cad_cubes['verified']}"
    )

    q_css = quantum_toric_css_check(L=4)
    print(
        f"[Q-CSS  ] {q_css['lattice']} | n={q_css['physical_qubits_n']} | "
        f"HX*HZ^T=0: {q_css['css_commutes_mod2']} | logical k={q_css['logical_qubits_k']}"
    )

    abc_rows = run_abc_cad_demo()
    for r in abc_rows:
        print(
            f"[CAD-ABC] {r['pla']:10s} | classic AND={r['classic_aig_ands']} -> "
            f"fuzzy5% AND={r['fuzzy5_aig_ands']} ({r['delta_ands']:+d}) | exact cec={r['exact_horn_cec_verified']}"
        )

    payload = {
        "volumes_1M": volume_results,
        "cad_million_minterm_cubes": cad_cubes,
        "quantum_toric_css": q_css,
        "cad_abc_horn_sop": abc_rows,
    }
    json_path = OUT_DIR / "industrial_million_point_results.json"
    json_path.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"Wrote {json_path}")

    # Generate crisp 2-panel industrial benchmark figure
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.8,
        "axes.titlesize": 11.2,
        "axes.titleweight": "bold",
        "axes.edgecolor": "#CBD5E1",
    })
    NAVY = "#102A43"
    TEAL = "#0E7C7B"
    CORAL = "#D64545"
    BLUE = "#2563EB"
    AMBER = "#D97706"

    short_x = ["CAD\nManifold", "CompBio\nCryo-EM", "CompBio\nVascular", "Quantum\nSpacetime"]
    labels = [f"{r['domain']}\n{r['label'].split('(')[0].strip()}" for r in volume_results]
    ex0 = [r["ex0_reduction_pct"] for r in volume_results]
    eps15 = [r["eps15_8t_red_pct"] for r in volume_results]
    ms8 = [r["ms_8t"] for r in volume_results]
    spd = [r["speedup_8t"] for r in volume_results]
    colors = [NAVY, TEAL, BLUE, AMBER]

    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.4))
    x = np.arange(len(labels))
    w = 0.36

    ax = axes[0]
    b1 = ax.bar(x - w / 2, ex0, w, color=CORAL, alpha=0.88, label=r"Exact $\varepsilon = 0$ (stalls on noise)")
    b2 = ax.bar(x + w / 2, eps15, w, color=TEAL, alpha=0.92, label=r"Horn $\varepsilon = 0.15$ (8T, exact $\chi$)")
    for bar, val in zip(b1, ex0):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 1.8, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.4, color=CORAL, fontweight="bold")
    for bar, val in zip(b2, eps15):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 1.8, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.4, color=TEAL, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(short_x, fontsize=9.0)
    ax.set_ylim(0, 128)
    ax.set_ylabel("Active Voxel Reduction (%)")
    ax.set_title(r"1,000,000-Point ($100^3$) Industrial Savings", color=NAVY)
    ax.legend(loc="upper center", ncol=2, fontsize=8.0, frameon=True, facecolor="white", edgecolor="#CBD5E1")
    ax.grid(axis="y", color="#E2E8F0", ls=":", lw=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax = axes[1]
    bars = ax.barh(x, ms8, color=colors, height=0.52, alpha=0.92)
    for bar, ms, sp, r in zip(bars, ms8, spd, volume_results):
        ax.text(
            ms + 0.6,
            bar.get_y() + bar.get_height() / 2,
            f"{ms:.1f} ms  ({sp:.2f}x, $\\chi$={r['chi_after']})",
            va="center",
            fontsize=8.6,
            fontweight="bold",
            color=NAVY,
        )
    ax.set_yticks(x)
    ax.set_yticklabels(labels, fontsize=8.4)
    ax.invert_yaxis()
    ax.set_xlim(0, max(ms8) * 1.58)
    ax.set_xlabel("8-Thread Tile-Parallel Wall Time (ms)")
    ax.set_title("Sub-40 ms Certified Runtime Across 3 Industries", color=NAVY)
    ax.grid(axis="x", color="#E2E8F0", ls=":", lw=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    fig_path = OUT_DIR / "fig_industrial_million_point.png"
    fig.savefig(fig_path, dpi=220, bbox_inches="tight", facecolor="white")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
