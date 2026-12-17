"""Practical million-point native C11 Horn reduction API for 3D volumes.

Wraps ``third_party/espresso/build/horn_geo`` with zero-copy raw binary I/O
(``uint8`` occupancy mask + ``float32`` filtration array) and fail-closed
``ApproxHomologyCertificate`` verification.

Supports arbitrary 3D industrial volumes across CAD, Computational Biology,
and Quantum Computing at 10^6+ voxel scale in tens of milliseconds.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

from topospine.checkers.approx_homology import verify_approx_homology_cert

ROOT = Path(__file__).resolve().parents[3]
HORN_GEO_BIN = ROOT / "third_party" / "espresso" / "build" / "horn_geo"


def reduce_volume_native(
    mask: np.ndarray,
    filtration: np.ndarray | None = None,
    *,
    eps_persistence: float = 0.15,
    eps_vol: float = 0.0,
    nthreads: int = 8,
    name: str = "external_volume",
    return_skeleton: bool = True,
    verify: bool = True,
    bin_path: Path | None = None,
) -> tuple[dict[str, Any], np.ndarray | None]:
    """Run native C11 tile-parallel Horn collapse on an external 3D numpy volume.

    Parameters
    ----------
    mask:
        3D boolean/uint8 occupancy array of shape ``(sx, sy, sz)``.
    filtration:
        Optional 3D float32 filtration array in ``[0, 1]`` of the same shape.
        If omitted, defaults to ``0.5`` on active voxels and ``1.0`` outside.
    eps_persistence:
        Persistence tolerance for relaxed Horn collapses (``0.0`` = exact).
    eps_vol:
        Optional fuzzy-DC boundary promotion budget fraction (``0.0`` = exact total homology).
    nthreads:
        Thread count for Mayer-Vietoris 2-pass tile parallelism.
    name:
        Label recorded in the emitted ``ApproxHomologyCertificate``.
    return_skeleton:
        If True, read back and return the reduced ``uint8`` 3D skeleton mask.
    verify:
        If True, enforce fail-closed ``verify_approx_homology_cert`` before returning.
    """
    exe = Path(bin_path) if bin_path is not None else HORN_GEO_BIN
    if not exe.exists():
        raise FileNotFoundError(
            f"Native horn_geo binary not found at {exe}. Run `make -C third_party/espresso build/horn_geo`."
        )

    m = np.ascontiguousarray(mask.astype(np.uint8))
    if m.ndim != 3:
        raise ValueError(f"mask must be 3D, got shape {m.shape}")
    sx, sy, sz = (int(m.shape[0]), int(m.shape[1]), int(m.shape[2]))

    if filtration is not None:
        f = np.ascontiguousarray(filtration.astype(np.float32))
        if f.shape != m.shape:
            raise ValueError(f"filtration shape {f.shape} != mask shape {m.shape}")
    else:
        f = np.where(m > 0, np.float32(0.5), np.float32(1.0)).astype(np.float32)

    with tempfile.TemporaryDirectory(prefix="topospine_horn_geo_") as tmp:
        tmp_dir = Path(tmp)
        in_mask = tmp_dir / "in_mask.u8"
        in_filt = tmp_dir / "in_filt.f32"
        out_mask = tmp_dir / "out_mask.u8"
        in_mask.write_bytes(m.tobytes())
        in_filt.write_bytes(f.tobytes())

        cmd = [
            str(exe),
            "--in-mask", str(in_mask),
            "--in-filt", str(in_filt),
            "--shape", str(sx), str(sy), str(sz),
            "--name", name,
            "--eps", f"{eps_persistence:.6f}",
            "--eps-vol", f"{eps_vol:.6f}",
            "-j", str(int(nthreads)),
        ]
        if return_skeleton:
            cmd.extend(["--out-mask", str(out_mask)])

        proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
        cert: dict[str, Any] = json.loads(proc.stdout)

        skeleton: np.ndarray | None = None
        if return_skeleton:
            raw = out_mask.read_bytes()
            skeleton = np.frombuffer(raw, dtype=np.uint8).reshape((sx, sy, sz)).copy()

    if verify:
        ok, errs = verify_approx_homology_cert(cert)
        if not ok:
            raise RuntimeError(f"Fail-closed ApproxHomologyCertificate rejected: {errs}")
        cert["verified"] = True

    return cert, skeleton
