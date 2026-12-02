"""Tests for patched native Berkeley ABC (`horn_sop` + internal `espresso -Dhorn` + `cec`)."""
from __future__ import annotations

import subprocess
import pytest

from topospine.cover.native_horn import abc_bin, repo_root, run_abc_horn_sop

TLEX = repo_root() / "third_party" / "espresso" / "examples" / "tlex"
SKIP_NO_ABC = pytest.mark.skipif(
    not abc_bin().exists(),
    reason="Patched Berkeley ABC binary not built (run `scripts/build_abc_horn.sh`)",
)


@SKIP_NO_ABC
@pytest.mark.parametrize("pla_name", ["misex3.pla", "alu4.pla", "bw.pla", "table3.pla", "5xp1.pla"])
def test_abc_horn_sop_exact_1t_and_8t_cec_equivalent(pla_name: str) -> None:
    p = TLEX / pla_name
    r_cls = run_abc_horn_sop(p, use_horn=False, threads=1, chains=1, run_cec=True)
    r_h1 = run_abc_horn_sop(p, use_horn=True, threads=1, chains=1, run_cec=True)
    r_h8 = run_abc_horn_sop(p, use_horn=True, threads=8, chains=4, run_cec=True)

    assert r_cls.cec_equivalent is True
    assert r_h1.cec_equivalent is True
    assert r_h8.cec_equivalent is True
    assert r_h8.cubes_out <= r_cls.cubes_out


@SKIP_NO_ABC
def test_abc_horn_sop_fuzzy_reduces_cubes_and_aig() -> None:
    p = TLEX / "table5.pla"
    r_cls = run_abc_horn_sop(p, use_horn=False, threads=1, chains=1, run_cec=True)
    r_fuz = run_abc_horn_sop(p, use_horn=True, threads=8, chains=1, fuzzy_eps=0.05, run_cec=False)

    assert r_fuz.cubes_out < r_cls.cubes_out
    assert r_fuz.fuzzy_promoted > 0
    assert r_fuz.max_distortion <= 0.05
    assert r_fuz.aig_ands is not None and r_cls.aig_ands is not None
    assert r_fuz.aig_ands < r_cls.aig_ands


@SKIP_NO_ABC
def test_abc_internal_espresso_horn_parallel_misex3() -> None:
    proc = subprocess.run(
        [str(abc_bin()), "-c", f"espresso -s -x -Dhorn -j 4 -K 4 {TLEX / 'misex3.pla'}"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "# horn:" in proc.stdout
    assert "c=68" in proc.stdout  # beats classic 690
