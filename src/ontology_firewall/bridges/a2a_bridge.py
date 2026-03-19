"""
Agent-to-Agent (A2A) Protocol Bridge for the ontology firewall.

Validates that source and target agents share compatible semantic contracts.
Detects semantic drift between agents.
"""

from typing import Any

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class A2ABridge:
    """Bridge for validating A2A protocol messages."""

    def __init__(self, firewall: OntologyFirewall) -> None:
        """Initialize A2A bridge.

        Args:
            firewall: OntologyFirewall instance.
        """
        self._firewall = firewall

    def validate_message(
        self,
        source_agent: str,
        target_agent: str,
        message: dict[str, Any],
    ) -> dict[str, Any]:
        """Validate A2A message for semantic consistency.

        Args:
            source_agent: Source agent ID.
            target_agent: Target agent ID.
            message: Message payload.

        Returns:
            Validation result with status and compatibility info.
        """
        result = self._firewall.guard_a2a_message(
            source_agent=source_agent,
            target_agent=target_agent,
            message=message,
        )
        return {
            "status": result.status,
            "source": source_agent,
            "target": target_agent,
            "allowed": result.validation.allowed,
            "violations": [
                {"message": v.message, "severity": v.severity}
                for v in result.validation.violations
            ],
        }

    def check_semantic_drift(
        self,
        agent_a_schema: dict[str, Any],
        agent_b_schema: dict[str, Any],
    ) -> dict[str, Any]:
        """Detect semantic drift between two agent schemas.

        Args:
            agent_a_schema: Schema from agent A.
            agent_b_schema: Schema from agent B.

        Returns:
            Drift report with incompatibilities.
        """
        drift = []
        a_keys = set(agent_a_schema.get("entities", {}).keys())
        b_keys = set(agent_b_schema.get("entities", {}).keys())
        if a_keys != b_keys:
            drift.append({
                "type": "entity_mismatch",
                "only_in_a": list(a_keys - b_keys),
                "only_in_b": list(b_keys - a_keys),
            })
        return {"drift_detected": len(drift) > 0, "issues": drift}
