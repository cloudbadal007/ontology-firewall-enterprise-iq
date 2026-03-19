"""Unit tests for MCP bridge."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from ontology_firewall.bridges.mcp_bridge import MCPBridge
from ontology_firewall.core.firewall import OntologyFirewall


@pytest.fixture
def firewall():
    """Firewall for MCP bridge."""
    base = Path(__file__).parent.parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )


@pytest.fixture
def mcp_bridge(firewall):
    """MCP bridge instance."""
    return MCPBridge(firewall=firewall)


def test_valid_mcp_call_passes(mcp_bridge):
    """Valid MCP tool call passes through."""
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


def test_invalid_mcp_call_blocked(mcp_bridge):
    """Invalid MCP call returns BLOCKED."""
    result = mcp_bridge.guard_tool_call(
        tool_name="ApproveBenefit",
        parameters={"applicantStatus": "Active"},
        agent_id="mcp-agent",
    )
    assert result["status"] == "BLOCKED"


def test_mcp_response_format(mcp_bridge):
    """Response matches expected format."""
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
    assert "status" in result
    assert "validation" in result or "allowed" in str(result).lower()


def test_mcp_tool_not_in_ontology(mcp_bridge):
    """Unknown tool handled gracefully (no crash)."""
    result = mcp_bridge.guard_tool_call(
        tool_name="NonExistentTool",
        parameters={"foo": "bar"},
        agent_id="mcp-agent",
    )
    assert "status" in result
    assert result["status"] in ("ALLOWED", "BLOCKED")


def test_mcp_parameters_validated(mcp_bridge):
    """Tool parameters validated against shapes."""
    result = mcp_bridge.guard_tool_call(
        tool_name="ApproveBenefit",
        parameters={
            "applicantStatus": "InvalidStatus",
            "incomeVerified": True,
        },
        agent_id="mcp-agent",
    )
    assert result["status"] == "BLOCKED"
