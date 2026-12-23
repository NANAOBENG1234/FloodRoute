"""Local static road-graph model and loader."""

from floodroute.graph.loader import (
    GraphLoadResult,
    GraphSummary,
    GraphValidationError,
    build_graph_from_data,
    load_graph,
)
from floodroute.graph.model import (
    Edge,
    Graph,
    Node,
    canonical_segment_id,
    haversine_m,
    weak_components,
)

__all__ = [
    "Edge",
    "Graph",
    "GraphLoadResult",
    "GraphSummary",
    "GraphValidationError",
    "Node",
    "build_graph_from_data",
    "canonical_segment_id",
    "haversine_m",
    "load_graph",
    "weak_components",
]
