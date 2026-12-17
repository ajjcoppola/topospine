"""Sparse CSC cubical boundary operators, metric-weighted Hodge Laplacians,
orthogonal discrete Hodge decomposition, conflict-graph coloring, and radial
ell-infinity horn deformation retractions.

Mathematical contract (metric-weighted cochain Hodge Laplacian):
    Given a finite cubical complex K with oriented boundary matrices
    B_k : C_k(K; R) -> C_{k-1}(K; R) satisfying B_{k-1} B_k = 0 and positive
    diagonal cell weights W_k = diag(w_c) > 0, equip C^k(K; R) with the inner
    product <u, v>_{W_k} = u^T W_k v and coboundary d_k = B_{k+1}^T.
    The adjoint of d_k : (C^k, W_k) -> (C^{k+1}, W_{k+1}) is
        d_k^* = W_k^{-1} B_{k+1} W_{k+1},
    so the W_k-self-adjoint positive semidefinite weighted Hodge Laplacian is
        L_k^{(W)} = d_k^* d_k + d_{k-1} d_{k-1}^*
                  = W_k^{-1} B_{k+1} W_{k+1} B_{k+1}^T + B_k^T W_{k-1}^{-1} B_k W_k.
    Note that the trailing W_k factor on the down-Laplacian is essential for
    W_k-self-adjointness (W_k L_k^{(W)} symmetric) and up/down orthogonality.
    Its symmetrically conjugated isospectral form is
        L~_k^{(W)} = W_k^{1/2} L_k^{(W)} W_k^{-1/2}
                   = B~_{k+1} B~_{k+1}^T + B~_k^T B~_k,
    where B~_k = W_{k-1}^{-1/2} B_k W_k^{1/2} still satisfies B~_{k-1} B~_k = 0.
    Hence ker(L_k^{(W)}) is isomorphic to H^k(K; R) and
        dim ker(L_k^{(W)}) = beta_k(K; R)
    for every positive diagonal weight family W_k > 0.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np
import scipy.sparse as sp

from topospine.core.cubical import CubicalComplex
from topospine.core.cubes import BooleanCube, GridCube
from topospine.core.laplacian import _all_cubical_faces, _cubical_sign_and_face


def cubical_sparse_boundaries(
    cx: CubicalComplex,
) -> tuple[dict[int, sp.csc_matrix], dict[int, list[BooleanCube | GridCube]]]:
    """Assemble oriented CSC sparse boundary matrices B_k for a CubicalComplex.

    Returns
    -------
    boundaries : dict[int, scipy.sparse.csc_matrix]
        ``boundaries[k]`` has shape ``(|C_{k-1}|, |C_k|)`` for ``k = 1..max_dim``.
        When the complex has 0-cells and no 1-cells, ``boundaries[1]`` has shape
        ``(|C_0|, 0)`` so 0-cell counts are preserved.
    cells_by_dim : dict[int, list[BooleanCube | GridCube]]
        Deterministic lexicographically sorted cells per dimension.
    """
    faces = _all_cubical_faces(cx)
    if not faces:
        return {}, {}
    by_dim: dict[int, list[BooleanCube | GridCube]] = {}
    for cell in faces.values():
        by_dim.setdefault(cell.dimension, []).append(cell)
    for d in by_dim:
        by_dim[d] = sorted(by_dim[d], key=str)
    index = {d: {str(c): i for i, c in enumerate(cs)} for d, cs in by_dim.items()}

    max_d = max(by_dim)
    boundaries: dict[int, sp.csc_matrix] = {}
    if max_d == 0:
        boundaries[1] = sp.csc_matrix((len(by_dim[0]), 0), dtype=float)
        return boundaries, by_dim

    for k in range(1, max_d + 1):
        rows = len(by_dim.get(k - 1, []))
        cols = len(by_dim.get(k, []))
        row_idx: list[int] = []
        col_idx: list[int] = []
        data: list[float] = []
        for j, cell in enumerate(by_dim.get(k, [])):
            for slot in range(k):
                for end in (0, 1):
                    sign, face = _cubical_sign_and_face(cell, slot, end)
                    row_idx.append(index[k - 1][str(face)])
                    col_idx.append(j)
                    data.append(float(sign))
        boundaries[k] = sp.csc_matrix((data, (row_idx, col_idx)), shape=(rows, cols), dtype=float)
    return boundaries, by_dim


def verify_sparse_d_squared_zero(
    boundaries: Mapping[int, sp.spmatrix],
    tol: float = 1e-12,
) -> bool:
    """Verify chain-complex nilpotency B_{k-1} @ B_k == 0 in sparse arithmetic."""
    for k in sorted(boundaries):
        if (k - 1) not in boundaries:
            continue
        prod = boundaries[k - 1] @ boundaries[k]
        if prod.nnz > 0 and float(np.max(np.abs(prod.data))) > tol:
            return False
    return True


def default_volume_weights(
    cells_by_dim: Mapping[int, Sequence[object]],
    base: float = 2.0,
) -> dict[int, np.ndarray]:
    """Positive diagonal cell weights w_c = base**dim(c) per dimension."""
    if base <= 0.0:
        raise ValueError("base must be strictly positive")
    return {
        d: np.full(len(cells), float(base**d), dtype=float)
        for d, cells in cells_by_dim.items()
    }


def _infer_ncells(boundaries: Mapping[int, sp.spmatrix]) -> dict[int, int]:
    ncells: dict[int, int] = {}
    for k, B in boundaries.items():
        ncells[k] = int(B.shape[1])
        ncells[k - 1] = int(B.shape[0])
    ncells.pop(-1, None)
    while ncells and ncells[max(ncells)] == 0 and max(ncells) > 0:
        ncells.pop(max(ncells))
    return ncells


def _validate_weights(
    n: int,
    w: np.ndarray | Sequence[float] | None,
) -> np.ndarray:
    if w is None:
        return np.ones(n, dtype=float)
    arr = np.asarray(w, dtype=float)
    if arr.shape != (n,):
        raise ValueError(f"weight vector length {arr.shape} != expected ({n},)")
    if n > 0 and np.any(arr <= 0.0):
        raise ValueError("Hodge Laplacian weights must be strictly positive")
    return arr


def weighted_hodge_laplacian(
    boundaries: Mapping[int, sp.spmatrix],
    k: int,
    weights: Mapping[int, np.ndarray | Sequence[float]] | None = None,
    symmetrized: bool = False,
) -> tuple[sp.csc_matrix, sp.csc_matrix, sp.csc_matrix]:
    """Build sparse CSC metric-weighted k-th Hodge Laplacian L_k = L_up + L_down.

    Parameters
    ----------
    boundaries : Mapping[int, sp.spmatrix]
        Oriented sparse boundary matrices B_d (shape ``(n_{d-1}, n_d)``).
    k : int
        Homological / cohomological degree ``k >= 0``.
    weights : Mapping[int, array-like] | None
        Optional strictly positive diagonal weight vector per degree.
        Defaults to identity weights (combinatorial Hodge Laplacian).
    symmetrized : bool
        If False (default), returns the W_k-self-adjoint cochain operator
            L_k^{(W)} = W_k^{-1} B_{k+1} W_{k+1} B_{k+1}^T + B_k^T W_{k-1}^{-1} B_k W_k.
        If True, returns the strictly symmetric PSD isospectral operator
            L~_k^{(W)} = W_k^{1/2} L_k^{(W)} W_k^{-1/2}.

    Returns
    -------
    (L_k, L_up, L_down) : tuple of scipy.sparse.csc_matrix
    """
    ncells = _infer_ncells(boundaries)
    nk = ncells.get(k, 0)
    if nk == 0:
        z = sp.csc_matrix((0, 0), dtype=float)
        return z, z, z

    wk = _validate_weights(nk, None if weights is None else weights.get(k))
    inv_wk = 1.0 / wk
    sqrt_wk = np.sqrt(wk)
    inv_sqrt_wk = 1.0 / sqrt_wk

    # Up-Laplacian: from B_{k+1} (shape (nk, n_{k+1}))
    Bkp = boundaries.get(k + 1)
    if Bkp is not None and Bkp.shape[1] > 0:
        Bkp_csc = sp.csc_matrix(Bkp, dtype=float)
        wkp = _validate_weights(Bkp_csc.shape[1], None if weights is None else weights.get(k + 1))
        if symmetrized:
            Bkp_tilde = sp.diags(inv_sqrt_wk) @ Bkp_csc @ sp.diags(np.sqrt(wkp))
            L_up = (Bkp_tilde @ Bkp_tilde.T).tocsc()
        else:
            L_up = (sp.diags(inv_wk) @ Bkp_csc @ sp.diags(wkp) @ Bkp_csc.T).tocsc()
    else:
        L_up = sp.csc_matrix((nk, nk), dtype=float)

    # Down-Laplacian: from B_k (shape (n_{k-1}, nk))
    Bk = boundaries.get(k) if k >= 1 else None
    if Bk is not None and Bk.shape[0] > 0:
        Bk_csc = sp.csc_matrix(Bk, dtype=float)
        wkm = _validate_weights(Bk_csc.shape[0], None if weights is None else weights.get(k - 1))
        if symmetrized:
            Bk_tilde = sp.diags(1.0 / np.sqrt(wkm)) @ Bk_csc @ sp.diags(sqrt_wk)
            L_down = (Bk_tilde.T @ Bk_tilde).tocsc()
        else:
            L_down = (Bk_csc.T @ sp.diags(1.0 / wkm) @ Bk_csc @ sp.diags(wk)).tocsc()
    else:
        L_down = sp.csc_matrix((nk, nk), dtype=float)

    return (L_up + L_down).tocsc(), L_up, L_down


def sparse_hodge_betti_and_gap(
    boundaries: Mapping[int, sp.spmatrix],
    weights: Mapping[int, np.ndarray | Sequence[float]] | None = None,
    tol: float = 1e-8,
    max_dense_dim: int = 512,
) -> tuple[list[int], list[float | None]]:
    """Compute real Betti numbers beta_k = dim ker(L_k^{(W)}) and spectral gaps."""
    ncells = _infer_ncells(boundaries)
    if not ncells:
        return [], []
    betti: list[int] = []
    gaps: list[float | None] = []
    max_k = max(ncells)
    for k in range(max_k + 1):
        nk = ncells.get(k, 0)
        if nk == 0:
            betti.append(0)
            gaps.append(None)
            continue
        L_sym, _, _ = weighted_hodge_laplacian(boundaries, k, weights=weights, symmetrized=True)
        if nk <= max_dense_dim:
            arr = L_sym.toarray()
            ev = np.linalg.eigvalsh(0.5 * (arr + arr.T))
            nullity = int(np.sum(np.abs(ev) <= tol))
            pos = ev[ev > tol]
            betti.append(nullity)
            gaps.append(float(pos.min()) if len(pos) else None)
        else:
            # Rank-based exact nullity via boundary QR/SVD on sparse-to-dense or eigsh
            # For large n_k, compute smallest eigenvalues via shift-invert eigsh
            import scipy.sparse.linalg as spla

            k_eigs = min(nk - 1, max(12, min(64, nk // 4)))
            try:
                ev = spla.eigsh(L_sym, k=k_eigs, sigma=-1e-6, which="LM", return_eigenvectors=False)
                ev = np.sort(np.real(ev))
                nullity = int(np.sum(np.abs(ev) <= tol))
                pos = ev[ev > tol]
                betti.append(nullity)
                gaps.append(float(pos.min()) if len(pos) else None)
            except Exception:
                arr = L_sym.toarray()
                ev = np.linalg.eigvalsh(0.5 * (arr + arr.T))
                nullity = int(np.sum(np.abs(ev) <= tol))
                pos = ev[ev > tol]
                betti.append(nullity)
                gaps.append(float(pos.min()) if len(pos) else None)
    return betti, gaps


def cubical_sparse_spectrum(
    cx: CubicalComplex,
    weights: Mapping[int, np.ndarray | Sequence[float]] | None = None,
    use_volume_weights: bool = False,
    tol: float = 1e-8,
) -> dict:
    """Compute Betti numbers, spectral gaps, cell counts, and CSC nnz on a CubicalComplex."""
    boundaries, by_dim = cubical_sparse_boundaries(cx)
    if weights is None and use_volume_weights:
        weights = default_volume_weights(by_dim)
    betti, gaps = sparse_hodge_betti_and_gap(boundaries, weights=weights, tol=tol)
    return {
        "betti_real": betti,
        "spectral_gaps": gaps,
        "n_cells": sum(len(v) for v in by_dim.values()),
        "cells_by_dim": {d: len(v) for d, v in by_dim.items()},
        "boundary_nnz": {k: int(B.nnz) for k, B in boundaries.items()},
        "d_squared_zero": verify_sparse_d_squared_zero(boundaries),
    }


@dataclass(frozen=True)
class HodgeDecomposition:
    """W_k-orthogonal decomposition f = grad + curl + harmonic of a k-cochain."""

    gradient: np.ndarray
    curl: np.ndarray
    harmonic: np.ndarray
    residual_norm: float
    orthogonality_error: float


def hodge_decompose(
    boundaries: Mapping[int, sp.spmatrix],
    k: int,
    signal: np.ndarray | Sequence[float],
    weights: Mapping[int, np.ndarray | Sequence[float]] | None = None,
    rcond: float = 1e-10,
) -> HodgeDecomposition:
    """Decompose a k-cochain f into W_k-orthogonal gradient, curl, and harmonic parts.

    Working in the symmetrically rescaled coordinates f~ = W_k^{1/2} f:
      - gradient subspace = im(B~_k^T) = im(W_k^{1/2} B_k^T W_{k-1}^{-1/2})
      - curl subspace     = im(B~_{k+1}) = im(W_k^{-1/2} B_{k+1} W_{k+1}^{1/2})
      - harmonic subspace = ker(L~_k^{(W)}) = (grad + curl)^perp
    Transforming back by W_k^{-1/2} gives f = f_grad + f_curl + f_harm with
        <f_grad, f_curl>_{W_k} = <f_grad, f_harm>_{W_k} = <f_curl, f_harm>_{W_k} = 0.
    """
    f = np.asarray(signal, dtype=float)
    ncells = _infer_ncells(boundaries)
    nk = ncells.get(k, len(f))
    if f.shape != (nk,):
        raise ValueError(f"signal shape {f.shape} != expected ({nk},)")
    if nk == 0:
        z = np.zeros(0, dtype=float)
        return HodgeDecomposition(z, z, z, 0.0, 0.0)

    wk = _validate_weights(nk, None if weights is None else weights.get(k))
    sqrt_wk = np.sqrt(wk)
    inv_sqrt_wk = 1.0 / sqrt_wk
    f_tilde = sqrt_wk * f

    # Gradient projection onto im(B~_k^T)
    Bk = boundaries.get(k) if k >= 1 else None
    if Bk is not None and Bk.shape[0] > 0:
        wkm = _validate_weights(Bk.shape[0], None if weights is None else weights.get(k - 1))
        A_grad = (sp.diags(sqrt_wk) @ sp.csc_matrix(Bk, dtype=float).T @ sp.diags(1.0 / np.sqrt(wkm))).toarray()
        alpha, *_ = np.linalg.lstsq(A_grad, f_tilde, rcond=rcond)
        grad_tilde = A_grad @ alpha
    else:
        grad_tilde = np.zeros(nk, dtype=float)

    # Curl projection onto im(B~_{k+1})
    Bkp = boundaries.get(k + 1)
    if Bkp is not None and Bkp.shape[1] > 0:
        wkp = _validate_weights(Bkp.shape[1], None if weights is None else weights.get(k + 1))
        A_curl = (sp.diags(inv_sqrt_wk) @ sp.csc_matrix(Bkp, dtype=float) @ sp.diags(np.sqrt(wkp))).toarray()
        beta, *_ = np.linalg.lstsq(A_curl, f_tilde, rcond=rcond)
        curl_tilde = A_curl @ beta
    else:
        curl_tilde = np.zeros(nk, dtype=float)

    harm_tilde = f_tilde - grad_tilde - curl_tilde

    f_grad = inv_sqrt_wk * grad_tilde
    f_curl = inv_sqrt_wk * curl_tilde
    f_harm = inv_sqrt_wk * harm_tilde

    res = float(np.linalg.norm(f - (f_grad + f_curl + f_harm)))
    orth = float(
        max(
            abs(float(f_grad @ (wk * f_curl))),
            abs(float(f_grad @ (wk * f_harm))),
            abs(float(f_curl @ (wk * f_harm))),
        )
    )
    return HodgeDecomposition(
        gradient=f_grad,
        curl=f_curl,
        harmonic=f_harm,
        residual_norm=res,
        orthogonality_error=orth,
    )


def _cell_vertices(cell: BooleanCube | GridCube) -> frozenset[tuple[int, ...]]:
    if isinstance(cell, BooleanCube):
        verts: list[tuple[int, ...]] = [()]
        for b in cell.bits:
            if b is None:
                verts = [v + (0,) for v in verts] + [v + (1,) for v in verts]
            else:
                verts = [v + (int(b),) for v in verts]
        return frozenset(verts)
    verts = [()]
    for c in cell.coords:
        if isinstance(c, tuple):
            lo, hi = c
            verts = [v + (int(lo),) for v in verts] + [v + (int(hi),) for v in verts]
        else:
            verts = [v + (int(c),) for v in verts]
    return frozenset(verts)


def conflict_graph_coloring(
    cells: Sequence[BooleanCube | GridCube],
    mode: str = "shared_face",
) -> tuple[list[int], dict[int, list[int]]]:
    """Greedy degree-ordered coloring of the cell conflict graph.

    Two distinct cells conflict if:
      - ``mode == "shared_face"``: they share at least one codimension-1 face
        (or vertex for 0-cells);
      - ``mode == "shared_vertex"``: they share at least one vertex.

    Returns
    -------
    colors : list[int]
        Non-negative color index for each cell.
    batches : dict[int, list[int]]
        Conflict-free parallel batches ``color -> [cell_indices]``.
    """
    n = len(cells)
    if n == 0:
        return [], {}
    if mode not in ("shared_face", "shared_vertex"):
        raise ValueError(f"unknown conflict mode: {mode!r}")

    owner_map: dict[object, list[int]] = defaultdict(list)
    for idx, cell in enumerate(cells):
        if mode == "shared_face":
            keys = [str(f) for f in cell.faces()] if cell.dimension > 0 else [str(cell)]
        else:
            keys = list(_cell_vertices(cell))
        for k in keys:
            owner_map[k].append(idx)

    adj: list[set[int]] = [set() for _ in range(n)]
    for idxs in owner_map.values():
        if len(idxs) <= 1:
            continue
        for i in idxs:
            for j in idxs:
                if i != j:
                    adj[i].add(j)

    # Welsh-Powell degree-descending greedy coloring
    order = sorted(range(n), key=lambda i: (-len(adj[i]), i))
    colors = [-1] * n
    for u in order:
        used = {colors[v] for v in adj[u] if colors[v] != -1}
        c = 0
        while c in used:
            c += 1
        colors[u] = c

    batches: dict[int, list[int]] = defaultdict(list)
    for idx, c in enumerate(colors):
        batches[c].append(idx)
    return colors, dict(sorted(batches.items()))


def color_batched_matvec(
    matrix: sp.spmatrix,
    x: np.ndarray,
    batches: Mapping[int, Sequence[int]],
) -> np.ndarray:
    """Evaluate ``matrix @ x`` accumulated across conflict-free color batches.

    Each color batch computes ``A[:, batch] @ x[batch]`` independently,
    modeling conflict-free parallel accumulation on a colored cell array.
    """
    A_csc = sp.csc_matrix(matrix, dtype=float)
    x_arr = np.asarray(x, dtype=float)
    out = np.zeros(A_csc.shape[0], dtype=float)
    for _color, cols in sorted(batches.items()):
        if not cols:
            continue
        idx = np.asarray(cols, dtype=int)
        out += A_csc[:, idx] @ x_arr[idx]
    return out


def radial_horn_retraction(x: np.ndarray | Sequence[float], t: float) -> np.ndarray:
    """Explicit radial ell-infinity strong deformation retraction of [0,1]^m
    onto the horn Lambda_0 = d[0,1]^m \\ ({0} x (0,1)^{m-1}).

    From focal point p = (-1/2, 1/2, ..., 1/2), every ray p + s(x - p) for
    x in [0,1]^m hits Lambda_0 at a unique continuous scaling factor
        s(x) = min( 3 / (2 x_0 + 1),  min_{j >= 1} 1 / |2 x_j - 1| ) >= 1,
    with s(x) = 1 iff x in Lambda_0. The straight-line homotopy
        H(x, t) = (1 - t) x + t (p + s(x) (x - p))
    satisfies H(x, 0) = x, H(x, 1) in Lambda_0, and H(x, t) = x for all x in Lambda_0.
    """
    pt = np.asarray(x, dtype=float)
    if pt.ndim != 1 or pt.size == 0:
        raise ValueError("x must be a non-empty 1D point in [0, 1]^m")
    if not (0.0 <= t <= 1.0):
        raise ValueError("t must lie in [0, 1]")
    if np.any(pt < -1e-12) or np.any(pt > 1.0 + 1e-12):
        raise ValueError("x must lie in [0, 1]^m")

    m = pt.size
    p = np.full(m, 0.5, dtype=float)
    p[0] = -0.5

    s_vals = [1.5 / (pt[0] + 0.5)]
    for j in range(1, m):
        d = abs(pt[j] - 0.5)
        if d > 0.0:
            s_vals.append(0.5 / d)
    s = min(s_vals)
    r_x = p + s * (pt - p)
    return (1.0 - t) * pt + t * r_x
