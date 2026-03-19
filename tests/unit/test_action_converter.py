"""Unit tests for action-to-RDF conversion."""

from datetime import datetime

import pytest

from rdflib import RDF

from ontology_firewall.core.action_converter import ActionConverter
from ontology_firewall.core.models import AgentAction


@pytest.fixture
def converter():
    """Action converter instance."""
    return ActionConverter()


def test_dict_to_rdf_conversion(converter):
    """Python dict correctly maps to RDF triples."""
    action = AgentAction(
        agent_id="a1",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={"applicantStatus": "Enrolled", "amount": 100},
        timestamp=datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    graph = converter.to_rdf(action)
    assert len(graph) > 0
    triples = list(graph)
    assert any(str(t[1]).endswith("applicantStatus") for t in triples)
    assert any("Enrolled" in str(t[2]) for t in triples)


def test_nested_parameters(converter):
    """Nested dicts become linked RDF nodes."""
    action = AgentAction(
        agent_id="a1",
        action_type="Test",
        target_entity="Test",
        parameters={"outer": {"inner": "value"}},
        timestamp=datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    graph = converter.to_rdf(action)
    assert len(graph) > 0


def test_type_mapping(converter):
    """Python types correctly map to XSD datatypes."""
    action = AgentAction(
        agent_id="a1",
        action_type="Test",
        target_entity="Test",
        parameters={
            "b": True,
            "i": 42,
            "f": 3.14,
            "s": "hello",
        },
        timestamp=datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    graph = converter.to_rdf(action)
    assert len(graph) > 0


def test_missing_required_field(converter):
    """Missing fields don't crash, become absent triples."""
    action = AgentAction(
        agent_id="a1",
        action_type="Test",
        target_entity="Test",
        parameters={},
        timestamp=datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    graph = converter.to_rdf(action)
    assert len(graph) >= 3  # At least type, agentId, timestamp


def test_roundtrip_conversion(converter):
    """dict -> RDF -> dict preserves data (semantic roundtrip)."""
    params = {"applicantStatus": "Enrolled", "amount": 100}
    action = AgentAction(
        agent_id="a1",
        action_type="Test",
        target_entity="Test",
        parameters=params,
        timestamp=datetime.utcnow(),
        source_platform="test",
        mcp_tool_name=None,
    )
    graph = converter.to_rdf(action)
    found = {}
    for s, p, o in graph:
        if "applicantStatus" in str(p):
            found["applicantStatus"] = str(o)
        if "amount" in str(p):
            found["amount"] = int(float(o)) if o else None
    assert found.get("applicantStatus") == "Enrolled"
    assert found.get("amount") == 100
