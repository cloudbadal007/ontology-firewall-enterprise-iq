"""Integration tests: MCP server."""

from pathlib import Path

import pytest

from ontology_firewall.bridges.mcp_bridge import MCPBridge
from ontology_firewall.core.firewall import OntologyFirewall


@pytest.fixture
def mcp_bridge():
    """MCP bridge with benefits firewall."""
    base = Path(__file__).parent.parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    return MCPBridge(firewall=firewall)


def test_mcp_bridge_valid_call(mcp_bridge):
    """Valid MCP call passes."""
    result = mcp_bridge.guard_tool_call(
        tool_name="ApproveBenefit",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        agent_id="mcp-agent",
    )
    assert result["status"] == "ALLOWED"


def test_mcp_bridge_blocked_call(mcp_bridge):
    """Invalid MCP call blocked."""
    result = mcp_bridge.guard_tool_call(
        tool_name="ApproveBenefit",
        parameters={"applicantStatus": "Active"},
        agent_id="mcp-agent",
    )
    assert result["status"] == "BLOCKED"
