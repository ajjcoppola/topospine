"""Tests for native C Espresso-Horn, parallel Sparse-Espresso, and JSON certificates."""
from __future__ import annotations

import pathlib
import pytest

from topospine.checkers.approx_homology import verify_approx_homology_cert
from topospine.cover.native_horn import espresso_bin, repo_root, run_native_espresso

TLEX = repo_root() / "third_party" / "espresso" / "examples" / "tlex"
SKIP_NO_BIN = pytest.mark.skipif(
    not espresso_bin().exists(),
    reason="Native Espresso C binary not built (run `make -C third_party/espresso build`)",
)


@SKIP_NO_BIN
@pytest.mark.parametrize("pla_name", ["misex3.pla", "ex1010.pla", "pdc.pla", "apex4.pla"])
def test_espresso_horn_never_regresses_classic(pla_name: str) -> None:
    p = TLEX / pla_name
    cls = run_native_espresso(p, mode="classic", threads=1, chains=1)
    h1 = run_native_espresso(p, mode="horn", threads=1, chains=1)
    h4 = run_native_espresso(p, mode="horn", threads=4, chains=4)

    assert h1.verified_exact is True
    assert h4.verified_exact is True
    assert h1.cubes_out <= cls.cubes_out
    assert h4.cubes_out <= h1.cubes_out
    assert h1.cert is not None and h4.cert is not None
    ok1, msg1 = verify_approx_homology_cert(h1.cert)
    ok4, msg4 = verify_approx_homology_cert(h4.cert)
    assert ok1, msg1
    assert ok4, msg4


@SKIP_NO_BIN
def test_espresso_horn_beats_classic_on_misex3_and_pdc() -> None:
    for name in ("misex3.pla", "pdc.pla"):
        p = TLEX / name
        cls = run_native_espresso(p, mode="classic", threads=1, chains=1)
        h4 = run_native_espresso(p, mode="horn", threads=4, chains=4)
        assert h4.cubes_out < cls.cubes_out, f"Expected Horn win on {name}: {h4.cubes_out} vs {cls.cubes_out}"


@SKIP_NO_BIN
def test_parallel_make_sparse_is_bit_identical() -> None:
    p = TLEX / "cps.pla"
    r1 = run_native_espresso(p, mode="make_sparse", threads=1)
    r4 = run_native_espresso(p, mode="make_sparse", threads=4)
    assert r1.cubes_out == r4.cubes_out
    assert r1.lits_out == r4.lits_out


@SKIP_NO_BIN
def test_espresso_horn_fuzzy_dc_certificate() -> None:
    p = TLEX / "alu4.pla"
    cls = run_native_espresso(p, mode="classic", threads=1, chains=1)
    fuz = run_native_espresso(p, mode="horn_fuzzy", threads=4, chains=4, fuzzy_eps=0.05)
    assert fuz.cert is not None
    assert fuz.cert["contract"] == "ApproxCoverFuzzyDC"
    assert fuz.cert["fuzzy_cubes_promoted"] > 0
    assert fuz.cubes_out < cls.cubes_out
    ok, msg = verify_approx_homology_cert(fuz.cert)
    assert ok, msg
