"""
RDF graph utilities for the ontology firewall.

Provides helpers for working with rdflib graphs.
"""

from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, XSD

# Common namespaces for ontology firewall
OF = Namespace("https://ontology-firewall.example.org/")
SH = Namespace("http://www.w3.org/ns/shacl#")
OWL = Namespace("http://www.w3.org/2002/07/owl#")


def create_action_graph(base_uri: str = "https://ontology-firewall.example.org/action/") -> Graph:
    """Create an empty RDF graph for action representation.

    Args:
        base_uri: Base URI for action resources.

    Returns:
        Empty RDF Graph with common namespaces bound.
    """
    g = Graph()
    g.bind("of", OF)
    g.bind("sh", SH)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)
    return g


def merge_graphs(target: Graph, source: Graph) -> None:
    """Merge source graph into target graph in-place.

    Args:
        target: Graph to merge into.
        source: Graph to merge from.
    """
    target += source


def get_ontology_classes(graph: Graph, ontology_ns: str) -> set[str]:
    """Extract class URIs from an ontology graph.

    Args:
        graph: RDF graph containing ontology.
        ontology_ns: Namespace prefix or URI for ontology classes.

    Returns:
        Set of class names from the ontology.
    """
    classes = set()
    for s, p, o in graph.triples((None, RDF.type, RDFS.Class)):
        if isinstance(s, URIRef) and s:
            class_name = s.split("#")[-1] if "#" in str(s) else s.split("/")[-1]
            classes.add(class_name)
    for s, p, o in graph.triples((None, RDF.type, OWL.Class)):
        if isinstance(s, URIRef) and s:
            class_name = s.split("#")[-1] if "#" in str(s) else s.split("/")[-1]
            classes.add(class_name)
    return classes
