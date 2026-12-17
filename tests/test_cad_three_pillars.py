"""Tests for three-pillar CAD applications (Physical, VLSI, Functional)."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from topospine.applications.cad.physical import (
    cad_aerospace_flange_bracket,
    cad_cooling_manifold,
    cad_tpms_gyroid_heatsink,
    write_cube_stl,
    voxelize_stl,
)
from topospine.applications.cad.vlsi import (
    ispd_to_free_volume,
    parse_ispd_gr,
    route_on_volume,
    vlsi_3d_routing_stack,
    vlsi_macro_floorplan_channels,
    write_synthetic_ispd_gr,
)
from topospine.applications.cad.functional import (
    cad_million_minterm_cubes,
    cad_n32_implicit_controller,
    rtl_path,
    synthesize_verilog_with_abc_horn,
    yosys_bin,
)
from topospine.applications.million_point import HORN_GEO_BIN, reduce_volume_native
from topospine.cover.native_horn import abc_bin


@pytest.mark.skipif(not HORN_GEO_BIN.exists(), reason="horn_geo binary not built")
@pytest.mark.parametrize(
    "builder,name",
    [
        (cad_cooling_manifold, "phys_manifold_32"),
        (cad_tpms_gyroid_heatsink, "phys_gyroid_32"),
        (cad_aerospace_flange_bracket, "phys_bracket_32"),
    ],
)
def test_physical_cad_volumes_preserve_euler(builder, name: str) -> None:
    mask, filt = builder(n=32)
    cert, skel = reduce_volume_native(
        mask, filt, eps_persistence=0.15, nthreads=4, name=name, return_skeleton=True
    )
    assert cert["verified"] is True
    assert cert["euler_preserved"] is True
    assert cert["reduction_pct"] > 10.0
    assert skel is not None
    assert int(skel.sum()) == cert["voxels_after"]


def test_stl_voxelizer_cube_roundtrip() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        stl = Path(tmp) / "cube.stl"
        write_cube_stl(stl, binary=True)
        mask, filt = voxelize_stl(stl, shape=(24, 24, 24))
        assert mask.shape == (24, 24, 24)
        assert mask.dtype == mask.dtype
        assert int(mask.sum()) > 0
        assert filt.shape == mask.shape
        # ASCII path
        stl_a = Path(tmp) / "cube_ascii.stl"
        write_cube_stl(stl_a, binary=False)
        mask2, _ = voxelize_stl(stl_a, shape=(16, 16, 16))
        assert int(mask2.sum()) > 0


@pytest.mark.skipif(not HORN_GEO_BIN.exists(), reason="horn_geo binary not built")
def test_vlsi_routing_stack_and_floorplan() -> None:
    mask, filt, meta = vlsi_3d_routing_stack(nx=32, ny=32, nl=8, seed=3)
    assert meta["gcells"] == 32 * 32 * 8
    assert meta["free_gcells"] > 0
    cert, _ = reduce_volume_native(
        mask, filt, eps_persistence=0.15, nthreads=4, name="vlsi_stack_32", return_skeleton=False
    )
    assert cert["verified"] is True
    assert cert["euler_preserved"] is True

    fmask, ffilt, fmeta = vlsi_macro_floorplan_channels(nx=40, ny=40, nz=4, seed=5)
    assert fmeta["free_components_before"] >= 1
    cert2, _ = reduce_volume_native(
        fmask, ffilt, eps_persistence=0.15, nthreads=2, name="vlsi_fp_40", return_skeleton=False
    )
    assert cert2["verified"] is True


def test_ispd_gr_parser_roundtrip_and_routing() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        gr = Path(tmp) / "tiny.gr"
        write_synthetic_ispd_gr(gr, grid_x=24, grid_y=24, n_layers=3, n_nets=6, seed=9)
        design = parse_ispd_gr(gr)
        assert design.grid_x == 24 and design.grid_y == 24 and design.n_layers == 3
        assert len(design.nets) == 6
        free, filt = ispd_to_free_volume(design)
        assert free.shape == (24, 24, 3)
        full = route_on_volume(free, design.nets, max_nets=6)
        assert full["nets_attempted"] == 6
        assert full["graph_nodes"] > 0


def test_boolean_layer0_n20_and_n32() -> None:
    r20 = cad_million_minterm_cubes()
    assert r20["ambient_minterm_space"] == 1 << 20
    assert r20["verified"] is True
    assert r20["opt_cubes"] < r20["input_cubes"]

    r32 = cad_n32_implicit_controller()
    assert r32["n_vars"] == 32
    assert r32["ambient_minterm_space"] == 1 << 32
    assert r32["verified"] is True
    assert r32["opt_cubes"] <= r32["input_cubes"]
    assert r32["n_blobs"] == 3


@pytest.mark.skipif(not abc_bin().exists(), reason="patched ABC not built")
@pytest.mark.skipif(not Path("/opt/homebrew/bin/yosys").exists() and not __import__("shutil").which("yosys"), reason="yosys missing")
@pytest.mark.parametrize(
    "fname,top",
    [
        ("cpu_rv32i_decoder.v", "cpu_rv32i_decoder"),
        ("gpu_warp_arbiter.v", "gpu_warp_arbiter"),
        ("tpu_systolic_ctrl.v", "tpu_systolic_ctrl"),
        ("compiler_fsm_hazard.v", "compiler_fsm_hazard"),
    ],
)
def test_functional_verilog_yosys_abc_horn_cec(fname: str, top: str) -> None:
    yosys_bin()  # raises if missing
    res = synthesize_verilog_with_abc_horn(
        rtl_path(fname), top, fuzzy_eps=0.05, nthreads=4, chains=2
    )
    assert res["exact_cec_equivalent"] is True
    assert res["baseline_aig_ands"] is not None
    assert res["exact_horn_cubes_out"] is not None
    # Co-selected gating must never accept a worse AIG
    if res["fuzzy_aig_ands"] is not None and res["baseline_aig_ands"] is not None:
        if res["co_selected_accepted"]:
            assert res["fuzzy_aig_ands"] <= res["baseline_aig_ands"]
        else:
            assert res["contract_fuzzy"] == "REJECTED_NONMONOTONE"
