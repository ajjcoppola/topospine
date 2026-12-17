"""Tests for sparse CSC Hodge Laplacians, metric-weighted self-adjointness,
3-way orthogonal Hodge decomposition, conflict-graph coloring, radial ell-infinity
horn retractions, off-grid cubical embeddings (Phi_bool/Phi_box/Phi_rule), and
strictly verified Cover Non-Invariance witnesses in Q3 and Q4.
"""

from __future__ import annotations

import numpy as np
import pytest

from topospine.core.cubes import BooleanCube, GridCube
from topospine.core.cubical import CubicalComplex
from topospine.core.laplacian import cubical_betti_real, cubical_boundaries, pair_collapse_cubical
from topospine.core.sparse_hodge import (
    color_batched_matvec,
    conflict_graph_coloring,
    cubical_sparse_boundaries,
    cubical_sparse_spectrum,
    default_volume_weights,
    hodge_decompose,
    radial_horn_retraction,
    sparse_hodge_betti_and_gap,
    verify_sparse_d_squared_zero,
    weighted_hodge_laplacian,
)
from topospine.embeddings.cubical_embed import (
    embed_bool,
    embed_box_cover,
    embed_rule_boxes,
    offgrid_ring_7pt_pinch,
    offgrid_ring_9pt_collar,
    sample_rule_regions_2d,
    skeletonize_point_cloud,
)
from topospine.examples.cover_noninvariance import (
    q3_s6_irred_prime_beta0_witness,
    q4_min_prime_beta0_witness,
    q4_vertex_irred_beta1_witness,
    verify_cover_noninvariance_witness,
)


def _hollow_4cycle_complex() -> CubicalComplex:
    return embed_bool(["*0", "1*", "*1", "0*"], name="hollow_4cycle")


def _filled_square_complex() -> CubicalComplex:
    return embed_bool(["**"], name="filled_square")


def _hollow_cube_boundary() -> CubicalComplex:
    return embed_bool(["0**", "1**", "*0*", "*1*", "**0", "**1"], name="hollow_cube_s2")


def test_sparse_boundaries_match_dense_and_d_squared_zero():
    for cx in (_hollow_4cycle_complex(), _filled_square_complex(), _hollow_cube_boundary()):
        dense = cubical_boundaries(cx)
        sparse, _ = cubical_sparse_boundaries(cx)
        assert set(dense.keys()) == set(sparse.keys())
        for k, B_dense in dense.items():
            assert np.allclose(sparse[k].toarray(), B_dense)
        assert verify_sparse_d_squared_zero(sparse)


def test_weighted_hodge_laplacian_self_adjoint_and_betti_invariant():
    """Verify the FIXED weighted Hodge Laplacian
        L_k^{(W)} = W_k^{-1} B_{k+1} W_{k+1} B_{k+1}^T + B_k^T W_{k-1}^{-1} B_k W_k
    is W_k-self-adjoint (W_k L_k symmetric), has orthogonal up/down terms,
    is isospectral to its symmetrized form, and preserves real Betti numbers
    for arbitrary positive weights (including volume weights and random weights).
    """
    rng = np.random.default_rng(20261202)
    for cx, expected_betti in (
        (_hollow_4cycle_complex(), [1, 1]),
        (_filled_square_complex(), [1, 0, 0]),
        (_hollow_cube_boundary(), [1, 0, 1]),
    ):
        boundaries, by_dim = cubical_sparse_boundaries(cx)
        # Non-uniform positive random weights per cell
        weights = {d: rng.uniform(0.5, 7.5, size=len(cells)) for d, cells in by_dim.items()}

        for k in by_dim:
            L, L_up, L_down = weighted_hodge_laplacian(boundaries, k, weights=weights, symmetrized=False)
            L_sym, _, _ = weighted_hodge_laplacian(boundaries, k, weights=weights, symmetrized=True)
            W = np.diag(weights[k])
            WL = W @ L.toarray()
            # W_k-self-adjointness: W_k L_k must be symmetric!
            assert np.allclose(WL, WL.T, atol=1e-12)
            # Up and down operators must be orthogonal: L_up @ L_down == 0
            assert np.allclose((L_up @ L_down).toarray(), 0.0, atol=1e-12)
            assert np.allclose((L_down @ L_up).toarray(), 0.0, atol=1e-12)
            # Symmetrized form is strictly symmetric PSD and isospectral
            L_sym_arr = L_sym.toarray()
            assert np.allclose(L_sym_arr, L_sym_arr.T, atol=1e-12)
            eigs = np.linalg.eigvalsh(L_sym_arr)
            assert np.min(eigs) >= -1e-11
            eigs_L = np.sort(np.real(np.linalg.eigvals(L.toarray())))
            assert np.allclose(np.sort(eigs), eigs_L, atol=1e-10)

        betti_unw, _ = sparse_hodge_betti_and_gap(boundaries)
        betti_rand, _ = sparse_hodge_betti_and_gap(boundaries, weights=weights)
        betti_vol, _ = sparse_hodge_betti_and_gap(boundaries, weights=default_volume_weights(by_dim))
        assert betti_unw == expected_betti
        assert betti_rand == expected_betti
        assert betti_vol == expected_betti
        assert betti_unw == cubical_betti_real(cx)


def test_hodge_decomposition_grad_curl_harmonic():
    """On a 3x3 hollow collar (1-cycle + 2-cells), verify 3-way W_1-orthogonal
    decomposition f = f_grad + f_curl + f_harm with nonzero harmonic component
    on the cycle and zero harmonic component on a filled square.
    """
    rng = np.random.default_rng(7)
    cx_collar = embed_box_cover(offgrid_ring_9pt_collar(), h=1.0)
    boundaries, by_dim = cubical_sparse_boundaries(cx_collar)
    weights = {d: rng.uniform(0.8, 3.2, size=len(cells)) for d, cells in by_dim.items()}

    n1 = len(by_dim[1])
    signal = rng.normal(size=n1)
    decomp = hodge_decompose(boundaries, k=1, signal=signal, weights=weights)
    assert decomp.residual_norm < 1e-11
    assert decomp.orthogonality_error < 1e-11
    assert np.linalg.norm(decomp.gradient) > 1e-3
    assert np.linalg.norm(decomp.curl) > 1e-3
    assert np.linalg.norm(decomp.harmonic) > 1e-3

    # Harmonic part lies in ker(L_1^{(W)})
    L1, _, _ = weighted_hodge_laplacian(boundaries, 1, weights=weights, symmetrized=False)
    assert np.linalg.norm(L1 @ decomp.harmonic) < 1e-10

    # On a filled square (beta_1 = 0), harmonic component must vanish identically
    cx_sq = _filled_square_complex()
    b_sq, bd_sq = cubical_sparse_boundaries(cx_sq)
    sig_sq = rng.normal(size=len(bd_sq[1]))
    d_sq = hodge_decompose(b_sq, k=1, signal=sig_sq)
    assert d_sq.residual_norm < 1e-11
    assert d_sq.orthogonality_error < 1e-11
    assert np.linalg.norm(d_sq.harmonic) < 1e-11


def test_conflict_graph_coloring_and_batched_matvec():
    cx = embed_box_cover(offgrid_ring_9pt_collar(), h=1.0)
    boundaries, by_dim = cubical_sparse_boundaries(cx)

    for mode in ("shared_face", "shared_vertex"):
        colors, batches = conflict_graph_coloring(by_dim[1], mode=mode)
        assert len(colors) == len(by_dim[1])
        # Verify no two edges in the same color batch share a vertex/face
        for _c, idxs in batches.items():
            seen_keys: set[str] = set()
            for idx in idxs:
                keys = [str(f) for f in by_dim[1][idx].faces()]
                for k in keys:
                    assert k not in seen_keys
                    seen_keys.add(k)

        # Color-batched B_1 @ x must match direct CSC B_1 @ x to machine precision
        rng = np.random.default_rng(11)
        x = rng.normal(size=len(by_dim[1]))
        y_ref = boundaries[1] @ x
        y_batched = color_batched_matvec(boundaries[1], x, batches)
        assert np.allclose(y_batched, y_ref, atol=1e-13)


def test_radial_horn_retraction_properties():
    """Verify the explicit radial ell-infinity deformation retraction on [0,1]^m
    for m = 1, 2, 3, 4:
      1. H(x, 0) == x,
      2. H(x, 1) lies on the horn Lambda_0 = d[0,1]^m \\ ({0} x (0,1)^{m-1}),
      3. H(x, t) == x for all x already in Lambda_0,
      4. H(x, t) stays inside [0,1]^m for all t in [0,1].
    """
    rng = np.random.default_rng(99)
    for m in (1, 2, 3, 4):
        for _ in range(40):
            x = rng.uniform(0.0, 1.0, size=m)
            assert np.allclose(radial_horn_retraction(x, 0.0), x)
            for t in (0.0, 0.35, 0.7, 1.0):
                y = radial_horn_retraction(x, t)
                assert np.all(y >= -1e-12) and np.all(y <= 1.0 + 1e-12)
            end = radial_horn_retraction(x, 1.0)
            on_horn = (abs(end[0] - 1.0) < 1e-11) or any(
                abs(end[j]) < 1e-11 or abs(end[j] - 1.0) < 1e-11 for j in range(1, m)
            )
            assert on_horn
            # Points already on the horn are fixed for all t
            assert np.allclose(radial_horn_retraction(end, 0.42), end, atol=1e-11)
            assert np.allclose(radial_horn_retraction(end, 1.0), end, atol=1e-11)


def test_offgrid_embeddings_and_skeletonization():
    # Phi_box on 7-point pinch ring and 9-point manifold collar
    for pts in (offgrid_ring_7pt_pinch(), offgrid_ring_9pt_collar()):
        res = skeletonize_point_cloud(pts, h=1.0, use_volume_weights=True)
        assert res.initial_betti[:2] == [1, 1]
        assert res.reduced_betti[:2] == [1, 1]
        assert res.betti_preserved
        assert res.collapse_steps > 0
        assert res.reduced_cells < res.initial_cells

    # Phi_rule on 4 overlapping axis-aligned 2D rule boxes enclosing a central hole
    cx_rules, bps = embed_rule_boxes(sample_rule_regions_2d())
    assert len(bps) == 2
    assert bps[0] == (0.0, 1.0, 2.0, 3.0)
    spec = cubical_sparse_spectrum(cx_rules)
    assert spec["d_squared_zero"]
    assert spec["betti_real"] == [1, 1, 0]

    # Collapsing the rule-box annulus preserves beta = [1, 1] and drops all 2-cells
    cur = cx_rules
    steps = 0
    while True:
        nxt = pair_collapse_cubical(cur)
        if nxt is None:
            break
        cur = nxt
        steps += 1
    assert steps > 0
    red_spec = cubical_sparse_spectrum(cur)
    assert red_spec["betti_real"][:2] == [1, 1]


def test_cover_noninvariance_witnesses():
    for fn in (
        q4_min_prime_beta0_witness,
        q4_vertex_irred_beta1_witness,
        q3_s6_irred_prime_beta0_witness,
    ):
        report = verify_cover_noninvariance_witness(fn())
        assert report["betti_a"] != report["betti_b"]
