"""Tests for fuzzy / epsilon-homological Horn collapse (Python + native C horn_geo)."""
from __future__ import annotations

import pytest

from topospine.checkers.approx_homology import verify_approx_homology_cert
from topospine.cover.fuzzy_homology import (
    cubical_euler_characteristic_3d,
    fuzzy_horn_collapse_3d,
    make_geometric_volume,
)
from topospine.cover.native_horn import horn_geo_bin, run_horn_geo

SKIP_NO_GEO = pytest.mark.skipif(
    not horn_geo_bin().exists(),
    reason="Native horn_geo C binary not built (run `make -C third_party/espresso build`)",
)


@pytest.mark.parametrize("kind,expected_chi", [("blob", 1), ("torus", 0), ("hollow_shell", 2)])
def test_python_fuzzy_horn_preserves_euler_and_cert(kind: str, expected_chi: int) -> None:
    mask, filt = make_geometric_volume(kind, shape=(12, 12, 12), noise_amp=0.08, seed=42)
    assert cubical_euler_characteristic_3d(mask) == expected_chi

    res = fuzzy_horn_collapse_3d(mask, filt, eps_pers=0.15, eps_vol=0.0, nthreads=1, name=f"{kind}_12")
    cert = res.certificate
    assert cert["euler_before"] == expected_chi
    assert cert["euler_after"] == expected_chi
    assert cert["voxels_after"] < cert["voxels_before"]
    assert cert["exact_persistence_isomorphism"] is False
    ok, msg = verify_approx_homology_cert(cert)
    assert ok, msg


def test_verifier_rejects_dishonest_certificates() -> None:
    bad_claim = {
        "type": "ApproxHomologyCertificate",
        "contract": "ApproxHomologyPersistence",
        "eps_persistence": 0.15,
        "max_pair_delta": 0.10,
        "bottleneck_bound_upper": 0.10,
        "eps_vol": 0.0,
        "fuzzy_cubes_promoted": 0,
        "fuzzy_distortion_upper_bound": 0.0,
        "voxels_before": 100,
        "voxels_after": 20,
        "euler_before": 0,
        "euler_after": 0,
        "exact_persistence_isomorphism": True,  # DISHONEST when eps > 0
        "exact_total_homology_preserved": True,
    }
    ok, msg = verify_approx_homology_cert(bad_claim)
    assert not ok
    assert "exact_persistence_isomorphism" in msg

    bad_euler = dict(bad_claim, exact_persistence_isomorphism=False, euler_after=1)
    ok2, msg2 = verify_approx_homology_cert(bad_euler)
    assert not ok2
    assert "Euler" in msg2


@SKIP_NO_GEO
@pytest.mark.parametrize("shape,expected_chi", [("blob", 1), ("torus", 0), ("hollow_shell", 2), ("double_torus", -1)])
def test_native_horn_geo_1t_and_parallel_8t_verified(shape: str, expected_chi: int) -> None:
    c0 = run_horn_geo(shape=shape, size=32, eps=0.0, noise=0.08, threads=1, seed=42)
    c1 = run_horn_geo(shape=shape, size=32, eps=0.15, noise=0.08, threads=1, seed=42)
    c8 = run_horn_geo(shape=shape, size=32, eps=0.15, noise=0.08, threads=8, seed=42)

    for cert in (c0, c1, c8):
        ok, msg = verify_approx_homology_cert(cert)
        assert ok, msg
        assert cert["euler_before"] == expected_chi
        assert cert["euler_after"] == expected_chi

    # Fuzzy persistence-relaxed collapse must dramatically beat eps=0 on noisy geometry
    assert c1["reduction_pct"] > c0["reduction_pct"] + 50.0
    assert c8["reduction_pct"] > c0["reduction_pct"] + 50.0
    assert c8["contract"] == "TileParallelFuzzyHorn"
