"""
Configuration management for the ontology firewall.

Loads configuration from environment variables and .env files.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from ontology_firewall.core.models import FirewallConfig

load_dotenv()


def get_config() -> FirewallConfig:
    """Load firewall configuration from environment.

    Returns:
        FirewallConfig populated from environment variables.
    """
    ontology_path = os.getenv("ONTOLOGY_PATH", "ontologies/examples/benefits_eligibility.ttl")
    shapes_path = os.getenv("SHAPES_PATH", "ontologies/shapes/benefits_shapes.ttl")
    enable_reasoning = os.getenv("ENABLE_REASONING", "true").lower() == "true"
    cache_ontology = os.getenv("CACHE_ONTOLOGY", "true").lower() == "true"
    audit_enabled = os.getenv("AUDIT_ENABLED", "true").lower() == "true"
    strict_mode = os.getenv("STRICT_MODE", "true").lower() == "true"

    return FirewallConfig(
        ontology_path=Path(ontology_path),
        shapes_path=Path(shapes_path),
        enable_reasoning=enable_reasoning,
        cache_ontology=cache_ontology,
        audit_enabled=audit_enabled,
        strict_mode=strict_mode,
    )
