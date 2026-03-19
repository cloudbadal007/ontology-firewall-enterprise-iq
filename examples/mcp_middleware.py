#!/usr/bin/env python3
"""Deploy as MCP middleware — Validate tool calls before execution."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.bridges.mcp_bridge import MCPBridge
from ontology_firewall.core.firewall import OntologyFirewall


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    bridge = MCPBridge(firewall=firewall)
    result = bridge.guard_tool_call(
        tool_name="ApproveBenefit",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        agent_id="mcp-client",
    )
    print(f"MCP middleware result: {result['status']}")


if __name__ == "__main__":
    main()
