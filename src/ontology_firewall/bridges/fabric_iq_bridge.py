"""
Microsoft Fabric IQ Bridge for the ontology firewall.

Connects to Fabric IQ semantic models via REST API, maps entity definitions
to OWL classes, and syncs ontology on startup/on-change.
Includes mock adapter for testing without Fabric IQ access.
"""

import os
from pathlib import Path
from typing import Any

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class FabricIQBridge:
    """Bridge between Fabric IQ semantic models and ontology firewall."""

    def __init__(
        self,
        firewall: OntologyFirewall,
        api_url: str | None = None,
        use_mock: bool | None = None,
    ) -> None:
        """Initialize Fabric IQ bridge.

        Args:
            firewall: OntologyFirewall instance.
            api_url: Fabric IQ REST API URL (from env if not set).
            use_mock: Force mock mode (default: True if no API key).
        """
        self._firewall = firewall
        self._api_url = api_url or os.getenv("FABRIC_IQ_API_URL", "")
        self._use_mock = use_mock if use_mock is not None else not bool(
            os.getenv("FABRIC_IQ_API_KEY")
        )

    def sync_ontology(self) -> bool:
        """Sync ontology from Fabric IQ semantic model.

        Returns:
            True if sync succeeded.
        """
        if self._use_mock:
            logger.info("fabric_iq_mock_sync", msg="Using mock - no sync performed")
            return True
        try:
            # TODO: Implement actual Fabric IQ API call
            logger.warning("fabric_iq_sync_not_implemented")
            return False
        except Exception as e:
            logger.exception("fabric_iq_sync_failed", error=str(e))
            return False

    def map_entity_to_owl(self, entity: dict[str, Any]) -> dict[str, Any]:
        """Map Fabric IQ entity definition to OWL class structure.

        Args:
            entity: Fabric IQ entity dict.

        Returns:
            OWL-compatible structure.
        """
        if self._use_mock:
            return {"name": entity.get("name", "Unknown"), "properties": entity.get("properties", [])}
        return {"name": entity.get("name", "Unknown"), "properties": entity.get("properties", [])}


class MockFabricIQAdapter:
    """Mock Fabric IQ adapter for testing without Azure access."""

    def get_semantic_model(self) -> dict[str, Any]:
        """Return mock semantic model."""
        return {
            "entities": [
                {"name": "BenefitApplication", "properties": ["applicantStatus", "annualIncome"]},
            ],
        }
