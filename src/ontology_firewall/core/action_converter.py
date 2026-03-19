"""
Converts agent actions to RDF graphs for validation.

Maps Python dicts and agent action parameters to RDF triples
that can be validated against SHACL shapes.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

from ontology_firewall.core.models import AgentAction
from ontology_firewall.utils.rdf_helpers import create_action_graph

logger = __import__("ontology_firewall.utils.logging", fromlist=["get_logger"]).get_logger(__name__)

# Base namespace for action resources
OF = Namespace("https://ontology-firewall.example.org/")
ACTION_NS = Namespace("https://ontology-firewall.example.org/action/")


class ActionConverter:
    """Converts AgentAction to RDF graph for SHACL validation."""

    def __init__(self, base_uri: str = "https://ontology-firewall.example.org/action/") -> None:
        """Initialize the action converter.

        Args:
            base_uri: Base URI for action resource identifiers.
        """
        self._base_uri = base_uri.rstrip("/") + "/"

    def to_rdf(self, action: AgentAction) -> Graph:
        """Convert an AgentAction to an RDF graph.

        Args:
            action: The agent action to convert.

        Returns:
            RDF Graph containing the action as triples.
        """
        graph = create_action_graph()
        graph.bind("of", OF)
        graph.bind("action", ACTION_NS)

        # Create subject for this action
        action_id = f"action_{action.agent_id}_{action.timestamp.timestamp():.0f}"
        subject = URIRef(self._base_uri + action_id)

        # Type triple
        if action.action_type:
            type_uri = self._to_uri(action.action_type)
            graph.add((subject, RDF.type, type_uri))

        # Target entity
        if action.target_entity:
            target_uri = self._to_uri(action.target_entity)
            graph.add((subject, OF.targetEntity, target_uri))

        # Agent and platform
        graph.add((subject, OF.agentId, Literal(action.agent_id, datatype=XSD.string)))
        graph.add((subject, OF.sourcePlatform, Literal(action.source_platform, datatype=XSD.string)))
        graph.add((subject, OF.timestamp, Literal(action.timestamp.isoformat(), datatype=XSD.dateTime)))

        if action.mcp_tool_name:
            graph.add((subject, OF.mcpToolName, Literal(action.mcp_tool_name, datatype=XSD.string)))

        # Convert parameters to RDF
        self._add_parameters(graph, subject, action.parameters)

        return graph

    def parameters_to_rdf(self, parameters: dict[str, Any], subject_uri: str | None = None) -> Graph:
        """Convert a parameter dict to RDF graph.

        Args:
            parameters: Dictionary of parameter key-value pairs.
            subject_uri: Optional base URI for the subject.

        Returns:
            RDF Graph with parameter triples.
        """
        graph = create_action_graph()
        subject = URIRef(subject_uri or self._base_uri + "params")
        self._add_parameters(graph, subject, parameters)
        return graph

    def _add_parameters(self, graph: Graph, subject: URIRef, params: dict[str, Any]) -> None:
        """Recursively add parameters to graph.

        Args:
            graph: Target RDF graph.
            subject: Subject node for the triples.
            params: Parameter dictionary.
        """
        for key, value in params.items():
            if value is None:
                continue
            pred = self._to_uri(key)
            if isinstance(value, dict):
                blank = URIRef(self._base_uri + f"blank_{hash(str(value)) % 10**10}")
                graph.add((subject, pred, blank))
                self._add_parameters(graph, blank, value)
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        blank = URIRef(self._base_uri + f"list_{hash(str(item)) % 10**10}_{i}")
                        graph.add((subject, pred, blank))
                        self._add_parameters(graph, blank, item)
                    else:
                        graph.add((subject, pred, self._to_literal(item)))
            else:
                graph.add((subject, pred, self._to_literal(value)))

    def _to_uri(self, name: str) -> URIRef:
        """Convert a name to URI (handles CamelCase and names with spaces)."""
        safe = name.replace(" ", "_").replace("#", "_")
        return URIRef(OF + safe)

    def _to_literal(self, value: Any) -> Literal:
        """Convert Python value to RDF Literal with appropriate XSD type."""
        if isinstance(value, bool):
            return Literal(value, datatype=XSD.boolean)
        if isinstance(value, int):
            # Use decimal for numeric constraints (income, amounts) to match SHACL
            return Literal(value, datatype=XSD.decimal)
        if isinstance(value, float):
            return Literal(value, datatype=XSD.double)
        if isinstance(value, Decimal):
            return Literal(float(value), datatype=XSD.decimal)
        if isinstance(value, datetime):
            return Literal(value.isoformat(), datatype=XSD.dateTime)
        # Use plain literal for strings to match SHACL sh:in enum values
        return Literal(str(value))
