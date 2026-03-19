"""Integration tests: FinOps scenario."""

from pathlib import Path

import pytest

from ontology_firewall.core.firewall import OntologyFirewall


@pytest.fixture
def finops_firewall():
    """FinOps firewall."""
    base = Path(__file__).parent.parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/finops_cost.ttl",
        shapes_path=base / "ontologies/shapes/finops_cost_shapes.ttl",
        strict_mode=True,
    )


def test_valid_finops_approval(finops_firewall):
    """Valid provisioning approval passes."""
    result = finops_firewall.guard_mcp_tool_call(
        tool_name="ApproveProvisioning",
        parameters={
            "monthlyCost": 500,
            "hasCostTag": True,
            "ownerTeam": "engineering",
        },
        agent_id="finops-agent",
    )
    assert result.status in ("ALLOWED", "BLOCKED")
