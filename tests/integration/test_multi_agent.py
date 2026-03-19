"""Integration tests: Multi-agent validation scenario."""

from datetime import datetime
from pathlib import Path

import pytest

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


@pytest.fixture
def benefits_firewall():
    """Benefits firewall for multi-agent test."""
    base = Path(__file__).parent.parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
        strict_mode=True,
    )


def test_four_agents_same_hallucination_all_blocked(benefits_firewall):
    """Four agents propose same invalid action, all four blocked with identical reasoning."""
    invalid_action = AgentAction(
        agent_id="placeholder",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Active",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    agents = ["gpt-4", "claude", "gemini", "llama"]
    results = []
    for agent_id in agents:
        invalid_action.agent_id = agent_id
        result = benefits_firewall.validate_action(invalid_action)
        results.append((result.allowed, tuple(v.message for v in result.violations)))
    assert all(not r[0] for r in results)
    assert len(set(results)) == 1


def test_agents_different_platforms_same_ontology(benefits_firewall):
    """Microsoft agent and ServiceNow agent validated against same ontology."""
    action_params = {
        "applicantStatus": "Enrolled",
        "incomeVerified": True,
        "annualIncome": 18000,
        "enrollmentComplete": True,
    }
    r1 = benefits_firewall.guard_mcp_tool_call(
        tool_name="ApproveBenefit",
        parameters=action_params,
        agent_id="microsoft-iq-agent",
    )
    r2 = benefits_firewall.guard_mcp_tool_call(
        tool_name="ApproveBenefit",
        parameters=action_params,
        agent_id="servicenow-agent",
    )
    assert r1.status == r2.status == "ALLOWED"


def test_semantic_drift_detection():
    """Two agents using different entity definitions detected."""
    from ontology_firewall.bridges.a2a_bridge import A2ABridge
    from ontology_firewall.core.firewall import OntologyFirewall
    from pathlib import Path

    base = Path(__file__).parent.parent.parent
    fw = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    bridge = A2ABridge(fw)
    agent_a = {"entities": {"Customer": {"id": "required"}}}
    agent_b = {"entities": {"Client": {"id": "required"}}}
    drift = bridge.check_semantic_drift(agent_a, agent_b)
    assert drift["drift_detected"] is True
    assert "issues" in drift
