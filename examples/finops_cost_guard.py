#!/usr/bin/env python3
"""FinOps cloud cost validation example."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.firewall import OntologyFirewall


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/finops_cost.ttl",
        shapes_path=base / "ontologies/shapes/finops_cost_shapes.ttl",
    )
    result = firewall.guard_mcp_tool_call(
        tool_name="ApproveProvisioning",
        parameters={"monthlyCost": 500, "hasCostTag": True, "ownerTeam": "engineering"},
        agent_id="finops-agent",
    )
    print(f"Status: {result.status}")


if __name__ == "__main__":
    main()
