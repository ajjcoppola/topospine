#!/usr/bin/env python3
"""Unified benchmark suite for TopoSpine native C Horn implementations:

  S1: Native C Espresso & Sparse-Espresso (Classic vs Horn 1T/4T/8T vs
      make_sparse 1T/8T vs horn_fuzzy -E 0.05) on Berkeley hard PLAs.
  S2: Patched Berkeley ABC (`horn_sop` Classic vs Horn 1T vs Horn 8T-K4 vs
      Fuzzy 8T-E0.05 + `fx; strash; cec`, plus internal `espresso -Dhorn`).
  S3: Large 3D Geometry (`horn_geo` 16^3, 32^3, 64^3 `blob`, `torus`,
      `hollow_shell`, `double_torus`; eps in {0.0, 0.05, 0.10, 0.15}; 1T vs 8T)
      with fail-closed `verify_approx_homology_cert()` verification.

Writes:
  benchmarks/results/c_horn_eval_2026-12-01.json
  benchmarks/results/c_horn_eval_tables.tex
"""
from __future__ import annotations

import json
import pathlib
import platform
import subprocess
import sys
import time
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from topospine.checkers.approx_homology import verify_approx_homology_cert
from topospine.cover.native_horn import (
    abc_bin,
    run_abc_horn_sop,
    run_horn_geo,
    run_native_espresso,
)

TLEX_DIR = ROOT / "third_party" / "espresso" / "examples" / "tlex"
OUT_DIR = ROOT / "benchmarks" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_suite_s1_espresso() -> dict[str, Any]:
    """Suite S1: Native C Espresso & Sparse-Espresso on Berkeley PLAs."""
    hard_plas = [
        "misex3.pla",
        "ex1010.pla",
        "pdc.pla",
        "alu4.pla",
        "table3.pla",
        "table5.pla",
        "ex4.pla",
        "cps.pla",
        "duke2.pla",
        "apex4.pla",
    ]
    rows: list[dict[str, Any]] = []
    sparse_rows: list[dict[str, Any]] = []

    print("\n=== Suite S1: Native C Espresso-Horn & Parallel Sparse-Espresso ===")
    for name in hard_plas:
        p = TLEX_DIR / name
        if not p.exists():
            continue
        r_cls = run_native_espresso(p, mode="classic", threads=1, chains=1)
        r_h1 = run_native_espresso(p, mode="horn", threads=1, chains=1)
        r_h4 = run_native_espresso(p, mode="horn", threads=4, chains=4)
        r_h8 = run_native_espresso(p, mode="horn", threads=8, chains=8)
        r_fuz = run_native_espresso(p, mode="horn_fuzzy", threads=4, chains=4, fuzzy_eps=0.05)

        for tag, r in [("h1", r_h1), ("h4", r_h4), ("h8", r_h8), ("fuz", r_fuz)]:
            if r.cert is not None:
                ok, msg = verify_approx_homology_cert(r.cert)
                if not ok:
                    raise AssertionError(f"S1 cert failed for {name}/{tag}: {msg}")

        row = {
            "pla": name,
            "cubes_in": r_cls.cubes_in,
            "classic_cubes": r_cls.cubes_out,
            "classic_lits": r_cls.lits_out,
            "classic_ms": round(r_cls.wall_ms, 2),
            "horn1t_cubes": r_h1.cubes_out,
            "horn1t_lits": r_h1.lits_out,
            "horn1t_ms": round(r_h1.wall_ms, 2),
            "horn1t_escapes": int((r_h1.cert or {}).get("horn_escapes_accepted", 0)),
            "horn4t_cubes": r_h4.cubes_out,
            "horn4t_ms": round(r_h4.wall_ms, 2),
            "horn8t_cubes": r_h8.cubes_out,
            "horn8t_lits": r_h8.lits_out,
            "horn8t_ms": round(r_h8.wall_ms, 2),
            "horn8t_escapes": int((r_h8.cert or {}).get("horn_escapes_accepted", 0)),
            "delta_cubes_h8_vs_cls": r_h8.cubes_out - r_cls.cubes_out,
            "fuzzy05_cubes": r_fuz.cubes_out,
            "fuzzy05_lits": r_fuz.lits_out,
            "fuzzy05_ms": round(r_fuz.wall_ms, 2),
            "fuzzy05_promoted": int((r_fuz.cert or {}).get("fuzzy_cubes_promoted", 0)),
            "fuzzy05_dist_ub": float((r_fuz.cert or {}).get("fuzzy_distortion_upper_bound", 0.0)),
        }
        rows.append(row)
        print(
            f"  {name:11s} | cls={r_cls.cubes_out:4d} ({r_cls.wall_ms:6.1f}ms) | "
            f"h1T={r_h1.cubes_out:4d} ({r_h1.wall_ms:6.1f}ms) | "
            f"h8T={r_h8.cubes_out:4d} ({r_h8.wall_ms:6.1f}ms, d={r_h8.cubes_out - r_cls.cubes_out:+d}) | "
            f"fuz5%={r_fuz.cubes_out:4d} (dist<={row['fuzzy05_dist_ub']:.4f})"
        )

    # Parallel Sparse-Espresso (make_sparse 1T vs 8T) on multi-output PLAs
    print("\n--- Parallel Sparse-Espresso (make_sparse 1T vs 8T) ---")
    for name in ["cps.pla", "pdc.pla", "ex4.pla", "table5.pla", "duke2.pla", "misex3.pla"]:
        p = TLEX_DIR / name
        if not p.exists():
            continue
        # Best of 3 runs for crisp timing
        t1s, t8s = [], []
        c1 = c8 = l1 = l8 = 0
        for _ in range(3):
            r1 = run_native_espresso(p, mode="make_sparse", threads=1)
            r8 = run_native_espresso(p, mode="make_sparse", threads=8)
            t1s.append(r1.wall_ms)
            t8s.append(r8.wall_ms)
            c1, l1 = r1.cubes_out, r1.lits_out
            c8, l8 = r8.cubes_out, r8.lits_out
        assert (c1, l1) == (c8, l8), f"make_sparse mismatch on {name}: {(c1, l1)} vs {(c8, l8)}"
        med1 = sorted(t1s)[1]
        med8 = sorted(t8s)[1]
        sp = med1 / med8 if med8 > 0 else 1.0
        sparse_rows.append(
            {
                "pla": name,
                "cubes": c1,
                "lits": l1,
                "ms_1t": round(med1, 2),
                "ms_8t": round(med8, 2),
                "speedup_8t": round(sp, 2),
                "bit_identical": True,
            }
        )
        print(f"  {name:11s} | cubes={c1:4d} lits={l1:5d} | 1T={med1:6.2f}ms | 8T={med8:6.2f}ms | speedup={sp:.2f}x")

    return {"horn_pla": rows, "sparse_parallel": sparse_rows}


def run_suite_s2_abc() -> dict[str, Any]:
    """Suite S2: Native patched Berkeley ABC `horn_sop` + `fx; strash; cec`."""
    abc_plas = [
        "misex3.pla",
        "alu4.pla",
        "ex1010.pla",
        "table3.pla",
        "table5.pla",
        "bw.pla",
        "5xp1.pla",
        "duke2.pla",
    ]
    rows: list[dict[str, Any]] = []
    print("\n=== Suite S2: Patched Berkeley ABC (`horn_sop` + `fx; strash; cec`) ===")
    for name in abc_plas:
        p = TLEX_DIR / name
        if not p.exists():
            continue
        r_cls = run_abc_horn_sop(p, use_horn=False, threads=1, chains=1, run_cec=True)
        r_h1 = run_abc_horn_sop(p, use_horn=True, threads=1, chains=1, run_cec=True)
        r_h8 = run_abc_horn_sop(p, use_horn=True, threads=8, chains=4, run_cec=True)
        r_fuz = run_abc_horn_sop(p, use_horn=True, threads=8, chains=1, fuzzy_eps=0.05, run_cec=False)

        assert r_cls.cec_equivalent is True, f"ABC classic CEC failed on {name}"
        assert r_h1.cec_equivalent is True, f"ABC horn 1T CEC failed on {name}"
        assert r_h8.cec_equivalent is True, f"ABC horn 8T CEC failed on {name}"

        # Throughput speedup: 4x chains on 8 threads vs 1 chain on 1 thread
        eff_speedup = (r_h1.wall_ms * 4.0) / r_h8.wall_ms if r_h8.wall_ms > 0 else 1.0
        row = {
            "pla": name,
            "nodes": r_cls.nodes,
            "cls_cubes": r_cls.cubes_out,
            "cls_lits": r_cls.lits_out,
            "cls_ands": r_cls.aig_ands,
            "cls_ms": round(r_cls.wall_ms, 2),
            "h1_cubes": r_h1.cubes_out,
            "h1_lits": r_h1.lits_out,
            "h1_ands": r_h1.aig_ands,
            "h1_escapes": r_h1.escapes,
            "h1_ms": round(r_h1.wall_ms, 2),
            "h8_k4_cubes": r_h8.cubes_out,
            "h8_k4_lits": r_h8.lits_out,
            "h8_k4_ands": r_h8.aig_ands,
            "h8_k4_escapes": r_h8.escapes,
            "h8_k4_ms": round(r_h8.wall_ms, 2),
            "h8_chain_throughput_speedup": round(eff_speedup, 2),
            "cec_all_equivalent": True,
            "fuz_cubes": r_fuz.cubes_out,
            "fuz_lits": r_fuz.lits_out,
            "fuz_ands": r_fuz.aig_ands,
            "fuz_levels": r_fuz.aig_levels,
            "fuz_dist_ub": round(r_fuz.max_distortion, 6),
            "fuz_ms": round(r_fuz.wall_ms, 2),
            "delta_ands_fuz_vs_cls": (r_fuz.aig_ands - r_cls.aig_ands)
            if (r_fuz.aig_ands is not None and r_cls.aig_ands is not None)
            else 0,
        }
        rows.append(row)
        print(
            f"  {name:11s} | cls={r_cls.cubes_out:4d}c/{r_cls.aig_ands:4d}and ({r_cls.wall_ms:5.1f}ms) | "
            f"h8T-K4={r_h8.cubes_out:4d}c ({r_h8.wall_ms:5.1f}ms, {eff_speedup:.2f}x chain-tput, cec=OK) | "
            f"fuz5%={r_fuz.cubes_out:4d}c/{r_fuz.aig_ands:4d}and (dAnd={row['delta_ands_fuz_vs_cls']:+d}, dist<={r_fuz.max_distortion:.4f})"
        )

    # Also test ABC internal multi-output `espresso -Dhorn -j 8 -K 8` on misex3.pla
    proc = subprocess.run(
        [str(abc_bin()), "-c", f"espresso -s -x -Dhorn -j 8 -K 8 {TLEX_DIR / 'misex3.pla'}"],
        capture_output=True,
        text=True,
        check=True,
    )
    abc_internal_line = next(
        (ln.strip() for ln in proc.stdout.splitlines() if ln.strip().startswith("# horn:")),
        "",
    )
    print(f"  ABC internal multi-output espresso -Dhorn: {abc_internal_line}")
    return {"abc_horn_sop": rows, "abc_internal_espresso_misex3": abc_internal_line}


def run_suite_s3_geometry() -> dict[str, Any]:
    """Suite S3: Large 3D geometry with epsilon-homological certificates (1T vs 8T)."""
    shapes = ["blob", "torus", "hollow_shell", "double_torus"]
    sizes = [16, 32, 64]
    eps_list = [0.00, 0.05, 0.10, 0.15]
    rows: list[dict[str, Any]] = []

    print("\n=== Suite S3: Large 3D Geometry (horn_geo 1T vs 8T + ApproxHomologyCertificate) ===")
    for size in sizes:
        for shape in shapes:
            for eps in eps_list:
                c1 = run_horn_geo(shape=shape, size=size, eps=eps, noise=0.08, threads=1, seed=42)
                c8 = run_horn_geo(shape=shape, size=size, eps=eps, noise=0.08, threads=8, seed=42)
                ok1, msg1 = verify_approx_homology_cert(c1)
                ok8, msg8 = verify_approx_homology_cert(c8)
                if not ok1:
                    raise AssertionError(f"S3 1T cert failed ({shape} {size}^3 eps={eps}): {msg1}")
                if not ok8:
                    raise AssertionError(f"S3 8T cert failed ({shape} {size}^3 eps={eps}): {msg8}")
                sp = c1["wall_ms"] / c8["wall_ms"] if c8["wall_ms"] > 0 else 1.0
                row = {
                    "shape": shape,
                    "size": size,
                    "eps": eps,
                    "voxels_before": c1["voxels_before"],
                    "voxels_after_1t": c1["voxels_after"],
                    "reduction_pct_1t": c1["reduction_pct"],
                    "wall_ms_1t": round(c1["wall_ms"], 3),
                    "voxels_after_8t": c8["voxels_after"],
                    "reduction_pct_8t": c8["reduction_pct"],
                    "wall_ms_8t": round(c8["wall_ms"], 3),
                    "speedup_8t": round(sp, 2),
                    "euler_before": c1["euler_before"],
                    "euler_after_1t": c1["euler_after"],
                    "euler_after_8t": c8["euler_after"],
                    "bottleneck_ub_1t": round(c1["bottleneck_bound_upper"], 6),
                    "bottleneck_ub_8t": round(c8["bottleneck_bound_upper"], 6),
                    "contract_8t": c8["contract"],
                    "certs_verified": True,
                }
                rows.append(row)
                if size == 64 and eps in {0.0, 0.15}:
                    print(
                        f"  {shape:12s} {size}^3 eps={eps:.2f} | "
                        f"vox={c1['voxels_before']:6d}->{c1['voxels_after']:5d} ({c1['reduction_pct']:5.1f}%) | "
                        f"chi={c1['euler_before']}->{c1['euler_after']} | "
                        f"1T={c1['wall_ms']:6.2f}ms 8T={c8['wall_ms']:5.2f}ms ({sp:.2f}x) | cert=OK"
                    )
    return {"geometry_3d": rows}


def emit_latex_tables(data: dict[str, Any], out_tex: pathlib.Path) -> None:
    """Emit publication-ready LaTeX tables for S1, S2, and S3."""
    lines: list[str] = [
        "% Auto-generated by benchmarks/run_c_horn_eval.py",
        "% Native C Espresso-Horn, Patched Berkeley ABC, and 3D Geometry Fuzzy-Homology Tables",
        "",
        "% === Table S1: Native C Espresso-Horn & Fuzzy-DC on Berkeley PLAs ===",
        r"\begin{table}[t]",
        r"\centering\small",
        r"\caption{Native C Espresso vs.\ Horn-Espresso (1T/8T) vs.\ Fuzzy-DC ($\varepsilon=0.05$) on Berkeley PLAs.}",
        r"\begin{tabular}{lrrrrrrrr}",
        r"\toprule",
        r"PLA & Classic & Horn 1T & Horn 8T & $\Delta$ & Cls (ms) & H8T (ms) & Fuzzy 5\% & Dist.\ UB \\",
        r"\midrule",
    ]
    for r in data["s1"]["horn_pla"]:
        pla = r["pla"].replace(".pla", "").replace("_", r"\_")
        lines.append(
            f"{pla} & {r['classic_cubes']} & {r['horn1t_cubes']} & {r['horn8t_cubes']} & "
            f"{r['delta_cubes_h8_vs_cls']:+d} & {r['classic_ms']:.1f} & {r['horn8t_ms']:.1f} & "
            f"{r['fuzzy05_cubes']} & {r['fuzzy05_dist_ub']:.4f} \\\\"
        )
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
        "",
        "% === Table S2: Patched Berkeley ABC horn_sop + fx; strash; cec ===",
        r"\begin{table}[t]",
        r"\centering\small",
        r"\caption{Native patched Berkeley ABC \texttt{horn\_sop} (Classic vs.\ Horn 8T-$K4$ with formal \texttt{cec}, and Fuzzy 5\%) followed by \texttt{fx; strash}.}",
        r"\begin{tabular}{lrrrrrrrr}",
        r"\toprule",
        r"PLA & Nodes & Cls Cubes & H8T-K4 Cubes & Cls AND & Fuz AND & $\Delta$AND & Tput Spd & CEC \\",
        r"\midrule",
    ]
    for r in data["s2"]["abc_horn_sop"]:
        pla = r["pla"].replace(".pla", "").replace("_", r"\_")
        lines.append(
            f"{pla} & {r['nodes']} & {r['cls_cubes']} & {r['h8_k4_cubes']} & "
            f"{r['cls_ands']} & {r['fuz_ands']} & {r['delta_ands_fuz_vs_cls']:+d} & "
            f"{r['h8_chain_throughput_speedup']:.2f}$\\times$ & EQ \\\\"
        )
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
        "",
        "% === Table S3: 64^3 3D Cubical Geometry with Epsilon-Homological Certificates ===",
        r"\begin{table}[t]",
        r"\centering\small",
        r"\caption{Native C \texttt{horn\_geo} on noisy $64^3$ cubical complexes ($\pm 0.08$ noise): exact ($\varepsilon=0$) vs.\ $\varepsilon=0.15$ persistence-relaxed Horn collapse (1T vs.\ 8T tile-parallel). All certificates verified fail-closed.}",
        r"\begin{tabular}{lrrrrrrrr}",
        r"\toprule",
        r"Shape ($64^3$) & $\varepsilon$ & Voxels In & Out (1T) & Red.\ \% & $\chi$ & 1T (ms) & 8T (ms) & Speedup \\",
        r"\midrule",
    ]
    for r in data["s3"]["geometry_3d"]:
        if r["size"] == 64 and r["eps"] in {0.0, 0.15}:
            sh = r["shape"].replace("_", r"\_")
            lines.append(
                f"{sh} & {r['eps']:.2f} & {r['voxels_before']} & {r['voxels_after_1t']} & "
                f"{r['reduction_pct_1t']:.1f}\\% & {r['euler_before']}$\\to${r['euler_after_1t']} & "
                f"{r['wall_ms_1t']:.2f} & {r['wall_ms_8t']:.2f} & {r['speedup_8t']:.2f}$\\times$ \\\\"
            )
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
        "",
    ]
    out_tex.write_text("\n".join(lines))


def main() -> None:
    t0 = time.perf_counter()
    results: dict[str, Any] = {
        "meta": {
            "date": "2026-12-01",
            "platform": platform.platform(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "s1": run_suite_s1_espresso(),
        "s2": run_suite_s2_abc(),
        "s3": run_suite_s3_geometry(),
    }
    results["meta"]["total_eval_s"] = round(time.perf_counter() - t0, 2)

    out_json = OUT_DIR / "c_horn_eval_2026-12-01.json"
    out_tex = OUT_DIR / "c_horn_eval_tables.tex"
    out_json.write_text(json.dumps(results, indent=2) + "\n")
    emit_latex_tables(results, out_tex)
    print(f"\nSaved JSON -> {out_json}")
    print(f"Saved LaTeX -> {out_tex}")
    print(f"Total benchmark time: {results['meta']['total_eval_s']:.2f}s")


if __name__ == "__main__":
    main()
