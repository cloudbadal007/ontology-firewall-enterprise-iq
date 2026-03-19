"""
SHACL validation engine wrapper for the ontology firewall.

Orchestrates action conversion, SHACL validation, and result formatting.
"""

from rdflib import Graph

from ontology_firewall.core.action_converter import ActionConverter
from ontology_firewall.core.models import AgentAction, ValidationResult, Violation
from ontology_firewall.constraints.shacl_engine import SHACLEngine
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class ValidationError(Exception):
    """Raised when validation fails fatally (e.g., missing ontology)."""

    pass


class Validator:
    """Validates agent actions against OWL ontology and SHACL shapes.

    Converts actions to RDF, runs SHACL validation, and produces
    structured ValidationResult objects.
    """

    def __init__(
        self,
        ontology_graph: Graph,
        shapes_graph: Graph | None = None,
        shapes_path: str | None = None,
        ontology_version: str = "",
        enable_shacl: bool = True,
    ) -> None:
        """Initialize the validator.

        Args:
            ontology_graph: Loaded ontology graph.
            shapes_graph: Optional pre-loaded SHACL shapes.
            shapes_path: Optional path to SHACL shapes file.
            ontology_version: Version hash for audit.
            enable_shacl: Whether to run SHACL validation.
        """
        self._ontology = ontology_graph
        self._shapes_graph = shapes_graph
        self._shapes_path = shapes_path
        self._ontology_version = ontology_version
        self._enable_shacl = enable_shacl
        self._converter = ActionConverter()
        self._shacl_engine = SHACLEngine(cache_shapes=True)

    def validate(self, action: AgentAction) -> ValidationResult:
        """Validate an agent action against ontology and SHACL.

        Args:
            action: The agent action to validate.

        Returns:
            ValidationResult with allowed/violations/reasoning.
        """
        # Convert action to RDF
        data_graph = self._converter.to_rdf(action)

        if not self._enable_shacl or (not self._shapes_graph and not self._shapes_path):
            # No SHACL - basic RDF structure check only
            return ValidationResult(
                allowed=True,
                deterministic=True,
                violations=[],
                reasoning="No SHACL shapes configured; basic structure accepted.",
                validation_time_ms=0.0,
                ontology_version=self._ontology_version,
                shapes_applied=[],
            )

        # Run SHACL validation
        shapes_input = self._shapes_graph if self._shapes_graph else self._shapes_path
        conforms, violations, time_ms = self._shacl_engine.validate(
            data_graph, shapes_input, self._ontology
        )

        shapes_applied = ["default"]  # Could be extracted from shapes graph

        if conforms:
            reasoning = "Action conforms to all SHACL constraints."
        else:
            reasoning = f"Action violated {len(violations)} constraint(s): " + "; ".join(
                v.message for v in violations[:3]
            )

        return ValidationResult(
            allowed=conforms,
            deterministic=True,
            violations=violations,
            reasoning=reasoning,
            validation_time_ms=time_ms,
            ontology_version=self._ontology_version,
            shapes_applied=shapes_applied,
        )
