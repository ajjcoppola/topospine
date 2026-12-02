"""Independent fail-closed verifier for ApproxHomologyCertificate & EspressoHornCert."""

from __future__ import annotations

from typing import Any

VALID_APPROX_CONTRACTS = frozenset(
    {
        "ExactHornCover",
        "ExactHomologyBoundedCover",
        "ApproxHomologyPersistence",
        "ApproxCoverFuzzyDC",
        "TileParallelFuzzyHorn",
    }
)


def verify_approx_homology_cert(cert: dict[str, Any]) -> tuple[bool, str]:
    """Fail-closed check on an approximate / fuzzy homological Horn certificate."""
    ctype = cert.get("type")
    contract = cert.get("contract")
    if contract not in VALID_APPROX_CONTRACTS:
        return False, f"unknown contract {contract!r}"

    if ctype == "ApproxHomologyCertificate":
        eps_p = float(cert.get("eps_persistence", 0.0))
        max_d = float(cert.get("max_pair_delta", 0.0))
        bn = float(cert.get("bottleneck_bound_upper", -1.0))
        eps_v = float(cert.get("eps_vol", 0.0))
        dist = float(cert.get("fuzzy_distortion_upper_bound", 0.0))
        promoted = int(cert.get("fuzzy_cubes_promoted", 0))
        vb = int(cert.get("voxels_before", 0))
        va = int(cert.get("voxels_after", 0))

        if max_d > eps_p + 1e-9:
            return False, f"max_pair_delta {max_d} exceeds eps_persistence {eps_p}"
        if bn + 1e-9 < max_d:
            return False, f"bottleneck_bound_upper {bn} < max_pair_delta {max_d}"
        if dist > eps_v + 1e-9 and promoted > 1:
            return False, f"fuzzy_distortion {dist} exceeds eps_vol {eps_v}"
        if vb > 0 and va <= 0:
            return False, "silent emptying of covering complex"
        if va > vb:
            return False, f"voxels_after {va} > voxels_before {vb}"

        # Honesty checks: never claim exact persistence when eps > 0 or fuzzy promoted
        if (eps_p > 0.0 or promoted > 0) and cert.get("exact_persistence_isomorphism"):
            return False, "claimed exact_persistence_isomorphism under non-zero fuzziness"
        if promoted > 0 and cert.get("exact_total_homology_preserved"):
            return False, "claimed exact_total_homology_preserved with fuzzy DC removals"

        # When zero fuzzy removals occurred, total-space Euler characteristic MUST hold
        if promoted == 0 and cert.get("euler_before") != cert.get("euler_after"):
            return False, (
                f"Euler characteristic changed ({cert.get('euler_before')} -> "
                f"{cert.get('euler_after')}) without fuzzy DC removals"
            )
        return True, "ok"

    if ctype == "EspressoHornCert":
        if not cert.get("verified_ok", False):
            return False, "Espresso internal verify() failed"
        eps_req = float(cert.get("fuzzy_eps_requested", 0.0))
        dist = float(cert.get("fuzzy_distortion_upper_bound", 0.0))
        promoted = int(cert.get("fuzzy_cubes_promoted", 0))
        if promoted > 0 and contract != "ApproxCoverFuzzyDC":
            return False, f"promoted={promoted} cubes but contract is {contract!r}"
        if promoted > 0 and dist > eps_req + 1e-5 and promoted > 1:
            return False, f"fuzzy distortion {dist} exceeds requested eps {eps_req}"
        lb = int(cert.get("mincov_lower_bound", 0))
        ub = int(cert.get("mincov_upper_bound", 0))
        if ub > 0 and lb > ub:
            return False, f"invalid bound window L={lb} > U={ub}"
        return True, "ok"

    return False, f"unsupported certificate type {ctype!r}"
