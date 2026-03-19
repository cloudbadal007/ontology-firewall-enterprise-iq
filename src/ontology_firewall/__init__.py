"""
Ontology Firewall for Enterprise IQ — Deterministic semantic validation for AI agents.

A validation layer that sits between AI agents and their tool/MCP execution layer,
preventing "contextually insane" decisions by validating every agent action against
OWL ontologies and SHACL constraints at runtime.

This tool bridges Microsoft IQ (Work IQ, Fabric IQ, Foundry IQ) and ServiceNow
AI Control Tower / AI Gateway — providing the semantic validation layer both lack.
"""

__version__ = "0.1.0"

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import (
    AgentAction,
    AuditEntry,
    GuardResult,
    ValidationResult,
    Violation,
)

__all__ = [
    "__version__",
    "OntologyFirewall",
    "AgentAction",
    "ValidationResult",
    "Violation",
    "GuardResult",
    "AuditEntry",
]
