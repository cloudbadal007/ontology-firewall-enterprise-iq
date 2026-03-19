#!/usr/bin/env python3
"""Validate OWL ontology for consistency."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.ontology_loader import OntologyLoader, OntologyLoadError


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_ontology.py <ontology.ttl>")
        return 1
    path = Path(sys.argv[1])
    try:
        loader = OntologyLoader(cache=False)
        graph, version = loader.load(path)
        print(f"OK: {path} ({len(graph)} triples, version {version[:12]}...)")
        return 0
    except OntologyLoadError as e:
        print(f"Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
