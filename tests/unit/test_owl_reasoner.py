"""Unit tests for OWL reasoning."""

from pathlib import Path

import pytest

from rdflib import Graph, URIRef

from ontology_firewall.constraints.owl_reasoner import OWLReasoner
from ontology_firewall.core.ontology_loader import OntologyLoader


@pytest.fixture
def ontology_graph():
    """Load benefits ontology."""
    base = Path(__file__).parent.parent.parent
    loader = OntologyLoader(cache=False, enable_reasoning=False)
    graph, _ = loader.load(base / "ontologies/examples/benefits_eligibility.ttl")
    return graph


@pytest.fixture
def reasoner():
    """OWL reasoner instance."""
    return OWLReasoner(cache_results=True)


def test_get_ontology_classes(reasoner, ontology_graph):
    """Extract classes from ontology."""
    classes = reasoner.get_ontology_classes(ontology_graph)
    assert len(classes) >= 1


def test_clear_cache(reasoner, ontology_graph):
    """Cache can be cleared."""
    reasoner.get_ontology_classes(ontology_graph)
    reasoner.clear_cache()
    # Should not raise
    reasoner.get_ontology_classes(ontology_graph)
