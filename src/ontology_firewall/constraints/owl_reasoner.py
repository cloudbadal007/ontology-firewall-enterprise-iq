"""
OWL reasoning module for the ontology firewall.

RDFS inference, class hierarchy, domain/range validation,
and consistency checking.
"""

import threading
from typing import Any

from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS, OWL

from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class OWLReasoner:
    """OWL/RDFS reasoning for ontology consistency and inference.

    Provides class hierarchy traversal, domain/range validation,
    and optional OWL RL reasoning via owlrl.
    """

    def __init__(self, cache_results: bool = True) -> None:
        """Initialize the OWL reasoner.

        Args:
            cache_results: Cache reasoning results for repeated validations.
        """
        self._cache: dict[str, Any] = {}
        self._cache_lock = threading.Lock()
        self._cache_enabled = cache_results

    def get_subclasses(self, ontology: Graph, class_uri: URIRef) -> set[URIRef]:
        """Get all subclasses of a class (including indirect).

        Args:
            ontology: Ontology graph.
            class_uri: The class to find subclasses of.

        Returns:
            Set of URIRefs for direct and indirect subclasses.
        """
        cache_key = f"subclasses_{class_uri}"
        if self._cache_enabled:
            with self._cache_lock:
                if cache_key in self._cache:
                    return self._cache[cache_key]

        subclasses = set()
        for s, p, o in ontology.triples((None, RDFS.subClassOf, class_uri)):
            if isinstance(s, URIRef):
                subclasses.add(s)
                subclasses.update(self.get_subclasses(ontology, s))

        if self._cache_enabled:
            with self._cache_lock:
                self._cache[cache_key] = subclasses

        return subclasses

    def get_superclasses(self, ontology: Graph, class_uri: URIRef) -> set[URIRef]:
        """Get all superclasses of a class.

        Args:
            ontology: Ontology graph.
            class_uri: The class to find superclasses of.

        Returns:
            Set of URIRefs for direct and indirect superclasses.
        """
        superclasses = set()
        for s, p, o in ontology.triples((class_uri, RDFS.subClassOf, None)):
            if isinstance(o, URIRef) and o != RDFS.Resource:
                superclasses.add(o)
                superclasses.update(self.get_superclasses(ontology, o))
        return superclasses

    def is_instance_of(self, ontology: Graph, instance_uri: URIRef, class_uri: URIRef) -> bool:
        """Check if instance is (directly or indirectly) of given class.

        Args:
            ontology: Ontology graph.
            instance_uri: The instance to check.
            class_uri: The class to check against.

        Returns:
            True if instance is of class (via rdf:type or subclass inference).
        """
        for s, p, o in ontology.triples((instance_uri, RDF.type, None)):
            if o == class_uri:
                return True
            if isinstance(o, URIRef):
                if class_uri in self.get_superclasses(ontology, o):
                    return True
        return False

    def get_property_domain(self, ontology: Graph, prop_uri: URIRef) -> set[URIRef]:
        """Get domain classes for a property.

        Args:
            ontology: Ontology graph.
            prop_uri: Property URI.

        Returns:
            Set of class URIs that are in the domain of the property.
        """
        domains = set()
        for s, p, o in ontology.triples((prop_uri, RDFS.domain, None)):
            if isinstance(o, URIRef):
                domains.add(o)
        return domains

    def get_property_range(self, ontology: Graph, prop_uri: URIRef) -> set[URIRef]:
        """Get range classes for a property.

        Args:
            ontology: Ontology graph.
            prop_uri: Property URI.

        Returns:
            Set of class URIs that are in the range of the property.
        """
        ranges = set()
        for s, p, o in ontology.triples((prop_uri, RDFS.range, None)):
            if isinstance(o, URIRef):
                ranges.add(o)
        return ranges

    def get_ontology_classes(self, ontology: Graph) -> set[URIRef]:
        """Get all OWL/RDFS classes defined in the ontology.

        Args:
            ontology: Ontology graph.

        Returns:
            Set of class URIRefs.
        """
        classes = set()
        for s, p, o in ontology.triples((None, RDF.type, RDFS.Class)):
            if isinstance(s, URIRef):
                classes.add(s)
        for s, p, o in ontology.triples((None, RDF.type, OWL.Class)):
            if isinstance(s, URIRef):
                classes.add(s)
        return classes

    def clear_cache(self) -> None:
        """Clear the reasoning cache."""
        with self._cache_lock:
            self._cache.clear()
        logger.debug("owl_reasoner_cache_cleared")
