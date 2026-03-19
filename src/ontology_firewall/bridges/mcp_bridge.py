"""
MCP Protocol Bridge for the ontology firewall.

Intercepts MCP tools/call requests before execution, validates against
ontology and SHACL, returns ALLOWED or BLOCKED in MCP response format.
"""

from typing import Any

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class MCPBridge:
    """Bridge that validates MCP tool calls through the ontology firewall."""

    def __init__(self, firewall: OntologyFirewall) -> None:
        """Initialize with a configured firewall.

        Args:
            firewall: OntologyFirewall instance for validation.
        """
        self._firewall = firewall

    def guard_tool_call(
        self,
        tool_name: str,
        parameters: dict[str, Any],
        agent_id: str = "unknown",
    ) -> dict[str, Any]:
        """Validate an MCP tool call and return MCP-formatted response.

        Args:
            tool_name: Name of the MCP tool.
            parameters: Tool call parameters.
            agent_id: Calling agent identifier.

        Returns:
            Dict with status (ALLOWED/BLOCKED), validation details, audit_id.
        """
        result = self._firewall.guard_mcp_tool_call(
            tool_name=tool_name,
            parameters=parameters,
            agent_id=agent_id,
        )
        return {
            "status": result.status,
            "tool": result.tool,
            "agent_id": result.agent_id,
            "allowed": result.validation.allowed,
            "violations": [
                {
                    "constraint": v.constraint_name,
                    "message": v.message,
                    "severity": v.severity,
                }
                for v in result.validation.violations
            ],
            "reasoning": result.validation.reasoning,
            "recommendation": result.recommendation,
            "audit_id": result.audit_id,
        }
