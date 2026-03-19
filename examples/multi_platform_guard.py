#!/usr/bin/env python3
"""Single firewall guarding Microsoft + ServiceNow agents."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.firewall import OntologyFirewall


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    params = {
        "applicantStatus": "Enrolled",
        "incomeVerified": True,
        "annualIncome": 18000,
        "enrollmentComplete": True,
    }
    r1 = firewall.guard_mcp_tool_call("ApproveBenefit", params, agent_id="microsoft-iq-agent")
    r2 = firewall.guard_mcp_tool_call("ApproveBenefit", params, agent_id="servicenow-agent")
    print(f"Microsoft IQ agent: {r1.status}")
    print(f"ServiceNow agent: {r2.status}")


if __name__ == "__main__":
    main()
