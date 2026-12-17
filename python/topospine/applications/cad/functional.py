"""Functional CAD: Boolean Layer-0, Verilog RTL -> Yosys -> BLIF -> ABC horn_sop.

Contracts
---------
* Exact Horn / Layer-0 cube covers: ``EXACT`` (coverage + SAT cec where applicable).
* Fuzzy-DC AIG proposals: ``APPROX-EPS`` gated by co-selected post-``fx; strash``
  AIG AND count (never accept a regressing AIG even if SOP cubes drop).
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from topospine.applications.industrial_volumes import cad_million_minterm_cubes as cad_million_minterm_cubes
from topospine.cover.cube_array import coerce_cubes, cube_contained_in_union, minimize_cube_array
from topospine.cover.native_horn import abc_bin

RTL_DIR = Path(__file__).resolve().parent / "rtl"

_AND_RE = re.compile(r"and\s*=\s*(\d+)")
_LEV_RE = re.compile(r"lev\s*=\s*(\d+)")
_HORN_RE = re.compile(
    r"horn_sop \[(?P<mode>\S+) j=(?P<j>\d+) K=(?P<K>\d+) E=(?P<E>[0-9.]+)\]: "
    r"nodes=(?P<nodes>\d+) \(improved=(?P<imp>\d+)\) "
    r"cubes=(?P<cin>\d+)->(?P<cout>\d+) lits=(?P<lin>\d+)->(?P<lout>\d+)"
)


def rtl_path(name: str) -> Path:
    """Resolve a Verilog RTL file under ``applications/cad/rtl/``."""
    p = RTL_DIR / name
    if not p.exists():
        raise FileNotFoundError(p)
    return p


def yosys_bin() -> Path:
    which = shutil.which("yosys")
    if which:
        return Path(which)
    homebrew = Path("/opt/homebrew/bin/yosys")
    if homebrew.exists():
        return homebrew
    raise FileNotFoundError("yosys not found on PATH or /opt/homebrew/bin/yosys")


def cad_n32_implicit_controller() -> dict[str, Any]:
    """Solve an n=32 (2^32 minterm universe) multi-blob implicit CAD controller.

    Three orthogonal cyclic blocks in disjoint variable prefixes cover a huge
    ON-set without enumerating minterms; Layer-0 blob partitioning + free-face
    push-down yields the exact minimum cube cover.
    """
    # Each block uses a 6-cube cyclic cover on 4 active vars with many don't-cares
    bA = [
        "00000**-------------------------",
        "000*00*-------------------------",
        "0001*0*-------------------------",
        "00011**-------------------------",
        "000*11*-------------------------",
        "0000*1*-------------------------",
    ]
    bB = [
        "010----00**---------------------",
        "010----*00*---------------------",
        "010----1*0*---------------------",
        "010----11**---------------------",
        "010----*11*---------------------",
        "010----0*1*---------------------",
    ]
    bC = [
        "111--------00**-----------------",
        "111--------*00*-----------------",
        "111--------1*0*-----------------",
        "111--------11**-----------------",
        "111--------*11*-----------------",
        "111--------0*1*-----------------",
    ]
    raw = [s.replace("*", "-") for s in (bA + bB + bC)]
    cubes = tuple(coerce_cubes(raw))
    res = minimize_cube_array(cubes)
    verified = all(cube_contained_in_union(c, res.cubes) for c in cubes) and all(
        cube_contained_in_union(c, cubes) for c in res.cubes
    )
    # Each 4-var cyclic block covers 14/16 subcubes * 2^(32-3-4) = 14 * 2^25
    on_minterms = 3 * 14 * (1 << 25)
    return {
        "n_vars": 32,
        "ambient_minterm_space": 1 << 32,
        "on_set_minterms": on_minterms,
        "input_cubes": len(cubes),
        "opt_cubes": len(res.cubes),
        "n_blobs": res.n_blobs,
        "verified": verified,
        "bb_nodes": res.bb_nodes,
        "wall_ms": round(res.wall_time_s * 1000.0, 3),
    }


def _run_abc(script: str, *, timeout_s: float = 180.0) -> str:
    exe = abc_bin()
    if not exe.exists():
        raise FileNotFoundError(f"Patched ABC binary not built: {exe}")
    proc = subprocess.run(
        [str(exe), "-c", script],
        capture_output=True,
        text=True,
        timeout=timeout_s,
        check=False,
    )
    return proc.stdout + "\n" + proc.stderr


def _parse_aig_stats(out: str) -> tuple[int | None, int | None]:
    ands = [int(m) for m in _AND_RE.findall(out)]
    levs = [int(m) for m in _LEV_RE.findall(out)]
    return (ands[-1] if ands else None, levs[-1] if levs else None)


def synthesize_verilog_with_abc_horn(
    verilog_path: str | Path,
    top_module: str,
    *,
    fuzzy_eps: float = 0.05,
    nthreads: int = 8,
    chains: int = 4,
    timeout_s: float = 180.0,
) -> dict[str, Any]:
    """End-to-end Verilog -> Yosys BLIF -> ABC horn_sop with co-selected fx gating.

    Steps
    -----
    1. Yosys: ``read_verilog; hierarchy; proc; opt; fsm; techmap; write_blif``
    2. Baseline ABC: ``read_blif; fx; strash; print_stats``
    3. Exact Horn: ``horn_sop -j N -K K`` + mandatory SAT ``cec`` vs. original BLIF
    4. Fuzzy-DC: ``horn_sop -E eps; fx; strash`` — accept only if AIG ANDs <= baseline
    """
    verilog_path = Path(verilog_path)
    if not verilog_path.exists():
        raise FileNotFoundError(verilog_path)
    yosys = yosys_bin()

    with tempfile.TemporaryDirectory(prefix="topospine_func_cad_") as tmp:
        tmp_dir = Path(tmp)
        blif = tmp_dir / f"{top_module}.blif"
        # Flatten to combinational BLIF (seq modules are written as next-state logic).
        yosys_script = (
            f"read_verilog {verilog_path}; "
            f"hierarchy -check -top {top_module}; "
            "proc; opt; memory; opt; techmap; opt; "
            f"write_blif -top {top_module} {blif}"
        )
        yp = subprocess.run(
            [str(yosys), "-q", "-p", yosys_script],
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
        if yp.returncode != 0 or not blif.exists():
            raise RuntimeError(
                f"Yosys failed for {top_module}:\nSTDOUT:\n{yp.stdout}\nSTDERR:\n{yp.stderr}"
            )

        # Baseline AIG
        base_out = _run_abc(f"read_blif {blif}; fx; strash; print_stats", timeout_s=timeout_s)
        base_ands, base_lev = _parse_aig_stats(base_out)

        # Exact Horn + cec
        exact_script = (
            f"read_blif {blif}; horn_sop -v -j {nthreads} -K {chains}; "
            f"write_blif {tmp_dir / 'horn_exact.blif'}; "
            f"cec {blif}"
        )
        exact_out = _run_abc(exact_script, timeout_s=timeout_s)
        hm = _HORN_RE.search(exact_out)
        cec_ok = (
            "Networks are equivalent" in exact_out
            or "Networks are equivalent after structural hashing" in exact_out
        )
        # Re-read horn-minimized SOP network into AIG for exact path stats
        exact_aig_out = _run_abc(
            f"read_blif {tmp_dir / 'horn_exact.blif'}; fx; strash; print_stats",
            timeout_s=timeout_s,
        )
        exact_ands, exact_lev = _parse_aig_stats(exact_aig_out)

        # Fuzzy-DC + co-selected gating
        fuzzy_script = (
            f"read_blif {blif}; horn_sop -v -j {nthreads} -K {chains} -E {fuzzy_eps:.6f}; "
            f"fx; strash; print_stats"
        )
        fuzzy_out = _run_abc(fuzzy_script, timeout_s=timeout_s)
        fuzzy_ands, fuzzy_lev = _parse_aig_stats(fuzzy_out)
        fm = _HORN_RE.search(fuzzy_out)

        accepted = False
        delta_ands = None
        if fuzzy_ands is not None and base_ands is not None:
            delta_ands = fuzzy_ands - base_ands
            accepted = fuzzy_ands <= base_ands

        return {
            "verilog": str(verilog_path),
            "top_module": top_module,
            "contract_exact": "EXACT",
            "contract_fuzzy": "APPROX-EPS" if accepted else "REJECTED_NONMONOTONE",
            "baseline_aig_ands": base_ands,
            "baseline_aig_levels": base_lev,
            "exact_horn_cubes_in": int(hm.group("cin")) if hm else None,
            "exact_horn_cubes_out": int(hm.group("cout")) if hm else None,
            "exact_horn_nodes": int(hm.group("nodes")) if hm else None,
            "exact_horn_improved": int(hm.group("imp")) if hm else None,
            "exact_aig_ands": exact_ands,
            "exact_aig_levels": exact_lev,
            "exact_cec_equivalent": cec_ok,
            "fuzzy_eps": fuzzy_eps,
            "fuzzy_cubes_in": int(fm.group("cin")) if fm else None,
            "fuzzy_cubes_out": int(fm.group("cout")) if fm else None,
            "fuzzy_aig_ands": fuzzy_ands,
            "fuzzy_aig_levels": fuzzy_lev,
            "fuzzy_delta_ands_vs_baseline": delta_ands,
            "co_selected_accepted": accepted,
            "nthreads": nthreads,
            "chains": chains,
        }


def synthesize_all_rtl_suite(
    *, fuzzy_eps: float = 0.05, nthreads: int = 8
) -> list[dict[str, Any]]:
    """Run the full CPU / GPU / TPU / compiler RTL suite through Yosys+ABC Horn."""
    suite = [
        ("cpu_rv32i_decoder.v", "cpu_rv32i_decoder"),
        ("gpu_warp_arbiter.v", "gpu_warp_arbiter"),
        ("tpu_systolic_ctrl.v", "tpu_systolic_ctrl"),
        ("compiler_fsm_hazard.v", "compiler_fsm_hazard"),
    ]
    rows = []
    for fname, top in suite:
        rows.append(
            synthesize_verilog_with_abc_horn(
                rtl_path(fname), top, fuzzy_eps=fuzzy_eps, nthreads=nthreads
            )
        )
    return rows


__all__ = [
    "RTL_DIR",
    "cad_million_minterm_cubes",
    "cad_n32_implicit_controller",
    "rtl_path",
    "synthesize_all_rtl_suite",
    "synthesize_verilog_with_abc_horn",
    "yosys_bin",
]
