#!/usr/bin/env python3
"""Microsoft Fabric IQ integration example (mock mode)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.bridges.fabric_iq_bridge import FabricIQBridge, MockFabricIQAdapter
from ontology_firewall.core.firewall import OntologyFirewall


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    bridge = FabricIQBridge(firewall=firewall, use_mock=True)
    bridge.sync_ontology()
    mock = MockFabricIQAdapter()
    model = mock.get_semantic_model()
    print(f"Mock Fabric IQ model: {model}")


if __name__ == "__main__":
    main()
