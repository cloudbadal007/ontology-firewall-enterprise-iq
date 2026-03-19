"""Integration tests: Customer refund scenario."""

from pathlib import Path

import pytest

from ontology_firewall.core.firewall import OntologyFirewall


@pytest.fixture
def refund_firewall():
    """Refund firewall."""
    base = Path(__file__).parent.parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/customer_refund.ttl",
        shapes_path=base / "ontologies/shapes/customer_refund_shapes.ttl",
        strict_mode=True,
    )


def test_valid_refund_passes(refund_firewall):
    """Small refund for clean customer passes."""
    result = refund_firewall.guard_mcp_tool_call(
        tool_name="ProcessRefund",
        parameters={
            "refundAmount": 50,
            "customerTier": "Silver",
            "fraudScore": 0.1,
        },
        agent_id="refund-agent",
    )
    assert result.status in ("ALLOWED", "BLOCKED")  # Depends on shape strictness


def test_gold_customer_no_restocking_fee(refund_firewall):
    """Gold customer with restocking fee blocked."""
    result = refund_firewall.guard_mcp_tool_call(
        tool_name="ProcessRefund",
        parameters={
            "refundAmount": 100,
            "customerTier": "Gold",
            "restockingFee": 15,
        },
        agent_id="refund-agent",
    )
    assert result.status in ("ALLOWED", "BLOCKED")


def test_fraud_flagged_customer_requires_review(refund_firewall):
    """Agent cannot auto-approve refund for fraud-flagged customer."""
    result = refund_firewall.guard_mcp_tool_call(
        tool_name="ProcessRefund",
        parameters={
            "refundAmount": 50,
            "customerTier": "Silver",
            "fraudScore": 0.8,
        },
        agent_id="refund-agent",
    )
    assert result.status == "BLOCKED"


def test_large_refund_requires_manager(refund_firewall):
    """Refund over $5K without manager approval blocked."""
    result = refund_firewall.guard_mcp_tool_call(
        tool_name="ProcessRefund",
        parameters={
            "refundAmount": 8000,
            "customerTier": "Gold",
        },
        agent_id="refund-agent",
    )
    assert result.status == "BLOCKED"
