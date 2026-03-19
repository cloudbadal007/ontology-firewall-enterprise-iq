#!/usr/bin/env python3
"""Customer refund validation example."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.firewall import OntologyFirewall


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/customer_refund.ttl",
        shapes_path=base / "ontologies/shapes/customer_refund_shapes.ttl",
    )
    result = firewall.guard_mcp_tool_call(
        tool_name="ProcessRefund",
        parameters={"refundAmount": 50, "customerTier": "Silver", "fraudScore": 0.1},
        agent_id="refund-agent",
    )
    print(f"Status: {result.status}")


if __name__ == "__main__":
    main()
