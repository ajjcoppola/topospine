"""Three-pillar CAD applications: Physical, VLSI, and Functional CAD."""

from __future__ import annotations

from topospine.applications.cad.physical import (
    cad_aerospace_flange_bracket,
    cad_cooling_manifold,
    cad_tpms_gyroid_heatsink,
    write_cube_stl,
    voxelize_stl,
)
from topospine.applications.cad.vlsi import (
    parse_ispd_gr,
    route_on_volume,
    vlsi_3d_routing_stack,
    vlsi_macro_floorplan_channels,
    write_synthetic_ispd_gr,
)
from topospine.applications.cad.functional import (
    cad_million_minterm_cubes,
    cad_n32_implicit_controller,
    synthesize_verilog_with_abc_horn,
)

__all__ = [
    "cad_aerospace_flange_bracket",
    "cad_cooling_manifold",
    "cad_million_minterm_cubes",
    "cad_n32_implicit_controller",
    "cad_tpms_gyroid_heatsink",
    "parse_ispd_gr",
    "route_on_volume",
    "synthesize_verilog_with_abc_horn",
    "vlsi_3d_routing_stack",
    "vlsi_macro_floorplan_channels",
    "voxelize_stl",
    "write_cube_stl",
    "write_synthetic_ispd_gr",
]
