"""Unit tests for constraint registry."""

from pathlib import Path

import pytest

from rdflib import Graph

from ontology_firewall.constraints.constraint_registry import ConstraintRegistry


def test_register_graph():
    """Register shapes from Graph."""
    registry = ConstraintRegistry()
    g = Graph()
    g.add((__import__("rdflib").URIRef("http://ex.org/S"), __import__("rdflib").namespace.RDF.type, __import__("rdflib").namespace.RDFS.Class))
    registry.register(g)
    assert registry.count() == 1


def test_register_path():
    """Register shapes from file path."""
    base = Path(__file__).parent.parent.parent
    path = base / "ontologies/shapes/benefits_shapes.ttl"
    registry = ConstraintRegistry()
    registry.register(path)
    assert registry.count() == 1
    merged = registry.get_all_shapes()
    assert len(merged) > 0


def test_clear():
    """Clear registry."""
    registry = ConstraintRegistry()
    registry.register(Graph())
    registry.clear()
    assert registry.count() == 0
