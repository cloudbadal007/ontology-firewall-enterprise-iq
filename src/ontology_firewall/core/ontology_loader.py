"""
Ontology loading and caching for the ontology firewall.

Loads OWL/RDF ontologies from files with optional caching and reasoning.
"""

import hashlib
import threading
from pathlib import Path

from rdflib import Graph
from rdflib.util import guess_format

from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class OntologyLoadError(Exception):
    """Raised when ontology loading fails."""

    pass


class OntologyLoader:
    """Loads and caches OWL ontologies with optional reasoning.

    Thread-safe for concurrent access. Supports .ttl, .owl, .rdf formats.
    """

    def __init__(self, cache: bool = True, enable_reasoning: bool = True) -> None:
        """Initialize the ontology loader.

        Args:
            cache: Whether to cache loaded ontologies in memory.
            enable_reasoning: Whether to apply RDFS reasoning on load.
        """
        self._cache: dict[str, tuple[Graph, str]] = {}
        self._cache_lock = threading.Lock()
        self._cache_enabled = cache
        self._enable_reasoning = enable_reasoning

    def load(self, path: str | Path, force_reload: bool = False) -> tuple[Graph, str]:
        """Load ontology from file path.

        Args:
            path: Path to ontology file (.ttl, .owl, .rdf).
            force_reload: Bypass cache and reload from disk.

        Returns:
            Tuple of (ontology Graph, version hash).

        Raises:
            OntologyLoadError: If file cannot be loaded.
        """
        path = Path(path)
        if not path.exists():
            raise OntologyLoadError(f"Ontology file not found: {path}")

        path_str = str(path.resolve())
        version_hash = self._compute_version(path)

        if not force_reload and self._cache_enabled:
            with self._cache_lock:
                if path_str in self._cache:
                    cached_graph, cached_version = self._cache[path_str]
                    if cached_version == version_hash:
                        logger.debug("ontology_loaded_from_cache", path=path_str)
                        return cached_graph, cached_version

        try:
            format_type = guess_format(str(path)) or "turtle"
            graph = Graph()
            graph.parse(path, format=format_type)
        except Exception as e:
            raise OntologyLoadError(f"Failed to parse ontology {path}: {e}") from e

        if self._enable_reasoning:
            try:
                from owlrl import DeductiveClosure, RDFS_Semantics
                DeductiveClosure(RDFS_Semantics).expand(graph)
            except ImportError:
                logger.warning("owlrl_not_available", msg="RDFS reasoning skipped")
            except Exception as e:
                logger.warning("reasoning_failed", error=str(e))

        if self._cache_enabled:
            with self._cache_lock:
                self._cache[path_str] = (graph, version_hash)

        logger.info("ontology_loaded", path=path_str, version=version_hash[:12])
        return graph, version_hash

    def _compute_version(self, path: Path) -> str:
        """Compute content hash for cache invalidation.

        Args:
            path: Path to ontology file.

        Returns:
            SHA256 hash of file content.
        """
        content = path.read_bytes()
        return hashlib.sha256(content).hexdigest()

    def clear_cache(self) -> None:
        """Clear the ontology cache."""
        with self._cache_lock:
            self._cache.clear()
        logger.debug("ontology_cache_cleared")

    def get_cached_graph(self, path: str | Path) -> Graph | None:
        """Get cached graph if available (without loading).

        Args:
            path: Path that was used for loading.

        Returns:
            Cached Graph or None.
        """
        path_str = str(Path(path).resolve())
        with self._cache_lock:
            if path_str in self._cache:
                return self._cache[path_str][0]
        return None
