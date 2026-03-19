#!/usr/bin/env python3
"""Enterprise procurement validation example."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.firewall import OntologyFirewall


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/procurement.ttl",
        shapes_path=base / "ontologies/shapes/procurement_shapes.ttl",
    )
    result = firewall.guard_mcp_tool_call(
        tool_name="SubmitPurchaseOrder",
        parameters={"orderAmount": 5000, "vendorStatus": "Active", "budgetRemaining": 10000},
        agent_id="procurement-agent",
    )
    print(f"Status: {result.status}")


if __name__ == "__main__":
    main()
