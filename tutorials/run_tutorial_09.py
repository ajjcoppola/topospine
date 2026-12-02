#!/usr/bin/env python3
"""Tutorial 09 runner: Large 64^3 noisy 3D geometry with certified epsilon-homological Horn collapse."""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from topospine.checkers.approx_homology import verify_approx_homology_cert
from topospine.cover.native_horn import horn_geo_bin, run_horn_geo


def main() -> None:
    print("=== Tutorial 09: Certified Epsilon-Homological 3D Horn Collapse ===\n")
    if not horn_geo_bin().exists():
        print("Native horn_geo binary missing. Build with: make -C third_party/espresso build")
        sys.exit(1)

    expected = {"blob": 1, "torus": 0, "hollow_shell": 2, "double_torus": -1}

    # 1. Exact (eps=0) vs Persistence-Relaxed (eps=0.15) on 64^3 noisy volumes (1T vs 8T)
    for shape, chi in expected.items():
        c0 = run_horn_geo(shape=shape, size=64, eps=0.00, noise=0.08, threads=1, seed=42)
        c1 = run_horn_geo(shape=shape, size=64, eps=0.15, noise=0.08, threads=1, seed=42)
        c8 = run_horn_geo(shape=shape, size=64, eps=0.15, noise=0.08, threads=8, seed=42)

        for cert in (c0, c1, c8):
            ok, why = verify_approx_homology_cert(cert)
            assert ok, f"Cert rejected: {why}"
            assert cert["euler_before"] == chi and cert["euler_after"] == chi

        sp = c1["wall_ms"] / max(c8["wall_ms"], 1e-6)
        print(
            f"[{shape:12s} 64^3] chi={chi:+d} | "
            f"eps=0.00: {c0['reduction_pct']:4.1f}% ({c0['voxels_before']}->{c0['voxels_after']}) | "
            f"eps=0.15: {c1['reduction_pct']:4.1f}% ({c1['voxels_before']}->{c1['voxels_after']}, "
            f"1T={c1['wall_ms']:.2f}ms vs 8T={c8['wall_ms']:.2f}ms, {sp:.2f}x, "
            f"bn<={c1['bottleneck_bound_upper']:.4f})"
        )

    # 2. Fail-closed honesty check: reject a forged certificate claiming exact persistence under eps > 0
    forged = dict(c1, exact_persistence_isomorphism=True)
    ok_bad, why_bad = verify_approx_homology_cert(forged)
    assert not ok_bad
    print(f"\n[Fail-closed verifier] Forged exact claim under eps=0.15 -> rejected ({why_bad})")
    print("\nTutorial 09 OK.")


if __name__ == "__main__":
    main()
