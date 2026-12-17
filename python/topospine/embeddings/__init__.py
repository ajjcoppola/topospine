"""Point clouds from embeddings: synthetic clusters and a local ``.npz`` loader."""

from topospine.embeddings.clouds import (
    load_embedding_npz,
    suggest_base_scale,
    synthetic_embedding_cloud,
    try_embedding_npz,
    write_minilm_npz,
)
from topospine.embeddings.cubical_embed import (
    SkeletonizationResult,
    embed_bool,
    embed_box_cover,
    embed_rule_boxes,
    offgrid_ring_7pt_pinch,
    offgrid_ring_9pt_collar,
    sample_rule_regions_2d,
    skeletonize_point_cloud,
)

__all__ = [
    "load_embedding_npz",
    "suggest_base_scale",
    "synthetic_embedding_cloud",
    "try_embedding_npz",
    "write_minilm_npz",
    "SkeletonizationResult",
    "embed_bool",
    "embed_box_cover",
    "embed_rule_boxes",
    "offgrid_ring_7pt_pinch",
    "offgrid_ring_9pt_collar",
    "sample_rule_regions_2d",
    "skeletonize_point_cloud",
]
