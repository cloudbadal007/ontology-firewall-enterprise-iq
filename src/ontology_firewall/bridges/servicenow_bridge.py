"""
ServiceNow AI Gateway Bridge for the ontology firewall.

Registers as MCP server in ServiceNow AI Gateway, validates agent actions
routed through AI Control Tower. Includes mock adapter for testing.
"""

import os
from typing import Any

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class ServiceNowBridge:
    """Bridge between ServiceNow AI Gateway and ontology firewall."""

    def __init__(
        self,
        firewall: OntologyFirewall,
        instance: str | None = None,
        use_mock: bool | None = None,
    ) -> None:
        """Initialize ServiceNow bridge.

        Args:
            firewall: OntologyFirewall instance.
            instance: ServiceNow instance URL.
            use_mock: Force mock mode.
        """
        self._firewall = firewall
        self._instance = instance or os.getenv("SERVICENOW_INSTANCE", "")
        self._use_mock = use_mock if use_mock is not None else not bool(
            os.getenv("SERVICENOW_CLIENT_ID")
        )

    def validate_control_tower_action(
        self,
        action: dict[str, Any],
        agent_id: str = "unknown",
    ) -> dict[str, Any]:
        """Validate action from AI Control Tower.

        Args:
            action: Action payload from Control Tower.
            agent_id: Agent identifier.

        Returns:
            Validation result with ALLOWED/BLOCKED.
        """
        tool_name = action.get("tool", action.get("action_type", "Unknown"))
        params = action.get("parameters", action.get("params", {}))
        result = self._firewall.guard_mcp_tool_call(
            tool_name=tool_name,
            parameters=params,
            agent_id=agent_id,
        )
        return {
            "status": result.status,
            "validation": result.validation.reasoning,
            "audit_id": result.audit_id,
        }


class MockServiceNowAdapter:
    """Mock ServiceNow adapter for testing."""

    def get_cmdb_entities(self) -> list[dict]:
        """Mock CMDB entities."""
        return [{"sys_class_name": "cmdb_ci", "name": "Server"}]
