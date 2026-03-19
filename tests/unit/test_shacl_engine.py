"""Unit tests for SHACL constraint engine."""

from pathlib import Path

import pytest

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF

from ontology_firewall.constraints.shacl_engine import SHACLEngine


@pytest.fixture
def shapes_path():
    """Path to benefits shapes."""
    return Path(__file__).parent.parent.parent / "ontologies/shapes/benefits_shapes.ttl"


@pytest.fixture
def engine():
    """SHACL engine instance."""
    return SHACLEngine(cache_shapes=True)


def test_shacl_min_count_violation(engine, shapes_path):
    """Missing required property detected."""
    data = Graph()
    of = Namespace("https://ontology-firewall.example.org/")
    subj = URIRef("https://example.org/action/1")
    data.add((subj, RDF.type, of.ApproveBenefit))
    # Missing applicantStatus, incomeVerified, etc.
    conforms, violations, _ = engine.validate(data, shapes_path)
    assert conforms is False
    assert len(violations) >= 1


def test_shacl_enum_violation(engine, shapes_path):
    """Invalid enum value detected."""
    data = Graph()
    of = Namespace("https://ontology-firewall.example.org/")
    subj = URIRef("https://example.org/action/1")
    data.add((subj, RDF.type, of.ApproveBenefit))
    data.add((subj, of.applicantStatus, Literal("InvalidStatus")))
    data.add((subj, of.incomeVerified, Literal(True)))
    data.add((subj, of.annualIncome, Literal(18000)))
    data.add((subj, of.enrollmentComplete, Literal(True)))
    conforms, violations, _ = engine.validate(data, shapes_path)
    assert conforms is False


def test_valid_graph_conforms(engine, shapes_path):
    """Fully valid graph passes all shapes."""
    data = Graph()
    of = Namespace("https://ontology-firewall.example.org/")
    subj = URIRef("https://example.org/action/1")
    data.add((subj, RDF.type, of.ApproveBenefit))
    data.add((subj, of.applicantStatus, Literal("Enrolled")))
    data.add((subj, of.incomeVerified, Literal(True)))
    data.add((subj, of.annualIncome, Literal(18000)))
    data.add((subj, of.enrollmentComplete, Literal(True)))
    conforms, violations, _ = engine.validate(data, shapes_path)
    assert conforms is True
    assert len(violations) == 0


def test_active_status_blocked(engine, shapes_path):
    """Active status fails validation (must be Enrolled or Renewed)."""
    data = Graph()
    of = Namespace("https://ontology-firewall.example.org/")
    subj = URIRef("https://example.org/action/1")
    data.add((subj, RDF.type, of.ApproveBenefit))
    data.add((subj, of.applicantStatus, Literal("Active")))
    data.add((subj, of.incomeVerified, Literal(True)))
    data.add((subj, of.annualIncome, Literal(18000)))
    data.add((subj, of.enrollmentComplete, Literal(True)))
    conforms, violations, _ = engine.validate(data, shapes_path)
    assert conforms is False
