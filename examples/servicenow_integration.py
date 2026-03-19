#!/usr/bin/env python3
"""ServiceNow AI Gateway integration example (mock mode)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.bridges.servicenow_bridge import ServiceNowBridge
from ontology_firewall.core.firewall import OntologyFirewall


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    bridge = ServiceNowBridge(firewall=firewall, use_mock=True)
    result = bridge.validate_control_tower_action(
        action={"tool": "ApproveBenefit", "parameters": {"applicantStatus": "Enrolled", "incomeVerified": True}},
        agent_id="servicenow-agent",
    )
    print(f"ServiceNow validation: {result}")


if __name__ == "__main__":
    main()
