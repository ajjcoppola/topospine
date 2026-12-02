#!/usr/bin/env python3
"""Tutorial 08 runner: Patched Berkeley ABC horn_sop, formal cec, fuzzy AIG, and espresso -Dhorn."""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from topospine.cover.native_horn import abc_bin, run_abc_horn_sop

TLEX = ROOT / "third_party" / "espresso" / "examples" / "tlex"


def main() -> None:
    print("=== Tutorial 08: Patched Native Berkeley ABC (`horn_sop` + `cec`) ===\n")
    if not abc_bin().exists():
        print("Patched ABC binary missing. Build with: ./scripts/build_abc_horn.sh")
        sys.exit(1)

    # 1. Classic vs Exact Horn 1T vs Exact Horn 8T-K4 with formal cec
    for name in ("misex3.pla", "table5.pla", "table3.pla", "bw.pla"):
        p = TLEX / name
        r_cls = run_abc_horn_sop(p, use_horn=False, threads=1, chains=1, run_cec=True)
        r_h1 = run_abc_horn_sop(p, use_horn=True, threads=1, chains=1, run_cec=True)
        r_h8 = run_abc_horn_sop(p, use_horn=True, threads=8, chains=4, run_cec=True)
        assert r_cls.cec_equivalent is True
        assert r_h1.cec_equivalent is True
        assert r_h8.cec_equivalent is True
        assert r_h8.cubes_out <= r_cls.cubes_out
        tput = (r_h1.wall_ms * 4.0) / max(r_h8.wall_ms, 1e-6)
        print(
            f"[ABC Exact] {name:10s}: cls={r_cls.cubes_out:4d}c ({r_cls.aig_ands:4d} AND) | "
            f"h8T-K4={r_h8.cubes_out:4d}c ({r_h8.wall_ms:5.1f}ms, {tput:.2f}x chain-tput) | cec=EQUIVALENT"
        )

    # 2. Fuzzy-DC approximate synthesis (-E 0.05) -> post-fx/strash AIG AND savings
    print("")
    for name in ("table5.pla", "table3.pla", "alu4.pla"):
        p = TLEX / name
        r_cls = run_abc_horn_sop(p, use_horn=False, threads=1, chains=1, run_cec=True)
        r_fuz = run_abc_horn_sop(p, use_horn=True, threads=8, chains=1, fuzzy_eps=0.05, run_cec=False)
        assert r_fuz.aig_ands is not None and r_cls.aig_ands is not None
        assert r_fuz.aig_ands < r_cls.aig_ands
        print(
            f"[ABC Fuzzy 5%] {name:10s}: cubes {r_cls.cubes_out}->{r_fuz.cubes_out}, "
            f"AIG ANDs {r_cls.aig_ands}->{r_fuz.aig_ands} ({r_fuz.aig_ands - r_cls.aig_ands:+d}), "
            f"max_dist<={r_fuz.max_distortion:.5f}"
        )

    # 3. Internal multi-output `espresso -Dhorn -j 8 -K 8` inside ABC
    proc = subprocess.run(
        [str(abc_bin()), "-c", f"espresso -s -x -Dhorn -j 8 -K 8 {TLEX / 'misex3.pla'}"],
        capture_output=True,
        text=True,
        check=True,
    )
    summary = next(ln.strip() for ln in proc.stdout.splitlines() if ln.strip().startswith("# horn:"))
    print(f"\n[ABC Internal Multi-Output] {summary}")
    print("\nTutorial 08 OK.")


if __name__ == "__main__":
    main()
