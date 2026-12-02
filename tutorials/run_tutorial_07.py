#!/usr/bin/env python3
"""Tutorial 07 runner: Native C Horn-Espresso, Parallel Sparse-Espresso, and Fuzzy-DC."""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from topospine.checkers.approx_homology import verify_approx_homology_cert
from topospine.cover.native_horn import espresso_bin, run_native_espresso

TLEX = ROOT / "third_party" / "espresso" / "examples" / "tlex"


def main() -> None:
    print("=== Tutorial 07: Native C Horn-Espresso & Parallel Sparse-Espresso ===\n")
    if not espresso_bin().exists():
        print("Native espresso binary missing. Build with: make -C third_party/espresso build")
        sys.exit(1)

    # 1. Exact monotone Horn wins on misex3.pla & pdc.pla (1T vs 8T)
    for name in ("misex3.pla", "pdc.pla", "ex1010.pla"):
        p = TLEX / name
        cls = run_native_espresso(p, mode="classic", threads=1, chains=1)
        h1 = run_native_espresso(p, mode="horn", threads=1, chains=1)
        h8 = run_native_espresso(p, mode="horn", threads=8, chains=8)
        assert h1.verified_exact is True and h8.verified_exact is True
        assert h8.cubes_out <= h1.cubes_out <= cls.cubes_out
        assert h8.cert is not None
        ok, why = verify_approx_homology_cert(h8.cert)
        assert ok, why
        print(
            f"[Exact Horn] {name:10s}: classic={cls.cubes_out:4d} ({cls.wall_ms:5.1f}ms) -> "
            f"1T={h1.cubes_out:4d} ({h1.wall_ms:5.1f}ms) -> "
            f"8T={h8.cubes_out:4d} ({h8.wall_ms:5.1f}ms, delta={h8.cubes_out - cls.cubes_out:+d}) | cert={why}"
        )

    # 2. Parallel Sparse-Espresso (make_sparse 1T vs 8T)
    pdc = TLEX / "pdc.pla"
    s1 = run_native_espresso(pdc, mode="make_sparse", threads=1)
    s8 = run_native_espresso(pdc, mode="make_sparse", threads=8)
    assert (s1.cubes_out, s1.lits_out) == (s8.cubes_out, s8.lits_out)
    print(
        f"\n[Sparse-Espresso] pdc.pla: cubes={s1.cubes_out}, lits={s1.lits_out} (bit-identical) | "
        f"1T={s1.wall_ms:.1f}ms vs 8T={s8.wall_ms:.1f}ms ({s1.wall_ms / max(s8.wall_ms, 1e-6):.2f}x)"
    )

    # 3. Certified Fuzzy-DC on alu4.pla
    alu4 = TLEX / "alu4.pla"
    cls_alu = run_native_espresso(alu4, mode="classic", threads=1, chains=1)
    fuz_alu = run_native_espresso(alu4, mode="horn_fuzzy", threads=4, chains=4, fuzzy_eps=0.05)
    assert fuz_alu.cert is not None
    ok_f, why_f = verify_approx_homology_cert(fuz_alu.cert)
    assert ok_f, why_f
    assert fuz_alu.cubes_out < cls_alu.cubes_out
    print(
        f"\n[Fuzzy-DC 5%] alu4.pla: classic={cls_alu.cubes_out} -> fuzzy={fuz_alu.cubes_out} "
        f"(delta={fuz_alu.cubes_out - cls_alu.cubes_out:+d}, "
        f"dist<={fuz_alu.cert['fuzzy_distortion_upper_bound']:.5f}, "
        f"contract={fuz_alu.cert['contract']}) | cert={why_f}"
    )

    print("\nTutorial 07 OK.")


if __name__ == "__main__":
    main()
