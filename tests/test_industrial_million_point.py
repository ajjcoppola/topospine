"""Tests for practical industrial million-point API (CAD, CompBio, Quantum)."""

from __future__ import annotations

import pytest

from topospine.applications.industrial_volumes import (
    cad_cooling_manifold,
    cad_million_minterm_cubes,
    compbio_cryoem_binding_channel,
    compbio_vascular_anastomosis,
    quantum_spacetime_syndrome_lattice,
    quantum_toric_css_check,
)
from topospine.applications.million_point import HORN_GEO_BIN, reduce_volume_native


@pytest.mark.skipif(not HORN_GEO_BIN.exists(), reason="horn_geo binary not built")
@pytest.mark.parametrize(
    "builder,name",
    [
        (cad_cooling_manifold, "cad_manifold_32"),
        (compbio_cryoem_binding_channel, "compbio_cryoem_32"),
        (compbio_vascular_anastomosis, "compbio_vascular_32"),
        (quantum_spacetime_syndrome_lattice, "quantum_spacetime_32"),
    ],
)
def test_external_industrial_volumes_preserve_euler_and_compress(builder, name: str) -> None:
    mask, filt = builder(n=32)
    cert, skel = reduce_volume_native(
        mask, filt, eps_persistence=0.15, nthreads=4, name=name, return_skeleton=True
    )
    assert cert["verified"] is True
    assert cert["euler_preserved"] is True
    assert cert["euler_before"] == cert["euler_after"]
    assert cert["reduction_pct"] > 50.0
    assert cert["bottleneck_bound_upper"] <= 0.15 + 1e-6
    assert skel is not None
    assert int(skel.sum()) == cert["voxels_after"]


def test_cad_million_minterm_implicit_cubes() -> None:
    res = cad_million_minterm_cubes()
    assert res["ambient_minterm_space"] == 1 << 20
    assert res["n_blobs"] == 3
    assert res["verified"] is True
    assert res["opt_cubes"] < res["input_cubes"]


def test_quantum_toric_css_homology() -> None:
    res = quantum_toric_css_check(L=4)
    assert res["css_commutes_mod2"] is True
    assert res["logical_qubits_k"] == 2
    b = res["local_patch_betti_f2"]
    assert b[0] == 1 and all(x == 0 for x in b[1:])
