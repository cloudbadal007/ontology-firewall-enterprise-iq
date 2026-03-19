"""Constraint evaluation modules — SHACL and OWL reasoning."""

from ontology_firewall.constraints.shacl_engine import SHACLEngine
from ontology_firewall.constraints.owl_reasoner import OWLReasoner
from ontology_firewall.constraints.constraint_registry import ConstraintRegistry

__all__ = ["SHACLEngine", "OWLReasoner", "ConstraintRegistry"]
