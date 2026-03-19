"""Integration tests: Procurement scenario."""

from datetime import datetime
from pathlib import Path

import pytest

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


@pytest.fixture
def procurement_firewall():
    """Procurement firewall."""
    base = Path(__file__).parent.parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/procurement.ttl",
        shapes_path=base / "ontologies/shapes/procurement_shapes.ttl",
        strict_mode=True,
    )


def test_valid_procurement_passes(procurement_firewall):
    """Valid low-value order with active contract passes."""
    result = procurement_firewall.guard_mcp_tool_call(
        tool_name="SubmitPurchaseOrder",
        parameters={
            "orderAmount": 5000,
            "vendorStatus": "Active",
            "budgetRemaining": 10000,
        },
        agent_id="procurement-agent",
    )
    assert result.status == "ALLOWED"


def test_high_value_order_without_vp_approval_blocked(procurement_firewall):
    """$15K order without VP approval blocked."""
    result = procurement_firewall.guard_mcp_tool_call(
        tool_name="ApprovePurchaseOrder",
        parameters={
            "orderAmount": 15000,
            "approvalLevel": "Manager",
        },
        agent_id="procurement-agent",
    )
    assert result.status == "BLOCKED"


def test_expired_contract_blocks_order(procurement_firewall):
    """Order against expired contract blocked."""
    result = procurement_firewall.guard_mcp_tool_call(
        tool_name="SubmitPurchaseOrder",
        parameters={
            "orderAmount": 5000,
            "vendorStatus": "Active",
            "budgetRemaining": 10000,
            "contractExpired": True,
        },
        agent_id="procurement-agent",
    )
    assert result.status == "BLOCKED"


def test_budget_overrun_blocked(procurement_firewall):
    """Order exceeding remaining budget blocked."""
    result = procurement_firewall.guard_mcp_tool_call(
        tool_name="SubmitPurchaseOrder",
        parameters={
            "orderAmount": 15000,
            "vendorStatus": "Active",
            "budgetRemaining": 5000,
        },
        agent_id="procurement-agent",
    )
    assert result.status == "BLOCKED"
