"""
Dynamic constraint loading and management for the ontology firewall.

Allows runtime registration of SHACL shapes without restarting.
"""

import threading
from pathlib import Path

from rdflib import Graph

from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class ConstraintRegistry:
    """Registry for dynamically loaded SHACL constraints.

    Thread-safe. Supports adding shapes at runtime for business rule updates.
    """

    def __init__(self) -> None:
        """Initialize the constraint registry."""
        self._shapes: list[Graph] = []
        self._lock = threading.Lock()

    def register(self, shape_graph: Graph | str | Path) -> None:
        """Register additional SHACL constraints at runtime.

        Args:
            shape_graph: SHACL shapes as Graph or path to .ttl file.
        """
        if isinstance(shape_graph, (str, Path)):
            path = Path(shape_graph)
            g = Graph()
            g.parse(path, format="turtle")
            shape_graph = g

        with self._lock:
            self._shapes.append(shape_graph)
        logger.info("constraint_registered", total_shapes=len(self._shapes))

    def get_all_shapes(self) -> Graph:
        """Get a merged graph of all registered shapes.

        Returns:
            Single Graph containing all registered SHACL shapes.
        """
        with self._lock:
            if not self._shapes:
                return Graph()

            merged = Graph()
            for g in self._shapes:
                merged += g
            return merged

    def clear(self) -> None:
        """Clear all dynamically registered constraints."""
        with self._lock:
            self._shapes.clear()
        logger.info("constraints_cleared")

    def count(self) -> int:
        """Return number of registered shape graphs."""
        with self._lock:
            return len(self._shapes)
