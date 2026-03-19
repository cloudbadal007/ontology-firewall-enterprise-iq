"""Benchmark: Ontology loading and caching."""

from pathlib import Path

import pytest


def test_ontology_load_benchmark(benchmark):
    """Benchmark ontology load time."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
    from ontology_firewall.core.ontology_loader import OntologyLoader
    base = Path(__file__).parent.parent
    loader = OntologyLoader(cache=False)
    def load():
        return loader.load(base / "ontologies/examples/benefits_eligibility.ttl")
    result = benchmark(load)
    assert result[0] is not None
