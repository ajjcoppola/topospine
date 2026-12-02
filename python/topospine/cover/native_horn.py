"""Python wrappers for TopoSpine's native C Horn-Espresso, horn_geo, and patched Berkeley ABC."""
from __future__ import annotations

from dataclasses import dataclass
import json
import pathlib
import re
import subprocess
import tempfile
import time
from typing import Any


def repo_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parents[3]


def espresso_bin() -> pathlib.Path:
    return repo_root() / "third_party" / "espresso" / "build" / "espresso"


def horn_geo_bin() -> pathlib.Path:
    return repo_root() / "third_party" / "espresso" / "build" / "horn_geo"


def abc_bin() -> pathlib.Path:
    return repo_root() / "third_party" / "abc" / "abc"


@dataclass(frozen=True)
class EspressoRunResult:
    mode: str
    pla_path: str
    cubes_in: int
    cubes_out: int
    lits_in: int
    lits_out: int
    wall_ms: float
    threads: int
    chains: int
    cert: dict[str, Any] | None = None
    verified_exact: bool | None = None


_COST_RE = re.compile(r"c=(\d+)\(\d+\)\s+in=(\d+)\s+out=(\d+)\s+tot=(\d+)")
_ONSET_RE = re.compile(r"ON-set cost is\s+c=(\d+)\(\d+\)\s+in=(\d+)\s+out=(\d+)\s+tot=(\d+)")


def run_native_espresso(
    pla_path: str | pathlib.Path,
    *,
    mode: str = "horn",
    threads: int = 1,
    chains: int = 1,
    gap: float = 0.0,
    fuzzy_eps: float = 0.0,
    timeout_s: float = 120.0,
) -> EspressoRunResult:
    """Invoke TopoSpine's native C Espresso binary and parse cost + JSON certificate."""
    exe = espresso_bin()
    if not exe.exists():
        raise FileNotFoundError(f"Native Espresso binary not built: {exe}")

    pla_str = str(pla_path)
    cert_data: dict[str, Any] | None = None

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        cert_file = pathlib.Path(tf.name)

    try:
        cmd: list[str] = [str(exe), "-s", "-x"]
        if mode != "classic":
            cmd.append(f"-D{mode}")
        if threads > 1:
            cmd.extend(["-j", str(threads)])
        if chains > 1:
            cmd.extend(["-K", str(chains)])
        if gap > 0.0:
            cmd.extend(["-g", f"{gap:.6f}"])
        if fuzzy_eps > 0.0:
            cmd.extend(["-E", f"{fuzzy_eps:.6f}"])
        if mode in {"horn", "horn_sparse", "horn_exact", "horn_fuzzy"}:
            cmd.extend(["-C", str(cert_file)])
        cmd.append(pla_str)

        t0 = time.perf_counter()
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=True,
        )
        wall_ms = (time.perf_counter() - t0) * 1000.0
        out = proc.stdout + "\n" + proc.stderr

        cubes_in = lits_in = cubes_out = lits_out = -1
        m_in = _ONSET_RE.search(out)
        if m_in:
            cubes_in = int(m_in.group(1))
            lits_in = int(m_in.group(4))
        matches = list(_COST_RE.finditer(out))
        if matches:
            last = matches[-1]
            cubes_out = int(last.group(1))
            lits_out = int(last.group(4))

        if cert_file.exists() and cert_file.stat().st_size > 0:
            cert_data = json.loads(cert_file.read_text())
            if cubes_in < 0 and "cubes_in" in cert_data:
                cubes_in = int(cert_data["cubes_in"])
            if cubes_out < 0 and "cubes_out" in cert_data:
                cubes_out = int(cert_data["cubes_out"])
            if lits_in < 0 and "lits_in" in cert_data:
                lits_in = int(cert_data["lits_in"])
            if lits_out < 0 and "lits_out" in cert_data:
                lits_out = int(cert_data["lits_out"])
            if "wall_ms" in cert_data and float(cert_data["wall_ms"]) > 0:
                wall_ms = float(cert_data["wall_ms"])

        verified = None
        if cert_data is not None and "verified_ok" in cert_data:
            verified = bool(cert_data["verified_ok"])
        elif mode in {"classic", "make_sparse"}:
            verified = True

        return EspressoRunResult(
            mode=mode,
            pla_path=pla_str,
            cubes_in=cubes_in,
            cubes_out=cubes_out,
            lits_in=lits_in,
            lits_out=lits_out,
            wall_ms=wall_ms,
            threads=threads,
            chains=chains,
            cert=cert_data,
            verified_exact=verified,
        )
    finally:
        if cert_file.exists():
            cert_file.unlink(missing_ok=True)


@dataclass(frozen=True)
class AbcHornSopResult:
    pla_path: str
    mode: str
    threads: int
    chains: int
    fuzzy_eps: float
    nodes: int
    nodes_improved: int
    cubes_in: int
    cubes_out: int
    lits_in: int
    lits_out: int
    escapes: int
    locked: int
    fuzzy_promoted: int
    max_distortion: float
    wall_ms: float
    aig_ands: int | None
    aig_levels: int | None
    cec_equivalent: bool | None


_ABC_HORN_RE = re.compile(
    r"horn_sop \[(?P<mode>\S+) j=(?P<j>\d+) K=(?P<K>\d+) E=(?P<E>[0-9.]+)\]: "
    r"nodes=(?P<nodes>\d+) \(improved=(?P<imp>\d+)\) "
    r"cubes=(?P<cin>\d+)->(?P<cout>\d+) lits=(?P<lin>\d+)->(?P<lout>\d+) "
    r"escapes=(?P<esc>\d+) locked=(?P<lock>\d+) fuzzy=(?P<fuz>\d+) "
    r"max_dist<=(?P<dist>[0-9.eE+-]+) wall=(?P<wall>[0-9.]+)ms"
)
_ABC_STATS_RE = re.compile(r"and\s*=\s*(\d+)\s+lev\s*=\s*(\d+)")


def run_abc_horn_sop(
    pla_path: str | pathlib.Path,
    *,
    use_horn: bool = True,
    threads: int = 1,
    chains: int = 1,
    fuzzy_eps: float = 0.0,
    run_cec: bool = True,
    timeout_s: float = 120.0,
) -> AbcHornSopResult:
    """Run TopoSpine's patched Berkeley ABC `horn_sop` + `fx; strash` (+ optional `cec`)."""
    exe = abc_bin()
    if not exe.exists():
        raise FileNotFoundError(f"Patched ABC binary not built: {exe}")

    pla_str = str(pla_path)
    flags = ["-v", "-j", str(threads), "-K", str(chains)]
    if not use_horn:
        flags.append("-C")
    if fuzzy_eps > 0.0:
        flags.extend(["-E", f"{fuzzy_eps:.6f}"])

    script = f"read_pla {pla_str}; horn_sop {' '.join(flags)}; fx; strash; print_stats"
    if run_cec and fuzzy_eps == 0.0:
        script += f"; cec {pla_str}"

    proc = subprocess.run(
        [str(exe), "-c", script],
        capture_output=True,
        text=True,
        timeout=timeout_s,
        check=True,
    )
    out = proc.stdout + "\n" + proc.stderr
    m = _ABC_HORN_RE.search(out)
    if not m:
        raise RuntimeError(f"Failed to parse horn_sop output from ABC:\n{out}")

    ms = _ABC_STATS_RE.search(out)
    aig_ands = int(ms.group(1)) if ms else None
    aig_levels = int(ms.group(2)) if ms else None

    cec_eq: bool | None = None
    if run_cec and fuzzy_eps == 0.0:
        if "Networks are equivalent." in out:
            cec_eq = True
        elif "Networks are NOT EQUIVALENT." in out:
            cec_eq = False

    return AbcHornSopResult(
        pla_path=pla_str,
        mode=m.group("mode"),
        threads=int(m.group("j")),
        chains=int(m.group("K")),
        fuzzy_eps=float(m.group("E")),
        nodes=int(m.group("nodes")),
        nodes_improved=int(m.group("imp")),
        cubes_in=int(m.group("cin")),
        cubes_out=int(m.group("cout")),
        lits_in=int(m.group("lin")),
        lits_out=int(m.group("lout")),
        escapes=int(m.group("esc")),
        locked=int(m.group("lock")),
        fuzzy_promoted=int(m.group("fuz")),
        max_distortion=float(m.group("dist")),
        wall_ms=float(m.group("wall")),
        aig_ands=aig_ands,
        aig_levels=aig_levels,
        cec_equivalent=cec_eq,
    )


def run_horn_geo(
    *,
    shape: str = "torus",
    size: int = 32,
    eps: float = 0.15,
    eps_vol: float = 0.0,
    noise: float = 0.08,
    threads: int = 1,
    seed: int = 42,
    timeout_s: float = 60.0,
) -> dict[str, Any]:
    """Run native C `horn_geo` 3D cubical Horn collapse and return its JSON certificate."""
    exe = horn_geo_bin()
    if not exe.exists():
        raise FileNotFoundError(f"Native horn_geo binary not built: {exe}")

    cmd = [
        str(exe),
        "--kind", shape,
        "--n", str(size),
        "--eps", f"{eps:.6f}",
        "--eps-vol", f"{eps_vol:.6f}",
        "--noise", f"{noise:.6f}",
        "-j", str(threads),
        "--seed", str(seed),
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout_s,
        check=True,
    )
    return json.loads(proc.stdout)
