#!/usr/bin/env python3
"""Tutorial 10: Sparse Weighted Hodge Laplacians, Off-Grid Embeddings, and
Machine-Checked Cover Non-Invariance.
"""

from __future__ import annotations

import numpy as np

from topospine.core.sparse_hodge import (
    color_batched_matvec,
    conflict_graph_coloring,
    cubical_sparse_boundaries,
    cubical_sparse_spectrum,
    default_volume_weights,
    hodge_decompose,
    radial_horn_retraction,
    weighted_hodge_laplacian,
)
from topospine.embeddings.cubical_embed import (
    embed_box_cover,
    embed_rule_boxes,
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


def main() -> None:
    print("=== 1. Cover Non-Invariance Witnesses (Lean 4 Machine-Checked) ===")
    for fn in (
        q4_min_prime_beta0_witness,
        q4_vertex_irred_beta1_witness,
        q3_s6_irred_prime_beta0_witness,
    ):
        r = verify_cover_noninvariance_witness(fn())
        print(
            f"  {r['name']}: |ON|={r['onset_size']} | "
            f"cover_a ({len(r['cover_a'])} cubes) beta={r['betti_a']} vs "
            f"cover_b ({len(r['cover_b'])} cubes) beta={r['betti_b']}"
        )

    print("\n=== 2. Off-Grid Point Cloud Skeletonization (Phi_box -> Collapse -> Sparse Hodge) ===")
    res = skeletonize_point_cloud(offgrid_ring_9pt_collar(), h=1.0, use_volume_weights=True)
    print(
        f"  9-pt collar + whisker: {res.initial_cells} cells -> {res.reduced_cells} cells "
        f"({res.collapse_steps} collapses), beta {res.initial_betti} -> {res.reduced_betti}, "
        f"preserved={res.betti_preserved}"
    )

    print("\n=== 3. Rule-Region Cubical Embedding (Phi_rule) ===")
    cx_rules, bps = embed_rule_boxes(sample_rule_regions_2d())
    spec = cubical_sparse_spectrum(cx_rules, use_volume_weights=True)
    print(
        f"  4 overlapping 2D rule boxes: breakpoints={bps}, "
        f"cells={spec['n_cells']}, d^2=0:{spec['d_squared_zero']}, beta={spec['betti_real']}"
    )

    print("\n=== 4. Metric-Weighted Hodge Decomposition (Gradient / Curl / Harmonic) ===")
    cx = embed_box_cover(offgrid_ring_9pt_collar(), h=1.0)
    boundaries, by_dim = cubical_sparse_boundaries(cx)
    weights = default_volume_weights(by_dim, base=2.0)
    L1, _, _ = weighted_hodge_laplacian(boundaries, k=1, weights=weights, symmetrized=False)
    W1 = np.diag(weights[1])
    sa_err = float(np.max(np.abs((W1 @ L1.toarray()) - (W1 @ L1.toarray()).T)))

    rng = np.random.default_rng(42)
    flow = rng.normal(size=len(by_dim[1]))
    dec = hodge_decompose(boundaries, k=1, signal=flow, weights=weights)
    print(
        f"  W1-self-adjointness error: {sa_err:.2e} | "
        f"||grad||={np.linalg.norm(dec.gradient):.3f}, "
        f"||curl||={np.linalg.norm(dec.curl):.3f}, "
        f"||harm||={np.linalg.norm(dec.harmonic):.3f}, "
        f"orth_err={dec.orthogonality_error:.2e}"
    )

    print("\n=== 5. Conflict-Graph Coloring & Color-Batched Sparse Matvec ===")
    _colors, batches = conflict_graph_coloring(by_dim[1], mode="shared_face")
    y_ref = boundaries[1] @ flow
    y_col = color_batched_matvec(boundaries[1], flow, batches)
    print(
        f"  1-cells={len(by_dim[1])}, conflict-free colors={len(batches)}, "
        f"batched matvec err={float(np.max(np.abs(y_ref - y_col))):.2e}"
    )

    print("\n=== 6. Radial ell-infinity Horn Deformation Retraction ===")
    x0 = np.array([0.2, 0.4, 0.7])
    x1 = radial_horn_retraction(x0, 1.0)
    print(f"  H({x0.tolist()}, 1.0) = {np.round(x1, 4).tolist()} (on horn Lambda_0)")


if __name__ == "__main__":
    main()
