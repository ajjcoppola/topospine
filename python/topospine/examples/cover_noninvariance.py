"""Canonical witnesses for Cover Non-Invariance in Boolean cube complexes.

Demonstrates rigorously why unconstrained Boolean ON-set minimization does NOT
preserve cubical topology (Betti numbers beta_0, beta_1, or Euler characteristic):

1. ``q4_min_prime_beta0_witness``:
   Two MINIMUM-CARDINALITY, PRIME-IMPLICANT-ONLY covers (size 4) of the EXACT
   same 10-minterm Boolean function in {0, 1}^4 having beta = [1, 0, 0]
   (connected) vs beta = [2, 0, 0] (disconnected).
   (Exhaustive enumeration shows this is impossible in {0, 1}^3, so n = 4 is
   minimal.)
2. ``q4_vertex_irred_beta1_witness``:
   Two strictly VERTEX-IRREDUNDANT cube covers of the EXACT same 12-minterm
   Boolean function in {0, 1}^4 having beta = [1, 1, 0] (1-cycle of four
   2-cubes touching pairwise at single corners) vs beta = [1, 0, 0]
   (contractible tree).
   (No vertex-irredundant 1-dimensional edge cover can ever have beta_1 > 0,
   since every vertex on a 1-cycle of edges has degree >= 2; thus dim >= 2
   cubes in n >= 4 are required for vertex-irredundant beta_1 non-invariance.)
3. ``q3_s6_irred_prime_beta0_witness``:
   Two vertex-irredundant prime-implicant covers of the 6-vertex cyclic core
   S_6 in {0, 1}^3 having beta = [3, 0] (size 3) vs beta = [2, 0] (size 4).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from topospine.core.sparse_hodge import cubical_sparse_spectrum
from topospine.embeddings.cubical_embed import embed_bool


@dataclass(frozen=True)
class CoverNonInvarianceWitness:
    name: str
    ambient_dim: int
    cover_a: tuple[str, ...]
    cover_b: tuple[str, ...]
    expected_betti_a: tuple[int, ...]
    expected_betti_b: tuple[int, ...]
    require_prime_only: bool = False
    require_minimum_cardinality: bool = False


def _cube_minterms(cube: str) -> frozenset[tuple[int, ...]]:
    res: list[tuple[int, ...]] = [()]
    for ch in cube:
        if ch in ("*", "-"):
            res = [r + (0,) for r in res] + [r + (1,) for r in res]
        else:
            res = [r + (int(ch),) for r in res]
    return frozenset(res)


def _is_vertex_irredundant(cover: tuple[str, ...]) -> bool:
    full = frozenset().union(*(_cube_minterms(c) for c in cover))
    for i in range(len(cover)):
        without = frozenset().union(*(_cube_minterms(c) for j, c in enumerate(cover) if j != i))
        if without == full:
            return False
    return True


def _all_primes_of_onset(onset: frozenset[tuple[int, ...]], n: int) -> set[str]:
    cubes = [""]
    for _ in range(n):
        cubes = [s + ch for s in cubes for ch in ("0", "1", "*")]
    implicants = [(s, _cube_minterms(s)) for s in cubes if _cube_minterms(s) <= onset]
    return {
        s
        for s, vs in implicants
        if not any(vs < vs2 for _, vs2 in implicants)
    }


def q4_min_prime_beta0_witness() -> CoverNonInvarianceWitness:
    """Two minimum-cardinality (size 4) prime-implicant covers of the same
    10-vertex ON-set in {0,1}^4 with beta_0 = 1 vs beta_0 = 2.
    """
    return CoverNonInvarianceWitness(
        name="q4_min_prime_beta0",
        ambient_dim=4,
        cover_a=("00**", "0*01", "1*1*", "*0*0"),
        cover_b=("0*01", "1*1*", "*01*", "*0*0"),
        expected_betti_a=(1, 0, 0),
        expected_betti_b=(2, 0, 0),
        require_prime_only=True,
        require_minimum_cardinality=True,
    )


def q4_vertex_irred_beta1_witness() -> CoverNonInvarianceWitness:
    """Two strictly vertex-irredundant cube covers of the same 12-vertex ON-set
    in {0,1}^4 with beta_1 = 1 (4-square ring) vs beta_1 = 0 (tree).
    """
    return CoverNonInvarianceWitness(
        name="q4_vertex_irred_beta1",
        ambient_dim=4,
        cover_a=("00**", "**11", "11**", "**00"),
        cover_b=("00**", "11**", "**00", "*111", "1*11"),
        expected_betti_a=(1, 1, 0),
        expected_betti_b=(1, 0, 0),
        require_prime_only=False,
        require_minimum_cardinality=False,
    )


def q3_s6_irred_prime_beta0_witness() -> CoverNonInvarianceWitness:
    """Two vertex-irredundant prime-implicant covers of the 6-vertex cyclic core
    S_6 in {0,1}^3 with beta_0 = 3 (size 3) vs beta_0 = 2 (size 4).
    """
    return CoverNonInvarianceWitness(
        name="q3_s6_irred_prime_beta0",
        ambient_dim=3,
        cover_a=("01*", "1*0", "*01"),
        cover_b=("01*", "0*1", "10*", "1*0"),
        expected_betti_a=(3, 0),
        expected_betti_b=(2, 0),
        require_prime_only=True,
        require_minimum_cardinality=False,
    )


def verify_cover_noninvariance_witness(w: CoverNonInvarianceWitness) -> dict:
    """Verify ON-set equality, vertex-irredundancy, primality/minimality, and
    distinct real Betti numbers via sparse Hodge Laplacians.
    """
    onset_a = frozenset().union(*(_cube_minterms(c) for c in w.cover_a))
    onset_b = frozenset().union(*(_cube_minterms(c) for c in w.cover_b))
    if onset_a != onset_b:
        raise AssertionError(f"{w.name}: covers do not share the same ON-set")
    if not _is_vertex_irredundant(w.cover_a):
        raise AssertionError(f"{w.name}: cover_a is NOT vertex-irredundant")
    if not _is_vertex_irredundant(w.cover_b):
        raise AssertionError(f"{w.name}: cover_b is NOT vertex-irredundant")

    if w.require_prime_only or w.require_minimum_cardinality:
        primes = _all_primes_of_onset(onset_a, w.ambient_dim)
        if w.require_prime_only:
            if not set(w.cover_a) <= primes or not set(w.cover_b) <= primes:
                raise AssertionError(f"{w.name}: cover contains non-prime implicant")
        if w.require_minimum_cardinality:
            if len(w.cover_a) != len(w.cover_b):
                raise AssertionError(f"{w.name}: covers differ in cardinality")
            k_min = len(w.cover_a)
            prime_list = [(p, _cube_minterms(p)) for p in sorted(primes)]
            for k in range(1, k_min):
                for comb in combinations(prime_list, k):
                    if frozenset().union(*(vs for _, vs in comb)) == onset_a:
                        raise AssertionError(f"{w.name}: smaller cover of size {k} exists")

    spec_a = cubical_sparse_spectrum(embed_bool(w.cover_a, name=f"{w.name}_a"))
    spec_b = cubical_sparse_spectrum(embed_bool(w.cover_b, name=f"{w.name}_b"))
    ba = tuple(spec_a["betti_real"])
    bb = tuple(spec_b["betti_real"])
    if ba != w.expected_betti_a or bb != w.expected_betti_b:
        raise AssertionError(
            f"{w.name}: Betti mismatch got ({ba}, {bb}) expected ({w.expected_betti_a}, {w.expected_betti_b})"
        )
    if ba == bb:
        raise AssertionError(f"{w.name}: Betti numbers did not differ")

    return {
        "name": w.name,
        "onset_size": len(onset_a),
        "cover_a": list(w.cover_a),
        "cover_b": list(w.cover_b),
        "betti_a": list(ba),
        "betti_b": list(bb),
        "cells_a": spec_a["n_cells"],
        "cells_b": spec_b["n_cells"],
    }
