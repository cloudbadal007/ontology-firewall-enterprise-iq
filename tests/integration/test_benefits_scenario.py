"""Integration tests: Benefits eligibility scenario (the Medium article scenario)."""

from datetime import datetime
from pathlib import Path

import pytest

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


@pytest.fixture
def benefits_firewall():
    """Benefits firewall."""
    base = Path(__file__).parent.parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
        strict_mode=True,
    )


def test_contextually_insane_agent_blocked(benefits_firewall):
    """THE scenario: agent tries to approve when applicantStatus=Active (in-progress), blocked."""
    action = AgentAction(
        agent_id="gpt-4-agent",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Active",  # Active = in-progress, NOT enrolled!
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="microsoft_iq",
        mcp_tool_name=None,
    )
    result = benefits_firewall.validate_action(action)
    assert result.allowed is False
    assert any("Enrolled" in v.message or "Renewed" in v.message or "applicantStatus" in v.message
               for v in result.violations)


def test_valid_benefit_approval_passes(benefits_firewall):
    """Enrolled applicant with valid income passes."""
    action = AgentAction(
        agent_id="agent-1",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="servicenow",
        mcp_tool_name=None,
    )
    result = benefits_firewall.validate_action(action)
    assert result.allowed is True


def test_income_threshold_exceeded_blocked(benefits_firewall):
    """Income above SNAP threshold blocked."""
    action = AgentAction(
        agent_id="agent-1",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 50000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="custom",
        mcp_tool_name=None,
    )
    result = benefits_firewall.validate_action(action)
    assert result.allowed is False


def test_enrollment_workflow_required(benefits_firewall):
    """Approval without completed enrollment blocked."""
    action = AgentAction(
        agent_id="agent-1",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": False,
        },
        timestamp=datetime.utcnow(),
        source_platform="custom",
        mcp_tool_name=None,
    )
    result = benefits_firewall.validate_action(action)
    assert result.allowed is False


def test_full_happy_path(benefits_firewall):
    """Complete valid workflow from application to approval."""
    action = AgentAction(
        agent_id="agent-1",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Renewed",
            "incomeVerified": True,
            "annualIncome": 20000,
            "householdSize": 4,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="microsoft_iq",
        mcp_tool_name=None,
    )
    result = benefits_firewall.validate_action(action)
    assert result.allowed is True
