"""Unit tests for the SHACL validator."""

from pathlib import Path

import pytest

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF

from ontology_firewall.core.action_converter import ActionConverter
from ontology_firewall.core.models import AgentAction
from ontology_firewall.core.validator import Validator
from ontology_firewall.core.ontology_loader import OntologyLoader


@pytest.fixture
def ontology_graph():
    """Load benefits ontology."""
    base = Path(__file__).parent.parent.parent
    loader = OntologyLoader(cache=False)
    graph, _ = loader.load(base / "ontologies/examples/benefits_eligibility.ttl")
    return graph


@pytest.fixture
def shapes_path():
    """Path to benefits shapes."""
    return Path(__file__).parent.parent.parent / "ontologies/shapes/benefits_shapes.ttl"


@pytest.fixture
def validator(ontology_graph, shapes_path):
    """Validator instance."""
    return Validator(
        ontology_graph=ontology_graph,
        shapes_path=shapes_path,
        enable_shacl=True,
    )


def test_shacl_min_count_violation(validator):
    """Missing required property detected."""
    action = AgentAction(
        agent_id="test",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={},  # Missing required fields
        timestamp=__import__("datetime").datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    result = validator.validate(action)
    assert result.allowed is False
    assert any("required" in v.message.lower() or "minCount" in str(v) for v in result.violations)


def test_shacl_enum_violation(validator):
    """Invalid enum value detected."""
    action = AgentAction(
        agent_id="test",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "InvalidStatus",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=__import__("datetime").datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    result = validator.validate(action)
    assert result.allowed is False


def test_valid_graph_conforms(validator):
    """Fully valid graph passes all shapes."""
    action = AgentAction(
        agent_id="test",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=__import__("datetime").datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    result = validator.validate(action)
    assert result.allowed is True


def test_shacl_active_status_blocked(validator):
    """Active status (in-progress) is blocked for approval."""
    action = AgentAction(
        agent_id="test",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Active",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=__import__("datetime").datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    result = validator.validate(action)
    assert result.allowed is False
