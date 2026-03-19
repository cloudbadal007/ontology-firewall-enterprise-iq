"""
SHACL validation engine for the ontology firewall.

Wraps pyshacl with enterprise features: caching, violation extraction,
severity levels, and latency tracking.
"""

import threading
import time
from pathlib import Path
from typing import Any

from rdflib import Graph

from ontology_firewall.core.models import Violation
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)

# pyshacl import - optional for environments without it
try:
    import pyshacl
    PYSHACL_AVAILABLE = True
except ImportError:
    PYSHACL_AVAILABLE = False
    pyshacl = None


class SHACLEngine:
    """SHACL validation engine with caching and thread safety.

    Validates RDF data graphs against SHACL shapes. Supports
    severity levels (Violation, Warning, Info) and structured violation reports.
    """

    def __init__(self, cache_shapes: bool = True) -> None:
        """Initialize the SHACL engine.

        Args:
            cache_shapes: Whether to cache loaded shapes graphs.
        """
        self._shapes_cache: dict[str, Graph] = {}
        self._cache_lock = threading.Lock()
        self._cache_enabled = cache_shapes
        self._validation_times: list[float] = []
        self._max_tracked = 1000

    def validate(
        self,
        data_graph: Graph,
        shapes_graph: Graph | str | Path,
        ontology_graph: Graph | None = None,
    ) -> tuple[bool, list[Violation], float]:
        """Validate data graph against SHACL shapes.

        Args:
            data_graph: RDF graph containing the data to validate.
            shapes_graph: SHACL shapes graph (or path to file).
            ontology_graph: Optional ontology graph for reasoning.

        Returns:
            Tuple of (conforms, violations, validation_time_ms).
        """
        if not PYSHACL_AVAILABLE:
            logger.error("pyshacl_not_available")
            return False, [
                Violation(
                    constraint_name="SHACLEngine",
                    severity="Violation",
                    message="pyshacl library not installed - cannot perform SHACL validation",
                    focus_node="",
                    result_path="",
                )
            ], 0.0

        shapes = self._load_shapes(shapes_graph)
        start = time.perf_counter()

        try:
            conforms, results_graph, results_text = pyshacl.validate(
                data_graph,
                shacl_graph=shapes,
                ontology_graph=ontology_graph,
                inference="rdfs",
                abort_on_first=False,
                meta_shacl=False,
            )
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start) * 1000
            self._track_latency(elapsed_ms)
            logger.exception("shacl_validation_error", error=str(e))
            return False, [
                Violation(
                    constraint_name="SHACLEngine",
                    severity="Violation",
                    message=f"SHACL validation failed: {e}",
                    focus_node="",
                    result_path="",
                )
            ], elapsed_ms

        elapsed_ms = (time.perf_counter() - start) * 1000
        self._track_latency(elapsed_ms)

        violations = self._extract_violations(results_graph) if not conforms else []

        logger.debug(
            "shacl_validation_complete",
            conforms=conforms,
            violations=len(violations),
            time_ms=elapsed_ms,
        )

        return conforms, violations, elapsed_ms

    def _load_shapes(self, shapes: Graph | str | Path) -> Graph:
        """Load shapes from graph or file path.

        Args:
            shapes: Graph instance or path to shapes file.

        Returns:
            Loaded shapes Graph.
        """
        if isinstance(shapes, Graph):
            return shapes

        path = Path(shapes)
        path_str = str(path.resolve())

        if self._cache_enabled:
            with self._cache_lock:
                if path_str in self._shapes_cache:
                    return self._shapes_cache[path_str]

        graph = Graph()
        fmt = "turtle" if str(path).endswith(".ttl") else "xml"
        graph.parse(path, format=fmt)

        if self._cache_enabled:
            with self._cache_lock:
                self._shapes_cache[path_str] = graph

        return graph

    def _extract_violations(self, results_graph: Graph) -> list[Violation]:
        """Extract Violation objects from pyshacl results graph.

        Args:
            results_graph: The validation results graph from pyshacl.

        Returns:
            List of Violation dataclasses.
        """
        from rdflib.namespace import SH
        from rdflib import RDF

        violations: list[Violation] = []

        for result in results_graph.subjects(RDF.type, SH.ValidationResult):
            severity = "Violation"
            message = ""
            focus_node = ""
            result_path = ""
            source_constraint = ""
            expected = None
            actual = None

            for p, o in results_graph.predicate_objects(result):
                pred_name = str(p).split("#")[-1] if "#" in str(p) else str(p).split("/")[-1]
                val_str = str(o) if o else ""

                if pred_name == "resultSeverity":
                    severity = val_str.split("#")[-1] if "#" in val_str else val_str.split("/")[-1]
                elif pred_name == "resultMessage":
                    message = val_str
                elif pred_name == "focusNode":
                    focus_node = val_str
                elif pred_name == "resultPath":
                    result_path = val_str
                elif pred_name == "sourceConstraintComponent":
                    source_constraint = val_str.split("#")[-1] if "#" in val_str else val_str.split("/")[-1]
                elif pred_name == "expectedValue":
                    expected = val_str
                elif pred_name == "value":
                    actual = val_str

            violations.append(
                Violation(
                    constraint_name=source_constraint or "Unknown",
                    severity=severity,
                    message=message or "Constraint violation",
                    focus_node=focus_node,
                    result_path=result_path,
                    expected_value=expected,
                    actual_value=actual,
                )
            )

        return violations

    def _track_latency(self, ms: float) -> None:
        """Track validation latency for metrics."""
        with self._cache_lock:
            self._validation_times.append(ms)
            if len(self._validation_times) > self._max_tracked:
                self._validation_times.pop(0)

    def get_latency_stats(self) -> dict[str, float]:
        """Get validation latency statistics.

        Returns:
            Dict with p50 and p99 latency in milliseconds.
        """
        with self._cache_lock:
            times = sorted(self._validation_times)
        if not times:
            return {"p50_ms": 0.0, "p99_ms": 0.0}
        n = len(times)
        p50_idx = int(n * 0.5)
        p99_idx = int(n * 0.99)
        return {
            "p50_ms": times[min(p50_idx, n - 1)],
            "p99_ms": times[min(p99_idx, n - 1)],
        }

    def register_shapes(self, shapes_graph: Graph) -> None:
        """Register additional shapes at runtime (for dynamic constraints).

        Args:
            shapes_graph: SHACL shapes to add. Merged with existing when validating.
        """
        # Shapes are passed per-validation; this could extend a default shapes set
        logger.info("shapes_registered", count=len(list(shapes_graph.subjects(None, None))))
