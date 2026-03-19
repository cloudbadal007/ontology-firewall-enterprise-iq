"""
Data models for the ontology firewall.

Defines the core structures for agent actions, validation results,
violations, guard results, and audit entries.
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class AgentAction:
    """Represents a proposed agent action for validation.

    Attributes:
        agent_id: Identifier of the proposing agent.
        action_type: Type of action (e.g., "ApproveBenefit", "ProcessRefund").
        target_entity: Target entity type (e.g., "BenefitApplication", "RefundRequest").
        parameters: The action parameters as key-value pairs.
        timestamp: When the action was proposed.
        source_platform: Origin platform ("microsoft_iq", "servicenow", "custom").
        mcp_tool_name: Optional MCP tool name if this is an MCP call.
    """

    agent_id: str
    action_type: str
    target_entity: str
    parameters: dict[str, Any]
    timestamp: datetime
    source_platform: str
    mcp_tool_name: str | None = None


@dataclass(frozen=True)
class Violation:
    """A single SHACL or OWL constraint violation.

    Attributes:
        constraint_name: Name of the violated constraint.
        severity: Violation severity ("Violation", "Warning", "Info").
        message: Human-readable violation message.
        focus_node: The RDF node that failed validation.
        result_path: The property path that failed.
        expected_value: Expected value for the constraint.
        actual_value: Actual value that caused the violation.
    """

    constraint_name: str
    severity: str
    message: str
    focus_node: str
    result_path: str
    expected_value: str | None = None
    actual_value: str | None = None


@dataclass
class ValidationResult:
    """Result of validating an agent action against ontology and SHACL.

    Attributes:
        allowed: Whether the action was allowed (passed validation).
        deterministic: Always True — every check is reproducible.
        violations: List of constraint violations if any.
        reasoning: Human-readable validation reasoning.
        validation_time_ms: Time taken for validation in milliseconds.
        ontology_version: Version or identifier of the ontology used.
        shapes_applied: List of SHACL shape names applied.
    """

    allowed: bool
    deterministic: bool = True
    violations: list[Violation] = field(default_factory=list)
    reasoning: str = ""
    validation_time_ms: float = 0.0
    ontology_version: str = ""
    shapes_applied: list[str] = field(default_factory=list)


@dataclass
class GuardResult:
    """Result of guarding an MCP tool call or A2A message.

    Attributes:
        status: "ALLOWED" or "BLOCKED".
        tool: The tool or message type being guarded.
        agent_id: Identifier of the agent.
        validation: The underlying validation result.
        recommendation: Suggested fix if blocked.
        audit_id: Unique ID for audit trail lookup.
    """

    status: str
    tool: str
    agent_id: str
    validation: ValidationResult
    recommendation: str | None = None
    audit_id: str = ""


@dataclass(frozen=True)
class AuditEntry:
    """Immutable audit trail entry for compliance reporting.

    Attributes:
        audit_id: Unique identifier for this audit entry.
        timestamp: When the validation occurred.
        agent_id: Identifier of the agent.
        action_type: Type of action validated.
        status: "ALLOWED" or "BLOCKED".
        violations: List of violations (empty if allowed).
        validation_time_ms: Validation duration in milliseconds.
        deterministic: Always True for audit integrity.
    """

    audit_id: str
    timestamp: datetime
    agent_id: str
    action_type: str
    status: str
    violations: tuple[Violation, ...]
    validation_time_ms: float
    deterministic: bool = True


@dataclass
class FirewallConfig:
    """Configuration for the ontology firewall.

    Attributes:
        ontology_path: Path to OWL ontology file.
        shapes_path: Path to SHACL shapes file.
        enable_reasoning: Enable OWL/RDFS reasoning.
        cache_ontology: Cache loaded ontology in memory.
        audit_enabled: Enable audit trail logging.
        strict_mode: Block on any violation; permissive logs but allows.
    """

    ontology_path: str | Path
    shapes_path: str | Path
    enable_reasoning: bool = True
    cache_ontology: bool = True
    audit_enabled: bool = True
    strict_mode: bool = True
