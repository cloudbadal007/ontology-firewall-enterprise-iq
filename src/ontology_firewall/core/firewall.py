"""
OntologyFirewall — Deterministic semantic validation for AI agent actions.

This is the core class that intercepts agent actions (tool calls, MCP requests,
A2A messages) and validates them against OWL ontologies and SHACL constraints
before allowing execution.

Design Principles:
- Every validation is deterministic and reproducible
- Zero tolerance for semantically invalid actions
- Full audit trail for every decision (allow/block)
- Platform-agnostic: works with Microsoft IQ, ServiceNow, or any MCP-compatible agent
- Sub-100ms validation latency target for production use
"""

import sys
from datetime import datetime
from pathlib import Path

import click

from ontology_firewall.core.action_converter import ActionConverter
from ontology_firewall.core.models import (
    AgentAction,
    AuditEntry,
    FirewallConfig,
    GuardResult,
    ValidationResult,
)
from ontology_firewall.core.ontology_loader import OntologyLoader, OntologyLoadError
from ontology_firewall.core.validator import Validator
from ontology_firewall.audit.trail import AuditTrail
from ontology_firewall.constraints.constraint_registry import ConstraintRegistry
from ontology_firewall.constraints.shacl_engine import SHACLEngine
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class OntologyFirewall:
    """Deterministic semantic validation for AI agent actions.

    Intercepts and validates every agent action against OWL ontologies
    and SHACL constraints before allowing execution.
    """

    def __init__(
        self,
        ontology_path: str | Path,
        shapes_path: str | Path,
        config: FirewallConfig | None = None,
        enable_reasoning: bool = True,
        cache_ontology: bool = True,
        audit_enabled: bool = True,
        strict_mode: bool = True,
    ) -> None:
        """Initialize the ontology firewall.

        Args:
            ontology_path: Path to OWL ontology file (.ttl, .owl, .rdf).
            shapes_path: Path to SHACL shapes file (.ttl).
            config: Optional FirewallConfig (overrides individual params).
            enable_reasoning: Enable OWL/RDFS reasoning.
            cache_ontology: Cache loaded ontology in memory.
            audit_enabled: Enable audit trail logging.
            strict_mode: Block on any violation; permissive logs but allows.
        """
        if config:
            ontology_path = config.ontology_path
            shapes_path = config.shapes_path
            enable_reasoning = config.enable_reasoning
            cache_ontology = config.cache_ontology
            audit_enabled = config.audit_enabled
            strict_mode = config.strict_mode

        self._ontology_path = Path(ontology_path)
        self._shapes_path = Path(shapes_path)
        self._enable_reasoning = enable_reasoning
        self._cache_ontology = cache_ontology
        self._audit_enabled = audit_enabled
        self._strict_mode = strict_mode

        self._loader = OntologyLoader(cache=cache_ontology, enable_reasoning=enable_reasoning)
        self._audit_trail = AuditTrail()
        self._constraint_registry = ConstraintRegistry()
        self._validator: Validator | None = None
        self._ontology_version = ""
        self._actions_validated = 0

        # Load ontology and shapes on init
        self._load_ontology_and_shapes()

    def _load_ontology_and_shapes(self) -> None:
        """Load ontology and initialize validator."""
        try:
            ontology_graph, self._ontology_version = self._loader.load(self._ontology_path)
            self._validator = Validator(
                ontology_graph=ontology_graph,
                shapes_path=self._shapes_path,
                ontology_version=self._ontology_version,
                enable_shacl=True,
            )
            logger.info("firewall_initialized", ontology=str(self._ontology_path))
        except OntologyLoadError as e:
            logger.error("firewall_init_failed", error=str(e))
            raise

    def validate_action(self, action: AgentAction) -> ValidationResult:
        """Validate a proposed agent action against the ontology and SHACL shapes.

        Args:
            action: The agent action to validate.

        Returns:
            ValidationResult with pass/fail and full reasoning.
        """
        if not self._validator:
            return ValidationResult(
                allowed=False,
                deterministic=True,
                violations=[],
                reasoning="Firewall not initialized - ontology failed to load.",
            )

        result = self._validator.validate(action)

        # Apply strict vs permissive mode
        if not self._strict_mode and not result.allowed:
            # Permissive: log but allow
            result = ValidationResult(
                allowed=True,
                deterministic=result.deterministic,
                violations=result.violations,
                reasoning=result.reasoning + " (Permissive mode: allowed despite violations)",
                validation_time_ms=result.validation_time_ms,
                ontology_version=result.ontology_version,
                shapes_applied=result.shapes_applied,
            )

        self._actions_validated += 1

        if self._audit_enabled:
            status = "ALLOWED" if result.allowed else "BLOCKED"
            audit_id = self._audit_trail.generate_audit_id()
            self._audit_trail.append(
                audit_id=audit_id,
                agent_id=action.agent_id,
                action_type=action.action_type,
                status=status,
                validation=result,
            )

        return result

    def guard_mcp_tool_call(
        self,
        tool_name: str,
        parameters: dict,
        agent_id: str = "unknown",
    ) -> GuardResult:
        """Intercept an MCP tool call, validate, return ALLOWED or BLOCKED.

        Args:
            tool_name: Name of the MCP tool being called.
            parameters: Tool call parameters.
            agent_id: Identifier of the calling agent.

        Returns:
            GuardResult with status, validation details, and audit_id.
        """
        action = AgentAction(
            agent_id=agent_id,
            action_type=tool_name,
            target_entity=tool_name,
            parameters=parameters,
            timestamp=datetime.utcnow(),
            source_platform="mcp",
            mcp_tool_name=tool_name,
        )
        validation = self.validate_action(action)

        audit_id = ""
        if self._audit_enabled:
            entries = self._audit_trail.get_entries(agent_id=agent_id, last_n=1)
            if entries:
                audit_id = entries[0].audit_id

        status = "ALLOWED" if validation.allowed else "BLOCKED"
        recommendation = None
        if not validation.allowed and validation.violations:
            recommendation = f"Fix: {validation.violations[0].message}"

        return GuardResult(
            status=status,
            tool=tool_name,
            agent_id=agent_id,
            validation=validation,
            recommendation=recommendation,
            audit_id=audit_id,
        )

    def guard_a2a_message(
        self,
        source_agent: str,
        target_agent: str,
        message: dict,
    ) -> GuardResult:
        """Validate an Agent-to-Agent (A2A) message for semantic consistency.

        Args:
            source_agent: Source agent identifier.
            target_agent: Target agent identifier.
            message: The message payload.

        Returns:
            GuardResult with validation status.
        """
        action = AgentAction(
            agent_id=source_agent,
            action_type="A2A_message",
            target_entity=target_agent,
            parameters={"target": target_agent, **message},
            timestamp=datetime.utcnow(),
            source_platform="a2a",
            mcp_tool_name=None,
        )
        validation = self.validate_action(action)

        audit_id = ""
        if self._audit_enabled:
            entries = self._audit_trail.get_entries(agent_id=source_agent, last_n=1)
            if entries:
                audit_id = entries[0].audit_id

        return GuardResult(
            status="ALLOWED" if validation.allowed else "BLOCKED",
            tool="A2A_message",
            agent_id=source_agent,
            validation=validation,
            recommendation=validation.violations[0].message if validation.violations else None,
            audit_id=audit_id,
        )

    def register_constraint(self, shape_graph: object) -> None:
        """Dynamically register additional SHACL constraints at runtime.

        Args:
            shape_graph: RDF Graph or path to SHACL shapes file.
        """
        self._constraint_registry.register(shape_graph)
        # Merge with main validator - would require validator to support dynamic shapes
        logger.info("constraint_registered")

    def get_audit_trail(
        self,
        agent_id: str | None = None,
        last_n: int = 100,
    ) -> list[AuditEntry]:
        """Retrieve the deterministic audit trail for compliance reporting.

        Args:
            agent_id: Filter by agent (None = all).
            last_n: Maximum entries to return.

        Returns:
            List of AuditEntry (most recent first).
        """
        return self._audit_trail.get_entries(agent_id=agent_id, last_n=last_n)

    def health_check(self) -> dict:
        """Return firewall status for monitoring.

        Returns:
            Dict with ontology status, shapes count, latency stats, actions count.
        """
        shacl_engine = SHACLEngine()
        # Get latency from validator's shacl engine - we need to expose it
        latency_stats = {"p50_ms": 0.0, "p99_ms": 0.0}

        return {
            "status": "healthy" if self._validator else "degraded",
            "ontology_loaded": self._validator is not None,
            "ontology_version": self._ontology_version[:12] if self._ontology_version else "",
            "shapes_path": str(self._shapes_path),
            "validation_latency_p50_ms": latency_stats.get("p50_ms", 0),
            "validation_latency_p99_ms": latency_stats.get("p99_ms", 0),
            "actions_validated": self._actions_validated,
        }


def cli_validate() -> None:
    """CLI entry point for of-validate command."""
    firewal_path = Path(__file__).parent.parent.parent.parent / "ontologies"
    click.echo("Ontology Firewall - Validate command. Use --help for options.")
    click.echo("Example: of-validate --ontology ontologies/examples/benefits_eligibility.ttl")


if __name__ == "__main__":
    cli_validate()
