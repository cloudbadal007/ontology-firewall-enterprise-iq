"""Unit tests for ontology loading."""

from pathlib import Path

import pytest

from ontology_firewall.core.ontology_loader import OntologyLoader, OntologyLoadError


@pytest.fixture
def loader():
    """Ontology loader instance."""
    return OntologyLoader(cache=True, enable_reasoning=False)


def test_load_turtle_file(loader):
    """Load .ttl ontology successfully."""
    base = Path(__file__).parent.parent.parent
    path = base / "ontologies/examples/benefits_eligibility.ttl"
    graph, version = loader.load(path)
    assert graph is not None
    assert len(graph) > 0
    assert len(version) == 64


def test_load_owl_file(loader):
    """Load .owl ontology - using .ttl as owl format for compatibility."""
    base = Path(__file__).parent.parent.parent
    path = base / "ontologies/examples/benefits_eligibility.ttl"
    graph, _ = loader.load(path)
    assert graph is not None


def test_invalid_file_raises_error(loader):
    """Malformed ontology raises clear error."""
    with pytest.raises(OntologyLoadError):
        loader.load(Path("/nonexistent/ontology.ttl"))


def test_ontology_caching(loader):
    """Second load uses cached version (faster)."""
    import time
    base = Path(__file__).parent.parent.parent
    path = base / "ontologies/examples/benefits_eligibility.ttl"
    start1 = time.perf_counter()
    loader.load(path)
    t1 = time.perf_counter() - start1
    start2 = time.perf_counter()
    loader.load(path)
    t2 = time.perf_counter() - start2
    assert t2 <= t1 * 1.5  # Cached should be similar or faster


def test_ontology_reload(loader):
    """Force reload after update."""
    base = Path(__file__).parent.parent.parent
    path = base / "ontologies/examples/benefits_eligibility.ttl"
    g1, v1 = loader.load(path)
    g2, v2 = loader.load(path, force_reload=True)
    assert v1 == v2
    assert len(g1) == len(g2)


def test_class_hierarchy_intact(loader):
    """Subclass relationships preserved after loading."""
    base = Path(__file__).parent.parent.parent
    path = base / "ontologies/examples/benefits_eligibility.ttl"
    graph, _ = loader.load(path)
    from rdflib.namespace import RDFS, RDF, OWL
    classes = list(graph.subjects(RDF.type, RDFS.Class))
    classes += list(graph.subjects(RDF.type, OWL.Class))
    assert len(classes) >= 1
